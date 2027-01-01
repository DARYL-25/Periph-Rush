import sys; sys.path[:0]=['/home/claude/audit']
from align import *
L=np.load('/home/claude/audit/peint.npy'); S=np.arange(L.shape[1])*.5; P,D=axe(S); NN=np.stack([-D[:,1],D[:,0]],1); res={}
for k in range(5):
    W=P+NN*L[k][:,None]; ok=~np.isnan(L[k])
    for i in range(0,len(S),6):
        s=S[i]; n=mq.voies(s); 
        if k>n: continue
        j=(i+np.arange(-64,65))%len(S); d=np.arange(-64,65)*.5; Q=W[j]-P[i]; u=Q@D[i]; v=Q@NN[i]; g=ok[j]; ce=np.abs(d)<=5; ex=g&(np.abs(d)>11)
        if (g&ce).sum()<3 or (ex&(d<0)).sum()<8 or (ex&(d>0)).sum()<8: continue
        for _ in range(3):
            f=np.polyfit(u[ex]/40,v[ex],3); r=v-np.polyval(f,u/40); ex&=np.abs(r)<max(.1,2.5*np.std(r[ex]))
            if ex.sum()<14: break
        else:
            res.setdefault(int(s),{})[k]=(np.median(r[g&ce]),np.std(r[ex]))
z=[]
for s in sorted(res):
    q=[(k,a) for k,(a,sd) in res[s].items() if abs(a)>.13 and sd<.1]
    if len(q)>=1:
        if z and s-z[-1][1]<=12: z[-1][1]=s; z[-1][2]+=q
        else: z.append([s,s,q])
for a,b,q in z:
    K={}
    for k,v in q: K[k]=v if abs(v)>abs(K.get(k,0)) else K[k]
    print(a,b,'voies',mq.voies(a),mq.voies(b),{k:round(float(v),2) for k,v in sorted(K.items())}, 'PONT' if any(x-15<=b and y+15>=a for x,y in PO) else '')
