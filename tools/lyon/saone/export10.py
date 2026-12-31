# prolonge les données de Lyon de s 34600 à 35793, où le parcours rejoint son départ (boucle réelle) : axe, tables, arbres, chaussées, lignes, chemins, sorties 23-25, branches
import re,json,os,sys,shutil,numpy as np
from tab10 import G as G0,SOLR,val,D
from tabliers10 import G,T,FIN
from ortho import frame
from voies10 import L
from chaines import C as RC
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
J='/home/claude/periph-rush/js/'; O=D+'js82/'; os.makedirs(O,exist_ok=True)
for f in('lyon-data.js','lyon-files-data.js','lyon-quai-data.js','lyon-branches-data.js'):
    if not os.path.exists(O+f): shutil.copy(J+f,O+f)
F=FIN; R=lambda a,n=2:[round(float(q),n)+0. for q in a]
net=lambda t:re.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',t); js=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)
def monde(s,l): X,Z,tx,tz=frame(G,np.asarray(s,float)); return X-tz*l,Z+tx*l
S0=34600
t=open(O+'lyon-data.js').read(); d={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',t)}
A0=d['LY_AXE']; xz=A0[:S0//2*2]; ax=np.arange(S0,F+66,2.); st=np.array(A0[:80]).reshape(-1,2); u=np.maximum(ax-F,0); X,Z,_,_=frame(G0,np.minimum(ax,F)); w=ax>F; X[w]=np.interp(u[w],np.arange(40)*2.,st[:,0]); Z[w]=np.interp(u[w],np.arange(40)*2.,st[:,1])
print('raccord axe',round(X[0]-A0[S0//2*2],2),round(Z[0]-A0[S0//2*2+1],2),'fin',X[-34:-30].round(2),Z[-34:-30].round(2),st[:2])
for a,b in zip(X,Z): xz+=[round(float(a),2),round(float(b),2)]
# tables : le début du parcours est repris (chaussée d'en face relevée sous la dalle)
tb={n:list(v) for n,v in d['LY_TAB'].items()}; q=np.arange(0,65,5.)
P=np.load(D+'pts_deb.npy'); h=[]
for a in q:
    k=(np.abs(P[:,0]-a)<3)&(P[:,1]>-6)&(P[:,1]<-2)&(P[:,3]==2)&(P[:,2]<0.3); h.append(np.median(P[k,2]) if k.sum()>30 else np.nan)
h=np.array(h); print('en face',h.round(2),tb['hN'][:13]); h[0]=-3.3; k=np.isfinite(h); h=np.interp(q,q[k],h[k]); w=np.clip((q-40)/15,0,1); tb['hN'][:13]=R(h*(1-w)+np.array(tb['hN'][:13])*w); no=np.interp(q,(0,18,45),(-6.85,-7.1,-8.4)); tb['NO'][:10]=R(no[:10])
from terre10 import altitude
def solz(s,l): x,z=monde(s,l); return altitude(x.reshape(1,-1),z.reshape(1,-1))[0]
kk=np.arange(S0//5,F//5+3); qk=kk*5.; e=np.clip((qk-F)/5,0,None); 
def fin(n,v): i=qk>=F; v=np.array(v,float); v[i]=np.interp(e[i],np.arange(12),tb[n][:12]); return v
i=np.minimum(kk*5,F).astype(int); gr=np.where(qk>35064,solz(np.maximum(qk,35040),T['BR'][i]+2.),T['hS'][i]+8); gl=np.where(qk>35064,solz(np.maximum(qk,35040),T['NO'][i]-3.5),T['hN'][i]+8)
new=dict(hS=T['hS'][i],hN=T['hN'][i],NI=T['NI'][i],NO=T['NO'][i],SR=T['SR'][i],gR=gr,gL=gl,BL=T['BL'][i],BR=T['BR'][i])
for n,v in new.items(): v=fin(n,v); print(n,round(tb[n][S0//5]-v[0],2),v[-4:].round(2),tb[n][:2]); tb[n]=tb[n][:S0//5]+R(v)
A=json.load(open(D+'arbres_pilote.json')); o=d['LY_ARBRES'][:]; o=[v for i in range(0,len(o),7) if o[i]<34900 for v in o[i:i+7]]
for a in A:
    if a[0]<35150: a[6]=2
    o.extend(a)
RT=d['LY_RT']; r0,r1=RT[0][:346],RT[1][:346]; al={}
for c in range(346,358):
    n=c
    if c<350: n=335; j=json.load(open(f'/home/claude/lyon9/rt/335.json')); al[c]=335
    else: j=json.load(open(D+f'rt/{n}.json'))
    r0.append(j[0]); r1.append(j[1])
open(J+'lyon-data.js','w').write(net('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {js(xz)};',f'export const LY_TAB = {js(tb)};',f'export const LY_ARBRES = {js(o)};',f'export const LY_RT = {json.dumps([r0,r1])};'])+'\n'))
# ---- lignes
t=open(O+'lyon-files-data.js').read(); LI=json.loads(re.search(r'LY_LIGNES = (\[.*?\]);\n',t,re.S)[1]); l0=int(re.search(r'LY_LIGNES0 = (\d+)',t)[1]); CH=json.loads(re.search(r'LY_CHEMINS = (\{.*?\});\n',t,re.S)[1]); n=(S0-l0)//10; s=l0+10.*np.arange(n,(F-l0)//10+2)
for i in range(5):
    v=L(i,np.minimum(s,F))*100; print('ligne',i,LI[i][n-1],v[0].round(),v[-1].round(),LI[i][0]); v[-1]=LI[i][0]; LI[i]=LI[i][:n]+[int(round(x)) for x in v]
def enc(P):
    dd=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=[0]
    for i in range(1,len(P)-1):
        j=k[-1]; m=np.arange(j,i+2); w=((dd[m]-dd[j])/(dd[i+1]-dd[j]+1e-9))[:,None]
        if np.abs(P[m]-(P[j]*(1-w)+P[i+1]*w)).max()>.05 or dd[i+1]-dd[j]>30: k.append(i)
    k.append(len(P)-1); q=np.round(P[k]*100).astype(int); return [int(v) for v in np.vstack([q[:1],np.diff(q,axis=0)]).ravel()]
def deco(a): return np.cumsum(np.array(a).reshape(-1,3),0)/100
def lisse(P,pas=4.,sg=2.):
    dd=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=np.r_[True,np.diff(dd)>.05]; P=P[k];dd=dd[k]; u=np.linspace(0,dd[-1],int(dd[-1]/pas)+1); Q=np.c_[[np.interp(u,dd,P[:,j]) for j in range(3)]].T; return np.c_[gf(Q[:,0],sg,mode='nearest'),gf(Q[:,1],sg,mode='nearest'),gf(Q[:,2],sg,mode='nearest')]
def dec(P,e): tx,tz=np.gradient(P[:,0]),np.gradient(P[:,2]); h=np.hypot(tx,tz); return np.c_[P[:,0]-tz/h*e,P[:,1],P[:,2]+tx/h*e]
dk=np.load(D+'dk10.npz'); DG,DF=dk['g'],dk['F']
def surf(P,haut=True):   # cote : tablier voisin s'il y en a un, sinon sol
    x,z=P[:,0],P[:,2]; y=altitude(x.reshape(1,-1),z.reshape(1,-1))[0]; g=val(DG.astype(float),x,z)>0; 
    if haut: y=np.where(g,val(DF,x,z),y)
    P=P.copy(); P[:,1]=gf(mf(y,5,mode='nearest'),1.5,mode='nearest'); return P
def suite(*ids):   # tronçons BD TOPO bout à bout
    p=None
    for i in ids:
        c=RC[abs(i)]; c=c if i>0 else c[::-1]; c=np.c_[c[:,0],c[:,2],c[:,1]]
        if p is None: p=c
        else:
            if np.hypot(*(p[-1]-c[0])[[0,2]])>3: print('trou',i,np.hypot(*(p[-1]-c[0])[[0,2]]).round(1))
            p=np.r_[p,c[1:]]
    return p
# chaussée d'en face : les trois files du départ continuent sous Perrache, sur le pont et jusqu'au tunnel
def fl(e): 
    s=np.arange(F-6,34960,-4.); i=s.astype(int); l=T['NI'][i]-e; n=np.clip(T['NO'][i]+1.55,-30,0); l=np.maximum(l,n); l=np.minimum(gf(l,3,mode='nearest'),T['NI'][i]-e+.1); l=gf(l,1,mode='nearest'); x,z=monde(s,l); return np.c_[x,T['hN'][i],z]
AX_=np.array(A0[:200]).reshape(-1,2)
def bas(P):   # les 60 premiers mètres : cote de la chaussée d'en face relevée sous le viaduc
    d_=np.hypot(P[:,0][:,None]-AX_[None,:,0],P[:,2][:,None]-AX_[None,:,1]); i=d_.argmin(1); k=(i*2<62)&(d_.min(1)<14); P=P.copy(); P[k,1]=np.interp(i[k]*2.,np.arange(14)*5.,tb['hN'][:14]); return P
for k,e in(('G0',1.65),('G1',5.0)):
    P0=bas(deco(CH[k])); P=np.r_[P0[:-1],fl(e)]; m=len(P0)-1; B=lisse(P[m-14:],4.,3.); B[0]=P[m-14]; CH[k]=enc(np.r_[P[:m-14],B]); print(k,'raccord',np.hypot(*(P0[-1]-fl(e)[0])[[0,2]]).round(1))
# F0 : la file de rive s'arrêtait sous la dalle ; elle vient de la bretelle du quai et suit la troisième file
P0=bas(deco(CH['F0'])); s=np.r_[np.arange(F-4,F-24,-4.),np.arange(F-26,35556,-8.)]; x,z=monde(s,np.interp(s,(35760,F-14,F-4),(-13.2,-12.9,-11.4))); P=np.r_[P0,np.c_[x,np.full(len(s),-3.28),z]]; m=len(P0)-6; CH['F0']=enc(np.r_[P[:m],lisse(P[m:],4.,2.)])
print('F0 fin',P0[-1],'NO',T['NO'][F-6])
def mur(ids,e=0,sg=2.,**k): return surf(dec(lisse(suite(*ids),4.,sg),e),**k)
def sl(x,z,a,b): s=np.arange(a,b); d_=np.hypot(G[1][s]-x,G[2][s]-z); i=s[d_.argmin()]; Xa,Za,tx,tz=frame(G,np.array([float(i)])); return float(i)+float((x-Xa[0])*tx[0]+(z-Za[0])*tz[0]),float(-(x-Xa[0])*tz[0]+(z-Za[0])*tx[0])
V={}
def coupe(P,m=.7):   # enlève les bouts où la cote saute (bord de tablier, bâtiment)
    j=np.nonzero(np.abs(np.diff(P[:,1]))>m)[0]
    if not len(j): return P
    b=np.r_[-1,j,len(P)-1]; k=np.diff(b).argmax(); return P[b[k]+1:b[k+1]+1]
def pose0(P):
    S=np.array([sl(a[0],a[2],35000,35700) for a in P]); k=S[:,0]>35528; y=P[:,1].copy(); i=np.argmin(k); y[k]=np.interp(S[k,0],(35528,35540),(y[i],1.6)); P=P.copy(); P[:,1]=gf(y,1.5,mode='nearest'); return P,S
V['F12']=mur([10836,10832,10842,10833],1.7); V['F13']=mur([10739,10836,10832,10842,10833],-1.7)
P=V['F13']; x_,z_=P[-1,0],P[-1,2]
# la bretelle de gauche rejoint la rive de la chaussée d'en face, puis le tunnel
def rejoint(P,e):
    i0=np.argmin(np.hypot(G[1][35000:35600]-P[-1,0],G[2][35000:35600]-P[-1,2]))+35000; s=np.arange(i0-14,34960,-4.); i=s.astype(int); l=np.where(s>35200,T['NO'][i]+1.75,np.maximum(T['NO'][i]+1.6,T['NI'][i]-5.)); l=np.where(s<35108,T['NI'][i]-8.6,l); x,z=monde(s,gf(l,4,mode='nearest')); return lisse(np.r_[P,np.c_[x,T['hN'][i],z]],4.,2.5)
V['F13']=rejoint(V['F13'],0); X_,S_=pose0(V['F13']); i=np.clip(S_[:,0],0,F).astype(int); w=np.clip((S_[:,1]-T['NO'][i]+4.2)/2,0,1)*(S_[:,0]<35420); X_[:,1]=gf(X_[:,1]*(1-w)+T['hN'][i]*w,1.5,mode='nearest'); k=S_[:,0]>35398; X_[k,1]=np.interp(S_[k,0],(35400,35420,35440,35460,35480,35500,35520,35540),(7.2,6.45,5.6,4.8,4.45,3.55,2.4,1.5)); V['F13']=X_
s_=np.r_[np.arange(35780.,35366,-5.)]; x,z=monde(s_,np.interp(s_,(35366,35380,35398,35420,35440,35460,35480,35500,35520,35540,35780),(-11.45,-11.6,-11.5,-11.6,-12.,-13.2,-16.3,-19.6,-21.2,-22,-21.5))); V['F13']=np.c_[x,np.interp(s_,(35366,35385,35400,35420,35440,35460,35480,35500,35520,35540),(8.,7.7,7.2,6.45,5.6,4.75,4.5,3.5,2.4,1.5)),z]; del V['F12']
print('F13 cotes',[(round(sl(a[0],a[2],35000,35700)[0]),round(sl(a[0],a[2],35000,35700)[1]),round(float(a[1]),1)) for a in V['F13'][:48:2]])
V['K1']=mur([-10852,-10861],0) if 0 else mur([10861,10852,10779],3.) ; V['K2']=mur([-10779,-10852,-10861],3.)
V['K3']=mur([10823,10788],1.6); V['K4']=mur([10823,10788],-1.6)
V['K5']=mur([10860,-10911] if 0 else [-10911,-10860],-1.8)
V['K6']=mur([10772,10849,10848],-.5)[:-4]; V['K7']=mur([10760,10761,10686,10670],0)
for k in V: V[k]=coupe(V[k])
# ---- sorties 23 (quai), 24 (Lyon-Centre), 25 (trémie de droite)
def chem(s_,l_,P,u0,sg=2.): x,z=monde(np.array(s_,float),np.array(l_,float)); d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; P=P[d>u0]; return lisse(np.r_[np.c_[x,np.interp(s_,np.arange(len(T['hS'])),T['hS']),z],P],3.,sg)
def pose(P,n):   # cote : chaussée avant le nez, puis relief ou tablier
    S=np.array([sl(a[0],a[2],35000,35700) for a in P]); hy=np.interp(S[:,0],np.arange(len(T['hS'])),T['hS']); q=surf(P)[:,1]; w=np.clip((S[:,0]-n+2)/10,0,1); w=np.maximum.accumulate(w); P=P.copy(); P[:,1]=gf(hy*(1-w)+q*w,1.5,mode='nearest'); return P,S
def decale(P):   # la bretelle du quai passe 1,5 m à droite de l'axe BD TOPO (orthophoto)
    S=np.array([sl(a[0],a[2],35000,35700)[0] for a in P]); S=np.maximum.accumulate(S); e=1.5*np.clip((S-35072)/14,0,1)[:,None]; Q=P+(dec(P,1.)-P)*e; Q[:,1]=P[:,1]; return Q
SNAP='cale' in sys.argv; import subprocess
def snap(P):
    if not SNAP: return P
    np.savez('/tmp/sn.npz',x=P[:,0],z=P[:,2],y=P[:,1]); r=subprocess.run(['python3','/home/claude/audit/cale2.py'],capture_output=True,text=True)
    if r.returncode: print('SNAP',r.stderr[-300:]); return P
    v=np.load('/tmp/sn2.npy'); print('calé',np.abs(v-P[:,1]).max().round(2)); P=P.copy(); P[:,1]=v; return P
def sortie(nom,o,n,b,fin,P,S,g,dr,W,file):
    m=int(np.argmax(np.diff(S[:,0])<=.2)) or len(S)-1; S=S[:m+1]; Y=P[:m+1,1]; e=min(S[-1,0],fin+28); s=np.unique(np.r_[np.arange(o,e,6.),e]); c=np.interp(s,S[:,0],S[:,1]); y=np.interp(s,S[:,0],Y)
    gg=np.where(s<b,np.interp(s,*g),c-W/2); dd=np.where(s<b,np.interp(s,*dr),c+W/2); return dict(nom=nom,o=float(o),t=1.,n=float(n),b=float(b),fin=float(fin),w=3.6,route='le parcours',P=[[float(a),round(float(e_),2),round(float(f_),2),None if a<b-6 else round(float(h),2)] for a,e_,f_,h in zip(s,gg,dd,y)])
B=np.c_[RC[10888][:,0],RC[10888][:,2],RC[10888][:,1]]; XA,SA=pose(decale(chem((35040,35050,35058,35066,35074,35082),(6.8,6.9,7.4,8.8,10.7,12.8),B,16)),35084); E1=sortie("Quai des Étroits, Saint-Georges",35062,35080,35084,35118,XA,SA,((35062,35070,35084),(8.9,9.1,9.8)),((35062,35079,35084),(11.4,14.6,15.4)),5.,1)
B=np.r_[np.c_[RC[10807][:,0],RC[10807][:,2],RC[10807][:,1]],np.c_[RC[10835][1:,0],RC[10835][1:,2],RC[10835][1:,1]]]; XB,SB=pose(dec(chem((35270,35280,35290,35300,35310,35320,35330,35338),(10.,10.,10.,10.2,10.5,11.2,12.6,14.4),B,44),0),35334); E2=sortie('Lyon-Centre, Perrache, La Confluence',35190,35331,35334,35372,XB,SB,((35190,35318,35331,35334),(8.55,8.3,9.,9.6)),((35190,35300,35318,35331,35334),(11.4,11.5,12.7,15.2,15.9)),6.4,2)
B=np.array([[*monde(np.array([s]),np.array([l]))] for s,l in((35524,12.),(35536,13.2),(35550,14),(35568,14.2))]).reshape(-1,2); s_=(35455,35465,35475,35485,35495,35505,35514); XC,SC=pose(chem(s_,(9.2,9.6,10.1,10.5,10.9,11.2,11.6),np.c_[B[:,0],np.array([1.6,1.5,1.5,1.5]),B[:,1]],-1),35522); w=np.clip((SC[:,0]-35525)/8,0,1); XC[:,1]=XC[:,1]*(1-w)+1.45*w; E3=sortie('Perrache',35470,35519,35522,35534,XC,SC,((35470,35500,35519,35522),(8.65,8.8,9.0,9.9)),((35470,35482,35500,35519,35522),(10.4,11.9,13.2,14.2,14.5)),4.6,2)
XA,XB,XC=snap(XA),snap(XB),snap(XC)
for n,P,S in(('A',XA,SA),('B',XB,SB),('C',XC,SC)): print(n,[(round(a),round(b,1),round(float(c),1)) for (a,b),c in zip(S[::3],P[::3,1])])
for k in V: V[k]=snap(V[k]) if k[0]=='K' else np.r_[V[k][:50],snap(V[k][50:])]
for k,p in V.items(): print(k,len(p),'y',p[::max(1,len(p)//8),1].round(1),'saut',np.abs(np.diff(p[:,1])).max().round(2)); CH[k]=enc(p)
t=open(O+'lyon-files-data.js').read(); t=re.sub(r'LY_LIGNES = \[.*?\];\n',lambda m:'LY_LIGNES = '+js(LI)+';\n',t,flags=re.S); t=re.sub(r'LY_CHEMINS = \{.*?\};\n',lambda m:'LY_CHEMINS = '+js(CH)+';\n',t,flags=re.S); open(J+'lyon-files-data.js','w').write(net(t))
QP=np.vstack([XA,XB,XC]+list(V.values()))[:,[0,2]]; from scipy.spatial import cKDTree as KD; kp=KD(np.vstack([QP]+[QP[:-1]*(1-f)+QP[1:]*f for f in(.33,.67)])); tt=open(J+'lyon-data.js').read(); m_=re.search(r'LY_ARBRES = (.*?);\n',tt); AR=json.loads(m_[1]); AA=[AR[i:i+7] for i in range(0,len(AR),7)]; n0_=len(AA); AA=[a for a in AA if a[0]<34900 or kp.query([a[1],a[3]])[0]>max(3.6,2.2+a[5]*1.1)]; print('arbres sur les voies',n0_-len(AA)); open(J+'lyon-data.js','w').write(tt[:m_.start(1)]+net(js([v for a in AA for v in a]))+tt[m_.end(1):])
t=open(O+'lyon-quai-data.js').read(); m=re.search(r'LY_SORTIES = (\[.*?\]);\n',t,re.S); SO=json.loads(m[1])[:23]+[E1,E2,E3]; open(J+'lyon-quai-data.js','w').write(net(t[:m.start(1)]+js(SO)+t[m.end(1):]))
t=open(O+'lyon-branches-data.js').read(); BR=json.loads(t[t.index('= [')+2:t.rindex(']')+1])
f_=lambda P:R([v for a in P[:,[0,2,1]] for v in a])
for n,(P,S,s0) in enumerate(((XA,SA,35046),(XB,SB,35290),(XC,SC,35470))): m=S[:,0]>=s0; m[np.argmax(m):]=True; BR.append(dict(nom=f'X{23+n}',k='part',n=1,s0=float(S[m][0,0]),x=23+n,P=f_(P[m])))
open(J+'lyon-branches-data.js','w').write(net(t[:t.index('= [')+2]+js(BR)+';\n'))
v=open(J+'lyon-valvert-data.js').read(); LV=json.loads(re.search(r'LV_RT = (\{.*?\});',v)[1]); 
for c in range(346,350): LV[str(c)]=335
v=re.sub(r'LV_RT = \{.*?\};',lambda m:'LV_RT = '+js(LV)+';',v); open(J+'lyon-valvert-data.js','w').write(v)
RV=json.load(open(D+'rives10.json'))
NV=[]
for r_ in RV:   # au nez de la sortie de Lyon-Centre, le parapet de droite prolonge celui du pont (bord relevé dans le LiDAR)
    a=np.array(r_).reshape(-1,3); q=np.array([sl(p_[0],p_[2],35000,35850) for p_ in a]); k=(q[:,0]>35325)&(q[:,0]<35350)&(q[:,1]>17)&(q[:,1]<30)
    if not k.any(): NV.append(r_); continue
    b=np.flatnonzero(np.diff(np.r_[True,k,True].astype(int))); seg=[(m,n) for m,n in zip(np.r_[0,b],np.r_[b,len(a)]) if n-m>4 and not k[m:n].any()]; print('nez',len(a),[(q[m].round(),q[n-1].round()) for m,n in seg])
    x,z=monde(np.array([35330.3,35333,35336,35339.5,35345]),np.array([16.45,17.4,18.6,20.1,22.2])); e=np.c_[x,[8.85,8.75,8.62,8.5,8.35],z]
    for m,n in seg:
        c=a[m:n]
        if q[m][0]<35356 and 18<q[m][1]<30: c=np.r_[e,c]
        elif q[n-1][0]<35356 and 18<q[n-1][1]<30: c=np.r_[c,e[::-1]]
        NV.append(R(c.ravel()))
RV=NV
open(J+'lyon-saone-data.js','w').write(net('// généré par tools/lyon/saone/export10.py : rives des tabliers voisins (x, y, z tous les 2 m), lues dans le LiDAR\n'+f'export const LS_RIVES = {js(RV)};\nexport const LS_SOUS = {js(json.load(open(D+"sous10.json")))};\n'))
print({f:os.path.getsize(J+f) for f in('lyon-data.js','lyon-saone-data.js')})
if 'dbg' in sys.argv:
    q=surf(XA)[:,1]; dk_=val(DG.astype(float),XA[:,0],XA[:,2])
    for a,b,c,e in zip(SA,XA[:,1],q,dk_): print((a[0].round(),a[1].round(1)),round(float(b),2),round(float(c),2),e)
