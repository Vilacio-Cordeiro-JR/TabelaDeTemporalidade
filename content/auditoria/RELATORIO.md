# Auditoria da Tabela de Temporalidade — Decreto n. 4.999/2025

Comparação item a item do `arvore_temporalidade.json` com o Anexo I do Decreto n. 4.999, de 26 de novembro de 2025 (Plano de Classificação e Tabela de Temporalidade de Documentos da Prefeitura de Bertioga, 241 páginas). Foram conferidos código, nome, prazo na unidade produtora, prazo na unidade com atribuições de arquivo, destinação e observações de cada tipologia, além dos nomes das funções, subfunções e atividades.

## Resumo

| Item | Quantidade |
|---|---|
| Tipologias no JSON antes | 1.914 |
| Tipologias no decreto | 1.976 |
| Tipologias adicionadas | 62 |
| Classes adicionadas (subfunção e atividade) | 2 |
| Nomes de tipologias corrigidos | 8 |
| Nomes de classes corrigidos | 3 |
| Observações corrigidas (grafia ou redação) | 35 |
| Itens marcados como inativados | 2 |
| Normalizações de texto (ligaduras tipográficas “ﬁ/ﬂ”, espaços duplos) | 71 |
| Prazos ou destinações divergentes | 0 |
| Tipologias depois | 1.976 |

Nenhum prazo nem destinação das 1.914 tipologias que já existiam divergia do decreto. As diferenças estavam em tipologias ausentes, nomes e observações.

## Tipologias adicionadas

Quase todas são o item de fechamento de cada atividade (“Processo relativo a…”, “Dossiê relativo a…”, “Expediente relativo a…”), que não existia no JSON. Página = página do PDF do decreto.

