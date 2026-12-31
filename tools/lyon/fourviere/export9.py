# prolonge les données de Lyon (axe, tables, arbres, chaussées, lignes, chemins d'en face, sorties, branches) de s 31000 à 34600
import re,json,os,sys,shutil,subprocess,numpy as np
from tab9 import G,SOLR,val,D
from ortho import frame
from voies9 import L,F9,NOSE
from ponts9 import PONTS
from chaines import suivre
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
J='/home/claude/periph-rush/js/'; O=D+'js81/'; os.makedirs(O,exist_ok=True)
for f in('lyon-data.js','lyon-files-data.js','lyon-quai-data.js','lyon-branches-data.js'):
    if not os.path.exists(O+f): shutil.copy(J+f,O+f)
T=dict(np.load(D+'tables.npz')); T['BL'][31704:31769]=np.interp(np.arange(31704,31769),(31704,31709,31715,31738,31748,31758,31768),(1.,-8.8,-8.1,-3.9,-2.1,-.2,.5)); F=F9; R=lambda a,n=2:[round(float(q),n)+0. for q in a]
net=lambda t:re.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',t); js=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)
def monde(s,l): X,Z,tx,tz=frame(G,np.asarray(s,float)); return X-tz*l,Z+tx*l
def solx(x,z,e=(0,)):
    x=np.asarray(x,float);z=np.asarray(z,float); v=val(SOLR,x,z); k=np.isfinite(v); return np.interp(np.arange(len(v)),np.nonzero(k)[0],v[k]) if k.any() else v
