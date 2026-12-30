import sys; from bake import *; from ortho import bande
def g(s0,s1,l0,l1,r=.07):
    b=bande('G',s0,s1,l0,l1,r)
    for l in range(int(l0)+1,int(l1)+1,2): y=int((l-l0)/r); cv2.line(b,(0,y),(b.shape[1],y),(0,220,255) if l%10 else (0,0,255),1); cv2.putText(b,str(l),(2,y-2),0,.45,(0,255,255),1)
    for s in range(int(s0),int(s1),10): x=int((s-s0)/r); cv2.line(b,(x,0),(x,b.shape[0]),(255,200,0),1); cv2.putText(b,str(s),(x+2,12),0,.45,(255,255,0),1)
    return b
if __name__=='__main__':
    a=[list(map(float,q.split(':'))) for q in sys.argv[1].split(',')]; I=[g(*q) for q in a]; w=max(i.shape[1] for i in I); cv2.imwrite('/tmp/m.jpg',np.vstack([cv2.copyMakeBorder(i,0,6,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in I]),[1,88])
