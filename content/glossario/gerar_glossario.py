#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera o glossário da Tabela de Temporalidade (glossario.json).

Para cada folha (tipologia documental) do arvore_temporalidade.json, escreve:
  - descricao      : o que é a espécie documental (base CONARQ/DBTA e glossário
                     de espécies da USP/SAUSP, linha do Arquivo Público do Estado
                     de SP), aplicada à tipologia e ao seu contexto no plano de
                     classificação (função > subfunção > atividade), com prazos.
  - palavras_chave : 10 palavras-chave, cada uma com peso de 0 a 1
                     (usadas na pesquisa e como "vetor" para consulta de IA).
  - sinonimos      : 5 formas alternativas de se referir à própria tipologia.

Uso:
    python3 content/glossario/gerar_glossario.py content/data/arvore_temporalidade.json content/data/glossario.json
    python3 content/glossario/gerar_glossario.py content/data/arvore_temporalidade.json content/data/glossario.json --compacto
        (--compacto: sem recuo e sem o bloco "contexto", para o site carregar mais rápido)

Só usa a biblioteca padrão do Python 3.8+. Nada é enviado para a internet.
As folhas cuja espécie não foi reconhecida ficam marcadas com
"revisar": true no JSON e listadas no resumo ao final.
"""

import json
import re
import sys
import unicodedata
from datetime import date

# ---------------------------------------------------------------------------
# Fontes
# ---------------------------------------------------------------------------

FONTES = {
    "DBTA": "ARQUIVO NACIONAL (Brasil). Dicionário Brasileiro de Terminologia Arquivística. "
            "Rio de Janeiro: Arquivo Nacional, 2005. (Publicações Técnicas, 51). Referência do CONARQ.",
    "USP": "UNIVERSIDADE DE SÃO PAULO. Sistema de Arquivos da USP (SAUSP). Glossário de espécies, "
           "formatos e tipos documentais. São Paulo: USP, 1997 (rev. 2021). Baseado no Dicionário de "
           "Terminologia Arquivística (AAB/SP, 1996).",
    "BELLOTTO": "BELLOTTO, Heloísa Liberalli. Como fazer análise diplomática e análise tipológica de "
                "documento de arquivo. São Paulo: Arquivo do Estado / Imprensa Oficial, 2002. "
                "(Projeto Como Fazer, 8).",
    "SP": "SÃO PAULO (Estado). Decreto n. 48.897 e Decreto n. 48.898, de 27 ago. 2004 "
          "(gestão de documentos; Plano de Classificação e Tabela de Temporalidade das atividades-meio). "
          "Comissões de Avaliação de Documentos e Acesso (CADA), Decreto n. 58.052/2012.",
    "PROPRIA": "Redação do glossário a partir das fontes acima; revisar.",
}

# ---------------------------------------------------------------------------
# Espécies documentais: definição, fonte, sinônimos da espécie, termos afins.
# A chave é o nome sem acento e em minúsculas; pode ter mais de uma palavra.
# ---------------------------------------------------------------------------

E = lambda nome, definicao, fonte, sinonimos=(), afins=(): {
    "nome": nome, "definicao": definicao, "fonte": fonte,
    "sinonimos": list(sinonimos), "afins": list(afins)}

ESPECIES = {
    # Unidades documentais
    "processo": E("Processo",
        "unidade documental em que se reúnem oficialmente documentos de natureza diversa no decurso de "
        "uma ação administrativa ou judicial, formando um conjunto autuado, numerado e ordenado.",
        "DBTA; USP", ["Autos", "Expediente", "Procedimento administrativo", "Protocolado", "Processo administrativo"],
        ["autuação", "tramitação", "protocolo", "despacho"]),
    "processo administrativo": E("Processo administrativo",
        "unidade documental em que se reúnem oficialmente documentos de natureza diversa no decurso de "
        "uma ação administrativa, formando um conjunto autuado, numerado e ordenado.",
        "DBTA; USP", ["Autos", "Expediente", "Procedimento administrativo", "Protocolado", "Processo"],
        ["autuação", "tramitação", "protocolo", "despacho"]),
    "expediente": E("Expediente",
        "conjunto de processos ou de outros documentos reunidos para tratar de um assunto e dar-lhe andamento "
        "na administração.", "USP", ["Processo", "Autos", "Procedimento", "Protocolado", "Documentação"],
        ["tramitação", "protocolo"]),
    "dossie": E("Dossiê",
        "unidade documental em que se reúnem informalmente documentos de natureza diversa, pertinentes a um "
        "mesmo assunto, pessoa ou entidade, com uma finalidade específica.",
        "DBTA; USP", ["Pasta", "Prontuário", "Documentação", "Coletânea de documentos", "Arquivo individual"],
        ["pasta", "histórico"]),
    "prontuario": E("Prontuário",
        "reunião cumulativa de documentos que acompanham a vida funcional, escolar ou de saúde de uma pessoa, "
        "registrando o seu histórico.", "USP", ["Dossiê", "Pasta individual", "Ficha individual", "Histórico", "Registro individual"],
        ["histórico", "individual"]),
    # Comunicação
    "oficio": E("Ofício",
        "forma de comunicação escrita entre autoridades, entre órgãos públicos ou destes com particulares, "
        "sobre assuntos de serviço.", "USP", ["Correspondência oficial", "Comunicação oficial", "Carta oficial", "Expediente", "Missiva"],
        ["correspondência", "comunicação"]),
    "memorando": E("Memorando",
        "forma de correspondência interna usada para assuntos rotineiros entre unidades de um mesmo órgão.",
        "USP", ["Comunicação interna", "CI", "Memorando interno", "Nota interna", "Despacho interno"],
        ["correspondência", "comunicação interna"]),
    "carta": E("Carta",
        "comunicação de teor variado entre particulares ou de um particular para uma autoridade pública.",
        "USP", ["Correspondência", "Missiva", "Mensagem", "Comunicação", "Ofício"], ["correspondência"]),
    "comunicado": E("Comunicado",
        "cientificação dada oficialmente sobre um fato, decisão ou providência.", "USP",
        ["Aviso", "Comunicação", "Informe", "Nota", "Circular"], ["comunicação", "divulgação"]),
    "aviso": E("Aviso",
        "comunicação pela qual uma ou mais pessoas são notificadas sobre algo.", "USP",
        ["Comunicado", "Notificação", "Informe", "Alerta", "Comunicação"], ["comunicação"]),
    "circular": E("Circular",
        "comunicação de mesmo teor dirigida simultaneamente a vários destinatários.", "USP",
        ["Comunicado", "Aviso", "Comunicação geral", "Informe", "Ofício circular"], ["comunicação"]),
    "notificacao": E("Notificação",
        "ciência dada a alguém de um ato, fato ou processo em que é interessado, para que faça ou deixe de "
        "fazer algo.", "USP", ["Intimação", "Aviso", "Comunicação", "Citação", "Cientificação"], ["prazo", "ciência"]),
    "convite": E("Convite",
        "documento pelo qual se convida alguém para participar de um ato, evento ou procedimento.", "PROPRIA",
        ["Convocação", "Chamado", "Convite oficial", "Comunicação", "Chamamento"], ["evento"]),
    "convocacao": E("Convocação",
        "ato pelo qual se chama alguém a comparecer ou a cumprir uma obrigação.", "PROPRIA",
        ["Chamamento", "Convite", "Intimação", "Notificação", "Chamada"], ["comparecimento"]),
    "despacho": E("Despacho",
        "decisão ou encaminhamento proferido por autoridade em processo, requerimento ou documento.", "DBTA; USP",
        ["Decisão", "Encaminhamento", "Deliberação", "Determinação", "Parecer"], ["decisão"]),
    "release": E("Release",
        "texto informativo distribuído à imprensa para divulgação de fatos ou ações do órgão.", "PROPRIA",
        ["Press release", "Nota à imprensa", "Comunicado à imprensa", "Informe", "Notícia"], ["imprensa", "divulgação"]),
    "clipping": E("Clipping",
        "seleção de notícias e matérias publicadas na imprensa sobre o órgão ou temas de interesse.", "PROPRIA",
        ["Recorte de imprensa", "Seleção de notícias", "Resenha de imprensa", "Monitoramento de mídia", "Coletânea de matérias"],
        ["imprensa", "notícia"]),
    "mala-direta": E("Mala-direta",
        "relação de destinatários e peças de comunicação enviadas em massa.", "PROPRIA",
        ["Lista de envio", "Mailing", "Cadastro de destinatários", "Correspondência em massa", "Mala direta"], ["envio"]),
    # Atos normativos e de assentamento
    "ata": E("Ata",
        "relato circunstanciado das ocorrências, resoluções e decisões de reuniões, assembleias, eleições ou "
        "sessões de colegiados.", "USP", ["Registro de reunião", "Súmula", "Relato de sessão", "Memória de reunião", "Termo de reunião"],
        ["reunião", "deliberação"]),
    "termo": E("Termo",
        "declaração escrita, em processo ou livro, que registra um ato administrativo, contratual, de ajuste "
        "ou uma vontade.", "USP", ["Instrumento", "Declaração", "Acordo", "Compromisso", "Registro"], ["assinatura", "compromisso"]),
    "contrato": E("Contrato",
        "acordo entre duas ou mais pessoas ou entidades pelo qual transferem entre si direitos ou obrigações.",
        "USP", ["Ajuste", "Acordo", "Instrumento contratual", "Termo de contrato", "Convênio"], ["licitação", "fornecedor"]),
    "convenio": E("Convênio",
        "acordo entre entidades públicas, ou entre estas e organizações privadas, para realização de objetivos "
        "de interesse comum.", "USP", ["Acordo de cooperação", "Parceria", "Ajuste", "Termo de cooperação", "Contrato"],
        ["parceria", "repasse"]),
    "lei": E("Lei",
        "ato normativo aprovado pelo Poder Legislativo e sancionado pelo Executivo.", "USP",
        ["Norma legal", "Legislação", "Diploma legal", "Ato normativo", "Lei municipal"], ["legislação"]),
    "decreto": E("Decreto",
        "ato normativo ou de efeito concreto expedido pelo chefe do Poder Executivo.", "USP",
        ["Ato do Executivo", "Norma", "Regulamento", "Ato normativo", "Decreto municipal"], ["legislação"]),
    "portaria": E("Portaria",
        "ato pelo qual as autoridades competentes determinam providências de caráter administrativo, dão "
        "instruções ou designam servidores.", "USP", ["Ato administrativo", "Ato de designação", "Instrução", "Determinação", "Resolução"],
        ["nomeação", "designação"]),
    "edital": E("Edital",
        "aviso publicado por autoridade competente em órgão oficial de imprensa ou afixado em local público, "
        "para conhecimento geral.", "USP", ["Aviso público", "Chamamento público", "Publicação oficial", "Convocação pública", "Instrumento convocatório"],
        ["publicação", "prazo"]),
    "normas": E("Normas",
        "conjunto de regras e procedimentos que orientam uma atividade.", "PROPRIA",
        ["Regulamento", "Regras", "Instruções", "Diretrizes", "Procedimentos"], ["regulamento"]),
    "diretriz": E("Diretriz",
        "orientação ou conjunto de instruções que define rumos para uma ação ou política.", "PROPRIA",
        ["Orientação", "Norma", "Instrução", "Linha de ação", "Política"], ["orientação"]),
    "sumula": E("Súmula",
        "resumo de decisões, deliberações ou de um ato.", "USP", ["Resumo", "Síntese", "Extrato", "Ementa", "Ata resumida"], ["resumo"]),
    "convencao": E("Convenção",
        "acordo firmado entre partes que estabelece regras de interesse comum.", "PROPRIA",
        ["Acordo", "Pacto", "Ajuste", "Tratado", "Convênio"], ["acordo"]),
    "escritura": E("Escritura",
        "documento lavrado por oficial público que formaliza um ato jurídico, como compra, venda ou doação de imóvel.",
        "PROPRIA", ["Instrumento público", "Escritura pública", "Título", "Ato notarial", "Registro de imóvel"], ["imóvel", "cartório"]),
    # Comprobatórios
    "certidao": E("Certidão",
        "declaração pela qual a autoridade comprova um fato ou situação com base em assentamento autêntico.",
        "USP", ["Atestado", "Declaração", "Certificado", "Comprovante", "Documento comprobatório"], ["comprovação", "emissão"]),
    "atestado": E("Atestado",
        "declaração pela qual a autoridade comprova um fato ou situação de que tem conhecimento em razão do cargo.",
        "USP", ["Declaração", "Certidão", "Certificado", "Comprovante", "Laudo"], ["comprovação"]),
    "certificado": E("Certificado",
        "declaração pela qual uma instituição comprova um fato ou situação próprios de suas atividades.",
        "USP", ["Certidão", "Diploma", "Atestado", "Comprovante", "Declaração"], ["comprovação", "conclusão"]),
    "declaracao": E("Declaração",
        "manifestação, assinada por autoridade ou interessado, de opinião, conceito ou fato a respeito de algo.",
        "USP", ["Atestado", "Certidão", "Afirmação", "Comprovante", "Termo"], ["comprovação"]),
    "comprovante": E("Comprovante",
        "recibo, nota ou documento que demonstra a realização de uma despesa, transação ou ato.", "USP",
        ["Recibo", "Prova", "Canhoto", "Nota", "Documento comprobatório"], ["pagamento", "comprovação"]),
    "recibo": E("Recibo",
        "declaração escrita de se haver recebido alguma quantia ou alguma coisa.", "USP",
        ["Comprovante", "Quitação", "Canhoto", "Nota de recebimento", "Termo de recebimento"], ["pagamento", "recebimento"]),
    "canhoto": E("Canhoto",
        "parte destacável de um documento que fica como comprovante da entrega ou do pagamento.", "PROPRIA",
        ["Comprovante", "Recibo", "Talão", "Via", "Controle"], ["comprovação"]),
    "guia": E("Guia",
        "documento que acompanha ou comprova pagamento, expedição de papéis, transferência ou encaminhamento.",
        "USP", ["Boleto", "Documento de arrecadação", "Comprovante", "Encaminhamento", "Formulário de recolhimento"],
        ["recolhimento", "pagamento"]),
    "nota": E("Nota",
        "breve comunicação ou registro escrito; também documento fiscal ou de empenho que registra uma operação.",
        "USP", ["Nota fiscal", "Comprovante", "Registro", "Apontamento", "Documento fiscal"], ["fiscal"]),
    "nota fiscal": E("Nota fiscal",
        "documento fiscal que registra a venda de mercadorias ou a prestação de serviços.", "PROPRIA",
        ["NF", "NF-e", "Documento fiscal", "Fatura", "Cupom fiscal"], ["imposto", "fornecedor"]),
    "ticket": E("Ticket",
        "comprovante simples de serviço, acesso ou benefício.", "PROPRIA",
        ["Tíquete", "Vale", "Comprovante", "Cupom", "Senha"], ["benefício"]),
    "credencial": E("Credencial",
        "documento que identifica e autoriza o portador a exercer uma função ou ter acesso a um local.", "PROPRIA",
        ["Crachá", "Identificação", "Autorização", "Carteira", "Passe"], ["identificação"]),
    "cedula": E("Cédula",
        "documento padronizado usado para votação ou identificação.", "PROPRIA",
        ["Boletim", "Voto", "Formulário", "Cartão", "Título"], ["votação"]),
    # Atos de permissão
    "alvara": E("Alvará",
        "documento pelo qual a autoridade pública autoriza ou licencia uma atividade, obra ou funcionamento.",
        "DBTA; redação própria", ["Licença", "Autorização", "Permissão", "Licença de funcionamento", "Habilitação"],
        ["funcionamento", "licenciamento"]),
    "licenca": E("Licença",
        "ato pelo qual a administração permite o exercício de uma atividade ou o afastamento de um servidor.",
        "PROPRIA", ["Alvará", "Autorização", "Permissão", "Afastamento", "Concessão"], ["autorização"]),
    "autorizacao": E("Autorização",
        "permissão ou consentimento expresso, por escrito, para que algo seja cumprido.", "USP",
        ["Permissão", "Licença", "Consentimento", "Aprovação", "Alvará"], ["aprovação"]),
    "permissao": E("Permissão",
        "consentimento dado pela administração para uso de bem ou exercício de atividade.", "PROPRIA",
        ["Autorização", "Licença", "Concessão", "Consentimento", "Termo de permissão"], ["uso"]),
    # Pedidos
    "requerimento": E("Requerimento",
        "instrumento pelo qual o signatário pede a uma autoridade pública algo rotineiro ou que lhe pareça justo ou legal.",
        "USP", ["Pedido", "Solicitação", "Petição", "Requisição", "Demanda"], ["pedido", "interessado"]),
    "requerimentos": None,  # plural -> requerimento
    "solicitacao": E("Solicitação",
        "pedido ou requerimento justificado para que se faça alguma coisa ou se realize algum ato.", "USP",
        ["Pedido", "Requerimento", "Requisição", "Petição", "Demanda"], ["pedido"]),
    "pedido": E("Pedido",
        "solicitação feita a uma autoridade ou unidade para obtenção de algo.", "USP (remissiva a Solicitação)",
        ["Solicitação", "Requerimento", "Requisição", "Petição", "Demanda"], ["solicitação"]),
    "requisicao": E("Requisição",
        "pedido ou exigência legalmente embasada, em geral de material, serviço ou informação.", "USP",
        ["Pedido", "Solicitação", "Ordem de fornecimento", "Requerimento", "Demanda"], ["material", "estoque"]),
    "requisicoes": None,
    "proposta": E("Proposta",
        "documento em que se apresenta uma oferta, plano ou sugestão para apreciação.", "PROPRIA",
        ["Oferta", "Sugestão", "Proposição", "Projeto", "Orçamento"], ["apreciação"]),
    # Opinativos e técnicos
    "parecer": E("Parecer",
        "opinião técnica ou jurídica sobre determinado assunto, que serve de base para decisão.", "USP",
        ["Manifestação técnica", "Opinião", "Nota técnica", "Laudo", "Avaliação"], ["análise", "decisão"]),
    "laudo": E("Laudo",
        "parecer de especialista no qual expõe observações e estudos a respeito de objeto sobre o qual foi "
        "solicitada sua opinião.", "USP", ["Parecer técnico", "Perícia", "Atestado", "Relatório técnico", "Avaliação"],
        ["perícia", "técnico"]),
    "estudo": E("Estudo",
        "documento que reúne análises e levantamentos sobre um tema para subsidiar decisões.", "PROPRIA",
        ["Análise", "Levantamento", "Diagnóstico", "Pesquisa", "Relatório técnico"], ["análise"]),
    "informacao": E("Informação",
        "manifestação escrita em processo que esclarece fatos ou fornece dados para decisão.", "USP",
        ["Esclarecimento", "Manifestação", "Nota", "Despacho informativo", "Parecer"], ["esclarecimento"]),
    # Relatos e controles
    "relatorio": E("Relatório",
        "exposição de ocorrências, fatos, despesas, transações ou atividades realizadas, apresentada por "
        "autoridade ou responsável a quem de direito.", "USP",
        ["Informe", "Relato", "Balanço", "Prestação de contas", "Demonstrativo"], ["resultado", "período"]),
    "boletim": E("Boletim",
        "aviso ou informe periódico para divulgação de atos, ocorrências ou dados.", "USP",
        ["Informativo", "Informe", "Comunicado", "Periódico", "Relatório"], ["ocorrência", "divulgação"]),
    "registro": E("Registro",
        "inscrição ou transcrição de atos, fatos, títulos ou dados a fim de autenticá-los e controlá-los.",
        "USP", ["Anotação", "Assentamento", "Inscrição", "Lançamento", "Apontamento"], ["controle"]),
    "livro": E("Livro",
        "conjunto de folhas encadernadas destinado ao registro sequencial de dados, atos ou ocorrências.", "USP",
        ["Livro de registro", "Caderno", "Livro de assentamento", "Livro de controle", "Registro"], ["registro"]),
    "caderno": E("Caderno",
        "conjunto de folhas usado para anotações e registros.", "PROPRIA",
        ["Livro", "Bloco", "Registro", "Livro de anotações", "Agenda"], ["registro"]),
    "diario": E("Diário",
        "registro diário de fatos, atividades ou atos; também a publicação oficial dos atos do órgão.",
        "PROPRIA", ["Diário de classe", "Registro diário", "Livro", "Diário Oficial", "Caderno"], ["registro"]),
    "ficha": E("Ficha",
        "formato de papel encorpado, ou registro equivalente, destinado à anotação padronizada de dados sobre "
        "pessoa, bem ou atividade.", "USP", ["Cartão", "Registro", "Formulário", "Cadastro", "Ficha cadastral"], ["cadastro", "dados"]),
    "formulario": E("Formulário",
        "modelo de documento com espaços para o preenchimento de dados variáveis.", "USP",
        ["Impresso", "Ficha", "Requerimento padronizado", "Modelo", "Questionário"], ["preenchimento"]),
    "questionario": E("Questionário",
        "série de perguntas para coleta de informações.", "PROPRIA",
        ["Formulário", "Pesquisa", "Entrevista", "Inquérito", "Levantamento"], ["pesquisa"]),
    "cadastro": E("Cadastro",
        "registro sistemático de informações sobre entidades, lugares, pessoas e bens.", "USP",
        ["Registro", "Ficha cadastral", "Inscrição", "Banco de dados", "Rol"], ["dados", "inscrição"]),
    "planilha": E("Planilha",
        "tabela com campos a serem preenchidos com dados, usada para controle e cálculo.", "USP",
        ["Tabela", "Quadro", "Controle", "Mapa", "Demonstrativo"], ["controle", "dados"]),
    "tabela": E("Tabela",
        "quadro no qual se registram esquematicamente cálculos, nomes, números ou valores.", "USP",
        ["Quadro", "Planilha", "Lista", "Mapa", "Demonstrativo"], ["valores"]),
    "quadro": E("Quadro",
        "apresentação esquemática de dados ou informações em linhas e colunas.", "USP",
        ["Tabela", "Planilha", "Demonstrativo", "Mapa", "Painel"], ["dados"]),
    "quadro demonstrativo": E("Quadro demonstrativo",
        "quadro que apresenta de forma sintética dados ou valores de uma situação ou período.", "USP",
        ["Demonstrativo", "Tabela", "Planilha", "Mapa", "Resumo"], ["valores"]),
    "demonstrativo": E("Demonstrativo",
        "documento que apresenta de forma sintética dados ou valores de uma situação ou período.", "USP (Quadro demonstrativo)",
        ["Quadro demonstrativo", "Extrato", "Resumo", "Planilha", "Balancete"], ["valores"]),
    "mapa": E("Mapa",
        "representação gráfica de um local; também quadro-resumo de dados de controle ou movimento.", "USP",
        ["Quadro", "Planilha", "Levantamento", "Planta", "Demonstrativo"], ["levantamento"]),
    "relacao": E("Relação",
        "rol de nomes ou itens reunidos com finalidade específica.", "USP (o mesmo que Lista)",
        ["Lista", "Listagem", "Rol", "Elenco", "Inventário"], ["listagem"]),
    "lista": E("Lista",
        "rol de nomes ou itens reunidos com finalidade específica.", "USP",
        ["Relação", "Listagem", "Rol", "Elenco", "Catálogo"], ["listagem"]),
    "rol": E("Rol",
        "relação ordenada de nomes ou itens.", "USP", ["Lista", "Relação", "Listagem", "Elenco", "Inventário"], ["listagem"]),
    "inventario": E("Inventário",
        "rol de bens, itens de estoque ou acervo, com sua descrição e situação.", "USP",
        ["Levantamento patrimonial", "Arrolamento", "Relação de bens", "Rol", "Catálogo"], ["patrimônio", "bens"]),
    "catalogo": E("Catálogo",
        "relação descritiva e ordenada de itens, bens ou publicações.", "PROPRIA",
        ["Relação", "Lista", "Índice", "Inventário", "Guia"], ["descrição"]),
    "controle": E("Controle",
        "registro usado para acompanhar e verificar a execução de uma atividade.", "PROPRIA",
        ["Registro", "Planilha", "Acompanhamento", "Mapa de controle", "Livro de controle"], ["acompanhamento"]),
    "escala": E("Escala",
        "quadro que designa horários, turnos ou períodos de trabalho de servidores em determinada função.",
        "USP", ["Escala de serviço", "Quadro de horários", "Plantão", "Turno", "Revezamento"], ["horário", "plantão"]),
    "folha": E("Folha",
        "documento que relaciona dados de um período, como pagamentos ou frequência.", "USP",
        ["Relação", "Planilha", "Lista", "Demonstrativo", "Mapa"], ["período"]),
    "folha de pagamento": E("Folha de pagamento",
        "relação dos servidores com seus vencimentos, descontos e valores líquidos de um período.", "PROPRIA",
        ["Holerite", "Relação de pagamento", "Demonstrativo de pagamento", "Folha salarial", "Contracheque"],
        ["salário", "remuneração", "vencimentos"]),
    "extrato": E("Extrato",
        "resumo de documento ou de movimentação, como o publicado em Diário Oficial ou o bancário.", "USP",
        ["Resumo", "Demonstrativo", "Súmula", "Saldo", "Relatório"], ["resumo"]),
    "balancete": E("Balancete",
        "balanço financeiro parcial de uma entidade ou órgão, em geral mensal.", "USP",
        ["Balanço parcial", "Demonstrativo contábil", "Demonstrativo financeiro", "Relatório contábil", "Extrato"],
        ["contábil", "financeiro"]),
    "balanco": E("Balanço",
        "demonstrativo contábil da situação patrimonial e financeira em determinada data.", "USP",
        ["Balancete", "Demonstrativo contábil", "Demonstração financeira", "Prestação de contas", "Relatório contábil"],
        ["contábil", "patrimônio"]),
    "orcamento": E("Orçamento",
        "documento que estima receitas e fixa despesas, ou que apresenta o custo previsto de um bem ou serviço.",
        "PROPRIA", ["Previsão de custos", "Cotação", "Estimativa", "Proposta de preço", "Planejamento financeiro"],
        ["despesa", "receita"]),
    "receita": E("Receita",
        "prescrição de medicamentos ou tratamento feita por profissional de saúde.", "PROPRIA",
        ["Prescrição", "Receituário", "Prescrição médica", "Indicação terapêutica", "Receita médica"], ["medicamento"]),
    "cardapio": E("Cardápio",
        "relação das refeições a serem servidas em determinado período.", "PROPRIA",
        ["Menu", "Plano alimentar", "Programação de refeições", "Lista de refeições", "Cardápio escolar"], ["alimentação"]),
    "agenda": E("Agenda",
        "registro de compromissos ou programação de atividades.", "PROPRIA",
        ["Programação", "Calendário", "Cronograma", "Pauta", "Compromissos"], ["compromisso"]),
    "pauta": E("Pauta",
        "relação dos assuntos a serem tratados em reunião ou sessão.", "PROPRIA",
        ["Ordem do dia", "Agenda", "Roteiro", "Relação de assuntos", "Programação"], ["reunião"]),
    "cronograma": E("Cronograma",
        "quadro que distribui no tempo as etapas de uma atividade ou projeto.", "PROPRIA",
        ["Calendário", "Programação", "Planejamento", "Agenda", "Plano de trabalho"], ["prazo", "etapas"]),
    "programacao": E("Programação",
        "relação planejada de atividades, eventos ou ações em um período.", "PROPRIA",
        ["Cronograma", "Agenda", "Calendário", "Planejamento", "Programa"], ["evento"]),
    # Planejamento
    "plano": E("Plano",
        "documento que estabelece objetivos, metas, ações e recursos para uma finalidade determinada.", "USP",
        ["Planejamento", "Programa", "Projeto", "Plano de ação", "Diretriz"], ["metas", "planejamento"]),
    "projeto": E("Projeto",
        "empreendimento a ser realizado segundo um esquema que comporta planejamento, pesquisa, execução e avaliação.",
        "USP", ["Plano", "Programa", "Proposta", "Empreendimento", "Iniciativa"], ["execução", "planejamento"]),
    "programa": E("Programa",
        "exposição sumária de ações conjugadas a serem cumpridas em prazo previsto.", "USP",
        ["Plano", "Projeto", "Ação", "Política", "Programação"], ["ação", "meta"]),
    "manual": E("Manual",
        "documento que reúne instruções e procedimentos sobre uma atividade.", "PROPRIA",
        ["Guia", "Instrução", "Procedimento", "Cartilha", "Normas"], ["procedimento"]),
    "roteiro": E("Roteiro",
        "sequência de etapas, itens ou instruções para realizar uma atividade.", "PROPRIA",
        ["Guia", "Itinerário", "Script", "Checklist", "Plano"], ["etapas"]),
    "modelo": E("Modelo",
        "padrão a ser seguido na elaboração de documentos ou produtos.", "PROPRIA",
        ["Padrão", "Formulário", "Template", "Minuta", "Exemplo"], ["padrão"]),
    "minuta": E("Minuta",
        "versão preliminar de um documento, submetida a revisão antes da forma final.", "USP",
        ["Rascunho", "Esboço", "Versão preliminar", "Proposta", "Anteprojeto"], ["revisão"]),
    "apostila": E("Apostila",
        "material didático de apoio a cursos; ou anotação feita em título ou documento para registrar alteração.",
        "PROPRIA", ["Material didático", "Caderno", "Manual", "Anotação", "Averbação"], ["curso"]),
    # Técnicos e gráficos
    "planta": E("Planta",
        "representação gráfica da projeção horizontal de edifício, instalação, terreno ou cidade.", "USP",
        ["Projeto arquitetônico", "Desenho técnico", "Mapa", "Croqui", "Levantamento planimétrico"], ["obra", "imóvel"]),
    "diagrama": E("Diagrama",
        "representação gráfica de processos, estruturas ou relações.", "PROPRIA",
        ["Fluxograma", "Esquema", "Gráfico", "Desenho", "Organograma"], ["representação"]),
    "organograma": E("Organograma",
        "representação gráfica da estrutura organizacional do órgão.", "PROPRIA",
        ["Estrutura organizacional", "Diagrama", "Quadro de estrutura", "Hierarquia", "Esquema"], ["estrutura"]),
    "grafico": E("Gráfico",
        "representação visual de dados numéricos.", "PROPRIA",
        ["Diagrama", "Quadro", "Estatística", "Indicador", "Representação gráfica"], ["dados"]),
    "base de dados": E("Base de dados",
        "conjunto estruturado de dados mantido em sistema informatizado.", "PROPRIA",
        ["Banco de dados", "Cadastro", "Sistema", "Registro eletrônico", "Arquivo digital"], ["sistema", "dados"]),
    "banco": E("Banco",
        "conjunto organizado de dados, informações ou itens.", "PROPRIA",
        ["Base de dados", "Cadastro", "Acervo", "Registro", "Repositório"], ["dados"]),
    "sistema": E("Sistema",
        "conjunto de dados e registros mantidos em sistema informatizado.", "PROPRIA",
        ["Base de dados", "Banco de dados", "Software", "Aplicativo", "Registro eletrônico"], ["informatizado"]),
    "sitio": E("Sítio",
        "conteúdo publicado em página ou portal na internet.", "PROPRIA",
        ["Site", "Portal", "Página eletrônica", "Página web", "Website"], ["internet"]),
    "video": E("Vídeo",
        "registro audiovisual de evento, ação ou conteúdo institucional.", "PROPRIA",
        ["Gravação", "Registro audiovisual", "Filme", "Mídia", "Audiovisual"], ["audiovisual"]),
    "foto": E("Foto",
        "registro fotográfico de pessoa, evento, local ou ação.", "PROPRIA",
        ["Fotografia", "Imagem", "Registro fotográfico", "Retrato", "Foto documental"], ["imagem"]),
    "partitura": E("Partitura",
        "registro gráfico de composição musical.", "PROPRIA",
        ["Notação musical", "Arranjo", "Composição", "Música escrita", "Pauta musical"], ["música"]),
    # Outros
    "auto": E("Auto",
        "narração escrita, pormenorizada e autenticada de um fato, lavrada por agente competente.", "USP",
        ["Termo", "Registro de ocorrência", "Lavratura", "Notificação", "Relato"], ["fiscalização"]),
    "auto de infracao": E("Auto de infração",
        "documento lavrado pelo agente fiscal que registra a infração cometida e a penalidade aplicável.",
        "USP; redação própria", ["AI", "Autuação", "Multa", "Notificação de infração", "Termo de infração"],
        ["fiscalização", "penalidade", "multa"]),
    "ordem": E("Ordem",
        "determinação escrita expedida por autoridade para execução de um serviço ou providência.", "USP (Ordem de serviço)",
        ["Determinação", "Ordem de serviço", "Instrução", "Comando", "Autorização"], ["execução"]),
    "ordem de servico": E("Ordem de serviço",
        "determinação técnica ou administrativa expedida por escrito por autoridade para execução de serviço.",
        "USP", ["OS", "Determinação", "Autorização de serviço", "Instrução de serviço", "Ordem de execução"], ["execução", "serviço"]),
    "multa": E("Multa",
        "penalidade pecuniária aplicada por infração.", "PROPRIA",
        ["Penalidade", "Sanção", "Autuação", "Infração", "Notificação de multa"], ["infração"]),
    "curriculo": E("Currículo",
        "documento que reúne formação e experiência de uma pessoa; ou estrutura de conteúdos de um curso.",
        "PROPRIA", ["Curriculum vitae", "CV", "Histórico profissional", "Grade curricular", "Matriz curricular"], ["formação"]),
    "prova": E("Prova",
        "instrumento de avaliação aplicado a candidatos ou alunos.", "PROPRIA",
        ["Exame", "Avaliação", "Teste", "Gabarito", "Exame de seleção"], ["avaliação"]),
    "copia": E("Cópia",
        "reprodução de documento original.", "DBTA",
        ["Reprodução", "Segunda via", "Fotocópia", "Duplicata", "Via"], ["reprodução"]),
    "copias": None,
    "provas": None,
    "censo": E("Censo",
        "levantamento sistemático de dados sobre uma população ou universo.", "PROPRIA",
        ["Recenseamento", "Levantamento", "Pesquisa", "Contagem", "Cadastro"], ["estatística"]),
    "anuario": E("Anuário",
        "publicação anual que reúne dados e informações de um período.", "PROPRIA",
        ["Publicação anual", "Relatório anual", "Almanaque", "Compêndio", "Boletim anual"], ["anual"]),
    "classificacao": E("Classificação",
        "documento que ordena ou hierarquiza pessoas, itens ou resultados.", "PROPRIA",
        ["Listagem", "Ranking", "Relação", "Resultado", "Ordenação"], ["resultado"]),
    "protocolo": E("Protocolo",
        "registro de entrada, tramitação ou entrega de documentos; ou conjunto de procedimentos padronizados.",
        "DBTA", ["Registro de entrada", "Comprovante de entrega", "Recibo", "Procedimento", "Controle de tramitação"],
        ["tramitação"]),
    "materia": E("Matéria",
        "texto jornalístico ou informativo produzido para divulgação.", "PROPRIA",
        ["Reportagem", "Notícia", "Artigo", "Texto", "Publicação"], ["imprensa"]),
    "artigo": E("Artigo",
        "texto autoral publicado em veículo de comunicação.", "PROPRIA",
        ["Texto", "Matéria", "Publicação", "Ensaio", "Coluna"], ["publicação"]),
    "discurso": E("Discurso",
        "texto de pronunciamento feito por autoridade.", "PROPRIA",
        ["Pronunciamento", "Fala", "Alocução", "Declaração", "Mensagem"], ["autoridade"]),
    "transcricao": E("Transcrição",
        "reprodução escrita de conteúdo falado ou de outro documento.", "PROPRIA",
        ["Degravação", "Reprodução", "Cópia", "Texto transcrito", "Registro escrito"], ["registro"]),
    "peca": E("Peça",
        "produto de comunicação, como cartaz, folheto ou anúncio.", "PROPRIA",
        ["Material de divulgação", "Arte", "Cartaz", "Anúncio", "Folheto"], ["divulgação"]),
    "arte": E("Arte",
        "peça gráfica produzida para comunicação ou divulgação.", "PROPRIA",
        ["Peça gráfica", "Layout", "Design", "Material de divulgação", "Leiaute"], ["divulgação"]),
    "prospectos": E("Prospectos",
        "impressos de divulgação de produtos, serviços ou eventos.", "PROPRIA",
        ["Folheto", "Panfleto", "Material de divulgação", "Folder", "Impresso"], ["divulgação"]),
    "briefing": E("Briefing",
        "conjunto de informações e orientações para elaboração de uma ação ou peça de comunicação.", "PROPRIA",
        ["Orientação", "Resumo", "Instrução", "Pauta", "Termo de referência"], ["comunicação"]),
    "portfolio": E("Portfólio",
        "reunião de trabalhos, produtos ou ações realizadas.", "PROPRIA",
        ["Coletânea", "Acervo", "Catálogo", "Mostra", "Book"], ["trabalhos"]),
    # grafia antiga usada antes da correção pelo Decreto n. 4.999/2025
    "portifolio": E("Portfólio",
        "reunião de trabalhos, produtos ou ações realizadas.", "PROPRIA",
        ["Coletânea", "Acervo", "Catálogo", "Mostra", "Book"], ["trabalhos"]),
    "perfil": E("Perfil",
        "descrição das características de pessoa, cargo, público ou situação.", "PROPRIA",
        ["Descrição", "Caracterização", "Diagnóstico", "Retrato", "Levantamento"], ["características"]),
    "resumo": E("Resumo",
        "apresentação concisa do conteúdo de um documento ou de um conjunto de dados.", "PROPRIA",
        ["Síntese", "Súmula", "Extrato", "Sinopse", "Sumário"], ["síntese"]),
    "dicionario": E("Dicionário",
        "relação ordenada de termos com suas definições.", "PROPRIA",
        ["Glossário", "Vocabulário", "Léxico", "Terminologia", "Tesauro"], ["termos"]),
    "instrumentos": E("Instrumentos",
        "documentos que formalizam ou orientam uma ação.", "PROPRIA",
        ["Documentos", "Ferramentas", "Meios", "Instrumentos de gestão", "Formulários"], ["gestão"]),
    "manifesto": E("Manifesto",
        "documento que relaciona cargas ou resíduos transportados; ou declaração pública de posição.", "PROPRIA",
        ["Declaração de carga", "Manifesto de transporte", "Relação de carga", "Guia de transporte", "Declaração"],
        ["transporte"]),
}

ALIASES = {"requerimentos": "requerimento", "requisicoes": "requisicao", "copias": "copia", "provas": "prova",
           "notificacao": "notificacao"}

# Documento genérico, para espécies não reconhecidas.
GENERICO = E("Documento",
    "unidade de registro de informações produzida ou recebida no exercício das atividades do órgão.",
    "DBTA", ["Documento", "Registro", "Peça documental", "Documentação", "Item documental"], [])

# ---------------------------------------------------------------------------
# Tesauro do domínio: termos do objeto -> formas equivalentes (para sinônimos
# e palavras-chave). Ampliar à vontade.
# ---------------------------------------------------------------------------

TESAURO = {
    "pagamento": ["quitação", "liquidação", "desembolso"],
    "servidor": ["funcionário público", "agente público", "funcionário"],
    "servidores": ["funcionários públicos", "agentes públicos", "funcionários"],
    "funcionario": ["servidor", "empregado"],
    "aposentadoria": ["inativação", "jubilação"],
    "ferias": ["descanso anual", "período de férias"],
    "salario": ["remuneração", "vencimentos", "proventos"],
    "remuneracao": ["salário", "vencimentos"],
    "pensao": ["pensão por morte", "benefício previdenciário"],
    "licitacao": ["certame", "concorrência", "pregão"],
    "contratacao": ["admissão", "contratação de pessoal", "aquisição"],
    "aquisicao": ["compra", "contratação"],
    "compra": ["aquisição"],
    "veiculo": ["viatura", "automóvel", "frota"],
    "veiculos": ["viaturas", "automóveis", "frota"],
    "frota": ["veículos", "viaturas"],
    "imovel": ["prédio", "edificação", "propriedade"],
    "iptu": ["imposto predial e territorial urbano", "imposto predial"],
    "iss": ["imposto sobre serviços", "ISSQN"],
    "itbi": ["imposto de transmissão de bens imóveis"],
    "fgts": ["fundo de garantia", "fundo de garantia por tempo de serviço"],
    "divida": ["débito", "passivo"],
    "debitos": ["dívidas", "pendências"],
    "multa": ["penalidade", "sanção"],
    "infracao": ["irregularidade", "violação"],
    "tributos": ["impostos", "taxas"],
    "imposto": ["tributo"],
    "taxas": ["tributos", "tarifas"],
    "certidao": ["atestado", "declaração"],
    "licenca": ["autorização", "alvará", "afastamento"],
    "alvara": ["licença", "autorização"],
    "autorizacao": ["permissão", "licença"],
    "concessao": ["outorga", "deferimento"],
    "cancelamento": ["anulação", "baixa"],
    "baixa": ["cancelamento", "encerramento"],
    "transferencia": ["remoção", "mudança"],
    "parcelamento": ["divisão em parcelas", "negociação de débito"],
    "isencao": ["dispensa", "desoneração"],
    "restituicao": ["devolução", "reembolso"],
    "devolucao": ["restituição", "reembolso"],
    "ressarcimento": ["reembolso", "indenização"],
    "indenizacao": ["ressarcimento", "compensação"],
    "adiantamento": ["antecipação", "suprimento de fundos"],
    "sindicancia": ["apuração", "investigação"],
    "apuracao": ["investigação", "averiguação", "sindicância"],
    "auditoria": ["fiscalização", "verificação"],
    "fiscalizacao": ["inspeção", "vistoria"],
    "vistoria": ["inspeção", "fiscalização"],
    "frequencia": ["assiduidade", "presença", "ponto"],
    "ponto": ["frequência", "jornada"],
    "concurso": ["seleção pública", "certame"],
    "estagio": ["estágio supervisionado", "aprendizado"],
    "matricula": ["inscrição", "registro escolar"],
    "alunos": ["estudantes", "educandos"],
    "aluno": ["estudante", "educando"],
    "escolar": ["educacional", "de ensino"],
    "ensino": ["educação", "escolar"],
    "paciente": ["usuário do SUS", "doente"],
    "pacientes": ["usuários do SUS", "doentes"],
    "saude": ["sanitário", "assistência à saúde"],
    "medicamentos": ["remédios", "fármacos"],
    "vacinas": ["imunizantes", "imunização"],
    "vacinacao": ["imunização"],
    "obito": ["falecimento", "morte"],
    "nascimento": ["nascido vivo"],
    "crianca": ["menor", "infante"],
    "adolescente": ["jovem", "menor"],
    "idoso": ["pessoa idosa", "terceira idade"],
    "assistencia": ["atendimento", "amparo"],
    "beneficio": ["auxílio", "benefício social"],
    "auxilio": ["benefício", "ajuda"],
    "bolsa": ["auxílio", "benefício"],
    "obra": ["construção", "edificação"],
    "obras": ["construções", "edificações"],
    "loteamento": ["parcelamento do solo"],
    "loteamentos": ["parcelamentos do solo"],
    "arruamentos": ["abertura de ruas", "vias"],
    "ambiental": ["meio ambiente", "ecológico"],
    "animais": ["fauna", "bichos"],
    "transito": ["tráfego", "circulação viária"],
    "transporte": ["condução", "deslocamento"],
    "material": ["insumo", "suprimento"],
    "materiais": ["insumos", "suprimentos"],
    "estoque": ["almoxarifado", "depósito"],
    "bens": ["patrimônio", "ativos"],
    "patrimonio": ["bens patrimoniais", "ativos"],
    "equipamentos": ["aparelhos", "máquinas"],
    "manutencao": ["conservação", "reparo"],
    "doacao": ["cessão gratuita", "transferência gratuita"],
    "locacao": ["aluguel", "arrendamento"],
    "emprestimo": ["cessão temporária", "consignação"],
    "convenio": ["parceria", "acordo de cooperação"],
    "evento": ["solenidade", "cerimônia"],
    "eventos": ["solenidades", "cerimônias"],
    "cultural": ["artístico", "de cultura"],
    "esporte": ["desporto", "atividade física"],
    "reuniao": ["encontro", "sessão"],
    "conselho": ["colegiado", "comissão"],
    "comissao": ["colegiado", "grupo de trabalho"],
    "orcamento": ["previsão orçamentária", "planejamento financeiro"],
    "orcamentaria": ["financeira", "de orçamento"],
    "receita": ["arrecadação", "entrada de recursos"],
    "despesa": ["gasto", "dispêndio"],
    "empenho": ["reserva orçamentária", "nota de empenho"],
    "acidente": ["sinistro", "ocorrência"],
    "ocorrencias": ["incidentes", "eventos"],
    "denuncia": ["reclamação", "queixa"],
    "reclamacoes": ["queixas", "denúncias"],
    "guarda": ["vigilância", "custódia"],
    "seguranca": ["proteção", "vigilância"],
    "defesa": ["proteção"],
    "alimentacao": ["nutrição", "merenda"],
    "merenda": ["alimentação escolar"],
    "leite": ["suplemento lácteo"],
    "acervo": ["coleção", "arquivo"],
    "publicacao": ["divulgação", "edição"],
    "comunicacao": ["divulgação", "informação"],
    "imprensa": ["mídia", "jornalismo"],
    "posse": ["investidura", "entrada em exercício"],
    "nomeacao": ["designação", "provimento"],
    "exoneracao": ["desligamento", "dispensa"],
    "demissao": ["desligamento", "dispensa"],
    "admissao": ["ingresso", "contratação"],
    "readaptacao": ["reabilitação funcional"],
    "promocao": ["progressão", "ascensão"],
    "treinamento": ["capacitação", "qualificação"],
    "capacitacao": ["treinamento", "qualificação"],
    "curso": ["capacitação", "formação"],
    "cursos": ["capacitações", "formações"],
    "monitoramento": ["acompanhamento", "vigilância"],
}

# Palavras sem valor de chave (artigos, preposições, auxiliares, termos de norma).
STOP = set("""
a o as os um uma uns umas de do da dos das em no na nos nas num numa ao aos à às por pelo pela pelos pelas
para pra com sem sob sobre entre ate após apos desde contra e ou mas nem que se como quando conforme
este esta estes estas esse essa esses essas aquele aquela seu sua seus suas cada todo toda todos todas
outro outra outros outras mesmo mesma nao sim ja mais menos muito ser sao foi ter tem ha haver sendo
relativo relativa relativos relativas referente referentes via vias etc demais diversos diversas
lei leis decreto decretos art arts artigo paragrafo inciso federal estadual municipal complementar
n no nº numero resolucao portaria instrucao normativa sp cf ver vide caso apos ate deve devem pode podem
documento documentos vigencia prazo guarda eliminacao permanente anos ano dia dias meses mes
""".split())

# ---------------------------------------------------------------------------
# Utilidades de texto
# ---------------------------------------------------------------------------

def norm(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def stem(w):
    """Plural -> singular, para não repetir palavra-chave."""
    if len(w) <= 3 or any(ch.isdigit() for ch in w):
        return w
    for suf, rep in (("coes", "cao"), ("oes", "ao"), ("aes", "ao"), ("ais", "al"), ("eis", "el"),
                     ("ois", "ol"), ("ns", "m"), ("res", "r"), ("zes", "z")):
        if w.endswith(suf):
            return w[: -len(suf)] + rep
    if w.endswith("s") and not w.endswith(("ss", "is", "us")):
        return w[:-1]
    return w


WORD_RE = re.compile(r"[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9\-]*")


def tokens(text):
    """Lista de (forma_original_minúscula, normalizada)."""
    out = []
    for m in WORD_RE.finditer(str(text or "")):
        w = m.group(0).strip("-")
        if not w:
            continue
        out.append((w.lower(), norm(w)))
    return out


def content_tokens(text):
    return [(o, n) for o, n in tokens(text) if n not in STOP and len(n) > 2 and not n.isdigit()]


def acronyms(text):
    return [a for a in re.findall(r"\b[A-Z]{2,6}\b", str(text or "")) if a not in {"II", "III", "IV", "VI", "SP"}]


def clean_spaces(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def cap(s):
    return s[:1].upper() + s[1:] if s else s


def strip_final_dot(s):
    return s.rstrip(" .;,")


# ---------------------------------------------------------------------------
# Espécie e objeto
# ---------------------------------------------------------------------------

CONNECTORS = ["relativo aos", "relativo as", "relativo ao", "relativo a", "relativa aos", "relativa as",
              "relativa ao", "relativa a", "referente a", "referente ao", "de", "do", "da", "dos", "das",
              "para", "sobre", "com", "em", "no", "na", "por", "ao", "a"]


def split_qualificador(descricao):
    """Separa o texto entre parênteses: "Folha de pagamento (via arquivada...)"."""
    desc = clean_spaces(descricao)
    quals = re.findall(r"\(([^)]*)\)", desc)
    main = clean_spaces(re.sub(r"\([^)]*\)", " ", desc))
    return main, "; ".join(clean_spaces(q) for q in quals)


def detect_especie(descricao):
    """Retorna (chave_da_especie, objeto, conector, modificadores)."""
    desc, _ = split_qualificador(descricao)
    words = desc.split(" ")
    nwords = [norm(w).strip(",.;:") for w in words]
    keys = sorted((k for k in ESPECIES if ESPECIES[k] is not None), key=lambda k: -len(k.split()))
    key = None
    size = 0
    for k in keys:
        kw = k.split()
        if nwords[: len(kw)] == kw:
            key, size = k, len(kw)
            break
    if key is None and nwords and nwords[0] in ALIASES:
        key, size = ALIASES[nwords[0]], 1
    if key is None and nwords:
        st = stem(nwords[0])
        if st in ESPECIES and ESPECIES[st]:
            key, size = st, 1
    if key is None:
        return None, desc, "", ""
    rest_words = " ".join(words[size:]).lstrip(" ,-–").split()
    # Adjetivos logo após a espécie ("Relatório mensal de ITBI") ficam com ela.
    modificadores = []
    single = {c for c in CONNECTORS if " " not in c}
    has_con = any(norm(w) in single or norm(w).startswith("relativ") for w in rest_words[:4])
    if not has_con and len(rest_words) <= 2:
        # "Proposta técnica", "Planilha consolidada": só modificadores.
        return key, "", "", " ".join(rest_words)
    for i in range(min(3, len(rest_words))):
        if norm(rest_words[i]) in single or norm(rest_words[i]).startswith("relativ") or norm(rest_words[i]) == "referente":
            modificadores = rest_words[:i]
            rest_words = rest_words[i:]
            break
    rest = " ".join(rest_words)
    conector = ""
    nrest = norm(rest)
    for c in CONNECTORS:
        if nrest.startswith(c + " "):
            conector = rest[: len(c)]
            rest = rest[len(c) + 1:]
            break
    return key, rest.strip(), conector, " ".join(modificadores)


# ---------------------------------------------------------------------------
# Geração por folha
# ---------------------------------------------------------------------------

def prazo_txt(v):
    t = clean_spaces(v)
    if not t or t == "-":
        return "não informado"
    if t.isdigit():
        return f"{t} {'ano' if t == '1' else 'anos'}"
    if norm(t) == "vigencia":
        return "enquanto vigente (ver observação)"
    return t


def build_descricao(leaf, esp, objeto, ctx):
    d = leaf["documento"]
    nome = esp["nome"]
    partes = [f"{nome}: {esp['definicao']}"]
    tip = clean_spaces(leaf["descricao"])
    alvo = f"Nesta tabela, a tipologia \"{tip}\""
    alvo += (f", produzida no âmbito da atividade \"{ctx['atividade']}\""
             f" (subfunção \"{ctx['subfuncao']}\", função \"{cap(ctx['funcao'].lower())}\", {ctx['area']}).")
    partes.append(alvo)
    dest = "eliminação" if d.get("eliminacao") else "guarda permanente"
    partes.append(f"Prazos: vigência {prazo_txt(d.get('prazo_vigencia'))}; "
                  f"arquivo {prazo_txt(d.get('unidade_atribuicao_arquivistica'))}; destinação final: {dest}.")
    if d.get("obs"):
        partes.append(f"Observação da tabela: {strip_final_dot(clean_spaces(d['obs']))}.")
    return " ".join(partes)


def build_keywords(leaf, key, esp, objeto, ctx, limit=10):
    cand = {}   # stem -> [peso, forma]

    def add(form, weight):
        form = clean_spaces(form)
        if not form:
            return
        n = norm(form)
        k = " ".join(stem(x) for x in n.split())
        if not k or k in STOP:
            return
        if k not in cand or cand[k][0] < weight:
            cand[k] = [round(weight, 2), form.lower() if not form.isupper() else form]

    # 1. objeto inteiro como expressão (curta)
    obj_words = content_tokens(objeto)
    if 1 < len(obj_words) <= 4:
        add(strip_final_dot(objeto), 1.0)
    # 2. espécie
    add(esp["nome"], 0.9)
    # 3. palavras do objeto, decrescendo pela posição
    for i, (o, n) in enumerate(obj_words):
        add(o, max(0.95 - 0.04 * i, 0.7))
    # 4. siglas
    for a in acronyms(leaf["descricao"]) + acronyms(leaf["documento"].get("obs")):
        add(a, 0.85)
    # 5. equivalências do tesauro para o objeto
    for o, n in obj_words[:4]:
        for alt in TESAURO.get(n, [])[:2]:
            add(alt, 0.6)
    # 6. contexto do plano de classificação
    for o, n in content_tokens(ctx["atividade"]):
        add(o, 0.55)
    for o, n in content_tokens(ctx["subfuncao"]):
        add(o, 0.45)
    for o, n in content_tokens(ctx["funcao"]):
        add(o, 0.35)
    # 7. qualificador entre parênteses e observação (sem referências normativas)
    for o, n in content_tokens(split_qualificador(leaf["descricao"])[1]):
        add(o, 0.4)
    for o, n in content_tokens(leaf["documento"].get("obs")):
        add(o, 0.4)
    # 8. termos afins da espécie
    for a in esp.get("afins", []):
        add(a, 0.3)

    ranked = sorted(cand.values(), key=lambda x: (-x[0], x[1]))
    return [{"termo": f, "peso": w} for w, f in ranked[:limit]]


def build_sinonimos(leaf, key, esp, objeto, conector, mods="", limit=5):
    tip = split_qualificador(leaf["descricao"])[0]
    seen = {norm(tip)}
    out = []

    def add(s):
        s = clean_spaces(s)
        if s and norm(s) not in seen:
            seen.add(norm(s))
            out.append(cap(s))

    obj = strip_final_dot(objeto)
    con = clean_spaces((mods + " " if mods else "") + conector)
    sin_esp = [s for s in esp["sinonimos"] if norm(s) != key and not norm(obj).startswith(norm(s))]
    # objeto com termo trocado pelo tesauro
    obj_alts = []
    if obj:
        for o, n in content_tokens(obj)[:4]:
            for alt in TESAURO.get(n, [])[:2]:
                obj_alts.append(re.sub(r"\b" + re.escape(o) + r"\b", alt, obj, count=1, flags=re.I))
    # siglas
    siglas = acronyms(leaf["descricao"])

    # alterna: espécie sinônima + objeto / espécie original + objeto equivalente
    i = j = 0
    while len(out) < limit and (i < len(sin_esp) or j < len(obj_alts)):
        if i < len(sin_esp):
            add(f"{sin_esp[i]} {con} {obj}" if obj else f"{sin_esp[i]} {mods}")
            i += 1
        if len(out) < limit and j < len(obj_alts):
            add(f"{esp['nome']} {con} {obj_alts[j]}")
            j += 1
    for s in siglas:
        if len(out) < limit:
            add(f"{esp['nome']} {con} {s}")
    if obj and len(out) < limit:
        add(cap(obj))
    return out[:limit]


def walk(node, path, out):
    if node.get("documento"):
        out.append((node, path))
    for c in node.get("filhos") or []:
        walk(c, path + [node], out)


def contexto(path):
    # path: [ROOT, Área, Função, Subfunção, Atividade]
    nomes = [clean_spaces(n.get("descricao")) for n in path]
    cods = [n.get("cod") for n in path]
    get = lambda i: nomes[i] if len(nomes) > i else ""
    return {
        "area": get(1), "funcao": get(2), "subfuncao": get(3), "atividade": get(4),
        "cod_funcao": cods[2] if len(cods) > 2 else "",
        "cod_subfuncao": cods[3] if len(cods) > 3 else "",
        "cod_atividade": cods[4] if len(cods) > 4 else "",
    }


def main(src, dst, compacto=False):
    with open(src, encoding="utf-8") as f:
        tree = json.load(f)
    leaves = []
    walk(tree, [], leaves)

    folhas = {}
    nao_reconhecidas = []
    usadas = {}
    for leaf, path in leaves:
        key, objeto, conector, mods = detect_especie(leaf["descricao"])
        esp = ESPECIES.get(key) if key else None
        revisar = esp is None
        if revisar:
            esp = GENERICO
            nao_reconhecidas.append(f"{leaf['cod']}  {leaf['descricao']}")
        usadas[esp["nome"]] = esp
        ctx = contexto(path)
        folhas[leaf["cod"]] = {
            "cod": leaf["cod"],
            "tipologia": clean_spaces(leaf["descricao"]),
            "especie": esp["nome"],
            "descricao": build_descricao(leaf, esp, objeto, ctx),
            "palavras_chave": build_keywords(leaf, key, esp, objeto, ctx),
            "sinonimos": build_sinonimos(leaf, key or "", esp, objeto, conector, mods),
            "contexto": ctx,
            "fonte_definicao": esp["fonte"],
            "revisar": revisar,
        }

    out = {
        "meta": {
            "titulo": "Glossário da Tabela de Temporalidade",
            "gerado_em": date.today().isoformat(),
            "origem": src.split("/")[-1],
            "total_folhas": len(folhas),
            "pesos": "palavras_chave[].peso vai de 0 a 1: 1.0 = objeto da tipologia; 0.9 = espécie; "
                     "0.7-0.95 = palavras do objeto; 0.85 = siglas; 0.6 = equivalentes do tesauro; "
                     "0.55/0.45/0.35 = atividade/subfunção/função; 0.4 = observação; 0.3 = termos afins da espécie.",
            "fontes": FONTES,
        },
        "especies": {e["nome"]: {"definicao": e["definicao"], "fonte": e["fonte"], "sinonimos": e["sinonimos"]}
                     for e in sorted(usadas.values(), key=lambda e: e["nome"])},
        "folhas": folhas,
    }
    if compacto:
        for f in folhas.values():
            f.pop("contexto", None)
    with open(dst, "w", encoding="utf-8") as f:
        if compacto:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"{len(folhas)} folhas escritas em {dst}")
    print(f"{len(usadas)} espécies usadas")
    if nao_reconhecidas:
        print(f"{len(nao_reconhecidas)} folhas com espécie não reconhecida (marcadas revisar=true):")
        for linha in nao_reconhecidas:
            print("  " + linha)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        sys.exit(1)
    main(args[0], args[1], compacto="--compacto" in sys.argv)
