from zone import *; from vue import pt; import time,sys
from zone import _g
def route():
    import pickle; G=pickle.load(open('/home/claude/lyon10/axeG.pkl','rb'))[0]; k=np.r_[35040:35793:10]; return np.c_[G[1][k],k*0,G[2][k]]
def rects(P,x0,z0,x1,z1):
    dx=np.maximum(np.maximum(x0-P[:,0],P[:,0]-x1),0);dz=np.maximum(np.maximum(z0-P[:,2],P[:,2]-z1),0); return np.hypot(dx,dz).min()
def bands():
    P=route(); o={3:[],2:[],1:[]}
    for t in index():
        d=rects(P,*t[1:])
        if d<900: o[3 if d<130 else 2 if d<420 else 1].append((t[0],d))
    return o,P
def region(n):
    r=n['boundingVolume']['region']; p=[_g.transform(math.degrees(a),math.degrees(b),0) for a in(r[0],r[2]) for b in(r[1],r[3])]; xs=[q[0]-X0 for q in p]; zs=[-(q[1]-Y0) for q in p]; return min(xs),min(zs),max(xs),max(zs)
def parts2(t,lvl,P,dmax):  # descend tant que la tuile est assez proche
    d=json.load(open(get(t+'/tileset.json'))); o=[]
    def w(n,l):
        D=rects(P,*region(n)); k=n.get('children',[]); L=3 if D<130 else 2 if D<420 else 1
        if l>=min(L,lvl) or not k: o.append((t+'/'+n['content']['uri'],l,D)); return
        for c in k: w(c,l+1)
    w(d['root'],0); return o
if __name__=='__main__':
    o,P=bands(); print({k:len(v) for k,v in o.items()}); T=[(t,3) for v in o.values() for t,_ in v]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda t:get(t[0]+'/tileset.json'),T))
    U=[u for t,l in dict.fromkeys(T) for u in parts2(t,l,P,900)]; U=[list(q) for q in {u[0]:u for u in U}.values()]; json.dump(U,open('/home/claude/lyon10/parts.json','w')); from collections import Counter; print(Counter(u[1] for u in U),flush=True)
    a=time.time(); 
    with ThreadPoolExecutor(8) as ex: 
        for i,_ in enumerate(ex.map(lambda u:get(u[0]),U)):
            if i%1000==0: print(i,round(time.time()-a),flush=True)
    print('fini')
