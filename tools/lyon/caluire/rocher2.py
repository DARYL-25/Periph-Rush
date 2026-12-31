import cv2,numpy as np,os
D='/home/claude/lyon8/'
def f(c,L,u1=2048):
    o=D+f'rocher_{c}_o.png'
    if not os.path.exists(o): os.replace(D+f'rocher_{c}.png',o)
    im=cv2.imread(o).astype(np.float32)
    for a,b,d in L:
        m=np.zeros(b-a,np.float32); m[14:-14]=1; m=cv2.GaussianBlur(m[None],(0,0),6)[0][None,:,None]; im[:,a:b]=im[:,a:b]*(1-m)+im[:,a+d:b+d]*m
    if u1<2048: k=np.arange(2048-u1)%(u1-40); im[:,u1:]=im[:,u1-40-1-k] if 0 else im[:,(u1-1-k)]
    g=im.mean(2,keepdims=True); im=im*.62+g*.38*np.array((.93,1.,1.06)); cv2.imwrite(D+f'rocher_{c}.png',np.clip(im*1.03,0,255).astype(np.uint8))
f(282,[(1500,1680,190)]); f(283,[(1840,2048,-260)]); f(284,[],740)
