from proche import *; import gc
T=np.load(D+'tables.npz'); os.makedirs(D+'b1',exist_ok=True)
def garde(c,s,l,h):
    i=np.clip(s.astype(int),0,len(T['s'])-1); return ~((l>T['NO'][i]-2.2)&(l<T['SR'][i]+1.6)&(s>35055)&(s<35536))|(h>1e8)
MUS=pickle.load(open(D+'musee.pkl','rb')) if os.path.exists(D+'musee.pkl') else None
def colline(s,l): return s<0
def tri1(M,f,s0,s1):
    for q in load(f):
        v=q['v']; v[:,1]-=H0+GEO; c=v[q['i']].mean(1); s,l=sl(c[:,0],c[:,2]); k=(s>=s0)&(s<s1)&(np.abs(l)<130)
        if not k.any(): continue
        g=sol(c[:,0],c[:,2]); h=c[:,1]-g; a=np.abs(l); m=k&(a<70); ib=np.zeros(len(c),bool); ib[m]=contains_xy(BU,c[m,0],c[m,2])&(h[m]>-.8)
        brut=(s>=35160)&(s<35335)&(l>52); per=(s>35530)&(s<35792)&(l>-66)&(l<45)&(c[:,1]>np.where((l>-42.5)&(l<22.8)&(s>35537.5)&(s<35786),17.5,1.)); m=k&per; per[m]=contains_xy(BU,c[m,0],c[m,2]); ib|=per
        col=colline(s,l)&~((h>1.6)&(veg(c[:,0],c[:,2])>0)); brut=brut|col
        k&=np.where((a<70)&~brut,ib,True)&garde(c,s,l,h)&(c[:,1]>-2.4)&~((s>35030)&(s<35056)&(c[:,1]<14))&~((s>35533)&(s<35791)&(l>-42.6)&(l<23.6)&(c[:,1]<np.where((s>35538.5)&(s<35783),17.5,23.4)))
        if MUS is not None:
            mm=k&(s>1850)&(s<2300)&(l<-15); q_=np.zeros(len(c),bool); q_[mm]=contains_xy(MUS,c[mm,0],c[mm,2]); k&=~q_
        k&=~(brut&(s>284)&(s<331)&(c[:,1]>5))     # pont ferroviaire : modélisé
        #k&=~(brut&(a<17)&(c[:,1]>T['hS'][np.clip(s.astype(int),0,len(T['hS'])-1)]-3.2))
        # arbres de la bande 70-90 m gardés tels quels
        M.add(q,k)
if __name__=='__main__':
    from multiprocessing import Pool
    def un(c):
        o=D+f'b1/{c}.npz'
        if os.path.exists(o): return
        t=time.time(); M=Mesh(); s0,s1=c*100-(1e3 if c==0 else 0)*0,c*100+100
        for f in choisir(s0,s1,0,130): tri1(M,f,s0,s1)
        if not M.i: np.savez(o,v=np.zeros((0,3)),i=np.zeros((0,3),int)); return
        M.fin(); n=len(M.i); v,i=simplifie(M.v,M.i,min(60000,n*.2)); np.savez(o,v=v,i=i); print(c,n,len(i),round(time.time()-t),flush=True)
    for c in ([int(a) for a in sys.argv[1:]] or range(350,358)): un(c)
