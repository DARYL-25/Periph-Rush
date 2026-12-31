# orthophoto redressée sur l'axe du jeu, quadrillée, et hauteur du LiDAR
from ortho import *; import pickle,sys
G=pickle.load(open('/home/claude/lyon8/axeG.pkl','rb'))[0]
a,b,l0,l1,r=[float(v) for v in sys.argv[1:6]]; mode=sys.argv[6] if len(sys.argv)>6 else 'o'
if mode=='o': B=bande(G,a,b,l0,l1,r)
else:
    R=np.load('/home/claude/lyon8/raster.npz'); H=R['haut'] if mode=='h' else R['sol']; s=np.arange(a,b,r);l=np.arange(l0,l1,r);X,Z,tx,tz=frame(G,s); x=X[None]-tz[None]*l[:,None];z=Z[None]+tx[None]*l[:,None]; i=((x-float(R['x0']))*2).astype(int);j=((z-float(R['z0']))*2).astype(int); h=H[np.clip(j,0,H.shape[0]-1),np.clip(i,0,H.shape[1]-1)]
    v0,v1=[float(q) for q in sys.argv[7:9]]; B=cv2.applyColorMap((np.clip((np.nan_to_num(h,nan=v0)-v0)/(v1-v0),0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO)
    for q in np.arange(a,b,10):
        for p in np.arange(l0+2,l1,6):
            v=h[int((p-l0)/r),int((q-a)/r)]
            if np.isfinite(v): cv2.putText(B,f'{v:.1f}',(int((q-a)/r),int((p-l0)/r)),0,.34,(255,255,255),1)
for q in np.arange(np.ceil(a/10)*10,b,10): x=int((q-a)/r); cv2.line(B,(x,0),(x,B.shape[0]),(0,255,255) if q%50==0 else (90,160,160),1); cv2.putText(B,str(int(q)),(x+2,12),0,.42,(0,255,255),1)
for p in np.arange(np.ceil(l0/5)*5,l1,5): y=int((p-l0)/r); cv2.line(B,(0,y),(B.shape[1],y),(0,0,255) if p==0 else (120,120,200),1); cv2.putText(B,str(int(p)),(2,y-2),0,.42,(0,0,255),1)
cv2.imwrite(sys.argv[-1],B)
