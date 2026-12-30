import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1000,'height':460})
    pg.set_default_timeout(120000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon'); 
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
    J="async(s)=>{const P=__periph;P.player.s=s;P.player.lat=5;P.player.v=22;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);P.ambience.startDay(14.5,'soleil');P.step(12);const i=P.renderer.info;i.autoReset=false;i.reset();P.step(1);const o=[i.render.calls,i.render.triangles];i.autoReset=true;return o}"
    for s in(700,1980): print(s,pg.evaluate(J,s)); pg.screenshot(path=f'/tmp/t{s}.png')
    print(pg.evaluate("()=>{const G=__periph.game;const w=G.wildlife;return [Object.keys(G).filter(k=>/wild|bird|amb/.test(k)), w&&Object.keys(w)]}"))
    print(pg.evaluate("()=>{const P=__periph,o=[];P.scene.children.forEach(c=>{let t=0,n=0;c.traverse(m=>{if(m.isMesh&&m.visible){n++;const g=m.geometry;t+=(g.index?g.index.count:g.attributes.position.count)/3*(m.isInstancedMesh?m.count:1)}});if(t>3000)o.push([c.name||c.type,n,Math.round(t)])});return o}"))
    pg.evaluate("()=>{const w=__periph.world.loin;w.visible=false;__periph.step(4)}"); pg.screenshot(path='/tmp/t1.png')
