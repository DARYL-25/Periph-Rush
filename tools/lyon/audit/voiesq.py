from reste import *
M=charge(); C=pickle.load(open('chemins2.pkl','rb')); P0=chemins()
def ext(n,P):
    for arr in(1,0):
        f=f'pro_{n[2:]}_{arr}.pkl'
        if n[2:] in('A','B','PA') and os.path.exists(f): q=pickle.load(open(f,'rb')); P=np.r_[q[::-1][:-4],P] if arr else np.r_[P,q[4:]]
    return P
for n in list(P0):
    if n[0]!='Q': continue
    if n in('Q:PB','Q:PC'): C.pop(n,None); continue
    C[n]=recale(ext(n,P0[n]),M,rappel=.05,bas=5.,haut=3.)[0]
pickle.dump(C,open('chemins3.pkl','wb'))
o=[]
for n in('Q:A','Q:B','Q:C','Q:D','Q:EA','Q:PA'):
    L=np.hypot(np.diff(C[n][:,0]),np.diff(C[n][:,2])).sum(); print(n,int(L)); o+=[f'{n}:{int(u)}' for u in np.arange(15,L-3,58)]
open('/tmp/vuesq.txt','w').write(' '.join(o)); print(len(o))
