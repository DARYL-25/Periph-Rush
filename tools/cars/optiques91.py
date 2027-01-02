# v91 : les optiques ne débordent plus sur les flancs. Chaque feu est recoupé là où la carrosserie cesse de regarder vers l'arrière (ou l'avant) ;
# le reste redevient de la carrosserie, et les clignotants passent sur la partie vue de derrière / de devant (assets/cars58/feux.json).
# python3 optiques.py <dépôt> [essai]
import json,struct,sys,os,glob,numpy as np
D={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
T_AR,T_AV=.34,.30
def lire(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]; A=[]
    for a in J['accessors']:
        v=J['bufferViews'][a['bufferView']]; t=D[a['componentType']]; k=K[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); assert 'byteStride' not in v or v['byteStride']==k*t().itemsize; A.append(np.frombuffer(B,t,a['count']*k,o).reshape(-1,k).copy())
    return J,A
def ecrire(f,J,A):
    for me in J['meshes']: me['primitives']=[p for p in me['primitives'] if len(A[p['indices']])]
    vides={i for i,me in enumerate(J['meshes']) if not me['primitives']}
    for no in J['nodes']:
        if no.get('mesh') in vides: del no['mesh']
    garde=[i for i in range(len(J['meshes'])) if i not in vides]; nm={o:n for n,o in enumerate(garde)}; J['meshes']=[J['meshes'][i] for i in garde]
    for no in J['nodes']:
        if 'mesh' in no: no['mesh']=nm[no['mesh']]
    ut=sorted({a for me in J['meshes'] for p in me['primitives'] for a in [*p['attributes'].values(),p['indices']]}); na={o:n for n,o in enumerate(ut)}; J['accessors']=[J['accessors'][i] for i in ut]; A=[A[i] for i in ut]
    for me in J['meshes']:
        for p in me['primitives']: p['attributes']={k:na[v] for k,v in p['attributes'].items()}; p['indices']=na[p['indices']]
    B=b''; J['bufferViews']=[]; 
    used={}
    for i,(a,x) in enumerate(zip(J['accessors'],A)):
        B+=b'\0'*(-len(B)%4); J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=x.nbytes)); a['bufferView']=i; a.pop('byteOffset',None); a['count']=len(x); B+=x.tobytes()
        if 'min' in a: a['min']=[float(v) for v in x.min(0)]; a['max']=[float(v) for v in x.max(0)]
    B+=b'\0'*(-len(B)%4); J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B)
def decoupe(V,F,f):
    "coupe les triangles selon f(sommet) ; V : attributs concaténés ; rend (V, F où f>0, F où f<0)"
    V=list(V); f=list(f); pos=[];neg=[];M={}
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in M: t=f[a]/(f[a]-f[b]); M[k]=len(V); V.append(V[a]+(V[b]-V[a])*t); f.append(0.)
        return M[k]
    for tri in F:
        s=[f[i]>0 for i in tri]
        if all(s): pos.append(tri); continue
        if not any(s): neg.append(tri); continue
        P=[];N=[]
        for i in range(3):
            a,b=int(tri[i]),int(tri[(i+1)%3]); (P if f[a]>0 else N).append(a)
            if (f[a]>0)!=(f[b]>0): m=mid(a,b); P.append(m); N.append(m)
        for L,o in((P,pos),(N,neg)):
            for i in range(2,len(L)): o.append((L[0],L[i-1],L[i]))
    return np.array(V),np.array(pos,int).reshape(-1,3),np.array(neg,int).reshape(-1,3)
def coupes(f):
    "abscisses de coupe d'un modèle, lues sur sa version moyenne : (xar, xav)"
    J,A=lire(f); r=[]; al=[]
    for me in J['meshes']:
        for p in me['primitives']: al.append(A[p['attributes']['POSITION']])
    X=np.concatenate(al); xr,xf=X[:,0].min(),X[:,0].max()
    for nom,sg,t in(('lensR',-1,T_AR),('lensF',1,T_AV)):
        P=[];N=[]
        for no in J['nodes']:
            if 'mesh' not in no or no.get('name','').startswith('Wheel'): continue
            for p in J['meshes'][no['mesh']]['primitives']:
                if J['materials'][p['material']]['name']==nom: P.append(A[p['attributes']['POSITION']]);N.append(A[p['attributes']['NORMAL']])
        P=np.concatenate(P);N=np.concatenate(N); k=(P[:,0]*sg>0)&(np.abs(P[:,2])>.45)&(P[:,1]<1.25)&(N[:,1]<.75); P=P[k];N=N[k]
        if len(P)<6: r.append(None); continue
        q=N[:,0]*sg/np.maximum(.2,np.hypot(N[:,0],N[:,2])); x=P[:,0]*sg; o=np.argsort(x); xs=np.linspace(x.min(),x.max(),60); m=np.array([np.median(q[np.argsort(np.abs(x-a))[:5]]) for a in xs]); bout=(-xr if sg<0 else xf); i=np.flatnonzero(m>t); xc=max(xs[i[0]] if len(i) else -9,bout-(.28 if sg<0 else .42)); xc=min(xc,bout-.14); r.append((sg*xc,round(float(bout-xc),2),round(float(bout-x.min()),2),float(P[:,1].min()),float(P[:,1].max())))
    return r
