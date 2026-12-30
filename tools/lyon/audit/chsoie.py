import json,sys,numpy as np
from monde import *
M=charge(178,210)
J='/home/claude/periph-rush/js/lyon-branches-data.js'; s=open(J).read(); L=json.loads(s[s.index('= [')+2:s.rindex(']')+1])
for b in L:
    if b['nom'] in('X14','X15','X16','E13','E14'):
        P=np.array(b['P']).reshape(-1,3); print(b['nom'],len(P)); S_,La=sl(P[:,0],P[:,1])
        for i in range(0,len(P),2 if b['nom']!='E14' else 5):
            x,z,y=P[i]; print(int(S_[i]),round(float(La[i]),1),y,end=' | ')
        print()