| Código | Tipologia | Vigência | Arquivo | Destinação | Observação | Pág. |
|---|---|---|---|---|---|---|
| 001.01.02.014 | Dossiê relativo ao controle de compromissos oficiais | Vigência | 1 ano | Guarda permanente | Vigência até o final de cada ano. | 40 |
| 001.01.03.004 | Expediente relativo à publicidade de atos oficiais | Vigência | 1 ano | Eliminação | Vigência até a publicação do ato. | 40 |
| 001.02.04.005 | Processo de chamamento público | Vigência | 5 anos | Eliminação | Lei federal n.13.019/2014, Lei federal n. 14.133/2021, art.79 e Decreto federal n. 8.726/2016. A vigência esgota-se com a publicação da homologação do chamamento. | 43 |
| 001.03.02.003 | Expediente relativo ao alistamento de serviço militar | Vigência | 1 ano | Eliminação | Vigência até o final de cada ano. | 45 |
| 001.03.04.022 | Processo de eleição de membros para comitê ou conselho municipal | Vigência | 4 anos | Eliminação | Vigência até a nova posse dos eleitos. | 48 |
| 001.03.04.023 | Dossiê de acompanhamento das atividades de comitê ou conselho municipal | Vigência | 1 ano | Guarda permanente | Vigência até a eleição de novo comitê ou Conselho. | 48 |
| 001.03.04.024 | Processo de monitoramento, medição, análise e avaliação de atividades | Vigência | 5 anos | Eliminação | A vigência esgota-se com o relatório final. | 48 |
| 001.03.07.009 | Processo relativo ao planejamento do desenvolvimento econômico | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 49 |
| 002.01.01.002 | Dossiê relativo à divulgação das ações de governo | 1 ano | 0 anos | Eliminação |  | 50 |
| 002.01.02.010 | Expediente relativo à divulgação das ações de governo | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 51 |
| 002.03.01.005 | Processo para elaboração de publicação oficial ou coedição | Vigência | 1 ano | Guarda permanente | Vigência até a publicação. | 54 |
| 003.01.01.018 | Processo relativo ao registro de frequência | 1 ano | 60 anos | Eliminação |  | 60 |
| 003.01.02.007 | Processo relativo aos atos de aposentadoria, reforma, pensão e disponibilidade | 1 ano | 60 anos | Eliminação |  | 61 |
| 003.02.05.010 | Processo relativo à elaboração de contrato de trabalho | Vigência | 60 anos | Eliminação | Vigência até o rompimento do vínculo jurídico com a Prefeitura. | 69 |
| 003.03.02.034 | Processo relativo à elaboração de expedientes para a folha de pagamento | Vigência | 60 anos | Eliminação | Vigência até o final de cada ano. | 78 |
| 004.02.03.007 | Processo relativo à verificação e controle de estoque | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 96 |
| 005.02.01.004 | Processo relativo ao acompanhamento da execução orçamentária e financeira | Até a aprovação das contas | 5 anos | Eliminação | Vigência até o final de cada ano. | 101 |
| 005.02.14.018 | Processo de prestação de contas de convênio, acordo, parceria ou cooperação técnica | Até a aprovação das contas | 12 anos | Eliminação | Decreto-Lei n. 2.848/1940 (Código Penal), art.109, III. Processo aberto em decorrência de convênio, acordo, parceria, colaboração, fomento ou cooperação técnica que envolva repasses de recursos públicos e ao qual deve sempre fazer referência. | 115 |
| 006.01.05.006 | Processo relativo à descrição de acervos | Vigência | 1 ano | Guarda permanente | Vigência até o final de cada ano. | 120 |
| 006.02.03.007 | Processo relativo à vistoria e controle da integridade de sistemas de informática | Vigência | 12 anos | Guarda permanente | Vigência até o final de cada ano. | 123 |
| 006.03.02.007 | Dossiê relativo ao controle de restrição de acesso | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 125 |
| 011.01.01.013 | Processo relativo à compra, venda ou uso de terreno em cemitério | Vigência | 20 anos | Guarda permanente | A vigência esgota-se com a venda ou o término do uso do terreno ou jazigo. | 156 |
| 011.02.04.008 | Processo relativo à drenagem, saneamento e canalização de rios e córregos | Vigência | 2 anos | Guarda permanente | Vigência até o final de cada ano. | 160 |
| 011.02.06.009 | Processo relativo à iluminação pública | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 160 |
| 011.02.11.015 | Processo relativo ao planejamento urbano | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 164 |
| 011.02.13.003 | Processo relativo à regularização de propriedade de conjunto habitacional | Vigência | 5 anos | Eliminação | Vigência até a regularização. | 165 |
| 011.05.03.004 | Processo relativo ao monitoramento da gestão e do descarte de resíduos | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 172 |
| 012.01.01.004 | Dossiê relativo à disponibilização de equipamentos públicos para atividades culturais | Vigência | 2 anos | Eliminação | Vigência até o final de cada ano. | 173 |
| 012.03.02.004 | Processo relativo à realização de pesquisa e difusão cultural | Vigência | 0 anos | Guarda permanente | Vigência até o final de cada ano. | 176 |
| 013.01.01.012 | Processo relativo ao cadastramento e controle de feiras e comércio livre | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 181 |
| 013.02.01.004 | Processo relativo à vigilância sanitária | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 183 |
| 014.01.01.005 | Expediente relativo ao apoio a projetos sociais e de cidadania | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 184 |
| 014.01.03.008 | Expediente relativo ao controle de repasse de recursos | Vigência | 5 anos | Guarda permanente | Vigência até elaboração de novo relatório. | 185 |
| 014.01.04.013 | Dossiê relativo ao fomento às atividades de geração de emprego | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 185 |
| 014.02.01.023 | Dossiê relativo ao gerenciamento e controle de programas de proteção social | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 188 |
| 015.01.01.010 | Processo relativo ao apoio administrativo de estabelecimentos escolares | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 192 |
| 015.01.03.003 | Dossiê relativo ao controle de repasse de verbas para promoção da educação | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 192 |
| 015.02.01.014 | Dossiê relativo ao controle da merenda escolar | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 195 |
| 015.02.02.005 | Expediente relativo ao controle de repasses e recursos financeiros para a alimentação escolar | 1 ano | 5 anos | Guarda permanente |  | 195 |
| 015.03.01.007 | Expediente relativo ao acompanhamento da vida escolar dos alunos | Vigência | 80 anos | Guarda permanente | Vigência até o final de cada ano. | 196 |
| 015.03.02.003 | Expediente relativo ao apoio didático-pedagógico | Vigência | 0 anos | Guarda permanente | Vigência até o final de cada ano. | 196 |
| 015.03.03.009 | Dossiê relativo à coordenação de estágios profissionalizantes | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 197 |
| 015.04.01.012 | Expediente relativo ao gerenciamento de vagas educacionais | Vigência | 5 anos | Guarda permanente | Vigência até o final do ano letivo. | 199 |
| 015.04.02.008 | Dossiê relativo ao planejamento das ações educacionais | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 200 |
| 015.04.03.006 | Dossiê relativo ao processamento de dados estatísticos da área escolar | Vigência | 0 anos | Guarda permanente | Vigência até o final de cada ano. | 200 |
| 016.02.01.001 | Processo de concessão de Bolsa Atleta | Vigência | 5 anos | Eliminação | A vigência esgota-se com o encerramento da concessão da bolsa. | 202 |
| 016.02.01.002 | Processo de ajuda de custo a atletas e equipes de esportes | Vigência | 5 anos | Eliminação | A vigência esgota-se com a aprovação das contas da ajuda de custo. | 202 |
| 017.03.01.005 | Dossiê relativo às estatísticas de trânsito | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 206 |
| 017.03.02.010 | Processo relativo à fiscalização de trânsito e aplicação de penalidades | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 207 |
| 018.01.01.017 | Expediente relativo ao acompanhamento e controle da realização de exames de diagnóstico e laboratorial | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 209 |
| 018.02.01.047 | Expediente de controle de procedimentos administrativos, ambulatoriais e hospitalares | 1 ano | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 213 |
| 018.02.05.018 | Expediente relativo ao gerenciamento da demanda, oferta e qualidade de tecidos, componentes e fluídos humanos para doação | Vigência | 20 anos | Guarda permanente | Vigência até o final de cada ano. | 222 |
| 018.05.02.006 | Dossiê relativo ao acompanhamento do programa de educação física | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 228 |
| 018.05.04.009 | Dossiê relativo ao controle de ações de reabilitação em saúde | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 229 |
| 018.06.04.005 | Dossiê relativo à implantação e controle do cartão nacional de saúde - Cartão SUS | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 232 |
| 018.07.03.010 | Dossiê relativo ao controle de Infecções Sexualmente Transmissíveis - IST | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 234 |
| 018.07.05.027 | Dossiê relativo ao controle e monitoramento de doenças e agravos | Vigência | 10 anos | Guarda permanente | Vigência até o final de cada ano. | 237 |
| 019.01.01.009 | Processo relativo à prevenção de acidentes em áreas de risco | Vigência | 5 anos | Guarda permanente | Vigência até o final de cada ano. | 239 |
| 019.02.01.003 | Processo relativo à apuração de infrações disciplinares de integrantes da guarda civil e da defesa civil | Vigência | 5 anos | Guarda permanente | Vigência até a conclusão da apuração. | 240 |
| 019.02.02.009 | Processo relativo à capacitação em segurança pública | Vigência | 5 anos | Guarda permanente | Vigência até a conclusão da capacitação. | 240 |
| 019.02.03.005 | Dossiê relativo ao controle de equipamentos de segurança | Vigência | 5 anos | Eliminação | Vigência até o final de cada ano. | 241 |
| 019.02.05.006 | Processo relativo ao registro e controle de ocorrências | Vigência | 10 anos | Guarda permanente | Vigência até elaboração do relatório anual. | 241 |

