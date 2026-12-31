import time,sys,json,collections
from playwright.sync_api import sync_playwright
import numpy as np
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(500000); pg.on('pageerror',lambda e:print(str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    r=pg.evaluate("""()=>{const K=__periph.track,o=[],p={};let lat=5;for(let s=0;s<35790;s+=.4){K.pointAt(s,p);o.push([p.x+p.rx*lat,p.z+p.rz*lat,lat,K.vCourbe(s),K.ecart(s)]);lat-=K.glissement(s,s+.4)}return o}"""); json.dump(r,open('ligne.json','w'))
    for lv in (0,1,3,2):
        q=pg.evaluate("""(LV)=>{const P=__periph,T=P.traffic,Q=P.quai,q=P.player,K=P.track;P.world.update=()=>{};T.level=LV;let D=10500;q.s=D;q.v=18;T.reset(D);const R=[],F=[];let fl=0,fp=0,hb=0,lc=0;const last=new Map();for(let i=0;i<60*150;i++){q.s+=q.v/60;q.lat=5;const lim=K.limite(q.s);T.update(1/60,q,null);for(const n of T.npcs){if((n.flashT||0)>(last.get(n)||0)+.1){fl++;const d=n.s-q.s;if(d<0&&d>-40)fp++}last.set(n,n.flashT||0)}if(i%60==0&&i>600){let g=1e9;for(const n of T.npcs){if(n.mode!='branche'){R.push([n.v*3.6,lim,n.kL||0,n.mode,n.lane]);if(n.s>q.s&&n.s-q.s<g&&Math.abs(n.lat-q.lat)<1.5)g=n.s-q.s}}q.v=Math.min(19,g<900?Math.max(3,(g-10)/1.5):19)}}return[R,fl,fp,q.s-D,T.npcs.length]}""",lv)
        R=[x for x in q[0] if x[1]==70 and x[3]=='lane']; v=np.array([x[0] for x in R]); print('niveau',lv,'n',len(v),'moy %.0f'%v.mean(),'pct',np.percentile(v,[5,25,50,75,90,98,100]).round(),'>80: %.1f%% >100: %.1f%%'%(100*(v>80).mean(),100*(v>100).mean()),'modes',dict(collections.Counter(x[3] for x in q[0])),'appels',q[1],'derrière joueur',q[2],'parcours',round(q[3]),q[4])
    b.close()
import subprocess
