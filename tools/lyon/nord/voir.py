import numpy as np,cv2
from vue import pt
d=np.load('/home/claude/lyon7/raster.npz'); g=d['sol'];v=d['veg'];b=d['bati'];c8=d['c8'];mx=d['haut']
im=np.zeros((*g.shape,3),np.uint8); q=np.clip((g+4)/14,0,1); im[...]=(np.nan_to_num(q)*200)[...,None]; im[v>1]=(60,160,60); im[b>1]=(80,80,220); im[~np.isnan(c8)&(b<2)&(v<2)]=(220,200,60); 
for ax,c,r in(('S',(0,255,255),range(2700,6400,4)),('N',(255,0,255),range(0,3750,4))):
    for s in r: p=pt(ax,s); cv2.circle(im,(int((p[0]-d['x0'])*2),int((p[2]-d['z0'])*2)),2,c,-1)
cv2.imwrite('/tmp/r.png',cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
# comparaison altitudes
for s in range(2850,6400,150):
    o=[]
    for ax,s_ in(('S',s),('N',6466-s+150)):
        if s_<0: continue
        p=pt(ax,s_); i=int((p[0]-d['x0'])*2);j=int((p[2]-d['z0'])*2); o+= [round(float(p[1]),2),round(float(np.nanmedian(g[j-2:j+3,i-2:i+3])),2),round(float(np.nanmedian(c8[j-2:j+3,i-2:i+3])),2)]
    print(s,o)