## Classes adicionadas

- **016.02** Apoio e financiamento do esporte (a função 016 não tinha esta subfunção/atividade; as tipologias 016.02.01.001 e 016.02.01.002 entram nela)
- **016.02.01** Incentivo ao esporte (a função 016 não tinha esta subfunção/atividade; as tipologias 016.02.01.001 e 016.02.01.002 entram nela)

## Nomes corrigidos

| Código | Antes | Depois (decreto) |
|---|---|---|
| 001.01.02.012 | Registro de controle de atos da presidência | Registro de controle de atos do Gabinete do Prefeito |
| 001.03.04.009 | Processo de constituição de comissão, conselho ou grupo de trabalho | Processo de constituição e acompanhamento de comissão, conselho ou grupo de trabalho |
| 003.02.02.022 | Processo de concesão e incorporação de vantagens pecuniárias | Processo de concessão e incorporação de vantagens pecuniárias |
| 003.07.02.008 | Processo de abertura de processo seletivo para preechimento de função-atividade mediante admissão | Processo de abertura de processo seletivo para preenchimento de função-atividade mediante admissão |
| 012.04.03.011 | Portifólio de artista | Portfólio de artista |
| 001.03.04.014 | Relatório anual de atividades, programas, projetos ou ações do orgão, entidade ou empresa | Relatório anual de atividades, programas, projetos ou ações do órgão, entidade ou empresa |
| 003.03.02.013 | Processo de compensação previdênciária | Processo de compensação previdenciária |
| 011.02.07.030 | Relatorio mensal de ITBI | Relatório mensal de ITBI |
| 014.01.02 | Controle de fonecimento de materiais, aparelhos, auxílios e benefícios | Controle de fornecimento de materiais, aparelhos, auxílios e benefícios |
| 014.02 | Coordenação de políticas e programas sociais | Coordenação de programas de proteção social |
| 018.06.01 | Apoio a ações de proteção a saúde | Apoio a ações de proteção à saúde |

