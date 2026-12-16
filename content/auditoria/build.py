"""Aplica a auditoria do Decreto 4.999/2025 ao arvore_temporalidade.json.
uso: python3 build.py <arvore_in> <tt2.json> <raw.json> <descr.json> <arvore_out> <log.json>"""
import json,re,sys,difflib,copy
arv_in,tt_p,raw_p,descr_p,arv_out,log_p=sys.argv[1:7]
tree=json.load(open(arv_in,encoding='utf-8'))
tt={}
for r in json.load(open(tt_p)): tt.setdefault(r['cod'],r)
plan=json.load(open(raw_p))['plan']; P={c:n for l,c,n,p in plan}
descr=json.load(open(descr_p))
log={'texto':[],'nome':[],'obs':[],'no':[],'novo_no':[],'novo_doc':[],'inativo':[]}

LIG=str.maketrans({'ﬁ':'fi','ﬂ':'fl','ﬀ':'ff','ﬃ':'ffi','ﬄ':'ffl'})
def clean(s):
    if s is None: return None
    t=re.sub(r'\s+',' ',s.translate(LIG)).strip()
    return t
idx={}
def walk(n,parent=None):
    n['_p']=parent; idx[n['cod']]=n
    for f in n['filhos']: walk(f,n)
walk(tree)
# 1) normalização de texto (ligaduras tipográficas, espaços duplos)
for c,n in idx.items():
    for holder,key in [(n,'descricao')]+([(n['documento'],'obs')] if n['documento'] else []):
        v=holder[key]; nv=clean(v)
        if v!=nv:
            if nv=='' : nv=None
            log['texto'].append({'cod':c,'campo':key,'antes':v,'depois':nv}); holder[key]=nv
# 2) nomes de tipologias corrigidos pelo decreto
NOMES={'001.01.02.012':'Registro de controle de atos do Gabinete do Prefeito',
 '001.03.04.009':'Processo de constituição e acompanhamento de comissão, conselho ou grupo de trabalho',
 '003.02.02.022':'Processo de concessão e incorporação de vantagens pecuniárias',
 '003.07.02.008':'Processo de abertura de processo seletivo para preenchimento de função-atividade mediante admissão',
 '012.04.03.011':'Portfólio de artista',
 '001.03.04.014':'Relatório anual de atividades, programas, projetos ou ações do órgão, entidade ou empresa',
 '003.03.02.013':'Processo de compensação previdenciária',
 '011.02.07.030':'Relatório mensal de ITBI'}
for c,v in NOMES.items():
    n=idx[c]; log['nome'].append({'cod':c,'antes':n['descricao'],'depois':v}); n['descricao']=v
# 3) observações: correções de grafia conforme o decreto
def nk(s): return re.sub(r'[^a-z0-9]','',(s or '').lower())
for c,n in idx.items():
    if not n['documento'] or c not in tt: continue
    j=n['documento']['obs'] or ''; p=clean(tt[c]['obs'])
    if nk(j)==nk(p) : continue
    r=difflib.SequenceMatcher(None,j,p).ratio()
    if r>=0.9 and abs(len(j)-len(p))<=8 and j:
        log['obs'].append({'cod':c,'antes':j,'depois':p}); n['documento']['obs']=p
MANUAL_OBS={
 '017.02.02.011':('Vigência até o cancelamento da autorização ou permissão.','Vigência até o cancelamento da permissão ou autorização.'),
}
for c,(a,b) in MANUAL_OBS.items():
    assert idx[c]['documento']['obs']==a,(c,idx[c]['documento']['obs'])
    idx[c]['documento']['obs']=b; log['obs'].append({'cod':c,'antes':a,'depois':b})
for c in ('001.02.03.002','001.02.03.003'):
    o=idx[c]['documento']['obs']; nv=o.replace('jurisprudencia','jurisprudência')
    if nv!=o: log['obs'].append({'cod':c,'antes':o,'depois':nv}); idx[c]['documento']['obs']=nv
# 4) nomes de classes (funções/subfunções/atividades)
for c,(nm) in [(c,n) for l,c,n,p in plan if l<4]:
    nm=clean(nm).replace('função- atividade','função-atividade')
    if c in idx and nk(idx[c]['descricao'])!=nk(nm):
        log['no'].append({'cod':c,'antes':idx[c]['descricao'],'depois':nm}); idx[c]['descricao']=nm
# 5) classes que faltam
def insert_sorted(parent,node):
    node['_p']=parent; idx[node['cod']]=node
    k=[i for i,f in enumerate(parent['filhos']) if f['cod']>node['cod']]
    parent['filhos'].insert(k[0] if k else len(parent['filhos']),node)
