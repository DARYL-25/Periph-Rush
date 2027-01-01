# zo.py s date azoff fov [out] ... : détail HD ; args "s:date:az:fov" …
import sys,re,os; OUT=os.environ.get('OUT','/tmp/zo.jpg'),os; OUT=os.environ.get('OUT',OUT),os; OUT=os.environ.get('OUT',OUT),os; OUT=os.environ.get('OUT',OUT)
src=open('/home/claude/l88/ph.py').read().split("S=[]")[0]; LL=[a.split(':') for a in sys.argv[1:]]
ss=[float(a[0]) for a in LL]; sys.argv=['x',str(min(ss)-30),str(max(ss)+40),'40']; exec(src)
M=[]
def dl(u):
    for _ in range(5):
        b=subprocess.run(['curl','-s','-m','120','-L',u],capture_output=True).stdout
        if len(b)>20000: return b
for s,dt,az,fv in LL:
    c=[o for o in O if o[4].startswith(dt) and -4<o[1]<26]
    if not c: continue
    o=min(c,key=lambda o:abs(o[0]-float(s))); b=dl(o[6]); i=cv2.imdecode(np.frombuffer(b,np.uint8),1); H,W=i.shape[:2]
    c=int(W/2+(-(o[2]+(180 if o[4]=='2026-08-18' else 0))+float(az))/360*W)%W; i=np.roll(i,W//2-c,1); w=int(W*float(fv)/360); y=int(H*.5); i=i[y-int(w*.48):y+int(w*.22),W//2-w//2:W//2+w//2]; i=cv2.resize(i,(900,630),interpolation=cv2.INTER_CUBIC); cv2.putText(i,'%d %s az%s'%(o[0],o[4],az),(8,28),0,.9,(0,0,255),2); M.append(i)
while len(M)%2: M.append(M[0]*0)
cv2.imwrite(OUT,np.vstack([np.hstack(M[k:k+2]) for k in range(0,len(M),2)]),[1,85])
