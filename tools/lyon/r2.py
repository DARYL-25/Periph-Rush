import sys,cv2,numpy as np,json
from ortho import bande
from passe1 import frame,G,sl
from pyproj import Transformer
t=Transformer.from_crs(4326,2154,always_xy=True)
COL={'pub_pcrs_limitevoiriepcrs':(0,0,255),'pub_pcrs_murpcrs':(255,0,255),'pub_pcrs_habillagelignespcrs':(0,255,255)}
LN={}
for f in COL:
    j=json.load(open(f'/home/claude/lyon/{f}.json')); q=[]
    for F in j['features']:
        g=F['geometry']; cs=g['coordinates'] if g['type'][0]=='M' else [g['coordinates']]
        for c in cs:
            c=np.array([q_[:2] for q_ in c]); X,Y=t.transform(c[:,0],c[:,1]); x=X-841700;z=6516900-Y
            if x.min()>900 or x.max()<-2500: continue
            s,l=sl(x,z)
            if ((s>200)&(s<3300)&(l>5)&(l<45)).any(): q.append(np.c_[s,l])
    LN[f]=q; print(f,len(q))
import pickle; pickle.dump(LN,open('/home/claude/lyon/pcrs_sl.pkl','wb'))
