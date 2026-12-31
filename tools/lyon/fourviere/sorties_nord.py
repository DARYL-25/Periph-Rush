import json,re
F='/home/claude/periph-rush/js/lyon-quai-data.js'; s=open(F).read(); q=json.load(open('/home/claude/lyon9/quai_est.json'))
def rep(nom,f):
    global s
    m=re.search(r'export const '+nom+r' = (.*?);\n',s,re.S); v=f(json.loads(m[1])); s=s[:m.start(1)]+json.dumps(v,ensure_ascii=False,separators=(',',':'))+s[m.end(1):]; return len(v)
print(rep('LY_SORTIES',lambda v:[a for a in v if a['o']<20800]+q['sorties']),rep('LY_PARC',lambda v:[a for a in v if a[0]<21000]+q['parc'])); open(F,'w').write(s)
