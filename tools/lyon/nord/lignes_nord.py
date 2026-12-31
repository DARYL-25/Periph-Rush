# lignes peintes (relevé orthophoto) et trajectoires du sens opposé pour s 21000 → 24900, ajoutées à js/lyon-files-data.js
from quai_mesh import *; import json,re
from scipy.interpolate import PchipInterpolator as PI
F='/home/claude/periph-rush/js/lyon-files-data.js'; O='/home/claude/lyon7/files-v78.js'
if not os.path.exists(O): import shutil; shutil.copy(F,O)
t=open(O).read(); LI=json.loads(re.search(r'LY_LIGNES = (\[.*?\]);\n',t,re.S)[1]); l0=int(re.search(r'LY_LIGNES0 = (\d+)',t)[1]); CH=json.loads(re.search(r'LY_CHEMINS = (\{.*?\});\n',t,re.S)[1])
K=[[(21000,1.3),(22360,1.5),(22400,1.75),(22430,1.7),(22470,1.3),(23800,1.),(23880,.9),(23930,.5),(23960,.3),(24005,.3),(24060,.8),(24140,1.2),(24900,1.3)],
[(21000,4.9),(22330,4.95),(22390,5.6),(22430,5.5),(22470,4.75),(23150,4.7),(23200,4.9),(23800,4.8),(23880,4.6),(23930,4.4),(23960,4.3),(24005,4.3),(24060,4.6),(24140,5.),(24900,4.75)],
[(21000,8.3),(21660,8.5),(21720,8.7),(22000,8.5),(22320,9.1),(22400,9.5),(22440,9.4),(22480,8.1),(23150,8.),(23180,8.4),(23290,8.6),(23800,8.5),(23850,8.2),(23900,8.3),(23930,8.6),(23960,8.7),(24005,8.7),(24060,8.5),(24140,8.6),(24430,8.5),(24480,8.1),(24900,8.1)],
[(21000,13.3),(21060,12.6),(21690,12.4),(21740,12.1),(21900,12.3),(21960,12.),(22320,12.2),(22440,12.6),(22480,11.5),(23145,11.4),(23180,12.1),(23290,12.2),(23800,11.9),(23870,11.7),(23930,12.8),(23960,13.),(24005,13.),(24060,12.4),(24100,11.7),(24440,12.),(24480,11.4),(24900,11.4)],
[(21000,16.8),(21690,15.8),(21960,15.4),(22320,15.7),(22480,14.9),(23145,14.8),(23180,15.1),(23210,15.7),(23290,15.8),(23800,15.4),(23870,15.2),(23930,17),(23960,17.4),(24005,17.4),(24060,16),(24100,15.2),(24900,14.8)]]
s=np.arange(21000,24901,10.); n=(21000-l0)//10
for k in range(5): p=np.array(K[k]); LI[k]=LI[k][:n]+[int(round(v*100)) for v in PI(p[:,0],p[:,1])(s)]
T_=T['hN']
def chem(P,pas=4.):
    p=np.array(P,float)[::-1]; q=np.arange(p[0,0],p[-1,0]+1,pas); l=PI(p[:,0],p[:,1])(q); X,Z=monde(q,l); y=T_[np.clip(q.astype(int),0,24899)]; return np.c_[X,y,Z][::-1]
def chem2(P,pas=3.):
    p=np.array(P,float); X,Z=monde(p[:,0],p[:,1]); d=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]; t_=np.arange(0,d[-1],pas); x,z=PI(d,X)(t_),PI(d,Z)(t_); from passe1 import sl; S,L=sl(x,z); yo=val(SPL,x,z)+.03; i=np.clip(S.astype(int),0,24899); a,b=T['NO'][i],T['NI'][i]; w=np.clip((a-.5-L)/3,0,1); y=T_[i]*(1-w)+yo*w; return np.c_[x,nd.gaussian_filter1d(y,2,mode='nearest'),z]
