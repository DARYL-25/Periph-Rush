from quai_def import *; from sols import *; import mapbox_earcut as ec, shapely, sys
from passe2 import OUT
# relief lissé dans le repère de la route
S0,S1=21000,24900
_s=np.arange(S0,S1+1,1.);_l=np.arange(8,62.01,.5); _X,_Z,_tx,_tz=frame(G,_s); _y=val(SPL,_X[:,None]-_tz[:,None]*_l[None],_Z[:,None]+_tx[:,None]*_l[None]).astype(np.float32)
for k in range(len(_s)): m0=T["SR"][int(_s[k])]+2.6; j=np.searchsorted(_l,m0); _y[k,:j]=_y[k,j]
_y=cv2.medianBlur(_y,5); _raw=_y.copy(); _y=nd.gaussian_filter(_y,(6,3),mode='nearest')
_hs=T['hS'][_s.astype(int)]; _i=lambda q:int(q-S0); _c=lambda l:int(round((l-8)/.5))
def _bande(a,b,l0,l1,f):   # force la cote d'une bande : f(s) -> cote
    for k in range(_i(a),_i(b)+1): m=(_l>=l0(_s[k]) if callable(l0) else _l>=l0)&(_l<=l1(_s[k]) if callable(l1) else _l<=l1); _y[k,m]=f(k)
_prof=lambda a,b,l0,l1,sg=7: nd.gaussian_filter1d(np.median(_raw[_i(a):_i(b)+1][:,_c(l0):_c(l1)+1],1),sg,mode='nearest')
import murs_soie as MS
from shapely import contains_xy as _cx
_SS,_LL=np.meshgrid(_s,_l,indexing='ij'); _pris=np.zeros(_y.shape,bool); _don=np.zeros(_y.shape,bool); _bd=(np.abs(np.gradient(_raw,axis=0))>.6)|(np.abs(np.gradient(_raw,axis=1))>.5)
for t_,g_ in SRF[::-1]:            # chaque chaussée garde sa propre cote, sans se mêler au talus ou au mur voisin
    if g_.is_empty: continue
    m=_cx(g_,_SS,_LL); 
    if m.sum()<6: continue
    q=_raw.copy()
    if 21118<g_.bounds[0]<21119:  # la rampe vers l'A42 franchit une rue
        for k in range(_i(21215),_i(21276)): q[k]=np.interp(_s[k],(21214,21276),(13.25,12.15))
    e=nd.binary_erosion(m,iterations=2)&~_bd; e=e if e.sum()>.25*m.sum() else m; w=e.astype(np.float32); q=np.nan_to_num(cv2.medianBlur(np.nan_to_num(q).astype(np.float32),5)); d=m.copy(); r=np.zeros_like(q); f=~m
    for sg in((3,2),(6,4),(14,8)):
        n_=nd.gaussian_filter(q*w,sg); w_=nd.gaussian_filter(w,sg); ok=f_=(w_>.03)&(nd.binary_dilation(m,iterations=3))&(r==0); r[ok]=n_[ok]/w_[ok]
    h=m&~_pris&(r!=0); _y[h]=r[h]; o=nd.binary_dilation(m,iterations=2)&~_pris&~_don&(r!=0)&~m; 
    for tt,gg in SRF:
        if gg is not g_ and gg.bounds[0]<g_.bounds[2]+3 and gg.bounds[2]>g_.bounds[0]-3: o&=~_cx(gg,_SS,_LL)
    _y[o]=r[o]; _don|=o; _pris|=m
_wr=MS.pied(MS.WR,_s)
for a_,b_,e0,e1 in((21118,21150,0,0),(21500,21506,0,0),(23331,23352,0,1),(23800,23850,0,0),(24395,24420,0,0),(22414,22420,0,0),(23172,23331,1,0)):
    for k in range(_i(a_),_i(b_)+1):
        q=_s[k]; B_=T['BR'][int(q)]+.3; w=np.clip(1-(_l-B_)/5,0,1); w=w*w*(3-2*w)*np.clip(min((q-a_)/6+e0,(b_-q)/6+e1,1),0,1); _y[k]=_y[k]*(1-w)+(_hs[k]-.03)*w
if __name__=='__main__': np.savez(globals()['D']+'alt_est.npz',y=_y.astype(np.float32))
def alt(s,l):
    s,l=np.broadcast_arrays(np.asarray(s,float),np.asarray(l,float)); r=nd.map_coordinates(_y,[(s-S0).ravel(),((l-8)/.5).ravel()],order=1,mode='nearest').reshape(s.shape)+.03; return r if r.ndim else float(r)
def monde(s,l): X,Z,tx,tz=frame(G,np.asarray(s,float)); return X-tz*l,Z+tx*l
HH={'r':0,'c':0,'t':.13,'d':.13,'p':.12,'v':.09,'b':.13,'k':.14}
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
            y_=[b-1]+[q for q in np.arange(np.floor(b/2)*2,d,2.) if q>b-1]+[d+1]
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
    for c in range(210,249):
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
