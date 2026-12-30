# bandes.py axe s0 s1 l0 l1 res pas -> /tmp/b*.jpg (6 bandes par image)
import sys; from ortho import *; import pickle
ax=sys.argv[1]; s0,s1,l0,l1,res,pas=map(float,sys.argv[2:8]); nb=int(sys.argv[8]) if len(sys.argv)>8 else 6
if ax=='G': AX['G']=pickle.load(open('/home/claude/lyon5/axeG.pkl','rb'))[0]
im=[];k=0
for a in np.arange(s0,s1,pas):
    b=bande(ax,a,min(a+pas,AX[ax][0][-1]-2),l0,l1,res,1 if res<.12 else 2); W=int(pas/res); b=cv2.copyMakeBorder(b,0,0,0,max(0,W-b.shape[1]),cv2.BORDER_CONSTANT)[:,:W].copy()
    for q in np.arange(np.ceil(a/10)*10,a+pas,10): x=int((q-a)/res); cv2.line(b,(x,0),(x,12 if q%50 else 24),(0,255,255),2); 
    for q in np.arange(np.ceil(a/50)*50,a+pas,50): cv2.putText(b,str(int(q)),(int((q-a)/res)+4,22),0,.6,(0,255,255),2)
    for l in np.arange(np.ceil(l0/5)*5,l1,5): y=int((l-l0)/res); cv2.line(b,(0,y),(14 if l%10 else 26,y),(255,0,255),2); cv2.putText(b,str(int(l)),(28,y+5),0,.4,(255,0,255),1)
    im+=[b,np.full((5,b.shape[1],3),255,np.uint8)]
    if len(im)==2*nb: k+=1; cv2.imwrite(f'/tmp/b{k}.jpg',np.vstack(im),[1,88]); im=[]
if im: k+=1; cv2.imwrite(f'/tmp/b{k}.jpg',np.vstack(im),[1,88])
print(k)
