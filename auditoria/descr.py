import subprocess,re,json,sys
txt=subprocess.run(['pdftotext','-f','11','-l','14',sys.argv[1],'-'],capture_output=True,text=True).stdout+'\n'+subprocess.run(['pdftotext','-f','127','-l','130',sys.argv[1],'-'],capture_output=True,text=True).stdout
H=re.compile(r'^(\d{3}(?:\.\d{2})?)\s+(.+?)\s*\((FUNÇÃO|SUBFUNÇÃO)\)\s*$')
out={};cur=None
for line in txt.split('\n'):
    s=line.strip()
    m=H.match(s)
    if m: cur=m.group(1); out[cur]=[]; continue
    if not s or re.fullmatch(r'\d+',s) or s.startswith(('DESCRIÇÃO DAS','PREFEITURA MUNICIPAL','ATIVIDADES-')): continue
    if cur: out[cur].append(s)
res={}
for k,v in out.items():
    t=' '.join(v); t=re.sub(r'\s+',' ',t); t=re.sub(r'(\w)- (\w)',r'\1-\2',t)
    res[k]=t.strip()
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(len(res))
for k,v in res.items(): print(k,v[:90],'...',v[-40:])
