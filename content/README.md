# CONTENT

Os dados que o site mostra e as ferramentas que os produzem. O site não tem dados embutidos: tudo o que aparece na tela sai daqui.

| Caminho | O que é |
|---|---|
| `data/arvore_temporalidade.json` | Plano de classificação e tabela de temporalidade em árvore (área > função > subfunção > atividade > tipologia). Publicado em `/data/arvore_temporalidade.json`. |
| `data/glossario.json` | Descrição, palavras-chave e sinônimos de cada tipologia, usados na pesquisa e no modal do glossário. Publicado em `/data/glossario.json`. |
| `glossario/` | `gerar_glossario.py`, que gera `data/glossario.json` a partir da árvore, e as referências usadas. |
| `auditoria/` | Extração do Decreto n. 4.999/2025, comparação com a árvore, relatório e log de cada alteração. |

Para atualizar os dados, rode os scripts e grave a saída em `data/`. Depois de mudar a árvore, gere de novo o glossário:

```bash
python3 content/glossario/gerar_glossario.py content/data/arvore_temporalidade.json content/data/glossario.json --compacto
```
