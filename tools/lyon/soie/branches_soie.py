# nouvelles branches (sorties 14 à 16, entrées 13 et 14), ajoutées à js/lyon-branches-data.js
from quai_mesh import *; import json
from scipy.interpolate import PchipInterpolator as PI
B={'X14':('part',18157,14,[(18157,12.9),(18168,14.9),(18182,17),(18197,20.2),(18209,23.8),(18219,28.6),(18228,35),(18238,45),(18246.5,55),(18252,62)]),
'X15':('part',18702,15,[(18702,13),(18735,15.6),(18768,16.9),(18850,17.3),(18950,17.8),(19050,19),(19100,21.4),(19140,24),(19183,25.6),(19250,26.4),(19272,27),(19290,30.2),(19302,34.2),(19314,39.8),(19326,46),(19338,53.5),(19346,59.5)]),
'X16':('part',20704,16,[(20704,13.3),(20740,15),(20768,16),(20800,17),(20900,17.2),(20967,17.8),(21000,19.2),(21040,23.5),(21100,33.2)]),
'E13':('arr',18345,-1,[(18268,61),(18268,48),(18270.6,40),(18277.5,30.5),(18287,22.5),(18300,17.8),(18318,14.4),(18345,12.7)]),
'E14':('arr',19716,-1,[(18962,33.4),(19066,33),(19190,33),(19240,32.6),(19290,31.6),(19314,31),(19330,30),(19357,26.5),(19400,22.9),(19440,20.6),(19480,18.6),(19550,15.6),(19614,14),(19660,13.8),(19716,14.2)])}
def snap(n,xs,zs,y):
    "cale le chemin sur la géométrie réelle du jeu (audit/geo)"
    import subprocess; np.savez('/tmp/sn.npz',x=xs,z=zs,y=y); r=subprocess.run(['python3','/home/claude/audit/cale.py'],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-300:]); return y
    return np.load('/tmp/sn2.npy')
J='/home/claude/periph-rush/js/lyon-branches-data.js'; s=open(J).read(); L=[b for b in json.loads(s[s.index('= [')+2:s.rindex(']')+1]) if b['nom'] not in B]
for n,(k,s0,x,P) in B.items():
    p=np.array(P,float); X,Z=monde(p[:,0],p[:,1]); d=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]; t=np.linspace(0,d[-1],int(d[-1]/4)+1); xs,zs=PI(d,X)(t),PI(d,Z)(t); S_,L_=sl(xs,zs); y=nd.gaussian_filter1d(alt(S_,np.clip(L_,8.2,61.5)),2.,mode='nearest'); hs=T['hS'][np.clip(S_.astype(int),0,21100)]; w=np.clip((T['BR'][S_.astype(int)]-L_)/2,0,1); y=y*(1-w)+hs*w
    if n=='X15': import cusset as CU; y=np.where((S_>19095)&(S_<19356),CU.yc1(S_),y)
    Y_=snap(n,xs,zs,y); y=Y_
    L.append(dict(nom=n,k=k,n=1,s0=float(s0),x=x,P=[round(float(v),2)+0. for a in zip(xs,zs,y) for v in a])); print(n,len(t),y.round(1)[::12])
open(J,'w').write(s[:s.index('= [')+2]+json.dumps(L,ensure_ascii=False,separators=(',',':'))+';\n')
