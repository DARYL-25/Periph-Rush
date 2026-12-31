import json,subprocess,os,sys,hashlib,math
from concurrent.futures import ThreadPoolExecutor
B='https://data.grandlyon.com/files/grandlyon/2023/mesh/';D='/home/claude/lyon/mesh/'
def get(u,bin=False):
    f=D+u.replace('/','__')
    if not os.path.exists(f):
        r=subprocess.run(['curl','-s','-f','--retry','4','-m','120','-o',(t:=f+'.%d.p'%__import__('threading').get_ident()),B+u])
        if r.returncode: raise SystemExit('KO '+u)
        os.replace(t,f)
    return f
if __name__=='__main__':
    u='pyramid/tileset.json'; d=json.load(open(get(u))); r=d['root']
    print(len(json.dumps(d)))
    def show(n,base,l=0):
        bv=n.get('boundingVolume',{}); print('  '*l,round(n.get('geometricError',-1),2),(n.get('content') or {}).get('uri'),n.get('refine'),{k:[round(x,5) for x in v[:12]] for k,v in bv.items()},len(n.get('children',[])),'T' if 'transform' in n else '')
        if l<7:
            for c in n.get('children',[])[:1]: show(c,base,l+1)
    show(r,'')
