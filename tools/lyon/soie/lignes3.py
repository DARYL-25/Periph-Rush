from lignes import *; import pickle
from scipy.ndimage import median_filter
G,_=pickle.load(open('/home/claude/lyon6/axeG.pkl','rb')); AX['G']=G; L=6700; A=3150
if __name__=='__main__':
    SL=ligne('G',A,L,[(A,1.3),(L,1.3)],.7)
    NI=ligne('G',A,L,[(A,-1.1),(4100,-1.3),(4300,-1.5),(4900,-1.7),(4950,-2.4),(5050,-3.5),(5200,-4.2),(5450,-4.5),(5800,-4.5),(5950,-4.3),(6060,-3.7),(6200,-3.1),(6440,-2.4),(L,-2.6)],1.)
    NO=ligne('G',A,L,[(A,-11.5),(4800,-11.4),(4940,-12),(5000,-14),(5035,-16),(5060,-17),(5110,-18),(5125,-14.2),(5400,-14.4),(5480,-14.4),(5650,-14.5),(5810,-14.6),(5960,-14.2),(6200,-13.8),(6400,-13.7),(L,-14)],1.3)
    SR=ligne('G',A,L,[(A,11.3),(5900,11.3),(6200,11.5),(L,11.5)],1.0)
    pickle.dump((SL,NI,NO,SR),open('/home/claude/lyon6/bords.pkl','wb'))
    for n,q in zip(('SL','NI','NO','SR'),(SL,NI,NO,SR)): print(n,[(int(a),round(float(b),1)) for a,b in zip(q[0][::100],median_filter(q[1],15)[::100])])
