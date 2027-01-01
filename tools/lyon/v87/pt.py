# pt.py "s s s" [sortie] : vue haute de conducteur dans l'axe (4,5 m), sans trafic
import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
V=[x.split(',') for x in sys.argv[1].split()]; I=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':760,'height':420}); pg.set_default_timeout(200000); pg.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})")
    for v in V:
        s=float(v[0]); pg.evaluate("""async([s,h,d])=>{const P=__periph,T=P.THREE_,K=P.track,E=P.events||P.game.events,q={};E.nextAt=1e9;P.player.s=s;P.world.prebuild(s);await P.world.attendre(s,11);P.ambience.startDay(13,'soleil');P.ambience.update(.1,P.player.bundle.group.position,false);P.traffic.npcs.forEach(n=>P.traffic.release(n.bundle));P.traffic.npcs=[];
          const w=(d,x,y)=>{K.pointAt(s+d,q);return new T.Vector3(q.x+q.rx*x,q.y+y,q.z+q.rz*x)},c=P.camera.clone(),n=K.lanesAt(s),e=(K.ligne(s,0)+K.ligne(s,n))/2;c.position.copy(w(0,e,h));c.lookAt(w(d,e,0));c.fov=50;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.player.bundle.group.visible=false;P.fleet.update(0,c);P.present(P.scene,c);P.present(P.scene,c)}""",[s,float(v[1]) if len(v)>1 else 3.6,float(v[2]) if len(v)>2 else 45]); pg.screenshot(path='/tmp/v.png'); i=cv2.imread('/tmp/v.png')[:360]; cv2.putText(i,str(int(s)),(8,30),0,1,(0,0,255),2); I.append(i)
    b.close()
while len(I)%3: I.append(I[-1]*0)
cv2.imwrite(sys.argv[2] if len(sys.argv)>2 else '/tmp/m.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),[1,86])
