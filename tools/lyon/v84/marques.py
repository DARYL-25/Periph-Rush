# contrôle des marquages : présence de peinture le long de chaque ligne sur tout le tour
import cv2,json,re,os,glob,numpy as np
J='/home/claude/periph-rush/js/'; t=open(J+'lyon-files-data.js').read(); LI=np.array(json.loads(re.search(r'LY_LIGNES = (\[.*?\]);\n',t,re.S)[1]))/100.; TB=json.loads(re.search(r'LY_TAB = (.*?);\n',open(J+'lyon-data.js').read())[1]); RT=json.loads(re.search(r'LY_RT = (.*?);\n',open(J+'lyon-data.js').read())[1])
v=re.search(r'const VOIES = (\[.*?\]\]);',open(J+'lyon-track.js').read())[1]; VO=json.loads(v)
def voies(s): 
    n=2
    for a,l in VO:
        if s>=a: n=l
    return n
V84=0
def src(c):
    n=f'/home/claude/l84/out/r{c}.png'
    if V84 and os.path.exists(n): return n
    f=[p for p in glob.glob(f'/home/claude/lyon*/out/r{c}.png')] or [p for p in glob.glob(f'/home/claude/lyon*/rt/{c}.png')]; return max(f,key=os.path.getmtime) if f else None
def lig(k,s): return np.interp(s,5+10*np.arange(LI.shape[1]),LI[k])
def bande(c):
    f=src(c); 
    if not f: return None
    im=cv2.imread(f); a,H=RT[0][c],RT[1][c]; h=im.shape[0]; return im,a,H*.06/h
if __name__=='__main__':
    R=[]
    for c in range(358):
        b=bande(c)
        if b is None: continue
        im,a,p=b; g=im.astype(np.float32).mean(2); W=im.shape[1]; s=c*100+(np.arange(W)+.5)*100/W; n=voies(c*100+50)
        def pr(l,w=.45):
            o=np.arange(-w-.5,w+.5,.05); Y=((l[None]+o[:,None]-a)/p).astype(np.float32); X=np.repeat(np.arange(W,dtype=np.float32)[None],len(o),0); q=cv2.remap(g,X,Y,cv2.INTER_LINEAR); m=np.abs(o)<=w; return cv2.blur(q[m],(1,3)).max(0)-np.median(q,0)
        for k in range(5):
            l=lig(k,s); d=pr(l)>28
            for i in range(10): R.append((c*100+i*10,k,d[int(i*W/10):int((i+1)*W/10)].mean()))
    R=np.array(R); np.save('marques.npy',R)
    for k in(0,1,2,3):
        q=R[R[:,1]==k]; out=[]
        for s_,_,f in q:
            n=voies(s_+5)
            if k>n: continue
            i=(np.abs(q[:,0]-s_)<=(5 if k in(0,n) else 15)); m=q[i,2].mean()
            if m<(.35 if k in(0,n) else .07): out.append(int(s_))
        z=[]
        for s_ in out:
            if z and s_-z[-1][1]<=20: z[-1][1]=s_
            else: z.append([s_,s_])
        print('ligne',k,[(a,b+10) for a,b in z if b-a>=0])
