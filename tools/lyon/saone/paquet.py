import subprocess,os,cv2,glob,json,sys,re
D='/home/claude/lyon10/';O=D+'out/';A='/home/claude/periph-rush/assets/lyon/'
for c in range(350,358):
    f=D+f'rt/{c}.png'; g=O+f'r{c}.png'
    if not os.path.exists(g) or os.path.getmtime(g)<os.path.getmtime(f): cv2.imwrite(g,cv2.resize(cv2.imread(f),(2048,512),interpolation=cv2.INTER_AREA if 0 else cv2.INTER_CUBIC))
K=[];M=[]
for p in glob.glob(O+'*.png'):
    if os.path.basename(p)[0]=='v': continue
    n=os.path.basename(p)[:-4]; k=A+n+'.ktx2'
    if not os.path.exists(k) or os.path.getmtime(k)<os.path.getmtime(p): K.append((p,k))
    b=O+n+'.bin'; m=A+n+'.mo'
    if os.path.exists(b) and (not os.path.exists(m) or os.path.getmtime(m)<os.path.getmtime(b)): M+=[b,m]
if M: subprocess.run(['node','pack.mjs']+M,cwd='/tmp/k',check=True,stdout=subprocess.DEVNULL)
print(len(K),'textures')
def go(x): 
    q={'r':235,'b':190,'s':170,'v':200}.get(os.path.basename(x[0])[0],180); r=subprocess.run(['node','enc.mjs',str(q),*x],cwd='/tmp/k',capture_output=True,text=True)
    if r.returncode: print('KO',x,r.stderr[-300:])
from multiprocessing.pool import ThreadPool
ThreadPool(2).map(go,K)
for b in glob.glob(O+'q*.bin')+glob.glob(O+'i*.bin'):
    m=A+os.path.basename(b)[:-4]+'.mo'
    if not os.path.exists(m) or os.path.getmtime(m)<os.path.getmtime(b): subprocess.run(['node','pack.mjs',b,m],cwd='/tmp/k',check=True,stdout=subprocess.DEVNULL)
L=[os.path.basename(p)[:-3] for p in glob.glob(A+'*.mo')]; N=lambda c:sorted(int(n[1:]) for n in L if re.match(c+r'\d',n)); json.dump(dict(b=N('b'),s=N('s'),q=N('q'),i=N('i'),loin=sorted(n for n in L if n[0] in 'mfh'),sud=sorted(n for n in L if n[0]=='z'),est=sorted(n for n in L if n[0]=='y'),par=sorted(n for n in L if n[0]=='w'),bron=sorted(n for n in L if n[0]=='u'),soie=sorted(n for n in L if n[0]=='t'),nord=sorted(n for n in L if n[0]=='x'),caluire=sorted(n for n in L if n[0]=='o'),valvert=sorted(n for n in L if re.match('pa',n)),viaduc=sorted(n for n in L if re.match('pb',n)),saone=sorted(n for n in L if re.match('pc',n))),open(A+'liste.json','w'))
print(sum(os.path.getsize(f) for f in glob.glob(A+'*'))/1e6,'Mo')
