import sys; from ortho import *; import json,pickle
G=pickle.load(open('/home/claude/lyon6/axeG.pkl','rb'))[0]; R=json.load(open('/home/claude/lyon7/routes.json'))
def carte(x0,z0,x1,z1,r,out,q=4):
    X,Z=np.meshgrid(np.arange(x0,x1,r),np.arange(z0,z1,r)); I=sample(X,Z,q); f=lambda P:np.round((np.array(P)[:,:2]-[x0,z0])/r).astype(np.int32)
    for a in R:
        p=a['properties']; c=np.array(a['geometry']['coordinates'])[:,:2]; c=np.c_[c[:,0]-X0,Y0-c[:,1]]; c=c[::-1] if p['sens_de_circulation']=='Sens inverse' else c
        if c[:,0].max()<x0 or c[:,0].min()>x1 or c[:,1].max()<z0 or c[:,1].min()>z1 or p['nature'] in('Sentier','Chemin','Escalier'): continue
        co=(0,0,255) if p['cpx_numero']=='D383' else (0,200,255) if p['nature']=='Bretelle' else (255,120,0) if 'utoroute' in p['nature'] or (p['cpx_numero'] or '')[:1]=='A' else (160,160,160); P=f(c); cv2.polylines(I,[P],False,co,2,cv2.LINE_AA)
        if p['sens_de_circulation'] in('Sens direct','Sens inverse'): m=len(P)//2; a_,b_=P[max(0,m-1)],P[m]; cv2.arrowedLine(I,tuple(map(int,a_)),tuple(map(int,b_)),co,3,cv2.LINE_AA,tipLength=.3)
    g=f(np.c_[G[1],G[2]]); cv2.polylines(I,[g[13800:]],False,(0,255,0),2)
    for s in range(13800,14290,100): cv2.putText(I,str(s),tuple(map(int,g[s])),0,.6,(0,255,0),2)
    S=AX['S']; h=f(np.c_[S[1],S[2]])
    for s in range(800,len(h),100): cv2.putText(I,str(s),tuple(map(int,h[s]+[4,0])),0,.55,(255,255,255),2); cv2.circle(I,tuple(map(int,h[s])),3,(255,255,255),-1)
    cv2.imwrite(out,I,[1,88])
if __name__=='__main__': carte(5450,250,6350,1250,.55,'/tmp/m.jpg')
