import sys; from ortho import *; import pickle
AX['G']=pickle.load(open('/home/claude/lyon6/axeG.pkl','rb'))[0]
def pan(a,w=150,l0=4,h=62,r=.08):
    b=bande('G',a,a+w,l0,l0+h,r,1); k=1/r; b=cv2.resize(b,(int(w*k),int(h*k)))
    for q in range(int(np.ceil(a/10)*10),int(a+w),10): x=int((q-a)*k); b[::7,x]=(255,255,0); cv2.putText(b,str(q),(x+2,14),0,.5,(0,255,255),1)
    for l in range(int(np.ceil(l0/5)*5),int(l0+h),5): y=int((l-l0)*k); b[y,::7]=(255,0,255); cv2.putText(b,str(l),(2,y-2),0,.5,(255,0,255),1)
    return b
if __name__=='__main__':
    A=[float(x) for x in sys.argv[1].split(',')]; w=float(sys.argv[2]); l0,h=float(sys.argv[3]),float(sys.argv[4]); n=int(sys.argv[5]); im=[pan(a,w,l0,h) for a in A]; cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]),[1,86])
