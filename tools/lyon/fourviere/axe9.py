# axe : bord gauche (ligne de rive) − 1,3 m, lu sur l'orthophoto ; tracé BD TOPO dans les tunnels
from lignes import *; import pickle,sys
from scipy.ndimage import median_filter,gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator as PI
O=24104   # s provisoire = d + O
PR=[(31156,-4.6),(31225,-4.1),None,(31262,-3.3),(31300,-2.7),(31335,-2.2),None,(31450,-3.8),(31520,-3.9),(31575,-4.4),(31610,-4.9),(31640,-4.6),(31665,-3.4),(31690,-3.),None,(31762,-3.7),(31950,-3.6),None,(32098,-3.6),(32755,-3.6),(32900,-3.),(32960,-2.6),(33050,-3.),(33110,-3.5),(33188,-3.1),None,(35052,-3.8),(35522,-3.6)]
FIX=[(31100,-4.1),(31128,-4.15),(31140,-4.4),(31345,-2.05),(31365,-2.2),(31400,-2.2),(31425,-2.7),(31715,-2.9),(31740,-3.3),(31975,-3.6),(32085,-3.6),(33215,-3.2),(33300,-3.5),(35000,-3.7),(35540,-3.6),(35760,-3.6)]
if __name__=='__main__':
    grp=[[]]; [grp.append([]) if q is None else grp[-1].append(q) for q in PR]; LA=[]; S_=[];L_=[]
    for g in grp:
        s,l,r=ligne('S',int(g[0][0]-O),int(g[-1][0]-O),[(a-O,b) for a,b in g],1.0); print(g[0][0],g[-1][0],np.percentile(r,[5,25,50]),np.abs(l-np.interp(s,[q[0]-O for q in g],[q[1] for q in g])).max()); LA.append((s,l,r)); f=gf(median_filter(l,25,mode='nearest'),7,mode='nearest'); S_+=list(s[::8]+O);L_+=list(f[::8])
    S_+=[q[0] for q in FIX]; L_+=[q[1] for q in FIX]; o=np.argsort(S_); a=np.array(S_,float)[o]; b=np.array(L_)[o]; a,u=np.unique(a,return_index=True); b=b[u]
    G0=pickle.load(open('/home/claude/lyon8/axeG.pkl','rb'))[0]; K=30940; q=np.arange(31060,35779.)-O; lat=PI(a-O,b)(q)-1.3; X,Z,tx,tz=frame('S',q); x=X-tz*lat;z=Z+tx*lat
    # du tunnel de la Duchère (axe v81) au portail, dans la partie couverte
    n=60; t=np.linspace(0,1,n+2)[1:-1]; p0=np.array([G0[1][K-1],G0[2][K-1]]); v0=p0-[G0[1][K-11],G0[2][K-11]]; p1=np.array([x[0],z[0]]); v1=np.array([x[10],z[10]])-p1; D_=np.hypot(*(p1-p0)); v0*=D_/np.hypot(*v0); v1*=D_/np.hypot(*v1); h=lambda t:(2*t**3-3*t**2+1)[:,None]*p0+(t**3-2*t**2+t)[:,None]*v0+(-2*t**3+3*t**2)[:,None]*p1+(t**3-t**2)[:,None]*v1; J=h(t)
    # fin : raccord exact au départ (s=0 du jeu)
    e=np.hypot(x-G0[1][0],z-G0[2][0]); j=e.argmin(); print('écart au départ',e[j],j+31060)
    d0=np.array([G0[1][0]-x[j],G0[2][0]-z[j]]); w=np.clip((np.arange(len(x))-(j-120))/120,0,1); w=w*w*(3-2*w); x=(x+d0[0]*w)[:j+1]; z=(z+d0[1]*w)[:j+1]
    ext=30; a_=np.r_[G0[1][:K],J[:,0],x,G0[1][1:ext]]; b_=np.r_[G0[2][:K],J[:,1],z,G0[2][1:ext]]
    c=np.r_[0,np.cumsum(np.hypot(np.diff(a_[K-60:]),np.diff(b_[K-60:])))]; T_=np.arange(0,c[-1],1.); A=np.interp(T_,c,a_[K-60:]); B=np.interp(T_,c,b_[K-60:])
    # lissage : doux dans l'anneau et les boucles serrées
    sg=5; A2=gf(A,sg,mode='nearest'); B2=gf(B,sg,mode='nearest'); w=np.clip((np.arange(len(A))-20)/20,0,1)*np.clip((len(A)-45-np.arange(len(A)))/20,0,1); A=A*(1-w)+A2*w; B=B*(1-w)+B2*w
    c=np.r_[0,np.cumsum(np.hypot(np.diff(A),np.diff(B)))]; T_=np.arange(0,c[-1],1.); A=np.interp(T_,c,A);B=np.interp(T_,c,B); xx=np.r_[G0[1][:K-60],A]; zz=np.r_[G0[2][:K-60],B]
    L0=np.hypot(xx[31500:]-G0[1][0],zz[31500:]-G0[2][0]).argmin()+31500; print('longueur de la boucle',L0,np.hypot(xx[L0]-G0[1][0],zz[L0]-G0[2][0]))
    G=(np.arange(len(xx),dtype=float),xx,zz); pickle.dump((G,None),open('/home/claude/lyon9/axeG.pkl','wb'))
    th=np.unwrap(np.arctan2(np.gradient(zz),np.gradient(xx))); k=np.abs(np.gradient(gf(th,4)))
    for a,b in((30800,31150),(31150,31350),(31350,31440),(31440,31500),(31500,31720),(31720,33200),(33200,35050),(35050,35778)): i=k[a:b].argmax(); print(a,b,'rayon mini',round(1/k[a+i],1),'à',a+i)
