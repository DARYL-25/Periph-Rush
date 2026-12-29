from fac2 import *
from collections import Counter
for a in range(340,1660,40): print(a,dict(Counter((o['col'][:4],round(o['l']/4)*4) for o in R if a<=o['s']<a+40 and 0<o['l']<34 and o['fov']==360 and 'ovh' in o['hd']+'')))
