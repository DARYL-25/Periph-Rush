import time,sys
from playwright.sync_api import sync_playwright
V=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(550000); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville='+V)
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    for lv in [0,1,3,2]:
        for g in ['npc','bleu','muet','orange']:
            print(V,lv,g,pg.evaluate("""([lv,g])=>{const P=__periph,T=P.traffic,E=P.events||P.game.events,K=P.track,q=P.player,L=K.length;P.world.update=()=>{};for(const e of E.active.slice())E.dispose(e);E.active.length=0;T.level=lv;q.reset(null,K.lyon?3000:5000);q.v=8;T.reset(q.s);q.gyro=null;
             const R={},ty={},F={n:0,inter:0,v:0};let em=0,cor=0,ve=0,hits=0,sp=0,ch=0,bord=0;const vu=new Set(),fus=new Set();
             for(let k=0;k<60*100;k++){let gp=1e9,vl=99;for(const n of T.npcs){const d=(n.s-q.s+L*1.5)%L-L/2;if(d>0&&d<90&&Math.abs(n.lat-q.lat)<1.9){const h=d-(n.len+q.len)/2;if(h<gp){gp=h;vl=n.v}}}
              const vw=Math.min(g==='npc'?(K.lyon?17:12):24,Math.max(0,gp<60?vl+(gp-3-q.v*1)*.5:99));q.v=Math.max(0,q.v+Math.max(-7/60,Math.min(2.5/60,vw-q.v)));q.s=(q.s+q.v/60)%L;ve+=0;const ln=Math.min(1,K.lanesAt(q.s)-1);q.lat+=Math.max(-.03,Math.min(.03,T.lc(ln,q.s)-q.lat));E.nextAt=1e9;
              if(k===600){if(g==='npc')sp=1;else q.gyro=g}
              if(sp&&k%1200===600&&!T.npcs.some(n=>n.mode==='emerg'))try{T.spawnEmergency(q.s,q.v)}catch(e){return ''+e}
              T.update(1/60,q,E);if(k<600)continue;if(g!=='npc')F.v+=q.v;
              for(const n of T.npcs){if(n.ced&&!vu.has(n)&&!n.moto){vu.add(n);ty[n.ced.type]=(ty[n.ced.type]||0)+1}if(n.fusee){fus.add(n);F.n++;F.inter+=n.mode==='interfile';F.vm=Math.max(F.vm||0,n.v*3.6|0)}if(n.mode==='emerg'){em++;cor+=!!n.cor;ve+=n.v;
                if(k%15===0){for(const o of T.npcs)if(o!==n&&o.mode!=='branche'){const d=Math.abs((o.s-n.s+L*1.5)%L-L/2);if(d<(n.len+o.len)/2-.1&&Math.abs(n.lat-o.lat)<(n.wid+o.wid)/2-.15)hits++}if(Math.abs(n.lat-n.latT)>1)ch++;}}}}
             q.gyro=null;return JSON.stringify({reactions:ty,urg_s:(em/60).toFixed(0),couloir:em?(100*cor/em).toFixed(0)+'%':'-',vUrg:em?(ve/em*3.6).toFixed(0):'-',hits,vJoueur:(F.v/5400*3.6).toFixed(0),fous:fus.size,fousInter:F.n?(100*F.inter/F.n).toFixed(0)+'%':'-',fousVmax:F.vm})}""",[lv,g]),flush=True)
    b.close()
