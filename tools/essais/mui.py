import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
I=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for (W,H) in ((int(sys.argv[1]),int(sys.argv[2])),):
        pg=b.new_page(viewport={'width':W,'height':H},has_touch=True); pg.set_default_timeout(280000); pg.on('pageerror',lambda e:print('ERR',str(e)[:600]))
        pg.goto('http://127.0.0.1:8814/?test&ville=paris')
        while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
        st=lambda n=20: pg.evaluate("n=>{__periph.renderer.setAnimationLoop(null);__periph.step(n)}",n)
        def shot(): pg.screenshot(path='/tmp/v.png'); i=cv2.imread('/tmp/v.png'); I.append(cv2.resize(i,None,fx=640/H,fy=640/H))
        st(2); shot(); pg.evaluate("document.getElementById('m-missions').click()"); time.sleep(.3); shot()
        pg.evaluate("__periph.game.ui.prog.data.settings.camera='cockpit';document.querySelectorAll('.mission')[2].click()"); time.sleep(4); st(40); pg.evaluate("__periph.game.missions.basculer()"); st(30); shot()
        pg.evaluate("document.getElementById('btn-pause').click();document.getElementById('p-restart').click()"); time.sleep(2); st(20); print(pg.evaluate("[__periph.game.missions.m.id,__periph.player.carId,__periph.player.gyro]"))
        pg.evaluate("__periph.game.ui.prog.data.settings.camera='chase';__periph.game.applyCamera()"); pg.evaluate("__periph.game.missions.basculer()"); st(120); shot()
        pg.evaluate("document.getElementById('btn-pause').click();document.getElementById('p-menu').click()"); st(2); print(pg.evaluate("[!!__periph.game.missions.m,__periph.player.carId,document.getElementById('btn-gyro').className]"))
        pg.evaluate("document.getElementById('m-play').click()"); st(30); print(pg.evaluate("[__periph.game.state,__periph.player.carId]")); pg.close()
    b.close()

if W>H: J=[cv2.resize(i,(930,int(i.shape[0]*930/i.shape[1]))) for i in I]; o=np.vstack([np.hstack(J[:2]),np.hstack(J[2:])])
else: o=np.hstack(I)
cv2.imwrite(sys.argv[3],o,[1,88])
