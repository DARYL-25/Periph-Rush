import cv2,numpy as np,re,json,glob,sys
s=open('/home/claude/periph-rush/js/lyon-data.js').read()
RT=json.loads(re.search(r'LY_RT = (\[\[.*?\]\]);',s,re.S)[1]); 
m=re.search(r'LY_TAB = (\{.*?\});',s,re.S)[1]; TAB=json.loads(re.sub(r'([{,])\s*(\w+):',r'\1"\2":',m))
tab=lambda k,q:np.interp(q,np.arange(len(TAB[k]))*5,TAB[k])
def img(k):
    for d in 'lyon5 lyon4 lyon3 lyon2 lyon'.split():
        for f in glob.glob(f'/home/claude/{d}/out/r{k}.png'): return cv2.imread(f)
def lignes(k):
    im=img(k); H=RT[1][k]*.06; a=RT[0][k]; h,w=im.shape[:2]; f=im.astype('f4'); g=f.min(2); bg=cv2.blur(g,(1,max(3,int(1.2*h/H)|1))); d=(g-bg)>22
    return im,d,a,H,h,w
if __name__=='__main__':
    print({k:len(v) for k,v in TAB.items()})
    for k in map(int,sys.argv[1:]):
        im,d,a,H,h,w=lignes(k); 
        for seg in range(2):
            p=d[:,seg*w//2:(seg+1)*w//2].mean(1); p=np.convolve(p,np.ones(3)/3,'same'); L=[]
            for i in range(2,h-2):
                if p[i]>.12 and p[i]==p[max(0,i-4):i+5].max(): L.append((round(a+i/h*H,2),round(float(p[i]),2)))
            q=k*100+25+50*seg; print(q,'NO',round(tab('NO',q),1),'NI',round(tab('NI',q),1),'BL',round(tab('BL',q),1),'SR',round(tab('SR',q),1),'|',L)