def traite(f,c):
    J,A=lire(f); mi={m['name']:i for i,m in enumerate(J['materials'])}; nb=0
    for me,no in [(J['meshes'][n['mesh']],n) for n in J['nodes'] if 'mesh' in n and not n.get('name','').startswith('Wheel')]:
        assert not any(k in no for k in('translation','scale','rotation','matrix')) or no.get('scale',[1,1,1])==[1,1,1]
        neuf=[]
        for p in me['primitives']:
            nom=J['materials'][p['material']]['name']
            if nom not in('lensR','lensF','glass','bright','det'): continue
            at=p['attributes']; co=None
            if nom=='det':   # bandeaux noirs qui prolongent le feu (pas les joints, plus sombres)
                if set(at)-{'POSITION','NORMAL','COLOR_0'} or 'COLOR_0' not in at: continue
                co=A[at['COLOR_0']][:,:3].astype(float); 
            elif set(at)-{'POSITION','NORMAL'}: continue
            P=A[at['POSITION']].astype(float); N=A[at['NORMAL']].astype(float); F=A[p['indices']].reshape(-1,3).astype(int); C=P[F].mean(1)
            for sg,q,L in((-1,c[0],'lensR'),(1,c[1],'lensF')):
                if q is None or nom in('lensR','lensF') and nom!=L: continue
                xc,_,_,y0,y1=q; zone=(C[:,0]*sg>0)&(C[:,1]>max(y0,y1-.24)-.04)&(C[:,1]<y1+.04)&(np.abs(C[:,2])>.4)
                if nom in('glass','bright'): zone&=(C[:,0]-xc)*sg>-.50; zone&=C[:,1]<y1+.03
                if co is not None: m_=co[F].max((1,2)); zone&=(m_<=8)&(m_>=3)&((C[:,0]-xc)*sg>-.50)&(np.abs(N[F].mean(1)[:,2])>.5)
                if co is not None and not zone.any(): continue
                if not zone.any(): continue
                V=np.c_[P,N] if co is None else np.c_[P,N,co]; V2,pos,neg=decoupe(V,F[zone],(V[:,0]-xc)*sg); nb+=len(neg)
                if not len(neg): continue
                F=np.r_[F[~zone],pos]; u,i=np.unique(neg,return_inverse=True); W=V2[u]; Fn=i.reshape(-1,3); P=V2[:,:3];N=V2[:,3:6]; C=P[F].mean(1); W=W[:,:6].copy(); W[:,3:]/=np.linalg.norm(W[:,3:],axis=1)[:,None]; neuf.append((W,Fn))
                if co is not None: co=V2[:,6:]
            if len(P)!=len(A[at['POSITION']]) or len(F)*3!=len(A[p['indices']]):
                u,i=np.unique(F,return_inverse=True); P=P[u];N=N[u]
                if co is not None: c4=np.full((len(u),A[at['COLOR_0']].shape[1]),255,'u1'); c4[:,:3]=np.round(co[u]); A[at['COLOR_0']]=c4
                N=N/np.linalg.norm(N,axis=1)[:,None]; A[at['POSITION']]=P.astype('f4');A[at['NORMAL']]=N.astype('f4'); t=A[p['indices']].dtype; A[p['indices']]=i.reshape(-1,1).astype(t)
        for W,Fn in neuf:
            a=len(J['accessors']); J['accessors']+=[dict(componentType=5126,type='VEC3',min=[],max=[]),dict(componentType=5126,type='VEC3'),dict(componentType=5123,type='SCALAR')]; A+=[W[:,:3].astype('f4'),W[:,3:].astype('f4'),Fn.reshape(-1,1).astype('u2')]; J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=a,NORMAL=a+1),indices=a+2,material=mi['paint'])])); J['nodes'].append(dict(name='Body_o%d'%len(J['meshes']),mesh=len(J['meshes'])-1)); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    return J,A,nb
