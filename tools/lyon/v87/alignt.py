import sys; sys.path[:0]=['/home/claude/audit']
from align import *
import pickle
L=[]
for k in range(5):
    R=[]
    for c in range(358):
        R.append(suivi(k,c*100,min(c*100+100,35793))[1]); 
    L.append(np.concatenate(R))
L=np.array(L); np.save('/home/claude/audit/peint.npy',L)
