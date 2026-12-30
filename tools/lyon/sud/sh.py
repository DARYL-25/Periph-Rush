import cv2,glob,numpy as np
L=[]
for f in sorted(glob.glob('/home/claude/lyon/out/v*.png'),key=lambda f:int(f.split('_')[-1][:-4])): 
    i=cv2.resize(cv2.imread(f),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA); i=cv2.copyMakeBorder(i,max(0,560-i.shape[0]),0,0,0,cv2.BORDER_CONSTANT)[-560:]; cv2.putText(i,f.split('/')[-1],(10,20),0,.6,(0,255,255),1); L.append(i)
if len(L)%3: L+=[L[0]*0]*(3-len(L)%3)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[k:k+3]) for k in range(0,len(L),3)]),[1,85])
