import pdfplumber, re, json, sys
pdf=pdfplumber.open(sys.argv[1])
CODE4=re.compile(r'^\d{3}\.\d{2}\.\d{2}\.\d{3}$')
LVL={'Função:':1,'Funções:':1,'Subfunção:':2,'Subfunções:':2,'Atividade:':3,'Atividades:':3}
def clean(s): return re.sub(r'\s+',' ',(s or '').replace('\n',' ')).strip()
# hyphen join: "Assessorame\nnto" -> handled per case
plan=[]  # (level, code, name, page)
plan_pages=list(range(15,39))+list(range(131,156))
for pn in plan_pages:
    p=pdf.pages[pn-1]
    for tb in p.extract_tables():
        for r in tb:
            cells=[c for c in r if c not in (None,'')]
            if not cells: continue
            if cells[0] in LVL and len(cells)>=3:
                plan.append((LVL[cells[0]],cells[1],clean(' '.join(cells[2:])),pn)); continue
            if cells[0] in ('Documentos:','Documento:'): cells=cells[1:]
            if cells and CODE4.match(cells[0]):
                plan.append((4,cells[0],clean(' '.join(cells[1:])),pn))
            elif cells and plan:
                # continuation
                l,c,n,pg=plan[-1]; plan[-1]=(l,c,clean(n+' '+' '.join(cells)),pg)
                print('PLANCONT',pn,c,cells,file=sys.stderr)
tt=[]
tt_pages=list(range(39,127))+list(range(156,242))
for pn in tt_pages:
    p=pdf.pages[pn-1]
    for tb in p.extract_tables():
        for r in tb:
            cells=[c for c in r if c is not None]
            idx=[i for i,c in enumerate(cells) if CODE4.match((c or '').strip())]
            if idx:
                i=idx[0]; rest=cells[i+1:]
                rest=(rest+['']*6)[:6] if len(rest)<6 else rest
                rec=dict(cod=cells[i].strip(),desc=rest[0],prod=rest[1],arq=rest[2],elim=rest[3],guarda=rest[4],obs='\n'.join(rest[5:]),page=pn,ativ=cells[0] if i>0 else '')
                tt.append(rec)
            else:
                if any(clean(c) for c in cells) and tt and not any(k in ' '.join(cells) for k in ['DOCUMENTOS','PRAZOS','DESTINAÇÃO','(em anos)','OBSERVAÇÕES']):
                    print('TTCONT',pn,tt[-1]['cod'],cells,file=sys.stderr)
                    tt[-1].setdefault('cont',[]).append(cells)
json.dump(dict(plan=plan,tt=tt),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(len(plan),len(tt))
