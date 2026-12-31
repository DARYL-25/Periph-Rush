# prolonge les données de Lyon (axe, tables, arbres, chaussées, lignes, chemins d'en face, sorties, branches) de s 24900 à 31100
import re,json,os,shutil,numpy as np
from fosse import sol,T,G,D
from ortho import frame
from voies8 import L
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
J='/home/claude/periph-rush/js/'; O=D+'js80/'; os.makedirs(O,exist_ok=True)
for f in('lyon-data.js','lyon-files-data.js','lyon-quai-data.js','lyon-branches-data.js'):
    if not os.path.exists(O+f): shutil.copy(J+f,O+f)
F=31100; R=lambda a,n=2:[round(float(q),n)+0. for q in a]
net=lambda t:re.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',t); js=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)
def monde(s,l): X,Z,tx,tz=frame(G,np.asarray(s,float)); return X-tz*l,Z+tx*l
# ---- axe et tables
t=open(O+'lyon-data.js').read(); d={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',t)}
xz=d['LY_AXE'][:12440*2]; ax=np.arange(24880,F+22,2.); X,Z,_,_=frame(G,ax)
for a,b in zip(X,Z): xz+=[round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=4976; kk=k[n0:]; q=kk.astype(float); SR,NO=T['SR'][kk],T['NO'][kk]; op=lambda s:(s>28221)&(s<28421)|(s>29567)&(s<30000)
gr=np.median([sol(q,T['BR'][kk]+e) for e in(1.2,2.,2.8)],0); gl=np.median([sol(q,NO-e) for e in(3,4)],0); gr=np.where(op(q),gr,T['hS'][kk]+8); gl=np.where(op(q),gl,T['hN'][kk]+8)
bl=np.interp(q,(24880,24900,31100),(d['LY_TAB']['BL'][n0-1],.55,.55)); new=dict(hS=T['hS'][kk],hN=T['hN'][kk],NI=T['NI'][kk],NO=NO,SR=SR,gR=gr,gL=gl,BL=bl,BR=T['BR'][kk]); tb={}
for n,v in new.items(): print(n,round(d['LY_TAB'][n][n0]-v[0],2) if len(d['LY_TAB'][n])>n0 else '-',end=' '); tb[n]=d['LY_TAB'][n][:n0]+R(v)
# ---- arbres : ni sur les chaussées, ni sur les toits, ni au-dessus des tranchées
def libre(a):
    x,y,z=a[1:4]; s=a[0]; Xx,Zz,tx,tz=[float(v[0]) for v in frame(G,np.array([s]))]; l=(x-Xx)*-tz+(z-Zz)*tx; i=int(s); r=a[5]
    if 29985<s<30075 and 7<l<18.5: return False
    if s<28221 or 28421<s<29567 or s>30000: return min(abs(s-c) for c in(28221,28421,29567,30000))>r and (s>28421 or s<28221)
    if T['NO'][i]-1.8-r*.5<l<T['BR'][i]+.6+r*.5: return False
    if s<28421 and l>0 and l<T['BR'][i]+22 and y<T['hS'][i]+14: return False   # paroi rocheuse nue
    if 28312<s<28450 and l>0 and l<24: return False
    if 29640<s<30060 and 0<l<16: return False
    return True
A=[a for a in json.load(open(D+'arbres_pilote.json')) if libre(a)]; o=d['LY_ARBRES'][:]; o=[v for i in range(0,len(o),7) if o[i]<24900 for v in o[i:i+7]]; [o.extend(a) for a in sorted(A)]; print('\narbres',len(A))
# ---- chaussées : une texture commune pour les tunnels courants
nom=lambda c:str(251 if 251<=c<=280 or 286<=c<=293 else 302 if c>=302 else c); RT=d['LY_RT']; r0,r1=RT[0][:249],RT[1][:249]; al={}
for c in range(249,F//100):
    n=nom(c); j=json.load(open(D+f'rt/{n}.json')); r0.append(j[0]); r1.append(j[1]); 
    if n!=str(c): al[c]=int(n)
open(J+'lyon-data.js','w').write(net('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {js(xz)};',f'export const LY_TAB = {js(tb)};',f'export const LY_ARBRES = {js(o)};',f'export const LY_RT = {json.dumps([r0,r1])};'])+'\n'))
# ---- lignes et chaussées d'en face
t=open(O+'lyon-files-data.js').read(); LI=json.loads(re.search(r'LY_LIGNES = (\[.*?\]);\n',t,re.S)[1]); l0=int(re.search(r'LY_LIGNES0 = (\d+)',t)[1]); CH=json.loads(re.search(r'LY_CHEMINS = (\{.*?\});\n',t,re.S)[1]); s=np.arange(24900,F+1,10.); n=(24900-l0)//10
for i in range(4): LI[i]=LI[i][:n]+[int(round(v*100)) for v in L(i,s)]
LI[4]=LI[4][:n]+[int(round(v*100+340)) for v in L(3,s)]
def enc(P):
    dd=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=[0]
    for i in range(1,len(P)-1):
        j=k[-1]; m=np.arange(j,i+2); w=((dd[m]-dd[j])/(dd[i+1]-dd[j]+1e-9))[:,None]
        if np.abs(P[m]-(P[j]*(1-w)+P[i+1]*w)).max()>.05 or dd[i+1]-dd[j]>30: k.append(i)
    k.append(len(P)-1); q=np.round(P[k]*100).astype(int); return [int(v) for v in np.vstack([q[:1],np.diff(q,axis=0)]).ravel()]
def ch(a,b,e):
    s=np.arange(a,b-1,-4.); i=s.astype(int); l=gf(T['NI'][i]-e,4,mode='nearest'); X,Z=monde(s,l); return enc(np.c_[X,T['hN'][i],Z])
CH.update(F4=ch(28700,27900,2.75),F5=ch(28700,27900,6.25),F6=ch(30260,29200,2.65),F7=ch(30260,29200,6.1))
t=re.sub(r'LY_LIGNES = \[.*?\];\n',lambda m:'LY_LIGNES = '+js(LI)+';\n',t,flags=re.S); t=re.sub(r'LY_CHEMINS = \{.*?\};\n',lambda m:'LY_CHEMINS = '+js(CH)+';\n',t,flags=re.S); open(J+'lyon-files-data.js','w').write(net(t))
# ---- sorties : axe de la bretelle, cote lue sur le LiDAR
RA_=[(28222,10.5),(28260,10.2),(28280,10.6),(28300,11.8),(28312,12.7),(28340,15),(28360,17),(28380,18.3),(28400,19.3),(28416,18.8),(28426,16.4),(28434,12),(28440,6),(28446,-3),(28451,-13)]
RB_=[(29500,9.9),(29530,9.9),(29572,10.2),(29600,10.9),(29632,12.4),(29660,12.7),(29690,12.6),(29720,12.4),(29742,12.3),(29753,13.6),(29760,17.5),(29765,24),(29769,34)]
def chemin(P):
    p=np.array(P,float); X,Z=monde(p[:,0],p[:,1]); dd=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]; u=np.linspace(0,dd[-1],int(dd[-1]/4)+1); return PI(dd,X)(u),PI(dd,Z)(u),PI(dd,p[:,0])(u),PI(dd,p[:,1])(u)
