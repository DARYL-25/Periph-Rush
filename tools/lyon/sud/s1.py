import sys
from planche import *
def L_(cols): return sorted([o for o in O if o['col'][:4] in cols and 0<o['S'][0]-2850<3350 and o['S'][1]<16 and o['fov']==360],key=lambda o:o['S'][0])
def feuille(L,out,fov=38,pitch=-9,w=760,h=430,cols=3,rel=0):
    V=[]
    fetch(L,'hd')
    for o in L:
        im=get(o,'hd')
        if im is None: continue
        v=persp(im,o['S'][2]+rel-(o['az'] or 0),pitch,fov,w,h); cv2.putText(v,f"s{o['S'][0]-2850:.0f} {str(o['t'])[:7]} {o['col'][:4]} d{o['S'][1]:.0f}",(8,24),0,.7,(0,255,255),2); V.append(v)
    sheet(V,out,cols)
if __name__=='__main__':
    L=L_(sys.argv[1].split(',')); a,b=float(sys.argv[2]),float(sys.argv[3]); L=[o for o in L if a<=o['S'][0]-2850<=b]; print(len(L)); st=max(1,len(L)//int(sys.argv[4])); feuille(L[::st],'/tmp/m.jpg',float(sys.argv[5]) if len(sys.argv)>5 else 60,float(sys.argv[6]) if len(sys.argv)>6 else -6)