e=lambda q,d:float(T['NI'][q]-d)
base=[21000,21100,21285,21400,21600,21800,22000,22200,22300,22360,22400,22450,22550,22650,22900,23100,23150,23300,23500,23700,23790]
OP=lambda k,d,g: [(24895,-.45-d)]+[(q,-.45-d) for q in(24800,24500,24300,24200)]+g+[(q,e(q,d)) for q in base[::-1]]+[(20988,e(20990,d))]
F0=OP(0,1.8,[(24150,-3.35),(24120,-5.1),(24090,-7.6),(24050,-11.2),(24015,-13.4),(24000,-13.7),(23975,-13.8),(23950,-14),(23900,-12.6),(23850,-7.6),(23820,-3.6)])
F1=OP(1,5.3,[(24150,-6.7),(24120,-8.4),(24090,-11.2),(24050,-15.2),(24015,-17.3),(24000,-17.5),(23975,-17.6),(23950,-17.8),(23900,-16.8),(23850,-11.6),(23820,-7.3)])
F2=[(23420,-15.6),(23360,-13.4),(23300,-10.6),(23240,-9.3),(23150,-8.9)]+[(q,e(q,8.4)) for q in(23000,22800,22600,22400,22200,22000,21800,21600,21400,21310)]+[(21280,-12.6),(21262,-15.2),(21248,-18.6),(21236,-23.5),(21226,-30)]
F3=[(21196,-26),(21186,-21.5),(21172,-18.6),(21150,-16.6),(21120,-15.2),(21090,-13.7),(21050,-12.4),(20988,-12.4)]
def dec_(a): a=np.array(a).reshape(-1,3); return np.cumsum(a,0)/100
def enc_(P):
    d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=[0]
    for i in range(1,len(P)-1):
        j=k[-1]; m=np.arange(j,i+2); w=((d[m]-d[j])/(d[i+1]-d[j]+1e-9))[:,None]
        if np.abs(P[m]-(P[j]*(1-w)+P[i+1]*w)).max()>.05 or d[i+1]-d[j]>30: k.append(i)
    k.append(len(P)-1); q=np.round(P[k]*100).astype(int); return [int(v) for v in np.vstack([q[:1],np.diff(q,axis=0)]).ravel()]
for nom,Q in(('F0',F0),('F1',F1),('F2',None)):
    old=dec_(CH[nom]); 
    if Q is None:   # la 3e file d'en face commence désormais à la bretelle de l'A42
        N=chem2(F3); 
    else: N=chem(Q)
    j=int(np.argmin(np.hypot(old[:400,0]-N[-1,0],old[:400,2]-N[-1,2]))); print(nom,'raccord',np.hypot(old[j,0]-N[-1,0],old[j,2]-N[-1,2]).round(2),(old[j,1]-N[-1,1]).round(2),j); P=np.r_[N,old[j+3:]]; CH[nom]=enc_(P)
N3=(np.r_[chem(F2[:-5]),chem2(F2[-6:])[2:]])
import subprocess; np.savez('/tmp/sn.npz',x=N3[:,0],z=N3[:,2],y=N3[:,1]); r=subprocess.run(['python3','/home/claude/audit/cale2.py'],capture_output=True,text=True); print('F3',r.stdout,r.stderr[-200:]); N3[:,1]=np.load('/tmp/sn2.npy'); CH['F3']=enc_(N3)
t=re.sub(r'LY_LIGNES = \[.*?\];\n',lambda m:'LY_LIGNES = '+json.dumps(LI,separators=(',',':'))+';\n',t,flags=re.S); t=re.sub(r'LY_CHEMINS = \{.*?\};\n',lambda m:'LY_CHEMINS = '+json.dumps(CH,separators=(',',':'))+';\n',t,flags=re.S); open(F,'w').write(t); print(len(LI[0]),{k:len(v)//3 for k,v in CH.items()})
