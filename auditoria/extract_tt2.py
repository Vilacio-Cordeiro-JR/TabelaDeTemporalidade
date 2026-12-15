import pdfplumber, re, json, sys
pdf=pdfplumber.open(sys.argv[1])
C=re.compile(r'^\d{3}\.\d{2}\.\d{2}\.\d{3}$')
COLS={'desc':(126,270),'prod':(270,316),'arq':(316,346)}
OBS=(388,600)
GAP=8.32
def lines_of(ws):
    ws=sorted(ws,key=lambda w:(w['top'],w['x0']))
    out=[]
    for w in ws:
        if out and abs(out[-1]['top']-w['top'])<2.5: out[-1]['ws'].append(w)
        else: out.append({'top':w['top'],'ws':[w]})
    for l in out: l['text']=' '.join(x['text'] for x in sorted(l['ws'],key=lambda w:w['x0']))
    return out
def blocks_of(ls):
    bs=[]
    for l in ls:
        if bs and l['top']-bs[-1][-1]['top']<=GAP: bs[-1].append(l)
        else: bs.append([l])
    return bs
recs=[]; problems=[]
pages=list(range(39,127))+list(range(156,242))
for pn in pages:
    p=pdf.pages[pn-1]
    ws=p.extract_words()
    hdrs=[w['top'] for w in ws if w['text']=='OBSERVAÇÕES']
    def excluded(w):
        if w['x0']>540 and w['top']>383 and w['text'].isdigit(): return True
        return any(h-75<=w['top']<=h+36 for h in hdrs)
    ws=[w for w in ws if not excluded(w)]
    anchors=[w for w in ws if C.match(w['text']) and w['x0']<100]
    at=[a['top'] for a in anchors]
    newrecs=[{'cod':a['text'],'page':pn,'obs':[],**{k:[] for k in COLS}} for a in anchors]
    checks=[w for w in ws if w['text']=='✓']
    for r,a in zip(newrecs,anchors):
        r['elim']=any(345<=c['x0']<365 and abs(c['top']-a['top'])<3 for c in checks)
        r['guarda']=any(365<=c['x0']<388 and abs(c['top']-a['top'])<3 for c in checks)
    rowtop=list(at)
    for name,(x0,x1) in COLS.items():
        cw=[w for w in ws if x0<=w['x0']<x1]
        bs=blocks_of(lines_of(cw))
        for bi,b in enumerate(bs):
            c=(b[0]['top']+b[-1]['top'])/2
            txt=[l['text'] for l in b]
            d=[abs(c-t) for t in at]
            d2=[min(abs(b[0]['top']-rt),abs(b[0]['top']-t)) for rt,t in zip(rowtop,at)]
            if d and min(d)<=2.6:
                k=d.index(min(d)); newrecs[k][name]+=txt; newrecs[k].setdefault('_ys',[]).extend([b[0]['top'],b[-1]['top']])
                if name=='desc': rowtop[k]=min(rowtop[k],b[0]['top'])
            elif name!='desc' and d2 and min(d2)<=2.6 and not newrecs[d2.index(min(d2))][name]:
                newrecs[d2.index(min(d2))][name]+=txt; newrecs[d2.index(min(d2))].setdefault('topalign',[]).append(name)
            elif bi==0 and (not at or b[-1]['top']<at[0]) and recs:
                recs[-1][name]+=txt; recs[-1].setdefault('cont',[]).append(name); recs[-1]['_contpage']=pn
            elif at and abs(b[0]['top']-at[-1])<3:
                newrecs[-1][name]+=txt; newrecs[-1].setdefault('split',[]).append(name); newrecs[-1].setdefault('_ys',[]).extend([b[0]['top'],b[-1]['top']])
            else:
                # try: block contains anchor line and is last-ish
                problems.append((pn,name,c,txt))
    # row extents
    ext=[]
    for k,a in enumerate(anchors):
        ys=[a['top']]+newrecs[k].pop('_ys',[])
        ext.append((min(ys),max(ys)))
    contprev = bool(recs) and recs[-1].get('_contpage')==pn
    ow=[w for w in ws if OBS[0]<=w['x0']<OBS[1]]
    obs_bs=blocks_of(lines_of(ow))
    newrecs_obs=[[] for _ in anchors]
    for b in obs_bs:
        c=(b[0]['top']+b[-1]['top'])/2; txt=[l['text'] for l in b]
        if not anchors:
            if recs: recs[-1]['obs']+=txt
            continue
        if contprev and b[-1]['top']<ext[0][0]-1.5:
            recs[-1]['obs']+=txt; continue
        k=0
        while k+1<len(ext) and c>(ext[k][1]+ext[k+1][0])/2: k+=1
        newrecs[k]['obs']+=txt
    recs+=newrecs
def j(ls):
    s=' '.join(ls)
    return re.sub(r'\s+',' ',s).strip()
for r in recs:
    for name in list(COLS)+['obs']: r[name]=j(r[name])
    r.pop('_contpage',None); r.pop('_ys',None)
json.dump(recs,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(len(recs),'problems',len(problems))
for x in problems: print(x)
