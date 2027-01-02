import time,sys,json
from playwright.sync_api import sync_playwright
V=sys.argv[1]; LV=[int(x) for x in sys.argv[2].split(',')]; S=[int(x) for x in sys.argv[3].split(',')]; T=int(sys.argv[4]) if len(sys.argv)>4 else 150
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(550000); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville='+V)
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    for lv in LV:
        for s in S:
            print(V,'niv',lv,'s',s,pg.evaluate("""([lv,s0,Tm])=>{const P=__periph,T=P.traffic,E=P.events||P.game.events,K=P.track,q=P.player,L=K.length;P.world.update=()=>{};for(const e of E.active.slice())E.dispose(e);E.active.length=0;T.level=lv;q.reset(null,s0);q.v=8;T.reset(s0);const R={n:0,vmoy:0,arret:0,immobSansRaison:0,travers:0,lc:0,abort:0,choc:0,diff:0,interfile:0,motos:0,motoVoie:0,dist:0,recul:0};
          const w=new Map();const a0=T.abortLaneChange.bind(T),s1=T.startLaneChange.bind(T);T.abortLaneChange=(n)=>{R.abort++;a0(n)};T.startLaneChange=(n,t)=>{const f=n.laneTo;s1(n,t);if(n.laneTo!==f)R.lc++};
          let k=0;for(;k<60*Tm;k++){ // joueur : suit la voie 1
            let g=1e9,vl=99;for(const n of T.npcs){const d=(n.s-q.s+L*1.5)%L-L/2;if(d>0&&d<90&&Math.abs(n.lat-q.lat)<1.9){const h=d-(n.len+q.len)/2;if(h<g){g=h;vl=n.v}}}
            const vw=Math.min(K.lyon?19:14,Math.max(0,g<60?vl+(g-3-q.v*1)*.5:99));q.v+=Math.max(-7/60,Math.min(2.5/60,vw-q.v));q.v=Math.max(0,q.v);q.s=(q.s+q.v/60)%L;R.dist+=q.v/60;const ln=Math.min(1,K.lanesAt(q.s)-1);const tg=T.lc(ln,q.s);q.lat+=Math.max(-.03,Math.min(.03,tg-q.lat));E.nextAt=1e9;
            T.update(1/60,q,E);
            if(k<600||k%30)continue;for(const n of T.npcs){const d=(n.s-q.s+L*1.5)%L-L/2;if(Math.abs(d)>250||n.mode==='branche')continue;R.n++;R.vmoy+=n.v*3.6;if(n.moto){R.motos++;if(n.mode==='interfile')R.interfile++;else if(n.mode==='lane')R.motoVoie++}if(n.v<.5)R.arret++;const o=w.get(n)||{i:0,t:0};if(n.mode==='lane'){if(n.v<1&&n._gap>9){if(++o.i===6)R.immobSansRaison++}else o.i=0;if(n.v<1&&Math.abs(n.lat-T.lc(n.laneTo,n.s))>.8&&Math.abs(n.yieldOff)<.2){if(++o.t===8)R.travers++}else o.t=0}w.set(n,o)}
            const l=T.npcs;for(let i=0;i<l.length;i++)for(let j=i+1;j<l.length;j++){const d=Math.abs((l[j].s-l[i].s+L*1.5)%L-L/2);if(d<(l[i].len+l[j].len)/2-.1&&Math.abs(l[i].lat-l[j].lat)<(l[i].wid+l[j].wid)/2-.15&&l[i].mode!=='branche'&&l[j].mode!=='branche'){R.choc++;(R.qui=R.qui||{});const a=l[i],c=l[j],z=(u)=>u.id+':'+u.mode+(u.laneT<1?'~':'')+(u.gl?'gl':'')+(u.exitPlan?'X':'')+(u.forced?'F':''),kk=z(a)+'/'+z(c)+' dlat'+(c.lat-a.lat).toFixed(1)+' v'+a.v.toFixed(0)+','+c.v.toFixed(0);R.qui[kk]=(R.qui[kk]||0)+1}}}
          T.abortLaneChange=a0;T.startLaneChange=s1;const ec=R.n;R.npcs=Math.round(R.n/((k-600)/30));R.vmoy=(R.vmoy/ec).toFixed(1);R.arret=(100*R.arret/ec).toFixed(1)+'%';R.dist=Math.round(R.dist);R.interfile=(100*R.interfile/Math.max(1,R.motos)).toFixed(0)+'%motos';delete R.n;delete R.diff;delete R.recul;return JSON.stringify(R)}""",[lv,s,T])[1:-1],flush=True)
    b.close()
