import sys; sys.path[:0]=['/home/claude/audit']
from align import *
L=np.load('/home/claude/audit/peint.npy'); n=L.shape[1]; S=np.arange(n)*.5; o={}
for k in range(5):
    for i in range(0,n):
        if k>mq.voies(S[i]): continue
        a=np.arange(i-16,i-1)%n; b=np.arange(i+2,i+17)%n; x=np.arange(-16,-1)*.5; y=np.arange(2,17)*.5; A=L[k][a];B=L[k][b]; p=~np.isnan(A);q=~np.isnan(B)
        if p.sum()<9 or q.sum()<9: continue
        f=np.polyfit(x[p],A[p],1);g=np.polyfit(y[q],B[q],1)
        if np.std(A[p]-np.polyval(f,x[p]))>.05 or np.std(B[q]-np.polyval(g,y[q]))>.05: continue
        d=np.polyval(g,0)-np.polyval(f,0)
        if abs(d)>.14: o.setdefault(k,[]).append((S[i],d))
for k,v in o.items():
    z=[]
    for s,d in v:
        if z and s-z[-1][1]<6:
            z[-1][1]=s
            if abs(d)>abs(z[-1][2]): z[-1][2:]=[d,s]
        else: z.append([s,s,d,s])
    print(k,' '.join('%d:%.2f'%(q[3],q[2]) for q in z))
