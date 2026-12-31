# efface une tache d'un sol s### : recopie la bande voisine décalée le long de la route  (s, l, demi-long, demi-large, décalage)
import sys,numpy as np,cv2
from passe1 import frame,G,D
def lire(f):
    b=open(f,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); a=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4); u=np.frombuffer(b,np.uint16,nv*2,32+nv*12).reshape(-1,2); return a[:,:3]/65535*q[3:]+q[:3],u/65535
c=int(sys.argv[1]); P,uv=lire(D+f'out/s{c}.bin'); A=np.linalg.lstsq(np.c_[P[:,0],P[:,2],np.ones(len(P))],uv,rcond=None)[0]; print('ajustement',np.abs(np.c_[P[:,0],P[:,2],np.ones(len(P))]@A-uv).max())
f=D+f'out/s{c}.png'; im=cv2.imread(f); H,W=im.shape[:2]; o=im.copy()
for a in sys.argv[2:]:
    s,l,ds,dl,dec=map(float,a.split(',')); X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([s]))]; x=X-tz*l;z=Z+tx*l; px=lambda x,z:(np.array([x,z,1])@A)*[W,H]; p=px(x,z); v=px(x+tx*dec,z+tz*dec)-p; q=np.array([px(x+tx*i*ds-tz*j*dl,z+tz*i*ds+tx*j*dl) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]); m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.round(q).astype(int)],1); m=cv2.GaussianBlur(m,(0,0),5)[...,None]
    M=np.float32([[1,0,-v[0]],[0,1,-v[1]]]); w=cv2.warpAffine(o,M,(W,H),borderMode=cv2.BORDER_REFLECT); im=np.clip(im*(1-m)+w*m,0,255).astype(np.uint8)
    y0,y1,x0,x1=[int(k) for k in(max(0,p[1]-260),p[1]+260,max(0,p[0]-300),p[0]+300)]; cv2.imwrite('/tmp/n.jpg',np.hstack([o[y0:y1,x0:x1],im[y0:y1,x0:x1]]))
if '-w' in sys.argv[0] or __import__('os').environ.get('E'): cv2.imwrite(f,im)
