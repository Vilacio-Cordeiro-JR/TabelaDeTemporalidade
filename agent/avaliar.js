#!/usr/bin/env node
'use strict';

/* Roda os casos de teste contra o assistente publicado.
   Uso: node agent/avaliar.js https://seu-site.vercel.app
   Cada caso gasta 1 pedido da cota do provedor; há uma pausa de 7 s entre
   eles para respeitar o limite de 10 pedidos por minuto do Groq gratuito. */

const path = require('path');
const raiz = path.join(__dirname, '..');
const T = require(path.join(raiz, 'view', 'search.js'));
const arvore = require(path.join(raiz, 'content', 'data', 'arvore_temporalidade.json'));
const glossario = require(path.join(raiz, 'content', 'data', 'glossario.json'));
const { casos } = require('./casos-de-teste.json');

const site = (process.argv[2] || '').replace(/\/+$/, '');
if (!site) { console.error('Uso: node agent/avaliar.js https://seu-site'); process.exit(1); }

const docs = [];
const pai = new Map();
(function visitar(n, p) {
    pai.set(n, p);
    if (n.documento) docs.push(n);
    (n.filhos || []).forEach((c) => visitar(c, n));
})(arvore, null);
const caminho = (n) => { const a = []; for (let x = n; x; x = pai.get(x)) a.unshift(x); return a; };
const indice = T.createIndex(docs, (d) => caminho(d).slice(2, -1).map((n) => n.descricao), glossario);

// Mesmo formato de agent/ui/agente.js.
function linha(doc) {
    const d = doc.documento || {};
    const p = caminho(doc);
    const fn = p[2] ? `${p[2].cod} ${p[2].descricao.toLowerCase()}` : '';
    const rota = [fn, p[3] && p[3].descricao, p[4] && p[4].descricao].filter(Boolean).join(' > ');
    const dest = d.eliminacao === true ? 'Eliminação' : d.eliminacao === false ? 'Guarda permanente' : 'conforme observação';
    const obs = String(d.obs || '').replace(/\s+/g, ' ').slice(0, 180);
    return [doc.cod, doc.descricao, d.prazo_vigencia ?? '', d.unidade_atribuicao_arquivistica ?? '', dest, obs || '-', rota].join(' | ');
}

const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
const existe = new Set(docs.map((d) => d.cod));

(async () => {
    let ok = 0;
    for (const [i, c] of casos.entries()) {
        if (i) await pausa(7000);
        const candidatas = T.retrieve(indice, c.pergunta, 14).map(linha);
        let texto = '';
        try {
            const r = await fetch(`${site}/api/agente`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ modo: 'chat', mensagens: [{ role: 'user', content: c.pergunta }], candidatas })
            });
            const data = await r.json().catch(() => ({}));
            if (!r.ok) throw new Error(`${r.status} ${data.erro || ''}`);
            texto = data.texto;
        } catch (e) {
            console.log(`ERRO  ${c.pergunta}\n      ${e.message}`);
            continue;
        }
        const citados = [...new Set(texto.match(/\b\d{3}\.\d{2}\.\d{2}\.\d{3}\b/g) || [])];
        const inventados = citados.filter((x) => !existe.has(x));
        const aceitos = [...c.esperado, ...(c.aceitos_tambem || [])];
        const acertou = c.esperado.length ? citados.some((x) => aceitos.includes(x)) : citados.length === 0;
        const passou = acertou && !inventados.length;
        if (passou) ok += 1;
        console.log(`${passou ? 'OK   ' : 'FALHA'} ${c.pergunta}`);
        console.log(`      citou: ${citados.join(', ') || '(nenhum)'} | esperado: ${aceitos.join(', ') || '(nenhum)'}${inventados.length ? ' | INVENTADOS: ' + inventados.join(', ') : ''}`);
        if (process.env.VERBOSE) console.log(texto.replace(/^/gm, '      > '));
    }
    console.log(`\n${ok} de ${casos.length} casos certos.`);
})();
