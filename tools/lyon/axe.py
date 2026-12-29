import json,math,numpy as np
R=json.load(open('/home/claude/lyon/routes.json'))
def chain(names,start,end):
    S=[]
    for f in R:
        n=f['properties']['nom_collaboratif_gauche'] or ''
        p=f['properties']
        ok=any(n==k for k in names) or (p['cpx_numero'] in('M6','M7') and n=='')
        if ok:
            c=[tuple(q) for q in f['geometry']['coordinates']]
            if p['sens_de_circulation']=='Sens inverse': c=c[::-1]
            S.append((c,p))
    cur=min(S,key=lambda s:math.dist(s[0][0][:2],start)); path=list(cur[0]); at=[(0,cur[1])]; used={id(cur)}
    while math.dist(path[-1][:2],end)>8:
        nx=[s for s in S if id(s) not in used and math.dist(s[0][0][:2],path[-1][:2])<1.5]
        if not nx: print('fin',path[-1]); break
        s=nx[0]; used.add(id(s)); at.append((len(path)-1,s[1])); path+=s[0][1:]
    P=np.array(path); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
    return P,d,[(float(d[i]),p['nombre_de_voies'],p['largeur_de_chaussee'],p['position_par_rapport_au_sol'],p['cpx_numero']) for i,p in at]
SUD=['VOI METROPOLITAINE M6 DE PARIS A LYON','VOI METROPOLITAINE M7 DE LYON A MARSEILLE']
NORD=['VOI METROPOLITAINE M7 DE MARSEILLE A LYON','VOI METROPOLITAINE M6 DE LYON A PARIS']
S=chain(SUD,(839905.0,6519992.1),(841428.7,6515005.2)); N=chain(NORD,(841442.3,6515005.5),(839821.4,6520072.7))
if __name__=='__main__':
    for n,(P,d,a) in (('sud',S),('nord',N)):
        print(n,len(P),d[-1]); 
        for q in a: print('  ',round(q[0]),q[1:])