def cote(S,Lt,x=None):
    y=np.median([sol(S,Lt+e) for e in(-1.4,-.7,0,.7,1.4)],0); return y
PR={}
for n,P,b in(('A',RA_,28308),('B',RB_,29638)):
    x,z,S,Lt=chemin(P); y=cote(S,Lt); h=T['hS'][S.astype(int)]; w=np.clip((S-b)/(8 if n=='A' else 19),0,1); y=mf(y,5,mode='nearest'); y=h*(1-w)+y*w; y=gf(y,1.5,mode='nearest'); PR[n]=(x,z,S,Lt,y); print(n,list(zip(S.round(0)[::4].tolist(),Lt.round(1)[::4].tolist(),(y).round(2)[::4].tolist(),h.round(2)[::4].tolist())))
def snap(x,z,y):
    import subprocess; np.savez('/tmp/sn.npz',x=x,z=z,y=y); r=subprocess.run(['python3','/home/claude/audit/cale2.py'],capture_output=True,text=True)
    if r.returncode: print('SNAP',r.stderr[-300:]); return y
    v=np.load('/tmp/sn2.npy'); print('calé',np.abs(v-y).max().round(2)); return v
if 'cale' in __import__('sys').argv:
    for n_ in PR: x,z,S,Lt,y=PR[n_]; PR[n_]=(x,z,S,Lt,snap(x,z,y))
