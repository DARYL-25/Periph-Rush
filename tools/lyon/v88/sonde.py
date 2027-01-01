import json,numpy as np,sys,time
from playwright.sync_api import sync_playwright
R=json.load(open('chaines.json')); A=np.array(json.load(open('ax.json')))
J=[]
for n,s0,ray in(('perrache',300,420),('perrache',2250,500),('perrache',3300,500),('plm',10500,450),('grenoble',10735,450),('clair',24450,500)):
    P=np.array(R[n]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; q=np.arange(0,d[-1],15); X=np.c_[np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1]),np.interp(q,d,P[:,2])-165,q]; a=A[s0//5]; X=X[np.hypot(X[:,0]-a[0],X[:,1]-a[1])<ray]; J.append((n,s0,X.tolist()))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':400,'height':260}); pg.set_default_timeout(280000)
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    O=[]
    for n,s0,X in J:
        r=pg.evaluate("""async([s,X])=>{const P=__periph,T=P.THREE_,W=P.world;P.renderer.setAnimationLoop(null);P.player.s=s;W.prebuild(s);await W.attendre(s,14);W.fondsMaj(s);await new Promise(r=>setTimeout(r,4000));P.scene.updateMatrixWorld(true);
        const M=[];P.scene.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||o.material&&o.material.isShaderMaterial)return;let v=o;while(v){if(!v.visible)return;v=v.parent}const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();if(g.boundingSphere.radius>6000)return;M.push(o)});
        const r=new T.Raycaster(),out=[];for(const [x,z,y,d] of X){r.set(new T.Vector3(x,120,z),new T.Vector3(0,-1,0));let H=[];for(const m of M){try{H=H.concat(r.intersectObject(m,false).map(h=>+h.point.y.toFixed(1)))}catch(e){}}H.sort((a,b)=>b-a);out.push([Math.round(d),Math.round(x),Math.round(z),+y.toFixed(1),[...new Set(H)].slice(0,7)])}return [M.length,out]}""",[s0,X]); print(n,s0,r[0]); 
        for o in r[1]: print('  ',*o)
        sys.stdout.flush()
    b.close()
