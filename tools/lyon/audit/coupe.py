from reste import *
PARTU=dict(A7=295,LC=450,X0=375,X1=112,X2=140,X3=245,X4=300,X5=60,X6=195,X7=185,X8=100,X9=850,X10=565,X11=125,X12=172,X13=155)
ARR=dict(D383=190,E1=170,E2=235,E3=235,E4=108,E5=440,E6=262,E7=425,E8=286,E9=322,E10=350,E11=600,E12=460,M=330)
DEC={'D383':[(230,0),(238,.6),(250,.6),(258,0)],'X10':[(122,0),(148,-3),(170,-3.4),(188,-3),(205,-1.6),(222,0),(236,0),(243,.6),(250,0)],'E9':[(0,.9),(25,.9),(48,.7),(60,0)],'E6':[(80,0),(95,-1),(150,-1.2),(170,0)],'X7':[(0,-1.),(30,-1.),(50,0)],'X2':[(48,0),(56,.7),(64,.7),(74,0)],'X8':[(0,-.7),(10,-1.3),(22,-.8),(34,0)],'X4':[(200,0),(235,2),(300,2.2)],'X9':[(740,0),(760,2),(850,2.2)]}
BAS={'X0':10}
if __name__=='__main__':
    M=charge(); KI={'b:'+b['nom']:b['k'] for b in branches()}; out={}
    for n,P in chemins().items():
        Q,t=dens(P,2.); 
        if n[0]=='b':
            k=n[2:]; Q=Q[t<=PARTU[k]] if k in PARTU else Q[t>=ARR[k]]
        if n[2:] in DEC and n[0]=='b':
            g=np.gradient(Q,axis=0); u=np.arange(len(Q))*2.; w=np.interp(u,*np.array(DEC[n[2:]],float).T); k=np.hypot(g[:,0],g[:,2]); Q=Q+np.c_[-g[:,2]/k*w,0*w,g[:,0]/k*w]
        r=recale(Q,M,ancre={'part':'début','arr':'fin'}.get(KI.get(n)),rappel=.35 if n[2:] in DEC and n[0]=='b' else .05,bas=BAS.get(n[2:],2.5),haut=2.5); out[n]=r[0]
    pickle.dump(out,open('chemins2.pkl','wb'))