def sol(s,l): return solx(*monde(s,l))
S0=30940
t=open(O+'lyon-data.js').read(); d={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',t)}
xz=d['LY_AXE'][:S0//2*2]; ax=np.arange(S0,F+22,2.); X,Z,_,_=frame(G,ax); print('raccord axe',round(X[0]-xz[-2],2),round(Z[0]-xz[-1],2))
for a,b in zip(X,Z): xz+=[round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=S0//5; kk=k[n0:]; q=kk.astype(float); SR,NO=T['SR'][kk],T['NO'][kk]; op=(q>31122)&(q<33212)
gr=np.median([sol(q,T['BR'][kk]+e) for e in(1.2,2.,2.8)],0); gl=np.median([sol(q,NO-e) for e in(3,4)],0); gr=np.where(op,gr,T['hS'][kk]+8); gl=np.where(op,gl,T['hN'][kk]+8)
new=dict(hS=T['hS'][kk],hN=T['hN'][kk],NI=T['NI'][kk],NO=NO,SR=SR,gR=gr,gL=gl,BL=T['BL'][kk],BR=T['BR'][kk]); tb={}
for n,v in new.items(): print(n,round(d['LY_TAB'][n][n0]-v[0],2),end=' '); tb[n]=d['LY_TAB'][n][:n0]+R(v)
A=json.load(open(D+'arbres_pilote.json')) if os.path.exists(D+'arbres_pilote.json') else []
o=d['LY_ARBRES'][:]; o=[v for i in range(0,len(o),7) if o[i]<31085 for v in o[i:i+7]]; [o.extend(a) for a in sorted(A)]; print('\narbres',len(A))
RT=d['LY_RT']; r0,r1=RT[0][:309],RT[1][:309]; al={}
for c in range(309,F//100):
    n=min(c,335); j=json.load(open(D+f'rt/{n}.json')); r0.append(j[0]); r1.append(j[1])
    if n!=c: al[c]=n
open(J+'lyon-data.js','w').write(net('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {js(xz)};',f'export const LY_TAB = {js(tb)};',f'export const LY_ARBRES = {js(o)};',f'export const LY_RT = {json.dumps([r0,r1])};'])+'\n'))
# ---- lignes : la numérotation des files saute à 31135 (voie qui s'ouvre à gauche), 31205 (elle s'en va), 31765 (on devient la 3e file de la M6)
t=open(O+'lyon-files-data.js').read(); LI=json.loads(re.search(r'LY_LIGNES = (\[.*?\]);\n',t,re.S)[1]); l0=int(re.search(r'LY_LIGNES0 = (\d+)',t)[1]); CH=json.loads(re.search(r'LY_CHEMINS = (\{.*?\});\n',t,re.S)[1]); n=(S0-l0)//10; s=l0+10.*np.arange(n,(F-l0)//10+1)
def LL(i,s):
    v=L(i,s); v=np.where((s>31100)&(s<31140),np.array([1.3,4.95,8.2,11.6,15.])[min(i,4)],v); v=np.where((s>31140)&(s<31150),L(i,np.full(s.shape,31152.)),v)
    return np.where(abs(s-31205)<1,L(i,np.full(s.shape,31204.5)),v)
for i in range(4): LI[i]=LI[i][:n]+[int(round(v*100)) for v in LL(i,s)]
LI[4]=LI[4][:n]+[int(round(v*100+340)) for v in LL(3,s)]
def enc(P):
    dd=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=[0]
    for i in range(1,len(P)-1):
        j=k[-1]; m=np.arange(j,i+2); w=((dd[m]-dd[j])/(dd[i+1]-dd[j]+1e-9))[:,None]
        if np.abs(P[m]-(P[j]*(1-w)+P[i+1]*w)).max()>.05 or dd[i+1]-dd[j]>30: k.append(i)
    k.append(len(P)-1); q=np.round(P[k]*100).astype(int); return [int(v) for v in np.vstack([q[:1],np.diff(q,axis=0)]).ravel()]
def lisse(P,pas=4.,sg=2.):
    dd=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=np.r_[True,np.diff(dd)>.05]; P=P[k];dd=dd[k]; u=np.linspace(0,dd[-1],int(dd[-1]/pas)+1); Q=np.c_[[np.interp(u,dd,P[:,j]) for j in range(3)]].T; return np.c_[gf(Q[:,0],sg,mode='nearest'),gf(Q[:,1],sg,mode='nearest'),gf(Q[:,2],sg,mode='nearest')]
def dec(P,e): tx,tz=np.gradient(P[:,0]),np.gradient(P[:,2]); h=np.hypot(tx,tz); return np.c_[P[:,0]-tz/h*e,P[:,1],P[:,2]+tx/h*e]
def caler(P,dy=2.):   # cote : LiDAR quand il est proche de la BD TOPO, sinon BD TOPO recalée
    v=val(SOLR,P[:,0],P[:,2]); e=v-P[:,1]; k=np.isfinite(e)&(abs(e)<dy); k&=abs(e-np.median(e[k]))<1.; P=P.copy(); P[:,1]+=np.interp(np.arange(len(P)),np.nonzero(k)[0],mf(e[k],7,mode='nearest')); P[:,1]=gf(P[:,1],2,mode='nearest'); return P
from terre9 import SF as SF0,bil as bil0,altitude
def ausol(P): P=P.copy(); P[:,1]=gf(mf(altitude(P[:,0],P[:,2]),7,mode='nearest'),2,mode='nearest'); return P
xyz=lambda p:np.c_[p[:,0],p[:,2],p[:,1]]
SNAP='cale' in sys.argv
def snap(P):
    if not SNAP: return P
    np.savez('/tmp/sn.npz',x=P[:,0],z=P[:,2],y=P[:,1]); r=subprocess.run(['python3','/home/claude/audit/cale2.py'],capture_output=True,text=True)
    if r.returncode: print('SNAP',r.stderr[-300:]); return P
    v=np.load('/tmp/sn2.npy'); print('calé',np.abs(v-P[:,1]).max().round(2)); P=P.copy(); P[:,1]=v; return P
# M6 vers le nord : du tunnel de Fourvière au viaduc, puis vers Écully
def face(a,b,e): s=np.arange(a,b-1,-4.); i=s.astype(int); l=gf(T['NI'][i]-e,3,mode='nearest'); x,z=monde(s,l); return np.c_[x,T['hN'][i],z]
p,_=suivre(6289,620,1); N=caler(lisse(xyz(p)))
for n_,e in(('F8',2.75),('F9',6.2)):
    a=face(33900,31736,e); b=dec(N,(e-4.5))[20:]; CH[n_]=enc(snap(lisse(np.r_[a,b],4.,3.)))
# boulevard qui entre dans le tunnel de la Duchère
p,_=suivre(6345,560,-1); E=ausol(lisse(xyz(p[::-1])))
for n_,e in(('F10',-1.75),('F11',1.75)):
    s_=np.arange(31100,30700,-4.); i=s_.astype(int); x,z=monde(s_,np.full(len(s_),-4.2-e)); CH[n_]=enc(snap(lisse(np.r_[dec(E,e)[:-3],np.c_[x,T['hN'][i],z]],4.,3.)))
# pont courbe B au-dessus de l'échangeur
def pont_ch(n,e):
    P,t_,Lg=PONTS[n]; return dec(np.asarray(P),e)
t=re.sub(r'LY_LIGNES = \[.*?\];\n',lambda m:'LY_LIGNES = '+js(LI)+';\n',t,flags=re.S); t=re.sub(r'LY_CHEMINS = \{.*?\};\n',lambda m:'LY_CHEMINS = '+js(CH)+';\n',t,flags=re.S); open(J+'lyon-files-data.js','w').write(net(t))
# ---- sortie 1 : vers la M6 nord (Paris), à droite
p,_=suivre(6307,520,1); C=xyz(p); u=np.r_[0,np.cumsum(np.hypot(np.diff(C[:,0]),np.diff(C[:,2])))]; C=C[u>62]; s_=np.array([31200.,31215,31230,31245,31262,31280,31295,31310,31322,31332,31341]); l_=np.array([6.2,6.2,6.1,6.1,6.1,6.3,6.8,7.6,8.4,9.6,11.3]); x,z=monde(s_,l_); PX=lisse(np.r_[np.c_[x,np.interp(s_,T['s'],T['hS']),z],C],3.,1.6)
def sl(x,z,a,b): s=np.arange(a,b); d_=np.hypot(G[1][s]-x,G[2][s]-z); i=s[d_.argmin()]; Xa,Za,tx,tz=frame(G,np.array([float(i)])); return float(i)+float((x-Xa[0])*tx[0]+(z-Za[0])*tz[0]),float(-(x-Xa[0])*tz[0]+(z-Za[0])*tx[0])
SL=np.array([sl(a[0],a[2],31150,31420) for a in PX]); m=np.arange(len(PX)); fin=np.argmax(SL[:,0]>31392) or len(PX); y=PX[:,1].copy(); hy=np.interp(SL[:,0],T['s'],T['hS']); lid=solx(PX[:,0],PX[:,2]); lid=mf(lid,5,mode='nearest'); w=np.clip((SL[:,0]-31334)/10,0,1); w[fin:]=1; PX[:,1]=gf(np.where(w<1,hy*(1-w)+lid*w,lid),1.5,mode='nearest'); PX=snap(PX)
S,Lt,Y=SL[:fin,0],SL[:fin,1],PX[:fin,1]; print('X22',[(round(a),round(b,1),round(float(c),1)) for a,b,c in zip(S[::4],Lt[::4],Y[::4])])
s=np.unique(np.r_[np.arange(31228,31391,6.),31390]); c=np.interp(s,S,Lt); yy=np.interp(s,S,Y); b=31333; dr=np.interp(s,(31228,31262,31290,31300,31320,31331),(7.75,7.75,8.,8.6,10.,11.9)); g=np.where(s<31322,L(1,s)+.1,np.maximum(L(1,s)+.1,c-2.0)); dd=np.where(s<b,dr,c+2.3)
E1=dict(nom='1 porte du Valvert, Paris',o=31228.,t=1.,n=31320.,b=float(b),fin=31362.,w=3.6,route='le périphérique',P=[[float(a),round(float(e),2),round(float(f),2),None if a<b-6 else round(float(h),2)] for a,e,f,h in zip(s,g,dd,yy)]); print(E1['P'][-14:])
t=open(O+'lyon-quai-data.js').read(); m=re.search(r'LY_SORTIES = (\[.*?\]);\n',t,re.S); SO=json.loads(m[1])[:22]+[E1]; open(J+'lyon-quai-data.js','w').write(net(t[:m.start(1)]+js(SO)+t[m.end(1):]))
# ---- branches : Tassin (à gauche), sortie 1, M6 qui arrive par la gauche
t=open(O+'lyon-branches-data.js').read(); BR=json.loads(t[t.index('= [')+2:t.rindex(']')+1]); BR=[b for b in BR if b['nom'] not in('X22','TA','M6')]
fl=lambda P:R([v for a in P[:,[0,2,1]] for v in a])
m=SL[:,0]>=31240; m[fin:]=True; BR.append(dict(nom='X22',k='part',n=1,s0=float(SL[m][0,0]),x=22,P=fl(PX[m])))
p,_=suivre(6312,620,1); C=xyz(p); u=np.r_[0,np.cumsum(np.hypot(np.diff(C[:,0]),np.diff(C[:,2])))]; C=C[u>84]; s_=np.arange(31170.,31208,6.); x,z=monde(s_,np.interp(s_,(31170,31204),(-1.9,-3.25))); TA=ausol(lisse(np.r_[np.c_[x,np.interp(s_,T['s'],T['hS']),z],C],3.,2.)); TA=snap(TA); BR.append(dict(nom='TA',k='part',n=2,s0=31170.,x=-1,P=fl(TA)))
p,_=suivre(6288,800,-1); C=caler(lisse(xyz(p[::-1])))[:-21]; s_=np.arange(31712.,31801,6.); x,z=monde(s_,np.interp(s_,(31712,31715,31738,31748,31758,31772),(-4.4,-3.9,.3,2.1,4.05,4.78))); M=lisse(np.r_[C,np.c_[x,np.interp(s_,T['s'],T['hS']),z]],4.,2.5); M=snap(M); BR.append(dict(nom='M6',k='arr',n=2,s0=31800.,x=-1,P=fl(M)))
print('M6 raccord',C[-1],x[0],z[0]); print('M6 fin',[sl(a[0],a[2],31700,31850) for a in M[-32::3]]); print('TA',[(round(v[0]),round(v[1],1)) for v in[sl(a[0],a[2],31150,31440) for a in TA[:60:6]]])
open(J+'lyon-branches-data.js','w').write(net(t[:t.index('= [')+2]+js(BR)+';\n'))
# ---- tabliers, crêtes, profil du sol sous les viaducs
q=np.arange(31100,33251,5); T['BL'][31704:31769]=np.interp(np.arange(31704,31769),(31704,31709,31715,31738,31748,31758,31768),(1.,-8.8,-8.1,-3.9,-2.1,-.2,.5)); cr={n:R(sol(q.astype(float),T[a][q]+e)) for n,a,e in(('R','BR',1.8),('L','NO',-3.4))}
PO={n:dict(P=R(np.asarray(P)[:, :].ravel()),t0=float(t_[0]),L=float(Lg)) for n,(P,t_,Lg) in PONTS.items()}
from terre9 import dans,SF as SF_,bil; solx1=lambda x,z:bil(SF_,np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float)))
import shapely,shapely.ops; from shapely.geometry import LineString
RS=[]
for f in json.load(open(D+'routes.json')):
    p=f['properties']; c=np.array(f['geometry']['coordinates'])
    if p['nature'] in('Sentier','Chemin','Escalier') or str(p['position_par_rapport_au_sol']) not in('0','-1') or p['cpx_numero']=='M6' or not(838500<c[0][0]<839400 and 6520300<c[0][1]<6521000): continue
    RS.append(LineString(np.c_[c[:,0]-841700,6516900-c[:,1]]).buffer(max(float(p['largeur_de_chaussee'] or 5),3.5)/2+.9))
