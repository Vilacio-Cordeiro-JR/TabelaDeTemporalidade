# Auditoria contra o Decreto n. 4.999/2025

Ferramentas usadas para conferir e atualizar `content/data/arvore_temporalidade.json` a partir do PDF do decreto. O relatório está em [RELATORIO.md](RELATORIO.md) e cada alteração, com valor anterior e novo, em [log.json](log.json).

```bash
pdf=Dec-4999.25.PDF
python3 extract.py      $pdf raw.json          # plano de classificação (pág. 15-38 e 131-155)
python3 extract_tt2.py  $pdf tabela.json       # tabela de temporalidade (pág. 39-126 e 156-241)
python3 descr.py        $pdf escopo.json       # descrição das funções e subfunções (pág. 11-14 e 127-130)
python3 build.py arvore_antiga.json tabela.json raw.json escopo.json ../data/arvore_temporalidade.json log.json
python3 report.py log.json RELATORIO.md
python3 ../glossario/gerar_glossario.py ../data/arvore_temporalidade.json ../data/glossario.json --compacto
```

`dados/` guarda o que foi extraído do PDF: `decreto_plano.json` (códigos e nomes do plano), `decreto_tabela.json` (prazos, destinação e observações da tabela) e `decreto_escopo.json`. Na tabela, algumas observações que atravessam a quebra de página do PDF saíram coladas na linha vizinha; essas foram conferidas à mão no decreto e não foram aplicadas ao JSON.