def sortie(nom,n,o,ne,b,fin,smax,gauche,dr):
    x,z,S,Lt,y=PR[n]; s=np.unique(np.r_[np.arange(o,smax+.1,6),smax]); c=np.interp(s,S,Lt); yy=np.interp(s,S,y); l=np.where(s<b-14,gauche(s),np.maximum(gauche(s),c-1.95)); d_=np.where(s<b,np.maximum(np.minimum(dr(s),c+2.3),c+1.6),c+2.0)
    return dict(nom=nom,o=float(o),t=1.,n=float(ne),b=float(b),fin=float(fin),w=3.6,route='le périphérique',P=[[float(a),round(float(e),2),round(float(f),2),None if a<b-6 else round(float(g),2)] for a,e,f,g in zip(s,l,d_,yy)])
E1=sortie('3 porte de Rochecardon','A',28224,28286,28312,28362,28420,lambda s:L(2,s)+.2,lambda s:np.interp(s,(28224,28250,28290,28311),(11.2,11.8,13.6,14.8)))
E2=sortie('2 porte de Vaise','B',29500,29602,29637,29692,29750,lambda s:L(2,s)+.2,lambda s:np.interp(s,(29500,29530,29567,29600,29636),(9.8,11.3,11.6,12.8,14.5)))
t=open(O+'lyon-quai-data.js').read(); m=re.search(r'LY_SORTIES = (\[.*?\]);\n',t,re.S); SO=json.loads(m[1])[:20]+[E1,E2]; open(J+'lyon-quai-data.js','w').write(net(t[:m.start(1)]+js(SO)+t[m.end(1):]))
# ---- branches
t=open(O+'lyon-branches-data.js').read(); BR=json.loads(t[t.index('= [')+2:t.rindex(']')+1]); BR=[b for b in BR if b['nom'] not in('X20','X21','E18')]
for n,k,s0 in(('A','X20',28262.),('B','X21',29560.)):
    x,z,S,Lt,y=PR[n]; m=S>=s0; BR.append(dict(nom=k,k='part',n=1,s0=float(S[m][0]),x=20 if n=='A' else 21,P=R([v for a in zip(x[m],z[m],y[m]) for v in a])))
EN=[(29800,40),(29806,31),(29814,22.5),(29826,16.4),(29845,13.6),(29870,13.1),(29925,13.2),(29960,13.1),(29990,12.6),(30010,11.8),(30040,11.2),(30070,10.4),(30100,10.),(30130,9.8)]
x,z,S,Lt=chemin(EN); y=cote(S,Lt); h=T['hS'][S.astype(int)]; w=np.clip((S-29985)/20,0,1); y=mf(y,5,mode='nearest'); y=y*(1-w)+h*w; y=np.where(S>29973,np.interp(S,(29973,30000,30013,30035),(10.83,8.55,7.62,0)),y); y=np.where(S>30013,np.maximum(h,np.interp(S,(30013,30030),(7.62,7.55))),y); y=gf(y,1.,mode='nearest'); y=np.where(S<29960,snap(x,z,y),y) if 'cale' in __import__('sys').argv else y; PR['E']=(x,z,S,Lt,y); print('E',list(zip(S.round(0)[::5].tolist(),y.round(2)[::5].tolist(),h.round(2)[::5].tolist())))
BR.append(dict(nom='E18',k='arr',n=1,s0=30130.,x=-1,P=R([v for a in zip(x,z,y) for v in a]))); open(J+'lyon-branches-data.js','w').write(net(t[:t.index('= [')+2]+js(BR)+';\n'))
# ---- haies du terre-plein et cotes utiles au décor
H=[]; rg=np.random.default_rng(4)
H=[28236.,-1.6,round(float(T['hS'][28236]),2),.5]   # le terre-plein est nu : glissières et lames vertes
q=np.arange(28200,30101,5); yR=sol(q.astype(float),T['BR'][q]+1.6); yL=sol(q.astype(float),T['NO'][q]-3.2)
open(J+'lyon-caluire-data.js','w').write(net('// généré par tools/lyon/caluire/export8.py : textures communes des tunnels, haies du terre-plein, crêtes des tranchées (tous les 5 m depuis 28200)\n'+f'export const LK_RT = {js(al)};\nexport const LK_HAIES = {js(H)};\nexport const LK_CRETE = {js(dict(R=R(yR),L=R(yL)))};\n'))
print({f:os.path.getsize(J+f) for f in('lyon-data.js','lyon-caluire-data.js')})