def avant(J,A,c):
    "clignotant avant droit : bout extérieur du phare recoupé"
    xc,_,_,y0,y1=c[1]; y0=max(y0,y1-.24); P=[];F=[];n=0
    for no in J['nodes']:
        if 'mesh' not in no or no.get('name','').startswith('Wheel'): continue
        for p in J['meshes'][no['mesh']]['primitives']:
            if J['materials'][p['material']]['name'] not in('lensF','glass','bright'): continue
            v=A[p['attributes']['POSITION']]+A[p['attributes']['NORMAL']]*.006; f=A[p['indices']].reshape(-1,3).astype(int); m=v[f].mean(1); k=(m[:,0]>xc-.01)&(m[:,1]>y0-.02)&(m[:,1]<y1+.02)&(m[:,2]>.3)&(A[p['attributes']['NORMAL']][f].mean(1)[:,1]<.8); P.append(v);F.append(f[k]+n);n+=len(v)
    P=np.concatenate(P).astype(float);F=np.concatenate(F); q=P[np.unique(F)]; z1=q[:,2].max(); z0=q[:,2].min(); return decoupe(P,F,P[:,2]-(z1-.36*min(z1-z0,.42)))[:2]
def feux(j,c,ox,av):
    "optiques allumées : j = {stop, cr, cf} en mm, repère centré (décalage ox)"
    o={}; U=lambda q:(np.array(q['p'],float).reshape(-1,3)/1000,np.array(q['f']).reshape(-1,3))
    def S(P,F): u,i=np.unique(F,return_inverse=True); return dict(p=np.round(P[u]*1000).astype(int).ravel().tolist(),f=i.ravel().tolist())
    def colle(L): P=[];F=[];n=0; [ (P.append(a),F.append(b+sum(len(x) for x in P[:-1]))) for a,b in L]; return np.concatenate(P),np.concatenate(F)
    def partage(P,F,sg,xc):
        P,F,_=decoupe(P,F,(P[:,0]+ox-xc)*sg); q=P[np.unique(F)]; z1=q[:,2].max(); 
        ext=q[q[:,2]>z1-.5]; z0=max(ext[:,2].min(),0); y0,y1=ext[:,1].min(),ext[:,1].max()
        if z1-z0<.19 and y1-y0>.13: yc=y0+.36*(y1-y0); return decoupe(P,F,yc-P[:,1])
        zc=z1-.40*min(z1-z0,.42); return decoupe(P,F,P[:,2]-zc)
    if c[0] and 'stop' in j and 'cr' in j: P,F=colle([U(j['stop']),U(j['cr'])]); V,a,b=partage(P,F,-1,c[0][0]); o['stop']=S(V,b); o['cr']=S(V,a)
    else: o.update({k:j[k] for k in('stop','cr') if k in j})
    if c[1]: o['cf']=S(*av)
    return o

if __name__=='__main__':
    import shutil
    R=sys.argv[1]+'/assets/'; FX=R+'cars58/feux.json'; J=json.load(open(FX)); VAN={'u6','u10','u14','u17','crs_van','samu_umh','patrol_van','ambu'}; seuls=sys.argv[2].split(',') if len(sys.argv)>2 else None; M={}
    for n in J:
        if n in VAN or seuls and n not in seuls: continue
        d=[q for q in('cars57','cars56') if os.path.exists(f'{R}{q}/{n}_far.glb')]
        if not d: print('sans modèle',n); continue
        M[n]=[(d[0],n)]
    for a,b in(('police_pn','crs_auto'),('police_pn','smur_ly')):
        if a in M: M[a].append(('cars86',b))
    for n,L in M.items():
        c=coupes(f'{R}{L[0][0]}/{n}_far.glb'); o=[]; av=None
        for d,g in L:
            for s in('','_hi','_far','_ufar'):
                f=f'{R}{d}/{g}{s}.glb'
                if os.path.exists(f): G,A,nb=traite(f,c); av=avant(G,A,c) if s=='_far' and av is None else av; ecrire(f,G,A); o.append((g+s,nb))
        J[n]=feux(J[n],c,0.,av); print(n,[q[1] if q else None for q in c],o,{k:len(v['f'])//3 for k,v in J[n].items()},flush=True)
    json.dump(J,open(FX,'w'),separators=(',',':'))
