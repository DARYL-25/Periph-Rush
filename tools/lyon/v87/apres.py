import sys; sys.path[:0]=['/home/claude/audit']
from align import *; import glob,os
mq.V87=1; L=np.load('/home/claude/audit/peint0.npy')
for f in glob.glob('/home/claude/l87/out/r*.png'):
    c=int(os.path.basename(f)[1:-4])
    for k in range(5): r=suivi(k,c*100,min(c*100+100,35793))[1]; L[k,c*200:c*200+len(r)]=r
np.save('/home/claude/audit/peint.npy',L)
