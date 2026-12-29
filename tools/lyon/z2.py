from z1 import *
import sys,cv2; from ortho import bande; from passe1 import G
PLUS=[[(656.6,27),(656.6,37)],[(505,17.75),(526,16.2),(547.2,14.8)],[(920,28),(920,37)],[(330,11),(330,37)],
 [(1560,13.2),(1612,13.6)],[(1592,16.3),(1604,16.8),(1625,17.4),(1650,18),(1690,17),(1750,19.4),(1762,20)],[(1433,24.6),(1441,24.6)],[(1433.5,24.6),(1433.5,37)],
 [(1583,13.3),(1610,13.4)],[(1428,27),(1428,37)],[(1056.2,36),(1056.2,37)]]
CC={'r':(90,60,40),'t':(60,160,220),'v':(40,200,40),'p':(200,200,200),'k':(0,0,255),'?':(255,0,255)}
def classe(f,im,s0,r,l0=10):
    b=f.bounds; ep=4*f.area/(f.length**2+1e-9); larg=2*f.area/f.length
    if larg<.33: return 'k'
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.round((np.array(f.exterior.coords)-[s0,l0])/r).astype(int)],1); p=im[m>0].astype(int)
    if len(p)<30: return 'k'
    v=((p[:,1]>p[:,2]+4)&(p[:,1]>p[:,0]+8)).mean(); q=p[(p.sum(1)>200)&~((p[:,1]>p[:,2]+4)&(p[:,1]>p[:,0]+8))]
    if v>.35 and larg<2.5: return 'v'
    if len(q)<20: return '?'
    c=np.median(q,0); d=c[2]-c[0]; 
    if larg<2 and c.mean()>140: return 'p'
    return 't' if d>3 or c.mean()>125 else 'r'
if __name__=='__main__':
    a=float(sys.argv[1]); n=int(sys.argv[2]); w=110; r=.06; F=[f for f in faces(330,2130,11,36.9,PLUS) if f.area>.3]; print(len(F)); O=[]
    big=bande('G',330,2130,10,37,.12); C=[classe(f,big,330,.12) for f in F]; pickle.dump((F,C),open('/home/claude/lyon/faces.pkl','wb'))
    for k in range(n):
        s0=a+k*w; im=bande('G',s0,s0+w,10,37,r).copy(); ov=im.copy()
        for i,f in enumerate(F):
            m=np.round((np.array(f.exterior.coords)-[s0,10])/r).astype(int); cv2.fillPoly(ov,[m],CC[C[i]]); cv2.polylines(ov,[m],True,(0,0,0),2)
        im=cv2.addWeighted(im,.4,ov,.6,0)
        for i,f in enumerate(F):
            if C[i]!='k': p=f.representative_point(); cv2.putText(im,str(i),(int((p.x-s0)/r)-15,int((p.y-10)/r)+6),0,.6,(255,255,255),2)
        O.append(im)
    cv2.imwrite('/tmp/m.jpg',np.vstack(O),[1,80])
