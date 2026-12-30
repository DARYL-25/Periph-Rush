# cotes des tabliers lues sur le photomaillage (rayons verticaux)
from calage import *; import ponts_def as PD, json
from imm_est import resample,nd
GEO_=49.42+165
P={'V1':PD.V1,'V2':PD.V2,'V3':PD.V3,'V4':PD.v4(),'V5':PD.v5()}
parts_=json.load(open('/home/claude/lyon3/parts.json')); sc=scene([u for u,l,D in parts_ if D<60 and l==3]); o={}
for k,E in P.items():
    A,B=resample(E[0],24),resample(E[1],24); Y=[]
    for t in(.2,.35,.65,.8):
        q=A*(1-t)+B*t; r=np.c_[q[:,0],np.full(25,400.),q[:,1],np.zeros(25),-np.ones(25),np.zeros(25)].astype(np.float32); Y.append(400-sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy()-GEO_)
    y=nd.gaussian_filter1d(nd.median_filter(np.nanmedian(np.array(Y),0),5,mode='nearest'),1.5,mode='nearest'); o[k]=[round(float(v),2) for v in y]; print(k,o[k][::3])
json.dump(o,open('/home/claude/lyon3/cotes_ponts.json','w'))
