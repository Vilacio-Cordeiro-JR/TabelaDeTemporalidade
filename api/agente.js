'use strict';

/* ==========================================================================
   Função serverless do agente (Vercel, Node 18+)
   --------------------------------------------------------------------------
   GET  /api/agente  -> { ativo: true|false }
   POST /api/agente
     { modo: 'chat',     mensagens: [{ role: 'user'|'assistant', content }], candidatas: [string] }
     { modo: 'pesquisa', consulta: string,                                    candidatas: [string] }

   Chama qualquer API compatível com OpenAI (Groq por padrão). A chave fica
   só aqui, em variável de ambiente. Nada é gravado: nem conversa, nem log
   do conteúdo.

   Variáveis de ambiente (Vercel > Settings > Environment Variables):
     LLM_API_KEY         chave da API (obrigatória; aceita também GROQ_API_KEY)
     LLM_API_URL         padrão https://api.groq.com/openai/v1
     LLM_MODELO          padrão openai/gpt-oss-20b
     LLM_MODELO_RESERVA  opcional; usado quando o principal responde 429 ou 5xx
     LLM_RACIOCINIO      padrão low (reasoning_effort); "off" não envia o campo
     LLM_ORIGENS         opcional; origens extras aceitas, separadas por vírgula
     LLM_LIMITE_HORA     padrão 20 pedidos por hora por IP
   ========================================================================== */

const { CHAT, PESQUISA } = require('./_prompts');

const MAX_MSG = 1000;          // caracteres por mensagem
const MAX_HIST = 6;            // mensagens da conversa enviadas ao modelo
const MAX_CAND = 14;           // candidatas por pedido
const MAX_CAND_LEN = 420;      // caracteres por candidata
const JANELA = 60 * 60 * 1000;

const pedidosPorIp = new Map(); // melhor esforço: vale por instância da função

function cfg() {
    const env = process.env;
    return {
        key: env.LLM_API_KEY || env.GROQ_API_KEY || '',
        url: (env.LLM_API_URL || 'https://api.groq.com/openai/v1').replace(/\/+$/, ''),
        modelo: env.LLM_MODELO || 'openai/gpt-oss-20b',
        reserva: env.LLM_MODELO_RESERVA || '',
        raciocinio: env.LLM_RACIOCINIO || 'low',
        origens: (env.LLM_ORIGENS || '').split(',').map((s) => s.trim()).filter(Boolean),
        limiteHora: Number(env.LLM_LIMITE_HORA) || 20
    };
}

function responder(res, status, corpo) {
    res.statusCode = status;
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 'no-store');
    res.end(JSON.stringify(corpo));
}

function origemAceita(req, origens) {
    const origin = req.headers.origin;
    if (!origin) return true; // mesma origem sem cabeçalho (ex.: alguns navegadores em GET)
    let host;
    try { host = new URL(origin).host; } catch (e) { return false; }
    if (host === req.headers.host) return true;
    return origens.some((o) => o === origin || o === host);
}

function dentroDoLimite(ip, limite) {
    const agora = Date.now();
    const lista = (pedidosPorIp.get(ip) || []).filter((t) => agora - t < JANELA);
    if (lista.length >= limite) { pedidosPorIp.set(ip, lista); return false; }
    lista.push(agora);
    pedidosPorIp.set(ip, lista);
    if (pedidosPorIp.size > 5000) pedidosPorIp.clear();
    return true;
}

