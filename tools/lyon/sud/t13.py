from rs import *
L=[]
for i in(48,49): L.append(montre(rect(get(Q[i],'hd'),P[Q[i]['id']][0],1265,1385,34,.05),1265,.05))
cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,88])
