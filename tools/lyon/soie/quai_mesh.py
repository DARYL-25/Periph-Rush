from quai_def import *; from sols import *; import mapbox_earcut as ec, shapely, sys
from passe2 import OUT
# relief lissé dans le repère de la route
S0,S1=17950,21000
_s=np.arange(S0,S1+1,1.);_l=np.arange(8,62.01,.5); _X,_Z,_tx,_tz=frame(G,_s); _y=val(SPL,_X[:,None]-_tz[:,None]*_l[None],_Z[:,None]+_tx[:,None]*_l[None]).astype(np.float32)
for k in range(len(_s)): m0=T["SR"][int(_s[k])]+2.6; j=np.searchsorted(_l,m0); _y[k,:j]=_y[k,j]
_y=cv2.medianBlur(_y,5); _raw=_y.copy(); _y=nd.gaussian_filter(_y,(6,3),mode='nearest')
_hs=T['hS'][_s.astype(int)]; _i=lambda q:int(q-S0); _c=lambda l:int(round((l-8)/.5))
def _bande(a,b,l0,l1,f):   # force la cote d'une bande : f(s) -> cote
    for k in range(_i(a),_i(b)+1): m=(_l>=l0(_s[k]) if callable(l0) else _l>=l0)&(_l<=l1(_s[k]) if callable(l1) else _l<=l1); _y[k,m]=f(k)
_prof=lambda a,b,l0,l1,sg=7: nd.gaussian_filter1d(np.median(_raw[_i(a):_i(b)+1][:,_c(l0):_c(l1)+1],1),sg,mode='nearest')
import murs_soie as MS
_wr=MS.pied(MS.WR,_s); _niv=nd.gaussian_filter1d(np.where((_s<18764)|(_s>19264),_hs-.05,np.median(_raw[:,_c(16):_c(19)],1)),4,mode='nearest')
for k in range(len(_s)):
    if np.isfinite(_wr[k]): m=_l<_wr[k]+1.2; _y[k,m]=_niv[k]
import cusset as CU
for k in range(_i(18196),_i(18230)): w=np.clip((18230-_s[k])/24,0,1); w=w*w*(3-2*w); m=_l<31; _y[k,m]=_y[k,m]*(1-w)+(_hs[k]-.05-np.clip((_l[m]-14)*.012,0,.2))*w
_dsm=nd.gaussian_filter1d(_raw,3,axis=0,mode='nearest')
for k in range(_i(18935),_i(19400)):
    q=_s[k]; w=np.clip((q-18935)/20,0,1)
    if q<=19262:
        n=np.interp(_l,[14,34,37],[_hs[k]-.05,_hs[k]-.05-.45*np.clip((19100-q)/60,.25,1)]+[_hs[k]-.05-.5*np.clip((19100-q)/60,.25,1)]); m=_l<_wr[k]-.1; _y[k,m]=_y[k,m]*(1-w)+n[m]*w
    if 19092<=q<=19184: m=(_l>15.4)&(_l<30.7); _y[k,m]=max(CU.yc1(q),_hs[k]-.05)
    if 18985<=q<=19189: m=(_l>37.9)&(_l<46.7); _y[k,m]=CU.yr2(q)
    if q>=19190:
        m=_l>_wr[k]+1.3
        if m.any() and np.isfinite(_wr[k]): _y[k,m]=nd.gaussian_filter1d(_dsm[k,m],2,mode='nearest')
_m=(_s>=18785)&(_s<=18852); _y[np.ix_(_m,_l>28.4)]=17.7   # dalle du pôle Bonnevay
for a_,b_,e0,e1 in((18180,18262,1,0),(18283,18344,0,1),(18764,19106,1,0),(19330,19446,0,1),(20764,21000,1,0)):
    for k in range(_i(a_),_i(b_)+1):
        q=_s[k]; B_=T['BR'][int(q)]+.3; w=np.clip(1-(_l-B_)/5,0,1); w=w*w*(3-2*w)*np.clip(min((q-a_)/12+e0,(b_-q)/12+e1),0,1); _y[k]=_y[k]*(1-w)+(_hs[k]-.03-np.clip((_l-B_)*.018,0,.12))*w
if __name__=='__main__': np.savez(globals()['D']+'alt_est.npz',y=_y.astype(np.float32))
def alt(s,l):
    s,l=np.broadcast_arrays(np.asarray(s,float),np.asarray(l,float)); r=nd.map_coordinates(_y,[(s-S0).ravel(),((l-8)/.5).ravel()],order=1,mode='nearest').reshape(s.shape)+.03; return r if r.ndim else float(r)