## Itens inativados pelo decreto

O decreto marca dois itens como inativados “com base na alteração da tabela de temporalidade do estado de São Paulo” e indica o código que os substitui. Eles continuam no JSON (para quem procurar o código antigo), com `"inativo": true` e `"substituido_por"`, e a página mostra o aviso com link para o código novo.

- **014.02.01.010** → use **001.03.04.022**
- **014.02.02.002** → use **001.03.04.023**

## Observações corrigidas

| Código | Antes | Depois (decreto) |
|---|---|---|
| 001.01.02.006 | O resultado da votação está registrada na Ata de sessão. | O resultado da votação está registrado na Ata de sessão. |
| 001.02.02.002 | Trata-se de processo para elaboração de decreto, estatuto, codigo, regulamento, regimento, instrução normativa, resolução, deliberação, portaria. Vigência até aprovação da autoridade competente ou com a sua negativa. | Trata-se de processo para elaboração de decreto, estatuto, código, regulamento, regimento, instrução normativa, resolução, deliberação, portaria. Vigência até aprovação da autoridade competente ou com a sua negativa. |
| 001.03.03.001 | Trata-se de segunda via, pois a primeira via foi encaminhado ao interessado. | Trata-se de segunda via, pois a primeira via foi encaminhada ao interessado. |
| 001.03.03.008 | Vigência até término da apuração. O parecer integra o Processo de apuração de denúncia ou reclamação. | Vigência até o término da apuração. O parecer integra o Processo de apuração de denúncia ou reclamação. |
| 002.03.01.002 | Trata-se de publicações em geral, como livro, periódico, cartilha, roteiro, manual, folheto, fôlder, flyer, cartaz institucional, vídeo, e-book. Um exemplar das publicações oficiais ou coedições (livros ou periódicos) dos órgãos e entidades da administração pública municipal deve ser encaminhado ao Arquivo Público do Município para guarda permanente e acesso público em sua Biblioteca. | Trata-se de publicações em geral, como livro, periódico, cartilha, roteiro, manual, folheto, folder, flyer, cartaz institucional, vídeo, e-book. Um exemplar das publicações oficiais ou coedições (livros ou periódicos) dos órgãos e entidades da administração pública municipal deve ser encaminhado ao Arquivo Público do Município para guarda permanente e acesso público em sua Biblioteca. |
| 002.04.01.010 | A vigência esgota-se com a concessão das condecorações, medalhas e outras honoroficências. O expediente deverá ser aberto a cada solicitação de condecorações, medalhas e outras honorificências. | A vigência esgota-se com a concessão das condecorações, medalhas e outras honorificências. O expediente deverá ser aberto a cada solicitação de condecorações, medalhas e outras honorificências. |
| 003.02.04.004 | O processo de revisão deverá ser apensado ao processo administrativo ou ao processo de sindicância até o témino da apuração. Vigência até a conclusão da revisão. A decisão deverá ser averbada no prontuário funcional. | O processo de revisão deverá ser apensado ao processo administrativo ou ao processo de sindicância até o término da apuração. Vigência até a conclusão da revisão. A decisão deverá ser averbada no prontuário funcional. |
| 003.03.02.015 | O documento é encaminhado pelo Derpartamento de Gestão de Pessoas para a Secretaria da Fazenda para pagamento e atualização de dados. | O documento é encaminhado pelo Departamento de Gestão de Pessoas para a Secretaria da Fazenda para pagamento e atualização de dados. |
| 003.07.01.004 | Intregram o Dossiê: requisição de treinamento aprovada, material didático, lista de presença, pesquisa de opinião de funcionários e material de divulgação. Vigência até a conclusão do curso. | Integram o Dossiê: requisição de treinamento aprovada, material didático, lista de presença, pesquisa de opinião de funcionários e material de divulgação. Vigência até a conclusão do curso. |
| 004.02.01.025 | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.6º, II e 89 ao 98; Lei Complemetar Estadual n.709/1993, art. 41, §1º. | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.6º, II e 89 ao 98; Lei Complementar Estadual n.709/1993, art. 41, §1º. |
| 004.02.02.013 | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.17, II e 89 ao 98; Lei Complemetar Estadual n. 709/1993, art. 41, §1º. | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.17, II e 89 ao 98; Lei Complementar Estadual n. 709/1993, art. 41, §1º. |
| 004.02.02.014 | Lei Complemetar Estadual n. 709/1993. | Lei Complementar Estadual n. 709/1993. |
| 004.02.02.015 | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.17, II e 89 ao 98; Lei Complemetar Estadual n. 709/1993, art. 41, §1º. | Decreto-Lei Federal n. 2.848/1940 (Código Penal), art. 109; Lei Federal n. 8.666/1993, arts.17, II e 89 ao 98; Lei Complementar Estadual n. 709/1993, art. 41, §1º. |
| 005.02.03.033 | Vigência durante a inscrição do municipio no programa. | Vigência durante a inscrição do município no programa. |
| 005.02.05.002 | Vigência até descisão final. | Vigência até decisão final. |
| 005.02.05.003 | Vigência até descisão final. | Vigência até decisão final. |
| 005.02.05.004 | Vigência até descisão final. | Vigência até decisão final. |
| 005.02.12.005 | Vigênica até liberação do recurso. | Vigência até liberação do recurso. |
| 005.02.12.006 | Lei n. 10.406/2002 (Código Civil), art. 205. Vigênica até liberação da verba. | Lei n. 10.406/2002 (Código Civil), art. 205. Vigência até liberação da verba. |
| 006.01.02.001 | Constam do Dossiê cópia do ato de criação da comissão, atas, ofícios, relatórios e demais documentos produzidos e recebidos pela Comissões Permanentes de Avaliação de Documentos - CPAD. Vigência até a extinção, dissolução, fusão, cisão, incorporação, transformação ou privatização do orgão/entidade. | Constam do Dossiê cópia do ato de criação da comissão, atas, ofícios, relatórios e demais documentos produzidos e recebidos pelas Comissões Permanentes de Avaliação de Documentos - CPAD. Vigência até a extinção, dissolução, fusão, cisão, incorporação, transformação ou privatização do órgão/entidade. |
| 006.01.03.015 | Vigência até a devolução do acervo arquivístico, bibliográfico, museológico ou artistíco. | Vigência até a devolução do acervo arquivístico, bibliográfico, museológico ou artístico. |
| 006.02.03.003 | Lei Federal n. 12.965/2014. Registro com os acessos dos usuários à Internet a partir da rede fornecida pelo orgão ou entidade. | Lei Federal n. 12.965/2014. Registro com os acessos dos usuários à Internet a partir da rede fornecida pelo órgão ou entidade. |
| 011.02.11.002 | Vigênca até alteração da legislação. | Vigência até alteração da legislação. |
| 011.04.02.008 | Vigência até a regullarização do loteamento. | Vigência até a regularização do loteamento. |
| 011.05.01.004 | Decreto Estadual n. 47.400/2002, art. 2º, III; Resolução CONAMA n. 237/1997, art. 18, III, §3º. Vigência até elaboração de novo relatório. | Decreto Estadual n. 47.400/2002, art. 2º, III; Resolução CONAMA n. 237/1997, art. 18, III, §3º. Vigência até a elaboração de novo relatório. |
| 012.04.01.008 | Vigência até a seleção do proposta. Se o documento integrar um processo, deve seguir a destinação deste. | Vigência até a seleção da proposta. Se o documento integrar um processo, deve seguir a destinação deste. |
| 017.03.01.003 | Vigência até elaboração de novo relatório. | Vigência até a elaboração de novo relatório. |
| 018.02.04.008 | Vigência até o prenchimento da declaração de nascido vivo. Trata-se da via que não integra o Prontuário do paciente. | Vigência até o preenchimento da declaração de nascido vivo. Trata-se da via que não integra o Prontuário do paciente. |
| 018.02.04.009 | Vigência até o prenchimento da declaração de óbito. Trata-se da via que não integra o Prontuário do paciente. | Vigência até o preenchimento da declaração de óbito. Trata-se da via que não integra o Prontuário do paciente. |
| 018.03.01.002 | Portaria MS/SVS n. 272/1998; RDC ANVISA n. 45/2003. Trata-se da via da farmácia. A outra via integra o prontúario de paciente. | Portaria MS/SVS n. 272/1998; RDC ANVISA n. 45/2003. Trata-se da via da farmácia. A outra via integra o prontuário de paciente. |
| 018.06.05.004 | Portaria de Consolidação do Ministério da Saúde, n. 01/2017, art. 97. Vigência até atulização da programação. | Portaria de Consolidação do Ministério da Saúde, n. 01/2017, art. 97. Vigência até atualização da programação. |
| 018.07.01.004 | Portaria MS 522/2013; Nota Técnica n. 05/2015 do Ministério da Saúde. Vigência até a autorizacao ou com sua negativa. | Portaria MS 522/2013; Nota Técnica n. 05/2015 do Ministério da Saúde. Vigência até a autorização ou com sua negativa. |
| 017.02.02.011 | Vigência até o cancelamento da autorização ou permissão. | Vigência até o cancelamento da permissão ou autorização. |
| 001.02.03.002 | Documento produzido em duas vias. Uma via instrui o processo e a outra via deve ser arquivada com os demais pareceres. A guarda permanente deve-se ao valor do documento para a jurisprudencia administrativa e a pesquisa. | Documento produzido em duas vias. Uma via instrui o processo e a outra via deve ser arquivada com os demais pareceres. A guarda permanente deve-se ao valor do documento para a jurisprudência administrativa e a pesquisa. |
| 001.02.03.003 | Documento produzido em duas vias. Uma via instrui o processo e a outra via deve ser arquivada com os demais pareceres. A guarda permanente deve-se ao valor do documento para a jurisprudencia administrativa e a pesquisa. | Documento produzido em duas vias. Uma via instrui o processo e a outra via deve ser arquivada com os demais pareceres. A guarda permanente deve-se ao valor do documento para a jurisprudência administrativa e a pesquisa. |

