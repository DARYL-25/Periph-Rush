# carte orthophoto en coordonnées locales x,z, avec repères : carte.py x0 z0 x1 z1 res
import sys; from ortho import *; import pickle
G=pickle.load(open('/home/claude/lyon9/axeG.pkl','rb'))[0]
def carte(x0,z0,x1,z1,r,pas=20,axe=1):
    x,z=np.meshgrid(np.arange(x0,x1,r),np.arange(z0,z1,r)); im=sample(x,z)
    for v in range(int(np.ceil(x0/pas)*pas),int(x1),pas): X=int((v-x0)/r); cv2.line(im,(X,0),(X,im.shape[0]),(0,220,255),1); cv2.putText(im,str(v),(X+2,12),0,.45,(0,255,255),1)
    for v in range(int(np.ceil(z0/pas)*pas),int(z1),pas): Y=int((v-z0)/r); cv2.line(im,(0,Y),(im.shape[1],Y),(0,220,255),1); cv2.putText(im,str(v),(2,Y-3),0,.45,(0,255,255),1)
    if axe:
        for s in range(6500,len(G[0]),20):
            p=(int((G[1][s]-x0)/r),int((G[2][s]-z0)/r))
            if 0<=p[0]<im.shape[1] and 0<=p[1]<im.shape[0]: cv2.circle(im,p,3,(0,0,255),-1); (s%100==0) and cv2.putText(im,str(s),(p[0]+4,p[1]),0,.6,(0,0,255),2)
    return im
if __name__=='__main__': cv2.imwrite('/tmp/m.jpg',carte(*map(float,sys.argv[1:6])))
