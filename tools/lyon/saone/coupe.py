# coupe de façade : points LiDAR projetés (l,y) pour une tranche de s ; coupe.py fichier s0 s1 l0 l1 y0 y1
import numpy as np,cv2,sys
f,a,b,l0,l1,y0,y1=sys.argv[1],*map(float,sys.argv[2:8]); P=np.load(f'/home/claude/lyon10/{f}.npy',mmap_mode='r'); k=(P[:,0]>a)&(P[:,0]<b)&(P[:,1]>l0)&(P[:,1]<l1)&(P[:,2]>y0)&(P[:,2]<y1); p=np.asarray(P[k]); r=1500/(l1-l0); H=int((y1-y0)*r); im=np.zeros((H,1500),np.float32); np.add.at(im,(np.clip(H-1-((p[:,2]-y0)*r).astype(int),0,H-1),np.clip(((p[:,1]-l0)*r).astype(int),0,1499)),1.); im=cv2.GaussianBlur(im,(0,0),1.2); im=np.clip(im/np.percentile(im[im>0],85)*255,0,255).astype(np.uint8); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
for l in range(int(np.ceil(l0/5)*5),int(l1)+1,5): X=int((l-l0)*r); cv2.line(im,(X,0),(X,H),(90,60,0),1); cv2.putText(im,str(l),(X+2,14),0,.5,(0,255,255),1)
for y in range(int(np.ceil(y0/2)*2),int(y1)+1,2): Y=H-1-int((y-y0)*r); cv2.line(im,(0,Y),(1500,Y),(60,60,0),1); cv2.putText(im,str(y),(2,Y-2),0,.45,(0,255,0),1)
cv2.imwrite(sys.argv[8] if len(sys.argv)>8 else '/tmp/n.jpg',im); print(len(p))