## Inconsistências do próprio decreto (mantidas, para decisão da CADA)

- **005.02.02.001 e 005.02.02.002** (Balancete de despesas com adiantamento; Ficha de controle de adiantamento): estão no plano de classificação, mas na tabela de temporalidade (pág. 101) as linhas foram impressas com os códigos e o conteúdo de 005.01.02.001 e 005.01.02.002 (projetos de lei). O decreto, portanto, não traz os prazos dessas duas tipologias. O JSON mantém os prazos que já tinha.
- **003.03.02.031 e 003.03.02.032**: o plano numera “Requerimento de inclusão de Vale Transporte” como 031 e “Requerimento de revisão de pagamento” como 032; a tabela inverte. O JSON segue a tabela, que é onde estão os prazos.
- **011.02.02.003 a 011.02.02.009** e **011.02.09.001 a 011.02.09.003**: o plano e a tabela listam as mesmas tipologias em ordem diferente, então o código de cada uma muda conforme a parte do decreto. O JSON segue a tabela.
- **005.02.03.015** (Planilha de cadastro de contribuintes): a tabela marca as duas colunas, eliminação e guarda permanente. O JSON mantém eliminação.
- **006.02.01.001** (Base de dados relativa a funções e atividades governamentais) e **019.01.01.001** (Auto de interdição): sem destinação marcada no decreto. O JSON mantém `"eliminacao": null` e a página agora mostra “Conforme observação” em vez de “Guarda permanente”.
- **016.02** (Apoio e financiamento do esporte): aparece no plano e na tabela, mas não no capítulo “Descrição das funções e subfunções”, por isso fica sem texto de escopo.
- Pequenas diferenças de redação entre o plano e a tabela (ex.: “Pauta para imprensa” × “Pauta para a imprensa”): o JSON manteve a forma que já tinha quando ela coincide com uma das duas.