ROUTES=shapely.ops.unary_union(RS)
libre=lambda x,z,r: not any(dans(ROUTES,np.array([[x+a]]),np.array([[z+b]]))[0,0] for a in(-r,0,r) for b in(-r,0,r))
PB={}; P_,t_,Lg=PONTS['B']; P_=np.asarray(P_)
gx=lambda t:[float(np.interp(t,t_,P_[:,j])) for j in range(3)]
der=-99
for t in np.arange(10,Lg-6,1.):
    x_,y_,z_=gx(t); dd=np.hypot(G[1][31200:31760]-x_,G[2][31200:31760]-z_).min()
    if t-der>=24 and libre(x_,z_,1.) and dd>7: PB[int(t)//2*2]=round(float(solx1(x_,z_)[0]),2); der=t
PV={}; der=0
for s_ in range(31762,31912):
    if s_-der<17: continue
    o_=[]
    for l in(-7.5,-2.,3.,8.5):
        x,z=monde(np.array([s_]),np.array([l])); dd=np.hypot(G[1][31125:31740]-x[0],G[2][31125:31740]-z[0]).min()
        if libre(x[0],z[0],1.2) and dd>5+abs(0): o_.append([l,round(float(solx1(x,z)[0]),2)])
    if len(o_)>=3: PV[s_]=o_; der=s_
print('piles',PB,PV)
v=np.arange(31750,32781,5); piles={n:R(sol(v.astype(float),np.full(len(v),float(l)))) for n,l in(('d',4.),('g',-5.))}
open(J+'lyon-valvert-data.js','w').write(net('// généré par tools/lyon/fourviere/export9.py : textures communes du tunnel, tabliers de Valvert, crêtes (tous les 5 m depuis 31100), sol sous les viaducs (depuis 31750)\n'+f'export const LV_RT = {js(al)};\nexport const LV_PONTS = {js(PO)};\nexport const LV_PILES = {js(dict(B=PB,V=PV))};\n'))
print({f:os.path.getsize(J+f) for f in('lyon-data.js','lyon-valvert-data.js')})
