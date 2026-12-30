import sys; sys.path.insert(0,'/home/claude/lysrc')
import jeu
X="""()=>{const P=__periph,r=P.scene;return 1}"""
from playwright.sync_api import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':700,'height':330})
    pg.set_default_timeout(120000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon'); 
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
    J="async(s)=>{const P=__periph;P.player.s=s;P.player.lat=5;P.player.v=22;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,4);P.ambience.startDay(14.5,'soleil');P.step(12);return [P.ambience.wet,P.ambience.cur.rain,P.ambience.elevation]}"
    for s in(1150,1250): print(s,pg.evaluate(J,s)); pg.screenshot(path=f'/tmp/t{s}.png')
    pg.evaluate("()=>{__periph.scene.traverse(o=>{if(o.castShadow&&o.userData.t)o.castShadow=false});__periph.player.s=1150;__periph.step(8)}"); pg.screenshot(path='/tmp/t1.png')
    pg.evaluate("()=>{__periph.scene.traverse(o=>{o.castShadow=false});__periph.player.s=1150;__periph.step(8)}"); pg.screenshot(path='/tmp/t2.png')
