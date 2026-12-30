from fac5 import *
P=pickle.load(open(D+'poses.pkl','rb')); by={o['id']:o for o in liste()}
O_=[]
for s in(700,1100):
    o=min([o for o in liste() if o['col'][:4]=='9505'],key=lambda o:abs(o['s']-s)); q=min(P,key=lambda q:abs(by[q]['s']-o['s'])); a=round(o['s']-20)
    A=rect(get(by[q],'hd'),P[q][0],a,a+40,30,.05); L=[A]; T=[]
    kA,dA=SI.detectAndCompute(gris(A),None)
    for l in(19,):
      for ds in(0,-6,-12):
       for yaw in(-10,-16,-22):
        for pi in(6,12):
         for ro in(-4,4):
          c=cam0(o); X,Z,tx,tz=frame(G,np.array([o['s']+ds])); c[0]=X[0]-tz[0]*l;c[2]=Z[0]+tx[0]*l; c[3:]+=np.radians((yaw,pi,ro)); B=rect(get(o,'hd'),c,a,a+40,30,.05)
          kB,dB=SI.detectAndCompute(gris(B),None); m=cv2.BFMatcher().knnMatch(dB,dA,k=2); g=[u for u,v in m if u.distance<.8*v.distance]
          if len(g)<8: continue
          Hm,ok=cv2.findHomography(np.array([kB[u.queryIdx].pt for u in g]),np.array([kA[u.trainIdx].pt for u in g]),cv2.RANSAC,6.); T.append((int(ok.sum()),len(g),ds,yaw,pi,ro,B))
    T.sort(key=lambda t:-t[0]); print([t[:6] for t in T[:6]]); L+=[t[6] for t in T[:3]]
    O_.append(np.hstack([cv2.resize(x,None,fx=.6,fy=.6) for x in L]))
cv2.imwrite('/tmp/m.jpg',np.vstack(O_),[1,85])
