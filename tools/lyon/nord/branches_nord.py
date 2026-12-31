# nouvelles branches (sorties 17 à 19, entrées 15 à 17), ajoutées à js/lyon-branches-data.js
from quai_mesh import *; import json
from scipy.interpolate import PchipInterpolator as PI
B={'X17':('part',21050,17,[(21050,11.2),(21085,12.6),(21118,14.2),(21150,17.4),(21180,18.2),(21240,18.6),(21262,20.2),(21282,24.2),(21298,30.5),(21309,39)]),
'X18':('part',22328,18,[(22328,12.2),(22365,12.6),(22394,13.6),(22409,17.),(22420,24.),(22427.6,33),(22432,42),(22435,53),(22436,62)]),
'X19':('part',23292,19,[(23292,10.5),(23331,12.2),(23350,14.3),(23375,16.9),(23400,20.8),(23434,22.3),(23480,22.3),(23516,20.4),(23550,15.8),(23590,13),(23620,12.7),(23653,15.6),(23680,20),(23700,26.3),(23725,32.4),(23770,36),(23800,42.5),(23840,51.6),(23866,55)]),
'E15':('arr',21720,-1,[(21338,42),(21350,28.5),(21364,23.4),(21400,20.8),(21450,20.6),(21500,19.4),(21540,17.2),(21560,16),(21600,14.3),(21650,12.4),(21690,10.9),(21720,10.5)]),
'E16':('arr',23890,-1,[(23645.,33.6),(23656.2,35.4),(23668,33.4),(23680,26.4),(23687.4,18.6),(23694,14.9),(23704,13.9),(23724,13.2),(23794,12.4),(23825,11.3),(23846,9.7),(23870,9.8),(23890,10.2)]),
'E17':('arr',24452,-1,[(24203.6,63),(24202.6,51),(24205.4,38.5),(24212.8,26.6),(24223,19.6),(24240,16.7),(24262,17),(24290,19.4),(24312,20.7),(24324,20.9),(24361,20.9),(24380,17.8),(24400,14.4),(24420,12.4),(24452,10.1)])}
def snap(n,xs,zs,y):
    "cale le chemin sur la géométrie réelle du jeu (audit/geo)"
    import subprocess; np.savez('/tmp/sn.npz',x=xs,z=zs,y=y); r=subprocess.run(['python3','/home/claude/audit/cale2.py' if n in('E16','E17','F3') else '/home/claude/audit/cale.py'],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-300:]); return y
    return np.load('/tmp/sn2.npy')
J='/home/claude/periph-rush/js/lyon-branches-data.js'; s=open(J).read(); L=[b for b in json.loads(s[s.index('= [')+2:s.rindex(']')+1]) if b['nom'] not in B]
for n,(k,s0,x,P) in B.items():
    p=np.array(P,float); X,Z=monde(p[:,0],p[:,1]); d=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]; t=np.linspace(0,d[-1],int(d[-1]/4)+1); xs,zs=PI(d,X)(t),PI(d,Z)(t); S_,L_=sl(xs,zs); y=nd.gaussian_filter1d(alt(S_,np.clip(L_,8.2,61.5)),2.,mode='nearest'); hs=T['hS'][np.clip(S_.astype(int),0,24899)]; w=np.clip((T['BR'][S_.astype(int)]-L_)/2,0,1); y=y*(1-w)+hs*w
    if n=='X17': y=np.where((S_>21214)&(S_<21276),np.interp(S_,(21214,21276),(13.25,12.15)),y)
    Y_=snap(n,xs,zs,y); y=Y_
    L.append(dict(nom=n,k=k,n=1,s0=float(s0),x=x,P=[round(float(v),2)+0. for a in zip(xs,zs,y) for v in a])); print(n,len(t),y.round(1)[::12])
open(J,'w').write(s[:s.index('= [')+2]+json.dumps(L,ensure_ascii=False,separators=(',',':'))+';\n')
