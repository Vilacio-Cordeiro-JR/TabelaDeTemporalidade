import json,sys
l=json.load(open(sys.argv[1])); out=sys.argv[2]
def pz(v):
    v=str(v)
    return 'Vigência' if v.lower()=='vigência' else (f'{v} ano' if v=='1' else (f'{v} anos' if v.isdigit() else v))
def dest(e): return 'Eliminação' if e is True else ('Guarda permanente' if e is False else 'Conforme obs.')
L=[]
A=L.append
A('# Auditoria da Tabela de Temporalidade — Decreto n. 4.999/2025\n')
A('Comparação item a item do `arvore_temporalidade.json` com o Anexo I do Decreto n. 4.999, de 26 de novembro de 2025 (Plano de Classificação e Tabela de Temporalidade de Documentos da Prefeitura de Bertioga, 241 páginas). Foram conferidos código, nome, prazo na unidade produtora, prazo na unidade com atribuições de arquivo, destinação e observações de cada tipologia, além dos nomes das funções, subfunções e atividades.\n')
A('## Resumo\n')
A(f'| Item | Quantidade |\n|---|---|')
A(f'| Tipologias no JSON antes | 1.914 |')
A(f'| Tipologias no decreto | 1.976 |')
A(f'| Tipologias adicionadas | {len(l["novo_doc"])} |')
A(f'| Classes adicionadas (subfunção e atividade) | {len(l["novo_no"])} |')
A(f'| Nomes de tipologias corrigidos | {len(l["nome"])} |')
A(f'| Nomes de classes corrigidos | {len(l["no"])} |')
A(f'| Observações corrigidas (grafia ou redação) | {len(l["obs"])} |')
A(f'| Itens marcados como inativados | {len(l["inativo"])} |')
A(f'| Normalizações de texto (ligaduras tipográficas “ﬁ/ﬂ”, espaços duplos) | {len(l["texto"])} |')
A(f'| Prazos ou destinações divergentes | 0 |')
A(f'| Tipologias depois | {l["total_tipologias"]:,} |'.replace(',','.'))
A('\nNenhum prazo nem destinação das 1.914 tipologias que já existiam divergia do decreto. As diferenças estavam em tipologias ausentes, nomes e observações.\n')
A('## Tipologias adicionadas\n')
A('Quase todas são o item de fechamento de cada atividade (“Processo relativo a…”, “Dossiê relativo a…”, “Expediente relativo a…”), que não existia no JSON. Página = página do PDF do decreto.\n')
A('| Código | Tipologia | Vigência | Arquivo | Destinação | Observação | Pág. |\n|---|---|---|---|---|---|---|')
for x in l['novo_doc']:
    A(f"| {x['cod']} | {x['descricao']} | {pz(x['prazo_vigencia'])} | {pz(x['unidade_atribuicao_arquivistica'])} | {dest(x['eliminacao'])} | {(x['obs'] or '').replace('|','/')} | {x['pagina_decreto']} |")
A('\n## Classes adicionadas\n')
for x in l['novo_no']: A(f"- **{x['cod']}** {x['descricao']} (a função 016 não tinha esta subfunção/atividade; as tipologias 016.02.01.001 e 016.02.01.002 entram nela)")
A('\n## Nomes corrigidos\n')
A('| Código | Antes | Depois (decreto) |\n|---|---|---|')
for x in l['nome']+l['no']: A(f"| {x['cod']} | {x['antes']} | {x['depois']} |")
A('\n## Itens inativados pelo decreto\n')
A('O decreto marca dois itens como inativados “com base na alteração da tabela de temporalidade do estado de São Paulo” e indica o código que os substitui. Eles continuam no JSON (para quem procurar o código antigo), com `"inativo": true` e `"substituido_por"`, e a página mostra o aviso com link para o código novo.\n')
for x in l['inativo']: A(f"- **{x['cod']}** → use **{x['substituido_por']}**")
A('\n## Observações corrigidas\n')
A('| Código | Antes | Depois (decreto) |\n|---|---|---|')
for x in l['obs']: A(f"| {x['cod']} | {x['antes']} | {x['depois']} |")
A('\n## Inconsistências do próprio decreto (mantidas, para decisão da CADA)\n')
A('''- **005.02.02.001 e 005.02.02.002** (Balancete de despesas com adiantamento; Ficha de controle de adiantamento): estão no plano de classificação, mas na tabela de temporalidade (pág. 101) as linhas foram impressas com os códigos e o conteúdo de 005.01.02.001 e 005.01.02.002 (projetos de lei). O decreto, portanto, não traz os prazos dessas duas tipologias. O JSON mantém os prazos que já tinha.
- **003.03.02.031 e 003.03.02.032**: o plano numera “Requerimento de inclusão de Vale Transporte” como 031 e “Requerimento de revisão de pagamento” como 032; a tabela inverte. O JSON segue a tabela, que é onde estão os prazos.
- **011.02.02.003 a 011.02.02.009** e **011.02.09.001 a 011.02.09.003**: o plano e a tabela listam as mesmas tipologias em ordem diferente, então o código de cada uma muda conforme a parte do decreto. O JSON segue a tabela.
- **005.02.03.015** (Planilha de cadastro de contribuintes): a tabela marca as duas colunas, eliminação e guarda permanente. O JSON mantém eliminação.
- **006.02.01.001** (Base de dados relativa a funções e atividades governamentais) e **019.01.01.001** (Auto de interdição): sem destinação marcada no decreto. O JSON mantém `"eliminacao": null` e a página agora mostra “Conforme observação” em vez de “Guarda permanente”.
- **016.02** (Apoio e financiamento do esporte): aparece no plano e na tabela, mas não no capítulo “Descrição das funções e subfunções”, por isso fica sem texto de escopo.
- Pequenas diferenças de redação entre o plano e a tabela (ex.: “Pauta para imprensa” × “Pauta para a imprensa”): o JSON manteve a forma que já tinha quando ela coincide com uma das duas.
''')
A('## Plano de classificação na página\n')
A('''Nova aba **Plano de classificação** (a navegação em colunas passou a se chamar **Navegar**):

- mostra a árvore como o decreto a publica: Função › Subfunção › Atividade › Tipologias, com o rótulo do nível e o código de cada classe;
- traz o texto de escopo de cada função e subfunção, extraído do capítulo “Descrição das funções e subfunções” do decreto (novo campo `escopo` no JSON);
- sumário lateral com as 15 funções e 54 subfunções (no celular vira uma lista “Ir para”);
- cada atividade abre e fecha; “Expandir tudo”, “Recolher tudo” e “Imprimir” (a impressão sai com o plano inteiro aberto);
- opção “Prazos e destinação” liga e desliga os prazos ao lado de cada tipologia, para ver só o plano ou o plano com a tabela;
- o nome da tipologia abre o glossário; no glossário, cada classe do caminho e o botão “Ver no plano de classificação” levam ao ponto exato do plano;
- link direto: `index.html#plano/011.02` abre o plano já na classe indicada.
''')
A('## Como foi feita a conferência\n')
A('O texto do PDF foi extraído com pdfplumber, pelas coordenadas de cada coluna, nas 88 páginas da tabela das atividades-meio, nas 86 das atividades-fim e nas 49 do plano. Os scripts e os dados extraídos estão em `content/auditoria/` no repositório, junto com `content/auditoria/log.json`, que registra cada alteração com o valor anterior e o novo. As divergências de observação que vinham de quebra de página no PDF foram conferidas uma a uma no texto do decreto e descartadas.\n')
open(out,'w').write('\n'.join(L)+'\n')
print(len(L))
