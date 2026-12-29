import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1180,'height':545})
    pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.on('console',lambda m:print('C',m.text[:600]) if m.type=='error' else None)
    pg.set_default_timeout(150000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon'); 
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
    J="async(s)=>{const P=__periph;P.player.s=s;P.player.lat=5;P.player.v=22;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);P.ambience.startDay(14.5,'soleil');P.step(25);return 1}"
    pg.evaluate(J,2290)
    pg.screenshot(path='/tmp/t1.png')
    print(pg.evaluate("""()=>{const P=__periph,T=P.THREE_,r=new T.Raycaster();P.scene.updateMatrixWorld(true);const L=[];P.scene.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o.visible&&o.geometry.index)L.push(o)});const nom=new Map();for(const [k,c] of P.world.chunks)c.group.traverse(o=>nom.set(o,'c'+k));P.world.loin.children.forEach((o,i)=>nom.set(o,'loin'+i));const out=[];
     for(const [x,y] of [[920,205],[940,215],[935,205],[1035,200],[1100,175],[960,225]]){r.setFromCamera(new T.Vector2(x/1180*2-1,1-y/545*2),P.camera);const h=r.intersectObjects(L,false).slice(0,3).map(q=>[nom.get(q.object)||q.object.type,Math.round(q.distance),q.point.toArray().map(Math.round),q.uv&&q.uv.toArray().map(v=>+v.toFixed(3))]);out.push([x,y,h])}return JSON.stringify(out)}"""))
    pg.evaluate("s=>{const P=__periph;P.ambience.startDay(22.5,'soleil');P.game._night=null;P.game.applyNight?.();P.step(25)}",0); pg.screenshot(path='/tmp/t2.png')
