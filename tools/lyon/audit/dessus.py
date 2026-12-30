# vue verticale avec tous les chemins : dessus.py fichier.pkl "s,l,h ..."
import sys,time,cv2,pickle,numpy as np
from monde import dens,pt,HS
from playwright.sync_api import sync_playwright
C=pickle.load(open(sys.argv[1],'rb')); V=[tuple(map(float,v.split(','))) for v in sys.argv[2].split(' ')]; F=[n for n in C if len(sys.argv)<4 or n in sys.argv[3].split(',')]
COL=[0xff2040,0x20c0ff,0xffe020,0x40ff60,0xff60ff,0xffffff]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1000,'height':1000}); pg.set_default_timeout(200000); pg.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)"); I=[]
    for s,l,h in V:
        c=pt(s,l)[0]; B=[]
        for i,n in enumerate(F):
            Q,t=dens(C[n],2.); k=np.flatnonzero(np.hypot(Q[:,0]-c[0],Q[:,2]-c[1])<h); print(s,n,COL[i%6]==0 or hex(COL[i%6]),(int(t[k[0]]),int(t[k[-1]])) if len(k) else None) if len(k) else None
            B+=[[*Q[j].tolist(),COL[i%6],int(t[j]) if t[j]%10<2 else -1] for j in k]
        pg.evaluate("""async([s,c,h,B,y])=>{const P=__periph,T=P.THREE_,s1=Math.max(5,Math.min(17700,s-60));P.player.s=s1;P.world.prebuild(s1);P.traffic.reset(s1);await P.world.attendre(s1,4);P.ambience.startDay(14.5,'soleil');P.step(2);if(P.scene.fog){P.scene.fog.density=0;P.scene.fog.near=9e3;P.scene.fog.far=1e4}
        for(const [k,q] of P.world.chunks)q.group.traverse(o=>{if(o.isInstancedMesh)o.visible=false});
        if(window.gB)P.scene.remove(gB);window.gB=new T.Group();B.forEach(q=>{const m=new T.Mesh(new T.BoxGeometry(q[4]>=0?1.4:.5,.3,q[4]>=0?1.4:.5),new T.MeshBasicMaterial({color:q[3]}));m.position.set(q[0],q[1]+.8,q[2]);gB.add(m)});P.scene.add(gB);
        const m=P.camera.clone(),a={};P.track.pointAt(s,a);m.position.set(c[0],y+h*2.2,c[1]);m.up.set(a.tx,0,a.tz);m.lookAt(c[0],y,c[1]);m.fov=49;m.aspect=1;m.updateProjectionMatrix();m.updateMatrixWorld(true);P.present(P.scene,m);P.present(P.scene,m)}""",[s,c.tolist(),h,B,float(HS[int(s)])])
        pg.evaluate("document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})");pg.screenshot(path='/tmp/v.png'); im=cv2.imread('/tmp/v.png'); cv2.putText(im,f's{s} l{l} h{h}',(8,24),0,.8,(0,0,255),2); I.append(im)
    b.close()
while len(I)%3: I.append(I[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),[1,86])
