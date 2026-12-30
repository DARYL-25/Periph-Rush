# parcours complet en jeu groupé : erreurs, fin de tronçon, images
import time,cv2,numpy as np
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':760,'height':350}); E=[]
    pg.on('pageerror',lambda e:E.append(str(e)[:400])); pg.on('console',lambda m:E.append(m.text[:300]) if m.type in('error','warning') and 'GL Driver' not in m.text and 'sigma' not in m.text else None); pg.on('response',lambda r:E.append(f'{r.status} {r.url}') if r.status>=400 else None)
    pg.set_default_timeout(200000); pg.goto('http://127.0.0.1:8814/?test&bundle&ville=lyon'); t=time.time()
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    print('boot',round(time.time()-t),pg.evaluate('PERIPH_V')); pg.evaluate("__periph.renderer.setAnimationLoop(null)"); pg.screenshot(path='/tmp/menu.png'); pg.evaluate("document.getElementById('m-play').click();__periph.step(2)")
    I=[]; last=None
    for k in range(18):
        s=pg.evaluate("async()=>{const P=__periph,p=P.player;const q=P.present;let n=0;for(let i=0;i<10;i++){p.v=Math.max(p.v,38);p.input.throttle=1;P.step(5,40);await new Promise(r=>setTimeout(r,5));}return [Math.round(p.s),+p.lat.toFixed(1),+(p.v*3.6).toFixed(),P.game.state,P.world.chunks.size,P.renderer.info.memory.textures,P.traffic.npcs.length]}"); print(s,flush=True)
        if s[3]!='running': pg.evaluate("document.getElementById('go-retry').click();__periph.step(2)")
        if k==11: pg.evaluate("__periph.player.s=2900")
    print('ERREURS',E[:8]); b.close()
