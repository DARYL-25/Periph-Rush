# axes BD TOPO : M7 puis A7, de La Mulatière au pont de Pierre-Bénite
import json,math,numpy as np
R=json.load(open('/home/claude/lyon2/routes.json'))
def chain(names,start,end,aide=None):
    S=[]
    for f in R:
        p=f['properties']; n=p['nom_collaboratif_gauche'] or ''
        if (n in names) or p['cpx_numero']=='A7' or (p['cpx_numero']=='M7' and n==''):
            c=[tuple(q) for q in f['geometry']['coordinates']]
            if p['sens_de_circulation']=='Sens inverse': c=c[::-1]
            S.append((c,p))
    cur=min((s for s in S if s[0][-1][1]>s[0][0][1]) if start[1]<end[1] else S,key=lambda s:math.dist(s[0][0][:2],start)); path=list(cur[0]); at=[(0,cur[1])]; used={id(cur)}
    while math.dist(path[-1][:2],end)>60:
        nx=[s for s in S if id(s) not in used and math.dist(s[0][0][:2],path[-1][:2])<1.5]
        if not nx: print('fin',path[-1]); break
        s=nx[0]; used.add(id(s)); at.append((len(path)-1,s[1])); path+=s[0][1:]
    P=np.array(path); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
    return P,d,[(float(d[i]),p['nombre_de_voies'],p['largeur_de_chaussee'],p['position_par_rapport_au_sol'],p['cpx_numero']) for i,p in at]
S=chain(['VOI METROPOLITAINE M7 DE LYON A MARSEILLE'],(841330.,6515560.),(843350.,6512150.)); N=chain(['VOI METROPOLITAINE M7 DE MARSEILLE A LYON'],(843500.,6512045.),(841272.,6515852.))
if __name__=='__main__':
    for n,(P,d,a) in (('sud',S),('nord',N)):
        print(n,len(P),d[-1],P[0],P[-1]); 
        for q in a: print('  ',round(q[0]),q[1:])
