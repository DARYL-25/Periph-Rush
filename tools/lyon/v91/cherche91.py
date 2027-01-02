import sys,subprocess; sys.path.insert(0,'/home/claude/audit')
from prol91 import *
t=subprocess.run(['git','-C','/home/claude/periph-rush','show','HEAD:js/lyon-branches-data.js'],capture_output=True,text=True).stdout; i0=t.index('LY_BRANCHES = ')+14; BR={b['nom']:b for b in json.loads(t[i0:t.index(';',i0)])}
R=pickle.load(open('cher91.pkl','rb')) if os.path.exists('cher91.pkl') else {}
for i in [int(x) for x in sys.argv[1].split(',')]:
    b=BR['X%d'%i]; P=np.array(b['P']).reshape(-1,3)[:,[0,2,1]]; s_,l_=sl(P[-1:,0],P[-1:,2]); k=int(s_[0]//100); M=charge(max(0,k-9),min(358,k+10)); e=P[-1]; d=(P[-1]-P[-7])[[0,2]]; d/=np.hypot(*d); acc,V=suites(e,d,700); memo={}; C=[]
    def vis(p):
        K=(round(p[0]/6),round(p[2]/6))
        if K not in memo: s,_=sl(np.array([p[0]]),np.array([p[2]])); memo[K]=vues(p,M,int(s[0]),pas=12)
        return memo[K]
    for q,co in V:
        q=q.copy(); ok=q[:,1]>-40; 
        if ok.sum()<20: continue
        q[:,1]=np.interp(np.arange(len(q)),np.flatnonzero(ok),q[ok,1]); pr=99
        for u in range(16,len(q),12):
            a=vis(q[u]); mi=min([z for _,z in a],default=999); mm=mi if mi<999 else 999
            if mm>300 and pr>300 and u>16: C.append((u+30*co,u,q,co,mi)); break
            pr=mm
    C.sort(key=lambda c:c[0]); print('X%d'%i,'acc',round(acc,1),'var',len(V),'cachés',[(c[1],round(c[3],1)) for c in C[:6]],flush=True); vu_=set()
    for c in C[:40]:
        key=(round(c[2][c[1],0]/8),round(c[2][c[1],2]/8))
        if key in vu_: continue
        vu_.add(key); q=c[2][:c[1]+14]; off=e-q[0]; kk=np.clip(1-np.arange(len(q))/40.,0,1); kk=(kk*kk*(3-2*kk))[:,None]; q=q+off*kk; r=np.r_[P[-12:],np.c_[gf(q[:,0],4,mode='nearest'),q[:,1],gf(q[:,2],4,mode='nearest')][4:]]; r=recale(r,M,ancre='début',bas=5.,haut=5.,rappel=.3)
        if r is None: continue
        Q,O,s,l,vv=bilan(r[0],M); bad=(O[:,2]>0)|(np.abs(O[:,1])>.5); print('   ',c[1],'murs',int((O[:,2]>0).sum()),'marches',int((np.abs(O[:,1])>.5).sum()),'vu bout',len(vues(Q[-1],M,int(s[-1]))),'s',int(s[-1]),'l',int(l[-1]),'pb:',[(int(n*2),int(O[n,2]),round(float(O[n,1]),1),len(vues(Q[n],M,int(s[n])))) for n in np.flatnonzero(bad)][:24],flush=True)
        if bad.sum()<=(13 if i in(16,9) else 5 if i==19 else 3): R[i]=Q; pickle.dump(R,open('cher91.pkl','wb')); break
    del M
