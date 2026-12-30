from chemins import *
import collections
from scipy.spatial import cKDTree
def routes():
    P=[];W=[]
    vu=set()
    for d_ in('lyon2','lyon5'):
        for f in json.load(open(f'/home/claude/{d_}/routes.json')):
            p=f['properties']
            if p['cleabs'] in vu or p['nature'] in('Sentier','Chemin','Piste cyclable','Escalier'): continue
            vu.add(p['cleabs']); c=np.array(f['geometry']['coordinates'],float); c=np.c_[c[:,0]-841700,6516900-c[:,1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; t=np.arange(0,d[-1]+1,1.5); q=np.c_[np.interp(t,d,c[:,0]),np.interp(t,d,c[:,1])]; P.append(q); W.append(np.full(len(q),max(4,p.get('largeur_de_chaussee') or 5)))
    return cKDTree(np.concatenate(P)),np.concatenate(W)
if __name__=='__main__':
    M=charge(); KR,WR=routes(); C=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'chemins1.pkl','rb')); L=[]
    for n,P in C.items():
        Q,O,s,l,v=bilan(P,M,200); dr,i=KR.query(Q[:,[0,2]]); vrai=dr<WR[i]/2+1.5
        for nom,b in(('HORSROUTE',(O[:,0]>0)&~vrai),('HAUT',np.abs(O[:,1])>.3),('MUR',O[:,2]>0)):
            i=np.flatnonzero(b&v); 
            if len(i)<2: continue
            for g in np.split(i,np.flatnonzero(np.diff(i)>4)+1):
                if len(g)>=2: m=g[len(g)//2]; print(n,nom,'u',g[0]*2,g[-1]*2,'s',int(s[m]),'l',int(l[m]),'max',round(float(np.abs(O[g,1]).max()),1) if nom=='HAUT' else collections.Counter(O[g,2].astype(int).tolist()) if nom=='MUR' else round(float(dr[g].max()),1)); L.append((n,int(m)))
    pickle.dump(L,open('reste.pkl','wb'))
