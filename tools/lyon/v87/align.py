# align.py : sous chaque pont, écart (repère monde) entre les lignes peintes et le prolongement lisse des lignes d'avant et d'après
import sys,re,json,numpy as np,cv2
sys.path[:0]=['/home/claude/l84','/home/claude/audit']
import marques as mq; mq.V84=1; from profil import axe
T=open('/home/claude/periph-rush/js/lyon-track.js').read(); PO=[(int(a),int(b)) for a,b in re.findall(r'\{ s0: (\d+), s1: (\d+) \}',re.search(r'LY_PONTS = (.*?);\n',T)[1])]
C={}
def im(c):
    if c not in C:
        if len(C)>12: C.clear()
        i,a,p=mq.bande(c) or (np.zeros((400,1000,3),np.uint8),-4.,.06); C[c]=(i.astype(np.float32).mean(2),a,p)
    return C[c]
def suivi(k,s0,s1,w=.75,pas=.5,e_=4):   # position peinte tous les 0,5 m (nan si pas de peinture)
    S=np.arange(s0,s1,pas); o=np.arange(-w-.4,w+.4,.02); R=np.full(len(S),np.nan); l0=mq.lig(k,S)
    for i,s in enumerate(S):
        q=s%35793; c=int(q//100); g,a,p=im(c); W=g.shape[1]; x=np.linspace((q-c*100)*W/100-e_,(q-c*100)*W/100+e_,7).clip(0,W-1)
        y=(l0[i]+o-a)/p; v=cv2.remap(g,np.repeat(x[None],len(y),0).astype(np.float32),np.repeat(y[:,None],7,1).astype(np.float32),cv2.INTER_LINEAR).mean(1); v=cv2.blur(v[:,None],(1,5))[:,0]; b=np.median(v); m=np.abs(o)<=w; e=np.where(m,v-b,0); j=e.argmax()
        if e[j]>24: z=np.abs(o-o[j])<.2; ww=(v[z]-b).clip(0); R[i]=l0[i]+(o[z]*ww).sum()/ww.sum()
    return S,R
def residu(k,s0,s1,d=28):
    S,L=suivi(k,s0-d,s1+d); P,D=axe(S%35793); N_=np.stack([-D[:,1],D[:,0]],1); W=P+N_*L[:,None]; m=(s0+s1)/2; Q,E=axe(np.array([m%35793])); u=((W-Q)@E[0]); v=(W-Q)@np.array([-E[0,1],E[0,0]]); ok=~np.isnan(L); ex=ok&((S<s0-1.)|(S>s1+1.))
    if (ex&(S<s0)).sum()<8 or (ex&(S>s1)).sum()<8: return None
    f=None
    for _ in range(3):
        f=np.polyfit(u[ex]/50,v[ex],3); r=v-np.polyval(f,u/50); ex&=np.abs(r)<max(.12,2.5*np.std(r[ex]))
        if (ex&(S<s0)).sum()<6 or (ex&(S>s1)).sum()<6: return None
    return S,r,ok,(S>=s0)&(S<=s1),np.std(r[ex])
if __name__=='__main__':
    for a,b in PO:
        if b-a>140: continue
        n=mq.voies((a+b)/2); o=[]
        for k in range(n+1):
            q=residu(k,a,b)
            if q is None: o.append('--'); continue
            S,r,ok,z,sd=q; g=ok&z
            o.append('%.2f(%.2f,%d%%)'%(np.abs(r[g]).max() if g.any() else 9,sd,100*g.sum()/max(1,z.sum())))
        print(a,b,' '.join(o))
