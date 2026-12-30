from bake import *
B=pickle.load(open('/home/claude/lyon3/branches.pkl','rb')); o=[]
for b in B: o.append(dict(nom=b['nom'],k=b['k'],n=b['n'],s0=round(float(b['s0']),1),x=b.get('x',-1),P=[round(float(v),2) for v in b['P'].ravel()]))
open('/home/claude/periph-rush/js/lyon-branches-data.js','w').write('// généré par tools/lyon/est/branches_js.py : trajectoires réelles des bretelles et des autres branches (x, z, cote)\nexport const LY_BRANCHES = '+json.dumps(o,separators=(',',':'))+';\n')
