import sys; sys.path.insert(0,'/home/claude/lysrc')
import jeu,cv2,numpy as np
S=[float(a) for a in sys.argv[1].split(',')]; kw=eval('dict('+(sys.argv[2] if len(sys.argv)>2 else '')+')')
kw.setdefault('st',25); jeu.run(S,**kw)
I=[cv2.imread(f'/tmp/j{k}.png') for k in range(len(S))]
if len(I)%2: I.append(I[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),[1,88])
