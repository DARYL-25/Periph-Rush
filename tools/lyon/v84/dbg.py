import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(500000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    print(pg.evaluate("""()=>{const P=__periph,T=P.traffic,q=P.player,K=P.track;P.world.update=()=>{};T.level=0;q.s=10500;q.v=18;T.reset(q.s);for(let i=0;i<60*40;i++){q.s+=q.v/60;T.update(1/60,q,null)}
    const a={};for(const n of T.npcs){const k=(n.kL||0).toFixed(1);a[k]=(a[k]||0)+1}let z=0,N=20000,c=[0,0,0,0];for(let i=0;i<N;i++){const n=T.makeNPC(T.pickId(false),12000);c[n.kL>1.5?3:n.kL>1.12?2:n.kL>.9?1:0]++}
    return [T.wet,T.snow,c,T.npcs.map(n=>[Math.round(n.s-q.s),n.lane,n.mode,+(n.kL||0).toFixed(2),Math.round(n.v0*3.6),Math.round(n.v*3.6),Math.round(n._gap),n.id].join(' '))]}"""))
    b.close()
