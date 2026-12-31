# cotes des tabliers lues sur le photomaillage (rayons verticaux)
from calage import *; import ponts_def as PD, json
from prim_est import resample,nd
GEO_=49.42+165
P={'V7':PD.v7(),'V8':PD.v8()}
parts_=json.load(open('/home/claude/lyon8/parts.json')); sc=None; o={}
for k,E in P.items():
    from passe1 import choisir,load; c_=1429 if k=='V7' else 1497; sc=o3d.t.geometry.RaycastingScene(nthreads=2); [sc.add_triangles(o3d.core.Tensor(q['v'].astype(np.float32)),o3d.core.Tensor(q['i'])) for f in choisir(c_*10-20,c_*10+30,0,70) for q in load(f)]
    A,B=resample(E[0],24),resample(E[1],24); Y=[]
    for t in(.2,.35,.65,.8):
        q=A*(1-t)+B*t; r=np.c_[q[:,0],np.full(25,400.),q[:,1],np.zeros(25),-np.ones(25),np.zeros(25)].astype(np.float32); Y.append(400-sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy()-GEO_)
    y=nd.gaussian_filter1d(nd.median_filter(np.nanmedian(np.array(Y),0),5,mode='nearest'),1.5,mode='nearest'); o[k]=[round(float(v),2) for v in y]; print(k,o[k][::3])
json.dump(o,open('/home/claude/lyon8/cotes_ponts.json','w'))
