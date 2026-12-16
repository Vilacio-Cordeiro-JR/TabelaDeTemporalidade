# Tabela de Temporalidade

Visualizador da Tabela de Temporalidade e do Plano de Classificação de Documentos da Prefeitura de Bertioga (Decreto n. 4.999/2025): navegação em cascata, plano de classificação, lista, favoritos, pesquisa com glossário e um assistente opcional.

## Organização

O repositório está dividido em três camadas:

| Pasta | Camada | O que tem |
|---|---|---|
| [`view/`](view/) | VIEW | O site: `index.html`, `style.css` e os scripts que renderizam os JSONs (`app.js`, `search.js`, `plano.js`). Não guarda dados. |
| [`content/`](content/) | CONTENT | Os JSONs da tabela e do glossário em `content/data/`, e os scripts que os geram e auditam. |
| [`agent/`](agent/) | AGENT | O assistente de classificação, uma camada acessória: painel no navegador, função serverless, prompts, base de conhecimento e casos de teste. |

Ficam na raiz só o que a Vercel exige ou o que junta as camadas:

- `api/agente.js`: ponto de entrada da função `/api/agente` (a Vercel só lê funções em `api/`); reexporta `agent/server/agente.js`.
- `scripts/build.js`: monta `public/` com `view/`, `content/data/` (em `/data`) e `agent/ui/` (em `/agent`).
- `scripts/dev.js`: servidor local com a mesma montagem e a função do assistente.
- `vercel.json`: manda a Vercel rodar o build e publicar `public/`.

## Rodar localmente

Precisa só do Node 18 ou mais novo, sem `npm install`.

```bash
node scripts/dev.js            # http://localhost:3000
LLM_API_KEY=... node scripts/dev.js   # com o assistente ligado
```

## Publicação

A Vercel roda `node scripts/build.js` e publica `public/`. A configuração do assistente (chave e variáveis) está em [agent/README.md](agent/README.md).
