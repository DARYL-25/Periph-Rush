from flux import *
from visible import visi
def bd(P,L,arr=False):
    "prolonge P par le filaire (dans le sens de marche, ou à contre-courant)"
    e=P[-1] if not arr else P[0]; d=(P[-1]-P[-2])[[0,2]] if not arr else (P[0]-P[1])[[0,2]]; d=d/np.hypot(*d); return suites(np.nan_to_num(e),d,arr,L)
def soude(*A): P=np.concatenate(A); return fin(P)
def yb(P): P=P.copy(); m=np.isnan(P[:,1]); P[m,1]=zref(P[m]) if m.any() else 0; return P
def liss(P,w=2): return np.c_[gf(P[:,0],w,mode='nearest'),P[:,1],gf(P[:,2],w,mode='nearest')]
F={}
# A : 14600 -> 13890, trois files
a0=mo(14560,-30,110,[(398,2),(378,150),(358,260),(338,330),(300,400),(262,472),(222,548),(180,620)]); a1=mo(13950,-30,110,[(118,2),(206,131),(264,246),(321,356),(359,456),(378,556)])
V=bd(a0,900); v=min(V,key=lambda v:np.hypot(v[:,0]-a1[0,0],v[:,2]-a1[0,2]).min()); i=np.hypot(v[:,0]-a1[0,0],v[:,2]-a1[0,2]).argmin(); v=v[40:i-40:20]
A=liss(fin(yb(np.r_[a0,v,a1])),4)
A=A[np.hypot(A[:,0]-a0[0,0],A[:,2]-a0[0,2])>12]
# B/C : 10102 -> 9868, deux files
B=liss(fin(yb(np.r_[KA0['B'] if 0 else pickle.load(open('ka.pkl','rb'))['B'][1:],pickle.load(open('ka.pkl','rb'))['C'][2:]])),3)
nom=lambda P,o,a,b,na=14,nb=14: None
def lie(p,milieu,q,o):
    m=decal(milieu,o); return liss(fin(np.r_[p,m[6:-6],q]),4)
k0=lie(file(0,17890,14600),A,file(0,13880,10125),-3.3); k1=lie(file(1,17890,14600),A,file(1,13880,10125),0.); k2=lie(file(2,17890,14600),A,file(2,13880,10140),3.3)
b0=lie(k0,B,file(1,9850,7905),-1.7); b1=lie(k1,B,file(2,9850,7915),1.7)
# file 2 : sortie de gauche vers Lyon
x=mo(10050,10,110,[(332,18),(290,75),(235,122),(170,160),(100,190),(30,212)]); w=max(bd(x,420),key=len); F['F2']=liss(fin(yb(np.r_[k2,x,w[25::20]])),3)
# file 1 -> viaduc -> boucle -> A7 nord, file de droite
EA,_=dens(C['Q:EA'],2.); s_,l_=sl(EA[:,0],EA[:,2]); F['F0']=liss(fin(np.r_[b0,EA[int(np.argmin(np.hypot(EA[:,0]-b0[-1,0],EA[:,2]-b0[-1,2])))+12:-1],file(2,7222,2)]),2)
# file 2 -> second viaduc -> A7 sud
z=np.r_[mo(7850,-20,80,[(340,160),(334,250),(325,400),(322,480)]),mo(7700,-60,110,[(416,60),(412,130),(403,185),(372,290),(342,400),(312,500),(275,600)])]; w=max(bd(z,450),key=len); F['F1']=liss(fin(yb(np.r_[b1,z,w[25::20]])),3)
# A7 nord depuis le sud : files de gauche et du milieu
u=mo(7250,-20,110,[(331,0),(333,100),(338,200)]); w=max(bd(u,520,True),key=len); U=fin(yb(np.r_[w[25::20][::-1],u]))
F['G0']=liss(fin(np.r_[decal(U,-1.7),file(0,7245,2)]),3); F['G1']=liss(fin(np.r_[decal(U,1.7),file(1,7245,2)]),3)
pickle.dump(F,open('flux1.pkl','wb')); D={}
for n,P in F.items():
    r=recale(P,M,rappel=.5,bas=3.,haut=5.)[0]; D['Q:'+n]=r; a=bilan(r,M,260); O,v=a[1],a[4]; print(n,int(dens(r,2.)[1][-1]),'hors',int((O[v,0]>0).sum()),'haut',int((np.abs(O[v,1])>.35).sum()),'mur',int((O[v,2]>0).sum()),flush=True)
pickle.dump(D,open('flux.pkl','wb'))
