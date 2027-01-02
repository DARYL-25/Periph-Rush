import sys,subprocess; sys.path.insert(0,'/home/claude/audit')
from prol91 import *
R=pickle.load(open('prol91.pkl','rb')); N=pickle.load(open('cher91.pkl','rb'))
for l_ in sys.argv[1:]: print(l_)
J='/home/claude/periph-rush/js/lyon-branches-data.js'
cur=branches(); cur={b['nom']:b for b in cur}
t=subprocess.run(['git','-C','/home/claude/periph-rush','show','HEAD:js/lyon-branches-data.js'],capture_output=True,text=True).stdout; i0=t.index('LY_BRANCHES = ')+14; e0=t.index(';',i0); B=json.loads(t[i0:e0])
# longueur totale voulue ; None = tout le tracé trouvé
T={3:360,5:448,7:216,8:236,11:190,13:320,14:296,18:244,20:260,21:260,22:1210,23:180,24:300,25:112}; C={2:None,6:None,9:None,12:None,16:None,19:None}
for b in B:
    if b['k']!='part' or b['nom'][0]!='X': continue
    i=int(b['nom'][1:]); P=np.array(b['P']).reshape(-1,3)
    if i==8: P=np.array(cur['X8']['P']).reshape(-1,3)
    elif i in C or i in T and T[i]>len(P)*4:
        Q=(N if i in C else R)[i][:,[0,2,1]]; j=np.hypot(*(P[:,:2]-Q[3,:2]).T).argmin(); M=np.r_[P[:j],Q[3:]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(M[:,:2],axis=0).T))]; k=np.r_[True,np.diff(d)>.3]; M=M[k]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(M[:,:2],axis=0).T))]; u=np.arange(0,d[-1],4.); M=np.c_[[np.interp(u,d,M[:,a]) for a in range(3)]].T
        g=np.c_[[gf(M[:,a],1.3,mode='nearest') for a in range(3)]].T; w=np.clip((np.arange(len(M))-j+3)/4,0,1)[:,None]; P=M*(1-w)+g*w
    if i in T: P=P[:T[i]//4]
    print(i,len(b['P'])//3*4,'->',len(P)*4,'pente',round(float(np.abs(np.diff(P[:,2])/4).max()),2)); b['P']=[round(float(v),2)+0. for v in P.ravel()]
    if i not in(4,10,17): P_=b.pop('P'); b['h']=1; b['P']=P_
for b in B:
    if b['nom'] in('TA',): P_=b.pop('P'); b['h']=1; b['P']=P_
open(J,'w').write(t[:i0]+json.dumps(B,separators=(',',':'),ensure_ascii=False)+t[e0:])