## Plano de classificação na página

Nova aba **Plano de classificação** (a navegação em colunas passou a se chamar **Navegar**):

- mostra a árvore como o decreto a publica: Função › Subfunção › Atividade › Tipologias, com o rótulo do nível e o código de cada classe;
- traz o texto de escopo de cada função e subfunção, extraído do capítulo “Descrição das funções e subfunções” do decreto (novo campo `escopo` no JSON);
- sumário lateral com as 15 funções e 54 subfunções (no celular vira uma lista “Ir para”);
- cada atividade abre e fecha; “Expandir tudo”, “Recolher tudo” e “Imprimir” (a impressão sai com o plano inteiro aberto);
- opção “Prazos e destinação” liga e desliga os prazos ao lado de cada tipologia, para ver só o plano ou o plano com a tabela;
- o nome da tipologia abre o glossário; no glossário, cada classe do caminho e o botão “Ver no plano de classificação” levam ao ponto exato do plano;
- link direto: `index.html#plano/011.02` abre o plano já na classe indicada.

## Como foi feita a conferência

O texto do PDF foi extraído com pdfplumber, pelas coordenadas de cada coluna, nas 88 páginas da tabela das atividades-meio, nas 86 das atividades-fim e nas 49 do plano. Os scripts e os dados extraídos estão em `content/auditoria/` no repositório, junto com `content/auditoria/log.json`, que registra cada alteração com o valor anterior e o novo. As divergências de observação que vinham de quebra de página no PDF foram conferidas uma a uma no texto do decreto e descartadas.