function texto(v, max, linhas = false) {
    const s = String(v ?? '');
    return (linhas ? s.replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n') : s.replace(/\s+/g, ' ')).trim().slice(0, max);
}

function lerCorpo(req) {
    if (req.body && typeof req.body === 'object') return Promise.resolve(req.body);
    if (typeof req.body === 'string') {
        try { return Promise.resolve(JSON.parse(req.body)); } catch (e) { return Promise.resolve(null); }
    }
    return new Promise((resolve) => {
        let dados = '';
        req.on('data', (c) => { dados += c; if (dados.length > 40000) req.destroy(); });
        req.on('end', () => { try { resolve(JSON.parse(dados)); } catch (e) { resolve(null); } });
        req.on('error', () => resolve(null));
    });
}

function montarMensagens(corpo) {
    const candidatas = (Array.isArray(corpo.candidatas) ? corpo.candidatas : [])
        .slice(0, MAX_CAND)
        .map((c) => texto(c, MAX_CAND_LEN))
        .filter(Boolean);
    const blocoCand = 'CANDIDATAS\n' + (candidatas.length ? candidatas.join('\n') : '(nenhuma encontrada pela busca local)');

    if (corpo.modo === 'pesquisa') {
        const consulta = texto(corpo.consulta, 200);
        if (!consulta) return null;
        return {
            json: true,
            mensagens: [
                { role: 'system', content: PESQUISA },
                { role: 'user', content: `CONSULTA: ${consulta}\n\n${blocoCand}` }
            ]
        };
    }

    const hist = (Array.isArray(corpo.mensagens) ? corpo.mensagens : [])
        .filter((m) => m && (m.role === 'user' || m.role === 'assistant'))
        .slice(-MAX_HIST)
        .map((m) => ({ role: m.role, content: texto(m.content, m.role === 'user' ? MAX_MSG : 2000, true) }))
        .filter((m) => m.content);
    if (!hist.length || hist[hist.length - 1].role !== 'user') return null;
    // As candidatas vão junto da última pergunta, depois do histórico.
    const ultima = hist.pop();
    return {
        json: false,
        mensagens: [
            { role: 'system', content: CHAT },
            ...hist,
            { role: 'user', content: `${ultima.content}\n\n${blocoCand}` }
        ]
    };
}

async function chamarModelo(c, modelo, pedido) {
    const corpo = {
        model: modelo,
        messages: pedido.mensagens,
        temperature: 0.2,
        max_tokens: pedido.json ? 500 : 900
    };
    if (c.raciocinio && c.raciocinio !== 'off') corpo.reasoning_effort = c.raciocinio;
    if (pedido.json) corpo.response_format = { type: 'json_object' };

    const r = await fetch(`${c.url}/chat/completions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${c.key}` },
        body: JSON.stringify(corpo)
    });
    if (!r.ok) {
        const err = new Error(`provedor ${r.status}`);
        err.status = r.status;
        err.retryAfter = r.headers.get('retry-after');
        throw err;
    }
    const data = await r.json();
    const msg = data && data.choices && data.choices[0] && data.choices[0].message;
    return { conteudo: (msg && msg.content) || '', modelo };
}

module.exports = async function handler(req, res) {
    const c = cfg();
    // GET diz ao site se o assistente está configurado, sem gastar nada.
    if (req.method === 'GET') return responder(res, 200, { ativo: !!c.key });
    if (req.method !== 'POST') return responder(res, 405, { erro: 'Use GET ou POST.' });
    if (!c.key) return responder(res, 503, { erro: 'O assistente ainda não foi configurado (falta a chave da API).' });
    if (!origemAceita(req, c.origens)) return responder(res, 403, { erro: 'Origem não permitida.' });

    const ip = String(req.headers['x-forwarded-for'] || req.socket?.remoteAddress || '').split(',')[0].trim();
    if (!dentroDoLimite(ip, c.limiteHora)) {
        return responder(res, 429, { erro: 'Limite de perguntas por hora atingido. A pesquisa da tabela continua funcionando.' });
    }

    const corpo = await lerCorpo(req);
    const pedido = corpo && montarMensagens(corpo);
    if (!pedido) return responder(res, 400, { erro: 'Pedido inválido.' });

    const modelos = [c.modelo, c.reserva].filter(Boolean);
    let ultimoErro = null;
    for (const modelo of modelos) {
        try {
            const out = await chamarModelo(c, modelo, pedido);
            if (pedido.json) {
                let json = null;
                try { json = JSON.parse(out.conteudo); } catch (e) { json = null; }
                if (!json) throw Object.assign(new Error('JSON inválido'), { status: 502 });
                return responder(res, 200, { json, modelo: out.modelo });
            }
            if (!out.conteudo.trim()) throw Object.assign(new Error('resposta vazia'), { status: 502 });
            return responder(res, 200, { texto: out.conteudo, modelo: out.modelo });
        } catch (e) {
            ultimoErro = e;
            const tentarReserva = e.status === 429 || e.status >= 500 || !e.status;
            if (!tentarReserva) break;
        }
    }

    const st = ultimoErro && ultimoErro.status;
    console.error('agente: falha no provedor', st || (ultimoErro && ultimoErro.message));
    if (st === 429) {
        return responder(res, 429, { erro: 'O limite diário gratuito do assistente acabou. Tente mais tarde; a pesquisa da tabela continua funcionando.' });
    }
    return responder(res, 502, { erro: 'O assistente não respondeu agora. Tente de novo em instantes.' });
};

// Exportado para os testes locais.
module.exports.montarMensagens = montarMensagens;
