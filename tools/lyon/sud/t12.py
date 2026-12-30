from rs import *
L=[]
for i in(43,44,45,46,47): L.append(montre(rect(get(Q[i],'hd'),c1(Q[i],(-12,11,0),-7,21),1265,1385,32,.06),1265,.06)); cv2.putText(L[-1],'#%d'%i,(10,40),0,1,(0,0,255),2)
cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,88])
