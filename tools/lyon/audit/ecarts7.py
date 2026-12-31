# écart au centre de la file réelle, et voitures qui se chevauchent
import json,sys,pickle,numpy as np,collections
LV=sys.argv[1]; D=json.load(open(f'poses{LV}.json')); import re; J=open('/home/claude/periph-rush/js/lyon-files-data.js').read(); R=np.array(json.loads(re.search(r'LY_LIGNES = (\[.*?\]);',J,re.S)[1]))/100; S=int(re.search(r'LY_LIGNES0 = (\d+)',J)[1])+10.*np.arange(R.shape[1])
e=[];big=[]
for r in D['R']:
    if r[1]=='Nlane' and not r[13]:
        L=[np.interp(r[2],S,R[k]) for k in range(5)]; W=r[9]/2; c=min(range(4),key=lambda k:abs((L[k]+L[k+1])/2-r[3])); d=r[3]-(L[c]+L[c+1])/2; e.append(d); deb=max(0,L[c]-(r[3]-W),(r[3]+W)-L[c+1])
        if deb>.15: big.append((r[0],round(r[2]),round(r[3],1),r[9],round(deb,2)))
e=np.array(e); print('écart au centre : médiane',np.median(np.abs(e)).round(2),'p95',np.percentile(np.abs(e),95).round(2),'mord la ligne >15 cm:',len(big),'/',len(e)); g=collections.Counter(b[1]//100*100 for b in big); print(g.most_common(14))
F=collections.defaultdict(list)
for r in D['R']: F[r[14]].append(r)
O=collections.Counter();ex={}
for q,L in F.items():
    A=np.array([[r[4],r[5],r[6],r[7],r[8],r[9]] for r in L])
    d=np.hypot(A[:,None,0]-A[None,:,0],A[:,None,2]-A[None,:,2]); I=np.argwhere((d<9)&(np.abs(A[:,None,1]-A[None,:,1])<2))
    for a,b in I:
        if a>=b: continue
        pa,pb=A[a],A[b]; tx,tz=np.sin(pa[3]),np.cos(pa[3]); f=(pb[0]-pa[0])*tx+(pb[2]-pa[2])*tz; l=(pb[0]-pa[0])*tz-(pb[2]-pa[2])*tx; c=abs(np.cos(pa[3]-pb[3])); s=abs(np.sin(pa[3]-pb[3]))
        if abs(f)<(pa[4]+pb[4]*c+pb[5]*s)/2-.4 and abs(l)<(pa[5]+pb[5]*c+pb[4]*s)/2-.35: k=tuple(sorted((L[a][1],L[b][1]))); O[k]+=1; ex.setdefault(k,[]).append((L[a][0],L[b][0],round(pa[0]),round(pa[2]),q))
for k,v in O.most_common(20): print('chevauche',k,v,'couples',len({x[:2] for x in ex[k]}),ex[k][0],ex[k][-1])
print('voitures par image: moy',np.mean([len(v) for v in F.values()]).round(1),'max',max(map(len,F.values())))
import re
h=collections.Counter()
P={(r[14],r[0]):r for r in D['R']}
for b in big: h[(b[0],b[1]//100)]+=1
seen=set()
for b in big:
    if b[1]//100 in(135,138,42,73,176) and b[0] not in seen and len(seen)<25: seen.add(b[0]); print(b,[round(float(np.interp(b[1],S,R[k])),2) for k in range(5)])
