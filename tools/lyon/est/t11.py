from t10 import *
A,ok=aerien(); a=535; L=[montre(A[:,int((a-S0)/RES_):int((a+80-S0)/RES_)][-560:],a,.05)]
for i in(2,3,4): L.append(montre(rect(get(Q[i],'hd'),c1(Q[i]),a,a+80,28,.05),a,.05))
cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,88])
