import time,json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(550000); pg.on('pageerror',lambda e:print(str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    for lv,D in ((1,5400),(2,10700),(3,18500),(1,21500)):
        print(lv,D,pg.evaluate("""([LV,D])=>{const P=__periph,T=P.traffic,E=P.events||P.game.events,K=P.track,q=P.player,L=K.length;P.world.update=()=>{};for(const e of E.active.slice())E.dispose(e);E.active.length=0;T.level=LV;q.s=D;q.v=18;T.reset(D);E.nextAt=1;const hit=new Map(),ev=[],ids={};let imm=0,mx=0;const arr=new Map();const seen=new Set();
          for(let i=0;i<60*200;i++){q.s=(q.s+q.v/60)%L;const n0=K.lanesAt(q.s);let ln=Math.min(1,n0-1);for(const c of E.closures)if(q.s>c.s0-150&&q.s<c.s1+20&&c.lanes.includes(ln))ln=ln?0:1;const tg=K.centre(q.s,ln);q.lat+=Math.max(-.03,Math.min(.03,tg-q.lat));
            E.update(1/60,q,T);if(E.nextAt>700)E.nextAt=700;T.update(1/60,q,E);for(const e of E.active)e.age=(e.age||0)+1/60;for(const e of E.active)if(!seen.has(e)){seen.add(e);ev.push([e.type,e.phase,Math.round(e.s0),e.lanes.join()])}
            if(i%6==0){let g=1e9;for(const n of T.npcs){if(n.mode==='branche'||n.gone)continue;if(n.s>q.s&&n.s-q.s<g&&Math.abs(n.lat-q.lat)<1.5)g=n.s-q.s;if(i%60==0)ids[n.id]=(ids[n.id]||0)+1;for(const e of E.active)for(const o of e.obstacles){const d=Math.abs(n.s-o.s);if(d<(n.len+o.len)/2-.1&&Math.abs(n.lat-o.lat)<(n.wid+o.wid)/2-(o.cone?.1:.12)){const k=(o.cone?'cone ':'VEH ')+n.id+' '+n.mode+' '+Math.round(e.s0)+' d'+Math.round(o.s-e.s0)+' L'+n.laneTo+'/'+e.lanes+' dl'+(n.lat-o.lat).toFixed(2)+' age'+Math.round((e.age||0))+' j'+Math.round(e.s0-q.s);if(!hit.has(n))hit.set(n,k)}}}q.v=Math.min(21,g<900?Math.max(1,(g-9)/1.5):21)}}
          const h=[...hit.values()];return JSON.stringify({ev,hits:h.length,veh:h.filter(x=>x[0]==='V').length,h:h.slice(0,14),parcours:Math.round(q.s-D),serv:Object.fromEntries(Object.entries(ids).filter(([k])=>/69|crs|dirce|autor|ambu|smur|pol|patr/.test(k)))})}""",[lv,D]),flush=True)
    b.close()
