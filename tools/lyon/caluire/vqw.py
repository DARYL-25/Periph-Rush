# vues libres : s,lat,haut>s2,lat2,haut2  ...
import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
V=[tuple(map(float,a.replace('>',',').split(','))) for a in sys.argv[1].split(' ')]; hour=float(sys.argv[2]) if len(sys.argv)>2 else 14.5
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1180,'height':600}); pg.set_default_timeout(200000)
    pg.on('pageerror',lambda e:print('ERR',str(e)[:600])); pg.on('console',lambda m:print('C',m.text[:700]) if m.type in('error','warning') and 'GPU' not in m.text and 'GL Driver' not in m.text else None); pg.on('response',lambda r:print(r.status,r.url) if r.status>=400 else None)
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon'); t=time.time()
    while time.time()-t<260 and not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body>*').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.display='none'})")
    I=[]
    for v in V:
        pg.evaluate("""async([v,h])=>{const P=__periph,T=P.THREE_,s=v[0];P.player.s=s;P.player.lat=5;P.player.v=20;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);P.ambience.startDay(h,'soleil');P.game._night=null;P.game.applyNight?.();P.step(4);
        const w=(s,l,y)=>{const q={};P.track.pointAt(s,q);return new T.Vector3(q.x+q.rx*l,q.y+y,q.z+q.rz*l)};const c=P.camera.clone();c.position.copy(w(v[0],v[1],v[2]));c.lookAt(w(v[3],v[4],v[5]));c.fov=v[6]||60;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.player.bundle.group.visible=v[1]<13;P.fleet.update(0,c);P.present(P.scene,c);P.present(P.scene,c)}""",[v,hour])
        pg.evaluate("document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})");pg.screenshot(path='/tmp/v.png'); I.append(cv2.imread('/tmp/v.png'))
    b.close()
if len(I)%2: I.append(I[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]) if len(I)>1 else I[0],[1,88])
