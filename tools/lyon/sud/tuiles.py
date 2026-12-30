import json,sys
sys.path.insert(0,'/home/claude/lysud')
from axe import S
from shapely.geometry import LineString,box
from pyproj import Transformer
tr=Transformer.from_crs(2154,3946,always_xy=True); P,d,_=S; P=P[d<3900]; U=LineString([tr.transform(*p[:2]) for p in P]).buffer(300); D='/home/claude/lyon/'
o=[]
x0,y0,x1,y1=U.bounds; n=0
for X in range(int(x0//500)*500,int(x1)+1,500):
    for Y in range(int(y0//500)*500,int(y1)+1,500):
        if box(X,Y,X+500,Y+500).intersection(U).area<4000: continue
        k=f"{X//100}_{Y//100}"; n+=1
        o.append(f"laz/{k}.laz https://data.grandlyon.com/files/grandlyon/imagerie/mnt2023/lidar/laz/{k}.laz"); o.append(f"ortho/{k}_5cm_CC46.tif https://data.grandlyon.com/files/grandlyon/imagerie/ortho2023/ortho/tiff/500m_5cm_cc46/{k}_5cm_CC46.tif")
print(n)
open('/home/claude/lyon2/liste.txt','w').write('\n'.join(o)+'\n')
