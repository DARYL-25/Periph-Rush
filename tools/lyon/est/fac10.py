from fac9 import *
E={'oL':(538.2,17.7),'oR':(559.8,17.7),'bL':(538.2,4.8),'bR':(559.8,4.8),'yL':(559.8,20.1),'yR':(575.4,20.1),'cb':(575.4,4.95),'cR':(591.2,20.55),'cbR':(591.2,4.95),'pL':(591.2,17.45)}
def manuel(i,start,pp,pr=(9,1.,9,.6,.4,.4)):
    o=Q[i]; im=get(o,'hd'); W,H=im.shape[1],im.shape[0]; g0=start[1]; c0=start[0]; g=float(np.median(ysol(np.arange(start[2],start[3],RES_))))
    a=np.array([q[0] for q in pp]);b=np.array([q[1] for q in pp]); xa,_,za=pts(a[:,0],0); xb,_,zb=pts(b[:,0],0); u,v=proj(c0,xa,g+a[:,1],za,W,H); gb=np.array([float(np.median(ysol(np.arange(max(S0,s-20),min(S1,s+20),1.)))) for s in b[:,0]])
    def f(p): uu,vv=proj(p,xb,gb+b[:,1],zb,W,H); du=(uu-u+W/2)%W-W/2; return np.r_[np.c_[du,vv-v].ravel()/12,(p-c0)/np.array(pr)]
    r=so.least_squares(f,c0,loss='soft_l1',x_scale=[1,1,1,.02,.02,.02]); e=np.abs(f(r.x)[:-6])*12; print(i,'manuel',e.round().reshape(-1,2).max(1)); return r.x
def fin(i,c):
    o=Q[i]; X,Z,_,_=frame(G,np.arange(330,1700,1.)); s=330+int(np.argmin((X-c[0])**2+(Z-c[2])**2)); s0=max(S0,s-20);s1=min(S1,s0+40); C=cibles(dict(o,s=s),s0,s1)
    c2,inf=raffine(o,c,C,s0,s1,rays=(2.,1.2,.8)) if C else (c,(0,99)); print(i,'s réel',s,inf,np.degrees((c2-cam0(o))[3:]).round(1),flush=True)
    if inf[0]<18: c2=c; inf=(20,3.)
    P[o['id']]=(c2,inf,'m'); pickle.dump(P,open(FP,'wb')); return c2
if __name__=='__main__':
    st=lambda i:(c1(Q[i]),0,535,615)
    M={2:[((552.85,18.9),E['oL']),((577.75,21.35),E['oR']),((553.25,5.1),E['bL']),((577.4,4.9),E['bR']),((602.5,26.75),E['yR']),((577.9,24.4),E['yL']),((601.75,5.0),E['cb'])],
     3:[((551.75,18.5),E['oL']),((573.15,19.2),E['oR']),((551.75,5.55),E['bL']),((572.9,4.9),E['bR']),((573.25,21.8),E['yL']),((590.65,22.5),E['yR']),((611,24.05),E['cR']),((611,4.7),E['cbR']),((590.5,4.8),E['cb'])],
     4:[((552.6,19.6),E['oL']),((572.5,19.75),E['oR']),((572.25,6.7),E['bR']),((573.25,22.2),E['yL']),((588.85,22.45),E['yR']),((606.25,22.75),E['cR']),((606.1,5.6),E['cbR']),((588.75,6.1),E['cb']),((606.25,19.85),E['pL'])]}
    L=[]
    for i in M: c=fin(i,manuel(i,st(i),M[i])); L.append(montre(rect(get(Q[i],'hd'),c,535,615,28,.05),535,.05))
    cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,88])
