# pilote automatique : joue les missions jusqu'au bout
import time,cv2,numpy as np,sys
from playwright.sync_api import sync_playwright
V=sys.argv[1]; LV=int(sys.argv[3]); I=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':932,'height':430},has_touch=True); pg.set_default_timeout(580000); pg.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    pg.goto('http://127.0.0.1:8814/?test&ville='+V)
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("lv=>{__periph.renderer.setAnimationLoop(null);__periph.game.ui.prog.data.settings.traffic=lv}",LV)
    for id in sys.argv[2].split(','):
        pg.evaluate("i=>{document.getElementById('m-missions').click();document.querySelectorAll('.mission')[i].click()}",['colis','samu','ambu','vsav','crsauto','police','crs','patrouille'].index(id))
        for _ in range(60):
            time.sleep(.3)
            if pg.evaluate("__periph.game.state==='running'&&!!__periph.game.missions.m"): break
        pg.evaluate("__periph.renderer.setAnimationLoop(null)")
        r=pg.evaluate("""async([ph])=>{const P=__periph,G=P.game,M=G.missions,m=M.m,pl=P.player,T=P.traffic,K=P.track,L=K.length,log=[];const upd=pl.update,wu=P.world.update,pc=pl.updateCamera;P.world.update=()=>{};if(M.genre())M.basculer();let ln=pl.laneIdx||1,cd=0,hits=0;const h0=G.hit.bind(G);G.hit=(a,b,c)=>{hits++;if(hits<4)log.push('choc '+b+(c?c.id:'')+' '+m.etapes[m.etape]);if(c)c.lat+=0};
          pl.update=function(dt){const s=pl.s,N=K.lanesAt(s);cd-=dt;const e=m.etapes[m.etape];ln=Math.min(ln,N-1);
            const lead=(k,C)=>{const c=C??T.lc(k,s);let g=150,v=40;for(const n of T.npcs){if(n.mode==='branche')continue;const d=(n.s-s+L*1.5)%L-L/2;if(d>-pl.len&&d<150&&Math.abs(n.lat-c)<(n.wid+pl.wid)/2+(C!=null?.02:.35)){const q=d-(n.len+pl.len)/2;if(q<g){g=q;v=n.v}}}for(const o of P.events.obstacles()){const d=(o.s-s+L*1.5)%L-L/2;if(d>-4&&d<150&&Math.abs(o.lat-c)<(o.wid+pl.wid)/2+.2){const q=d-(o.len+pl.len)/2-3;if(q<g){g=q;v=0}}}return[g,v]};
            let [g,v]=lead(ln);if(cd<=0&&g<14+pl.v*2){let b=null,bq=g+v*3+8;for(const k of[ln-1,ln+1])if(k>=0&&k<N){const c=T.lc(k,s);const occ=T.npcs.some(n=>{const d=(n.s-s+L*1.5)%L-L/2;return n.mode!=='branche'&&Math.abs(n.lat-c)<(n.wid+pl.wid)/2+.3&&d>-(n.len+pl.len)/2-4-Math.max(0,n.v-pl.v)*2&&d<(n.len+pl.len)/2+4})||P.events.obstacles().some(o=>{const d=(o.s-s+L*1.5)%L-L/2;return d>-8&&d<30&&Math.abs(o.lat-c)<(o.wid+pl.wid)/2+.3});if(occ)continue;const[q,w]=lead(k);if(q+w*3>bq){bq=q+w*3;b=k}}if(b!=null){ln=b;cd=3}}
            if(pl.gyro&&pl.gyro!=='orange'&&N>1){const f=T.flux(s,60);if(!m.co&&f&&f.v<5.5&&pl.v<5)m.co=1;else if(m.co&&(!f||f.v>9))m.co=0}else m.co=0;if(e==='scene'&&(m.distS??1e9)<60)m.co=0;if(m.co){ln=ln>1?1:ln;const q=lead(0,T.ic(0,s));g=q[0];v=q[1]}const tg=m.co?T.ic(0,s):T.lc(ln,s),y=(pl.lat-tg);if(Math.abs(y)>.5&&!m.co){const[a,c]=lead(Math.round(ln));if(a<g){g=a;v=c}}
            let vm=m.co?9:K.lyon?30:21;if(e==='scene'){const d=(m.sceneS-s+L*1.5)%L-L/2-pl.len/2-2.4;if(d<400)vm=Math.min(vm,Math.sqrt(Math.max(0,d-22)*2*2.6))}
            const vw=Math.min(vm,Math.max(0,g<90?v+(g-4-pl.v*.9)*.45:99));if(pl.v<.5){m.st=(m.st||0)+dt;if(m.st>12&&!m.sl){m.sl=1;let L0=null,G0=99;for(const n of T.npcs){const d=(n.s-s+L*1.5)%L-L/2,q=d-(n.len+pl.len)/2;if(d>-2&&Math.abs(n.lat-tg)<(n.wid+pl.wid)/2+.35&&q<G0){G0=q;L0=n}}log.push('BLOQUE '+(s|0)+' co'+m.co+' N'+N+' lat'+pl.lat.toFixed(1)+' tg'+tg.toFixed(1)+' e='+e+' dS'+((m.distS??0)|0)+' par '+(L0?L0.id+' '+L0.mode+' v'+L0.v.toFixed(1)+' lat'+L0.lat.toFixed(2)+' gap'+G0.toFixed(1)+' ced'+(L0.ced?L0.ced.type:'-')+' y'+L0.yieldOff.toFixed(2)+' lane'+L0.laneTo+' niche'+L0.niche:'rien')+' flux'+JSON.stringify(T.flux(s,60)))}}else{m.st=0;if(pl.v>3)m.sl=0}pl.ax=Math.max(-5,Math.min(2.2,(vw-pl.v)*2));pl.v=Math.max(0,pl.v+pl.ax*dt);pl.s=(s+pl.v*dt)%L;pl.distance+=pl.v*dt;pl.lat+=Math.max(-1.6*dt,Math.min(1.6*dt,(tg-pl.lat)))*(Math.min(1,pl.v/3));pl.laneIdx=ln;pl.wallContact=0;pl.place();
            if(m.dest&&(e==='sortie'||e==='hopital')){const d=(m.dest.s-pl.s+L*1.5)%L-L/2;if(d<5){pl.leftPeriph=true;pl.ramp=null;pl.lastRamp={j:m.dest}}}};
          const cam=P.camera;let k=0,prevE=m.etape;for(;k<60*1500&&G.state==='running';k++){G.update(1/60,cam);if(m.etape!==prevE){log.push('étape '+m.etape+' à '+m.duree.toFixed(0)+' s, reste '+m.reste.toFixed(0));prevE=m.etape}if(G.state==='crashing')break;if(ph&&m.pose>2&&m.etapes[m.etape]!=='x'&&!m.ph){m.ph=1;P.world.update=wu;P.world.prebuild(pl.s);await (P.world.attendre?.(pl.s,8));P.step(1);P.present(P.scene,P.camera);P.world.update=()=>{};const i=await createImageBitmap(document.getElementById('gl'));const c=document.createElement('canvas');c.width=932;c.height=430;c.getContext('2d').drawImage(i,0,0,932,430);window._ph=c.toDataURL('image/jpeg',.85)}if(k%3000===0)await new Promise(r=>setTimeout(r,0))}
          pl.update=upd;P.world.update=wu;G.hit=h0;return JSON.stringify({id:m.id,veh:m.vehicule,etat:G.state,titre:document.getElementById('go-title').textContent,txt:document.getElementById('go-damage').textContent,extra:document.getElementById('go-extra').textContent.slice(0,80),duree:m.duree|0,temps:m.temps|0,reste:m.reste|0,et:m.etat|0,hits,log})}""",[len(sys.argv)>4]); print(r,flush=True)
        if len(sys.argv)>4:
            u=pg.evaluate("window._ph||''"); pg.evaluate("window._ph=''")
            if u: import base64; I.append(cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1))
            time.sleep(.4); pg.screenshot(path='/tmp/v.png'); I.append(cv2.imread('/tmp/v.png'))
        pg.evaluate("()=>{const g=document.getElementById('go-menu');if(__periph.game.state==='over')g.click();else{document.getElementById('btn-pause').click();document.getElementById('p-menu').click()}__periph.renderer.setAnimationLoop(null)}")
    b.close()
if I:
    while len(I)%2: I.append(I[0]*0)
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[j:j+2]) for j in range(0,len(I),2)]),[1,88])
