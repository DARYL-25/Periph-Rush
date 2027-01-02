import time,cv2,numpy as np
from playwright.sync_api import sync_playwright
I=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':500,'height':330},device_scale_factor=2); pg.set_default_timeout(280000); pg.on('pageerror',lambda e:print('ERR',str(e)[:500])); pg.on('console',lambda m:print('C',m.text[:600]) if m.type=='error' else None)
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})")
    for id,tm,br,bl,lod,fov in [('ouragan',0,0,0,6,8),('ouragan',0,1,0,6,8),('ouragan',.1,0,1,6,8),('ouragan',.16,1,1,6,8),('ouragan',.35,0,1,6,8),('ouragan',.35,1,1,1,8),('magma',.15,0,1,6,10),('etoile',.15,0,1,6,10),('zephyr',.15,0,1,6,10)]:
        pg.evaluate("""async([id,tm,br,bl,lod,fov])=>{const P=__periph,T=P.THREE_,K=P.track,q={};const s=16500;if(P._s!==s){P.player.s=s;P.world.prebuild(s);await P.world.attendre(s,4);P._s=s;P.ambience.startDay(13,'soleil');P.ambience.update(.1,P.player.bundle.group.position,false)}
         P.traffic.npcs.forEach(n=>P.traffic.release(n.bundle));P.traffic.npcs=[];const h=P.fleet.add(id,{color:0x55585c});const w=(d,l,y)=>{K.pointAt(s+d,q);return new T.Vector3(q.x+q.rx*l,q.y+y,q.z+q.rz*l)};const L=K.centre(s,1);h.group.position.copy(w(0,L,0));h.group.rotation.y=Math.atan2(q.tx,q.tz);h.group.updateMatrixWorld(true);P.player.bundle.group.visible=false;h.blink=bl;h.brake.visible=!!br;const c=P.camera.clone();const D=h.ud.L/2;c.fov=fov;
         await new Promise(r=>setTimeout(r,P._w?150:9000));P._w=1;for(let i=0;i<5;i++){P.fleet.lodScale=lod;P.fleet.time=800*1+tm;if(!h.seq)h.blinkPhase=0;c.position.copy(w(-D-9,L+.9,1.5));c.lookAt(w(-D,L+.1,.85));c.updateProjectionMatrix();c.updateMatrixWorld(true);P.fleet.update(0,c);P.present(P.scene,c)}P.fleet.remove?.(h);h.group.position.y-=500;h.group.updateMatrixWorld(true)}""",[id,tm,br,bl,lod,fov])
        pg.screenshot(path='/tmp/v.png'); I.append(cv2.imread('/tmp/v.png'))
    b.close()
cv2.imwrite('/tmp/m.jpg',cv2.resize(np.vstack([np.hstack(I[j:j+3]) for j in range(0,9,3)]),None,fx=.66,fy=.66,interpolation=3),[1,90])
