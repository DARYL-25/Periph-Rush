from passe1 import *; from ortho import AX,frame
s=G[0]; P='/home/claude/periph-rush/'
R=lambda a,n=2:[round(float(q),n) for q in a]
ax=np.arange(0,3301,2.); X=np.interp(ax,s,G[1]);Z=np.interp(ax,s,G[2]); k=np.arange(0,3301,5)
xz=[];[xz.extend((round(float(a),2),round(float(b),2))) for a,b in zip(X,Z)]
A=json.load(open(D+'arbres_pilote.json')); fl=[v+0.0 if v else 0 for o in A for v in o]  # -0.0 interdit (pack-data)
sg=[]  # niveau du terrain à droite / à gauche de la plateforme
def lig(l): X,Z,tx,tz=frame(G,np.minimum(k,3299).astype(float)); return sol(X-tz*l,Z+tx*l)
SR=T['SR'][k];NO=T['NO'][k]
gr=np.median([lig(SR+q) for q in(3.2,4.2,5.2)],0); gl=np.median([lig(NO-q) for q in(3,4)],0)
RT=[json.load(open(D+f'rt/{c}.json'))[0] for c in range(33)]; RH=[json.load(open(D+f'rt/{c}.json'))[1] for c in range(33)]
o=['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',
 f'export const LY_AXE = {json.dumps(xz)};',f'export const LY_TAB = {json.dumps(dict(hS=R(T["hS"][k]),hN=R(T["hN"][k]),NI=R(T["NI"][k]),NO=R(NO),SR=R(SR),gR=R(gr),gL=R(gl)))};',
 f'export const LY_ARBRES = {json.dumps(fl)};',f'export const LY_RT = {json.dumps([RT,RH])};']
open(P+'js/lyon-data.js','w').write('\n'.join(o)+'\n'); print(os.path.getsize(P+'js/lyon-data.js'))