def monde(s,l): X,Z,tx,tz=frame(G,np.asarray(s,float)); return X-tz*l,Z+tx*l
HH={'r':0,'t':.13,'d':.13,'p':.12,'v':.09,'b':.13,'k':.14}
# matière : (couleur sRGB, famille de détail 0 enrobé 1 trottoir 2 pavé 3 dalle 4 terre 5 peinture)
MAT={'r':((74,73,73),0),'t':((112,107,103),1),'d':((160,154,144),3),'p':((168,158,142),2),'v':((70,62,44),4),'b':((150,147,141),3),'k':((150,146,139),3),'w':((226,226,220),5),'c':((58,59,62),0)}
def partition():
    R=[];reste=shapely.set_precision(DOM,.005)
    for t,g in reversed(SRF):
        q=g.intersection(reste); 
        if q.is_empty: continue
        R.append((t,q)); reste=reste.difference(g)
    D={}
    for t,q in R: D.setdefault(t,[]).append(q)
    return {t:unary_union(v) for t,v in D.items()}
def polys(g): return [p for p in(g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.003]
class M2:
    def __init__(s): s.v=[];s.n=[];s.c=[];s.i=[];s.k=0
    def add(s,P,N,mat,I,sh=1.):
        c,f=MAT[mat]; s.v.append(P);s.n.append(N); s.c.append(np.tile([*(int(min(255,x*sh)) for x in c),f*40],(len(P),1))); s.i.append(np.asarray(I)+s.k); s.k+=len(P)
    def nappe(s,g,mat,dh,pas=4.):
        if g.is_empty: return
        a,b,c,d=g.bounds
        for i in np.arange(np.floor(a/pas)*pas,c,pas):
            y_=[b-1,d+1]
            if 19088<=i<19190: y_=sorted({b-1,30.4,31.1,37.4,38.0,d+1}|{q for q in(20.,25.,34.,42.) if b<q<d}); y_=[q for q in y_ if b-1<=q<=d+1]
            elif 18180<=i<18300 or 18760<=i<19088 or 19190<=i<19460 or 21000<=i: y_=[b-1]+[q for q in np.arange(np.floor(b/2)*2,d,2.) if q>b-1]+[d+1]
            for p in [p for y0,y1 in zip(y_[:-1],y_[1:]) for p in polys(g.intersection(box(i,y0,i+pas,y1)))]:
                pts=np.array(p.exterior.coords)[:-1]; ends=[len(pts)]; 
                for h in p.interiors: h=np.array(h.coords)[:-1]; pts=np.r_[pts,h]; ends.append(len(pts))
                I=ec.triangulate_float64(pts,np.array(ends,np.uint32)).reshape(-1,3); 
                if not len(I): continue
                x,z_=monde(pts[:,0],pts[:,1]); P3=np.c_[x,alt(pts[:,0],pts[:,1])+dh,z_]; n=np.cross(P3[I[:,1]]-P3[I[:,0]],P3[I[:,2]]-P3[I[:,0]])[:,1]; I=np.where((n<0)[:,None],I[:,::-1],I); s.add(P3,np.tile([0,1,0],(len(P3),1)),mat,I)
    def mur(s,line,h0,h1,mat,cote):  # face verticale le long d'une ligne (s,l)
        p=np.array(line.segmentize(4.).coords); 
        for a,b in zip(p[:-1],p[1:]):
            q=np.array([a,b]); x,z_=monde(q[:,0],q[:,1]); y=alt(q[:,0],q[:,1]); P3=np.array([[x[0],y[0]+h0,z_[0]],[x[1],y[1]+h0,z_[1]],[x[1],y[1]+h1,z_[1]],[x[0],y[0]+h1,z_[0]]]); d=np.array([x[1]-x[0],0,z_[1]-z_[0]]); L=np.hypot(d[0],d[2]); 
            if L<1e-3: continue
            n=np.array([-d[2],0,d[0]])/L*cote; I=np.array([[0,1,2],[0,2,3]]); 
            if np.dot(np.cross(P3[1]-P3[0],P3[2]-P3[0]),n)<0: I=I[:,::-1]
            s.add(P3,np.tile(n,(4,1)),mat,I,.8)
def marques():
    "polygones de peinture"
    O=[]
    for p,w,a,b,c in MRK:
        L=LineString(p); 
        if a==0: O.append(L.buffer(w/2,cap_style=2,join_style=2)); continue
        for d in np.arange(0,L.length-.2,a+b): O.append(shapely.ops.substring(L,d,min(d+a,L.length)).buffer(w/2,cap_style=2))
    for s0,s1,l0,l1,k in PAS:
        if k=='l': O+= [box(x,l0,min(x+.5,s1),l1) for x in np.arange(s0,s1-.2,1.05)]
        else: O+=[box(s0,y,s1,min(y+.5,l1)) for y in np.arange(l0,l1-.2,1.05)]
    def fl(s,l,k):
        d=1; pt=[(0,-.07),(2.6,-.07),(2.6,-.32),(4,0),(2.6,.32),(2.6,.07),(0,.07)]
        if k=='-': d=-1
        if k in('t','td','-'): O.append(P([(s+x*d,l+y) for x,y in pt]))
        if k in('d','td'): O.append(P([(s+x,l+y) for x,y in((.6,0),(1.5,.55),(1.5,.3),(2.6,1.05),(1.35,1.0),(1.35,.8),(.6,.18))]))
        if k=='g': O.append(P([(s+x,l-y) for x,y in((0,-.07),(2,-.07),(2.2,.5),(2.2,.3),(3.2,1.0),(2,1.0),(2,.75),(1.7,.07),(0,.07))]).buffer(0))
    for a in FLE: fl(*a)
    for s,l,d in VEL:   # vélo stylisé + double chevron
        r=lambda x,y: (s+y*d*1.15,l+x*d*.8)
        for cx in(-.38,.38): O.append(Point(0,0).buffer(.27,8).difference(Point(0,0).buffer(.2,8)).__class__([r(cx+q[0],q[1]*1.25) for q in Point(0,0).buffer(.27,6).exterior.coords],[[r(cx+q[0],q[1]*1.25) for q in Point(0,0).buffer(.19,6).exterior.coords]]))
        for q in([(-.38,0),(-.12,.45),(.26,.45),(0,.02),(-.12,.45)],[(-.38,0),(0,.02)],[(.38,0),(.22,.62),(.34,.66)],[(-.2,.58),(-.05,.58)]): O.append(LineString([r(*c) for c in q]).buffer(.04,cap_style=2))
        for h in(1.3,1.8): O.append(LineString([r(-.42,h),r(0,h+.42),r(.42,h)]).buffer(.05,cap_style=2))
    return O
def principal():
    D=partition(); route=D['r']; bord=Polygon(); K=Polygon()
    O=[o.intersection(DOM) for o in marques()]; O=[o for o in O if not o.is_empty]
    tr=shapely.STRtree(O); res={}
    from collections import defaultdict
    for c in range(179,210):
        B=box(c*100,0,c*100+100,62)
        if not DOM.intersects(B): continue
        M=M2()
        for t,g in D.items():
            q=g.intersection(B); q=q if t=='r' else q.difference(K)
            if not q.is_empty: M.nappe(q,t,HH[t])
        q=K.intersection(B); M.nappe(q,'k',HH['k'])
        w=bord.intersection(B); w=shapely.line_merge(w) if w.geom_type not in('LineString','Polygon') and not w.is_empty else w
        for L in(w.geoms if hasattr(w,'geoms') else [w]):
            if L.is_empty: continue
            if L.geom_type!='LineString' or L.length<.05: continue
            a=L.interpolate(L.length/2); b_=L.interpolate(L.length/2+.02); ds,dl=b_.x-a.x,b_.y-a.y; n=np.hypot(ds,dl)+1e-9; t=Point(a.x-dl/n*.08,a.y+ds/n*.08); M.mur(L,-.06,HH['k'],'k',1 if route.distance(t)<1e-6 else -1)
        for j in tr.query(B):
            o=O[j].intersection(B); 
            if o.is_empty: continue
            ce=o.representative_point(); dh=0 if route.buffer(.05).contains(ce) else .13
            M.nappe(o,'w',dh+.026,4. if c in(181,182,192,193) else 8.)
        if not M.v: continue
        v=np.concatenate(M.v);n=np.concatenate(M.n);col=np.concatenate(M.c);i=np.concatenate(M.i)
        lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3); nv=len(v); p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); nn=np.zeros((nv,4),np.int8); nn[:,:3]=np.round(n*127)
        open(OUT+f'q{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes())
        print(c,nv,i.size//3,flush=True)
    pickle.dump((D,DOM),open(D_+'quai_part.pkl','wb'))
D_=globals()['D']
if __name__=='__main__': principal()
def vue(a,n,w=110):
    D=partition(); C={'r':(70,68,66),'t':(103,107,112),'d':(160,170,176),'p':(120,150,190),'v':(40,120,60),'b':(170,176,178)}; O=marques(); L=[]; r=.06
    for k in range(n):
        s0=a+k*w; im=bande('G',s0,s0+w,10,37,r).copy(); ov=np.full_like(im,20)
        def dr(g,c):
            for p in polys(g):
                cv2.fillPoly(ov,[np.round((np.array(q.coords)-[s0,10])/r).astype(int) for q in [p.exterior,*p.interiors]],c)
        for t,g in D.items(): dr(g.intersection(box(s0,0,s0+w,60)),C[t])
        for o in O:
            if o.bounds[2]>s0 and o.bounds[0]<s0+w: dr(o,(255,255,255))
        L.append(cv2.addWeighted(im,.3,ov,.7,0))
    cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,80])
