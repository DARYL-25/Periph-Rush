import time,json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(280000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    r=pg.evaluate("""()=>{const T=__periph.track,o=[],p={};for(let s=0;s<35793;s++){T.pointAt(s,p);o.push([+p.x.toFixed(3),+p.z.toFixed(3),+Math.atan2(p.tx,p.tz).toFixed(5),+p.y.toFixed(3),+T.ramps.mainMin(s,.72).toFixed(2),+T.ramps.mainMax(s,.72).toFixed(2),T.lanesAt(s),+T.centre(s,0).toFixed(2),+T.centre(s,1).toFixed(2),+T.centre(s,2).toFixed(2)])}return o}"""); json.dump(r,open('geom.json','w')); b.close()
