# Assistente de classificação

Chat e ajuda na pesquisa, usando um modelo pronto (sem treinamento) por uma API compatível com OpenAI. O padrão é o Groq com `openai/gpt-oss-20b` no plano gratuito.

Esta pasta é a camada AGENT do projeto: um acessório. O site funciona sem ela, só com a busca local; o painel aparece quando `/api/agente` responde que está configurada.

| Arquivo | O que faz |
|---|---|
| `ui/agente.js` | No navegador: painel de chat, botão "Melhorar pesquisa com o assistente", escolha das tipologias candidatas pela busca local e conferência de todo código citado. Publicado em `/agent/agente.js`. |
| `ui/agente.css` | Estilos do painel e das sugestões. Usa as variáveis de cor de `view/style.css`. |
| `server/agente.js` | Função serverless. Guarda a chave, monta o prompt e chama o modelo. Não grava conversa nem conteúdo. |
| `server/prompts.js` | Prompts compactos (chat e pesquisa), resumo de `conhecimento.md`. |
| `conhecimento.md` | Base de conhecimento completa (manual de classificação). |
| `casos-de-teste.json` | Perguntas de referência com os códigos esperados. |
| `avaliar.js` | Roda os casos de teste contra um site publicado: `node agent/avaliar.js https://seu-site.vercel.app`. |

A Vercel só cria funções a partir de `api/` na raiz, por isso `api/agente.js` é um arquivo de uma linha que reexporta `server/agente.js`.

## Como ligar na Vercel

1. Crie uma chave em https://console.groq.com/keys.
2. Na Vercel, abra o projeto > **Settings** > **Environment Variables** e cadastre `LLM_API_KEY` com a chave (ambientes Production e Preview).
3. Faça um novo deploy. O botão **Assistente** aparece no site quando a função responde que está configurada.

Variáveis opcionais:

| Variável | Padrão | Uso |
|---|---|---|
| `LLM_API_URL` | `https://api.groq.com/openai/v1` | Qualquer API compatível com OpenAI (Groq, OpenAI, OpenRouter...). |
| `LLM_MODELO` | `openai/gpt-oss-20b` | Modelo principal. |
| `LLM_MODELO_RESERVA` | vazio | Usado quando o principal responde 429 (limite) ou erro 5xx. Ex.: `openai/gpt-oss-120b`, que tem cota própria no Groq. |
| `LLM_RACIOCINIO` | `low` | `reasoning_effort` enviado ao modelo; `off` não envia o campo (para modelos que não o aceitam). |
| `LLM_LIMITE_HORA` | `20` | Perguntas por hora por IP. |
| `LLM_ORIGENS` | vazio | Outros domínios autorizados a chamar a função, separados por vírgula. Por padrão só o próprio site. |

## Consumo no plano gratuito do Groq

Limites publicados para `openai/gpt-oss-20b` em dez/2026: 10 pedidos por minuto, 100 por dia, 8 mil tokens por minuto e 200 mil por dia ([documentação](https://console.groq.com/docs/rate-limits)).

- Cada pergunta do chat envia cerca de 2,2 mil tokens (prompt compacto + até 14 candidatas + histórico curto) e recebe até 900. A ajuda da pesquisa é menor e só roda quando a pessoa clica no botão.
- 50 processos por dia com uma pergunta cada ficam em torno de 50 pedidos e 150 mil tokens, dentro dos limites. Perguntas de acompanhamento contam como pedidos novos.
- Ao estourar o limite, o chat avisa e a busca local continua funcionando. Configurar `LLM_MODELO_RESERVA` praticamente dobra a cota diária.

## Privacidade

A conversa fica em `sessionStorage` da aba e some ao fechá-la ou em "Nova conversa". Nada vai para `localStorage`, cookie ou banco. O texto da pergunta passa pelo provedor do modelo, por isso o painel pede para não colar dados pessoais.
