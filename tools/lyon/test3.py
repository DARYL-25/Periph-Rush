import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1000,'height':460})
    pg.set_default_timeout(120000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon'); 
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
    J="async(s)=>{const P=__periph;P.player.s=s;P.player.lat=5;P.player.v=22;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);P.ambience.startDay(14.5,'soleil');P.step(25);return [P.ambience.wet,P.ambience.cur.rain,P.player.s]}"
    for s in(420,780): print(s,pg.evaluate(J,s)); pg.screenshot(path=f'/tmp/t{s}.png')
    print(pg.evaluate("()=>{const o=[];for(const [k,c] of __periph.world.chunks)c.group.children.forEach(m=>{if(m.userData.t&&m.material.normalMap)o.push([k,m.material.cineKind,m.material.roughness,m.material.map.image.width,!!m.material.normalMap.image,m.material.version,m.position.y])});return o}"))
    pg.evaluate("()=>{const P=__periph;P.scene.traverse(o=>{o.castShadow=false});P.step(6)}"); pg.screenshot(path='/tmp/t1.png')
    pg.evaluate("()=>{const P=__periph;P.world.chunks.get(8).group.visible=false;P.step(6)}"); pg.screenshot(path='/tmp/t2.png')
