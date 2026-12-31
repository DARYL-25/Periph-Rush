import pickle,json,numpy as np
J='/home/claude/periph-rush/js/'; RES=pickle.load(open('corr.pkl','rb'))
tf=open(J+'lyon-files-data.js').read(); i=tf.index('LY_CHEMINS = ')+13; e=tf.index(';\n',i); CH=json.loads(tf[i:e]); tb=open(J+'lyon-branches-data.js').read(); ib=tb.index('LY_BRANCHES = ')+14; eb=tb.index(';',ib); BR=json.loads(tb[ib:eb])
for k,(d,u,de,dy,hx,hz) in RES.items():
    if abs(de).max()<.03 and abs(dy).max()<.04: continue
    f=lambda s:(np.interp(s,u,de),np.interp(s,u,dy),np.interp(s,u,hx),np.interp(s,u,hz))
    if k[:2]=='b:':
        b=[q for q in BR if q['nom']==k[2:]][0]; P=np.array(b['P']).reshape(-1,3); a,y,x,z=f(d); P[:,0]-=z*a; P[:,1]+=x*a; P[:,2]+=y; b['P']=[round(float(v),2)+0. for v in P.ravel()]
    else:
        p=np.cumsum(np.array(CH[k]).reshape(-1,3),0)/100.; act=u[(abs(de)>.01)|(abs(dy)>.02)]; aj=np.unique(np.round(act/3)*3); aj=aj[(aj>.5)&(aj<d[-1]-.5)]; s=np.unique(np.r_[d,aj]); s=s[np.r_[True,np.diff(s)>.6]]; s[-1]=d[-1]
        a,y,x,z=f(s); q=np.c_[np.interp(s,d,p[:,0])-z*a,np.interp(s,d,p[:,1])+y,np.interp(s,d,p[:,2])+x*a]; c=np.round(q*100).astype(int); CH[k]=[int(v) for v in np.diff(np.vstack([[0,0,0],c]),axis=0).ravel()]
    print('écrit',k)
open(J+'lyon-files-data.js','w').write(tf[:i]+json.dumps(CH,separators=(',',':'))+tf[e:]); open(J+'lyon-branches-data.js','w').write(tb[:ib]+json.dumps(BR,separators=(',',':'),ensure_ascii=False)+tb[eb:])
