import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
I=[];V,W,H,O=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
BOT="""(tm)=>{const P=__periph,G=P.game,C=G.chrono,a=C.a,pl=P.player,T=P.traffic,K=P.track,L=K.length,wu=P.world.update,u=pl.update;P.world.update=()=>{};const h=G.hit;G.hit=()=>{};G.checkNearMisses=()=>{};pl.update=function(dt){pl.v=tm;pl.s=(pl.s+pl.v*dt)%L;pl.distance+=pl.v*dt;const g=T.lc(1,pl.s);pl.lat+=Math.max(-.02,Math.min(.02,g+Math.sin(pl.distance/300)-pl.lat));pl.wallContact=0;pl.place()};let k=0;const E=[];for(;k<60*900&&G.state==='running';k++){G.update(1/60,P.camera);if(k%1800===0)E.push([a.t.toFixed(1),a.ecart!=null?a.ecart.toFixed(2):null,!!(C.g&&C.g.visible)]);if(window._stop&&a.t>window._stop)break}pl.update=u;P.world.update=wu;G.hit=h;delete G.checkNearMisses;return JSON.stringify([G.state,a.t,E.slice(0,8)])}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':W,'height':H},has_touch=True); pg.set_default_timeout(280000); pg.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    def go(u):
        pg.goto(u)
        while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
        pg.evaluate("__periph.renderer.setAnimationLoop(null);__periph.step(2)"); time.sleep(.3)
    def shot(): pg.screenshot(path='/tmp/v.png'); I.append(cv2.imread('/tmp/v.png'))
    J=lambda s: pg.evaluate("()=>{"+s+";__periph.renderer.setAnimationLoop(null)}")
    go('http://127.0.0.1:8814/?test&ville='+V); shot()
    J("document.getElementById('m-chrono').click()"); pg.fill('#ch-joueurs input','Léa'); pg.press('#ch-joueurs input','Enter'); time.sleep(.2); pg.fill('#ch-joueurs input','<b>Tom'); pg.press('#ch-joueurs input','Enter'); time.sleep(.3)
    J("document.getElementById('ch-go').click()"); print('tom',pg.evaluate(BOT,20)); time.sleep(.3); shot()
    J("document.querySelector('#go-extra [data-j=\"Léa\"]').click();document.getElementById('go-retry').click();window._stop=40"); print('lea',pg.evaluate(BOT,19.55)); J("{const c=document.querySelector('canvas');__periph.game.updateHUD();__periph.world.prebuild(__periph.player.s);__periph.player.updateCamera(__periph.camera,1);__periph.player.updateCamera(__periph.camera,1);__periph.fleet.update(0,__periph.camera);__periph.present(__periph.scene,__periph.camera);__periph.present(__periph.scene,__periph.camera)}"); shot()
    J("window._stop=0"); print('lea fin',pg.evaluate(BOT,19.55)); time.sleep(.3); shot()
    url=pg.evaluate("async()=>{const m=await import('/js/records.js');const u=m.lienDefi(__periph.game.chrono.dernier);return u}"); print(len(url),url[:150])
    J("document.getElementById('go-garage').click()"); time.sleep(.3); shot()
    J("document.getElementById('ch-back').click();document.getElementById('m-records').click();document.querySelector('#rc-type [data-t=chrono]').click()"); time.sleep(.3); shot()
    J("document.getElementById('rc-back').click();document.getElementById('m-play').click()"); pg.evaluate("()=>{const G=__periph.game;__periph.step(30);G.score.points=5230;G.exitPeriph();__periph.renderer.setAnimationLoop(null)}"); time.sleep(.3); shot()
    print('stock',pg.evaluate("Object.entries(JSON.parse(localStorage['periph-rush-records-v1'])).map(([k,l])=>k+' '+l.map(e=>e.n+':'+e.v+(e.f?'f'+e.f.length:''))).join(' | ')"))
    u2=url.replace('/?ville','/?test&ville'); pg.goto('about:blank'); go(u2); time.sleep(.5); shot(); print(pg.evaluate("[location.hash,__periph.game.chrono.defi&&__periph.game.chrono.defi.nom]"))
    print('faux',pg.evaluate("async()=>{const m=await import('/js/records.js');return ['#defi=1~paris~x~5~1~2000~%3Cimg~azur~AAAA','#defi=1~rome~x~5~1~2000~a~azur~A','#defi=%','abc'].map(s=>JSON.stringify(m.lireDefi(s)))}"))
    b.close()
n=3 if W>H else 8
while len(I)%n: I.append(I[0]*0)
o=np.vstack([np.hstack(I[j:j+n]) for j in range(0,len(I),n)]); cv2.imwrite(O,cv2.resize(o,None,fx=min(1,1900/o.shape[1]),fy=min(1,1900/o.shape[1]),interpolation=3),[1,88])