LEVEL_PARENT=lambda c: c.rsplit('.',1)[0]
for l,c,nm,pg in plan:
    if l in (2,3) and c not in idx:
        node={'cod':c,'descricao':clean(nm),'documento':None,'filhos':[]}
        insert_sorted(idx[LEVEL_PARENT(c)],node); log['novo_no'].append({'cod':c,'descricao':node['descricao']})
# 6) tipologias que faltam
FIX={'003.03.02.034':{'prod':'Vigência','arq':'60'},'006.03.02.007':{'arq':'5','obs':'Vigência até o final de cada ano.'},
     '015.01.01.010':{'obs':'Vigência até o final de cada ano.'},'017.03.01.005':{'nome':'Dossiê relativo às estatísticas de trânsito'},
     '015.03.02.003':{'nome':'Expediente relativo ao apoio didático-pedagógico'}}
def prazo(v):
    v=clean(v)
    if v.lower()=='vigência': return 'vigência'
    if re.fullmatch(r'(?i)até a aprovação das contas',v): return 'Até a aprovação das contas'
    return v
docs_dec=[c for l,c,n,p in plan if l==4]
for c in docs_dec:
    if c in idx: continue
    t=tt[c]; f=FIX.get(c,{})
    assert t['elim']!=t['guarda'],c
    nome=f.get('nome') or clean(P[c])
    node={'cod':c,'descricao':nome,'documento':{'cod':c,'prazo_vigencia':prazo(f.get('prod',t['prod'])),
          'unidade_atribuicao_arquivistica':clean(f.get('arq',t['arq'])),'eliminacao':bool(t['elim']),
          'obs':clean(f.get('obs',t['obs'])) or None},'filhos':[]}
    insert_sorted(idx[LEVEL_PARENT(c)],node); log['novo_doc'].append({'cod':c,'descricao':nome,**{k:node['documento'][k] for k in ('prazo_vigencia','unidade_atribuicao_arquivistica','eliminacao','obs')},'pagina_decreto':t['page']})
# 7) itens inativados pelo decreto
for c,sub in (('014.02.01.010','001.03.04.022'),('014.02.02.002','001.03.04.023')):
    d=idx[c]['documento']; d['inativo']=True; d['substituido_por']=sub
    d['obs']=f'Inativado, utilizar {sub}. Item inativado com base na alteração da tabela de temporalidade do estado de São Paulo.'
    idx[c]['descricao']=re.sub(r'\s*-\s*Inativado.*$','',idx[c]['descricao'])
    log['inativo'].append({'cod':c,'substituido_por':sub})
# 8) escopo das funções e subfunções (descrição do decreto)
descr['003.04']=descr['003.04'].split(' 003.05 ')[0]
descr['003.05']='Esta subfunção refere-se às atividades de promoção da qualidade de vida dos funcionários ou servidores, atendimento de suas necessidades básicas e de seus familiares.'
descr['003.03']='Esta subfunção refere-se à elaboração dos expedientes necessários ao processamento da folha de pagamento e ao controle efetivo do pagamento.'
def with_escopo(n):
    out={}
    for k in ('cod','descricao'): out[k]=n[k]
    if n['cod'] in descr: out['escopo']=descr[n['cod']]
    for k,v in n.items():
        if k not in out and k not in ('_p','filhos'): out[k]=v
    out['filhos']=[with_escopo(f) for f in n['filhos']]
    return out
tree=with_escopo(tree)
tree['fonte']='Decreto n. 4.999, de 26 de novembro de 2025 (Prefeitura do Município de Bertioga), Anexo I: Plano de Classificação e Tabela de Temporalidade de Documentos.'
# chave 'fonte' depois de descricao
tree={k:tree[k] for k in ('cod','descricao','fonte','documento','filhos')}
# sanidade
n_docs=0;seen=set()
def chk(n):
    global n_docs
    assert n['cod'] not in seen,n['cod']; seen.add(n['cod'])
    if n['documento']: n_docs+=1
    cs=[f['cod'] for f in n['filhos']]
    if n['cod']!='ROOT': assert cs==sorted(cs),(n['cod'],cs)
    for f in n['filhos']: chk(f)
chk(tree)
missing=[c for c in docs_dec if c not in seen]; assert not missing,missing
open(arv_out,'w',encoding='utf-8').write(json.dumps(tree,indent=2,ensure_ascii=False)+'\n')
log['total_tipologias']=n_docs
json.dump(log,open(log_p,'w'),ensure_ascii=False,indent=1)
print({k:(len(v) if isinstance(v,list) else v) for k,v in log.items()})
