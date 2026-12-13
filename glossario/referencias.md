# Glossário da Tabela de Temporalidade: contexto e referências

## Conceitos de base
- **Espécie documental:** é a configuração que o documento assume pela forma como as informações estão dispostas, por exemplo ata, certidão, ofício, processo e relatório.
- **Tipo documental (tipologia):** é a espécie aplicada a uma atividade, por exemplo "Processo de aposentadoria". Cada folha da tabela é um tipo documental.
- **Plano de classificação:** organiza a tabela em níveis, nesta ordem: Função, Subfunção, Atividade e Tipo documental. É o modelo dos Decretos SP 48.897 e 48.898/2004, que as CADA aplicam.
- **Processo × Dossiê:** o processo reúne documentos *oficialmente*, com autuação, numeração e tramitação. O dossiê reúne documentos *informalmente*, por assunto ou pessoa.

## Como o script escreve cada folha
1. **Espécie:** o script identifica a espécie pelas primeiras palavras da descrição. Ele tem 136 espécies cadastradas, incluindo as compostas, como "Auto de infração", "Folha de pagamento" e "Ordem de serviço".
2. **Descrição:** é formada pela definição da espécie (com a fonte), mais o contexto da folha no plano (atividade, subfunção, função e área), mais os prazos e a destinação, mais a observação da tabela.
3. **Palavras-chave (10, peso de 0 a 1):** os pesos seguem esta escala:
   - objeto da tipologia: 1.0
   - espécie: 0.9
   - palavras do objeto: 0.95 a 0.7
   - siglas: 0.85
   - equivalentes do tesauro: 0.6
   - atividade: 0.55
   - subfunção: 0.45
   - função: 0.35
   - observação: 0.4
   - termos afins da espécie: 0.3
4. **Sinônimos (5):** o script combina sinônimos da espécie ("Autos de…", "Expediente de…") com equivalentes do objeto tirados do tesauro ("aposentadoria" → "inativação").
5. **Revisão:** folhas cuja espécie não foi reconhecida recebem `revisar: true`. A definição de cada espécie traz a fonte. Quando aparece "PROPRIA", é redação nossa e precisa de conferência.

## Limitações conhecidas
- Os sinônimos são montados por modelo e às vezes erram concordância ("Projeto técnica", "débito Ativa"). Para corrigir: revisar o tesauro, ou fazer uma segunda passada com IA só nos sinônimos.
- As definições marcadas DBTA foram redigidas a partir do dicionário do Arquivo Nacional. Não foi possível abrir o PDF oficial a partir do ambiente de trabalho, então convém conferir o texto literal.

## Referências
- ARQUIVO NACIONAL (Brasil). *Dicionário Brasileiro de Terminologia Arquivística* (DBTA). Rio de Janeiro: Arquivo Nacional, 2005. Referência terminológica do CONARQ. https://www.gov.br/arquivonacional/pt-br/servicos/gestao-de-documentos/orientacao-tecnica-1/publicacoes-tecnicas-de-referencia/copy_of_dicionrio_de_terminologia_arquivistica.pdf
- UNIVERSIDADE DE SÃO PAULO, SAUSP. *Glossário de espécies, formatos e tipos documentais*. Segue a terminologia da AAB-SP/APESP. https://sites.usp.br/arquivogeral/wp-content/uploads/sites/39/2021/04/2021.04-Glossario.pdf
- BELLOTTO, H. L. *Como fazer análise diplomática e análise tipológica de documento de arquivo*. São Paulo: Arquivo do Estado/Imprensa Oficial, 2002. https://edisciplinas.usp.br/pluginfile.php/4177734/mod_resource/content/3/texto_pdf_17_Como%20fazer%20analise%20diplomatica%20e%20analise%20tipologica.pdf
- SÃO PAULO (Estado). Decreto 48.897/2004 (gestão de documentos) e Decreto 48.898/2004 (Plano de Classificação e Tabela de Temporalidade das atividades-meio). https://www.al.sp.gov.br/repositorio/legislacao/decreto/2004/decreto-48898-27.08.2004.html
- SÃO PAULO (Estado). Comissões de Avaliação de Documentos e Acesso (CADA). Exemplo de material de orientação da Secretaria da Saúde: https://saude.sp.gov.br/resources/ccd/homepage/acesso-rapido/cada/apresentacao_-_ccd_-_cada.pdf
