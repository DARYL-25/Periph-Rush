# voies ferrées réelles (BD TOPO IGN, Licence Ouverte) → js/lyon-rails-data.js : axe lissé tous les 5 m, hauteur posée sur le décor
import json,numpy as np,re,scipy.ndimage as nd
R=json.load(open('chaines.json')); A=np.array(json.load(open('ax.json')))
SD={};k=None
for l in open('sonde.txt'):
    if not l.startswith('  '): a=l.split(); k=(a[0],int(a[1])); SD[k]=[]; continue
    m=re.match(r'\s+(-?\d+) (-?\d+) (-?\d+) (\S+) \[(.*)\]',l); d,x,z,y=map(float,m.groups()[:4]); H=[float(v) for v in m.group(5).split(',') if v.strip()]; SD[k].append((d,y,H))
def W(s,l): f=s/5;i=int(f);t=f-i; q=A[i]*(1-t)+A[i+1]*t; return q[0]-q[4]*l,q[1]+q[3]*l,q[2]
def lisse(P,pas=5,sg=5):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; q=np.arange(0,d[-1],pas); X=np.c_[[np.interp(q,d,P[:,i]) for i in range(3)]].T
    n=len(X); pad=np.pad(X,((20,20),(0,0)),mode='reflect',reflect_type='odd'); return nd.gaussian_filter1d(pad,sg,axis=0)[20:20+n]
def chaine(n,d0,d1,cle,tol=1.6,leve=.25,fixe=()):
    P=np.array(R[n]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; q=np.arange(d0,d1,5.); X=np.c_[np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1]),np.interp(q,d,P[:,2])-165]
    D=[];E=[]
    for c in cle:
        for dd,y,H in SD[c]:
            h=[v for v in H if abs(v-y)<tol]
            if h: D.append(dd);E.append(max(h)+leve-y)
    D=np.array(D);E=np.array(E);o=D.argsort(); E=nd.median_filter(E[o],7,mode='nearest') if len(E) else E; off=np.interp(q,D[o],E) if len(E) else 0*q+.3; X[:,2]+=off
    for a,b,v in fixe: X[(q>=a)&(q<=b),2]=v
    return lisse(X,5,4)
O={}
O['perrache']=dict(s=310,v=17,ecart=2.0,P=chaine('perrache',1180,2330,[('perrache',300)],fixe=[(1750,1950,8.66)]))
O['mulatiere']=dict(s=2241,v=22,ecart=1.9,P=chaine('perrache',3300,5400,[('perrache',2250)],fixe=[(4645,4830,5.5)]))
def recale(P,C):   # recale l'axe sur des points connus du pont
    d=np.arange(len(P))*5.; t=np.gradient(P[:,[0,2]] if 0 else P[:,:2],axis=0); t/=np.hypot(*t.T)[:,None]; D=[];E=[]
    for c in C: i=np.hypot(P[:,0]-c[0],P[:,1]-c[1]).argmin(); v=np.subtract(c,P[i,:2]); D.append(d[i]);E.append(-t[i,1]*v[0]+t[i,0]*v[1])
    o=np.argsort(D); D=np.array(D)[o];E=np.array(E)[o]; e=np.interp(d,np.r_[D[0]-120,D,D[-1]+120],np.r_[0,E,0]); P[:,0]+=-t[:,1]*e; P[:,1]+=t[:,0]*e; return P
O['mulatiere']['P']=recale(O['mulatiere']['P'],[(-474.2,547.4),(-565.56,712.2)]); O['mulatiere']['ecart']=2.2
O['clair']=dict(s=24470,v=25,ecart=2.0,P=chaine('clair',0,1770,[('clair',24450)]))
# sous la D383 : les voies modélisées (v78), prolongées par la BD TOPO
def raccord(n,rails,cle):
    P=chaine(n,600,3300 if n=='plm' else 3800,[cle],leve=.3); M=[]
    for s,l in rails: x,z,_=W(s,l); i=np.hypot(P[:,0]-x,P[:,1]-z).argmin(); M.append((x,z,i))
    if M[0][2]>M[-1][2]: M=M[::-1]
    i0,i1=M[0][2],M[-1][2]; y=P[:,2]; mid=[(x,z,y[i]) for x,z,i in M]; dz=lambda m,i: (m[0]-P[i,0],m[1]-P[i,1])
    a,b=dz(M[0],i0),dz(M[-1],i1); Q=P.copy(); n0=60
    for j in range(max(0,i0-n0),i0): f=(j-i0+n0)/n0; f=f*f*(3-2*f); Q[j,0]+=a[0]*f;Q[j,1]+=a[1]*f
    for j in range(i1+1,min(len(Q),i1+n0)): f=1-(j-i1)/n0; f=f*f*(3-2*f); Q[j,0]+=b[0]*f;Q[j,1]+=b[1]*f
    return lisse(list(map(tuple,Q[:i0]))+mid+list(map(tuple,Q[i1+1:])),5,5)
RL=[[(10516.8,-60),(10517.2,5),(10520.2,50),(10522.8,92)],[(10521.4,-60),(10521.8,5),(10524.8,50),(10527.4,92)],[(10672,-24),(10703,-7),(10719,6.5),(10731,16.3),(10767,46),(10798,72)]]
O['plm1']=dict(s=10518,v=36,ecart=0,P=raccord('plm',RL[0],('plm',10500))); O['plm2']=dict(s=10523,v=36,ecart=0,inv=1,P=raccord('plm',RL[1],('plm',10500)))
O['grenoble']=dict(s=10715,v=26,ecart=0,P=raccord('grenoble',RL[2],('grenoble',10735)))
T=[]
for n,o in O.items():
    P=o['P']; h=np.degrees(np.unwrap(np.arctan2(np.diff(P[:,0]),np.diff(P[:,1])))); D=np.hypot(A[:,None,0]-P[None,:,0],A[:,None,1]-P[None,:,1]); i,j=np.unravel_index(D[max(0,o['s']//5-40):o['s']//5+40].argmin(),(len(D[max(0,o['s']//5-40):o['s']//5+40]),len(P))); i+=max(0,o['s']//5-40)
    print(n,len(P)*5,'m ; croise s',i*5,'à d',j*5,'y rail',P[j,2].round(2),'route',A[i,2],'; virage max /5 m',abs(np.diff(h)).max().round(2),'pente max %',(abs(np.diff(P[:,2])).max()/5*100).round(1),'y',P[:,2].min().round(1),P[:,2].max().round(1))
    T.append("{ nom: '%s', s: %d, d: %d, v: %d, ecart: %s, inv: %d, P: [%s] }"%(n,i*5,j*5,o['v'],o['ecart'],o.get('inv',0),','.join('%.1f,%.2f,%.1f'%(p[0],p[2],p[1]) for p in P)))
open('/home/claude/periph-rush/js/lyon-rails-data.js','w').write("// v88 : axes des voies ferrées proches du périphérique (BD TOPO IGN, Licence Ouverte), un point tous les 5 m : x, y du rail, z. Généré par tools/lyon/v88/bake88.py\nexport const LY_RAILS = [\n"+',\n'.join(T)+"\n];\n")
