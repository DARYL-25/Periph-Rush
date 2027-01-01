# lisibilité : rendu à la densité de l'iPhone, caméra qui avance à 20 m/s ; panneaux puis plaques, détails agrandis
import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
out=sys.argv[1]; V='lyon'
PAN=[(13000-6,d) for d in(70,45,28)]+[(13582,d) for d in(70,45)]+[(2290,45),(18602,35),(7000,60)]
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':874,'height':402},device_scale_factor=2); pg.set_default_timeout(280000); pg.on('pageerror',lambda e:print('ERR',str(e)[:400])); pg.on('console',lambda m:print('C',m.text[:900]) if m.type=='error' else None)
    pg.goto('http://127.0.0.1:8814/?test&ville='+V)
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'});Math.random=()=>.4")
    print('échelle',pg.evaluate("[__periph.pipe.scale,__periph.renderer.getPixelRatio(),__periph.tier]"))
    HE=sys.argv[2] if len(sys.argv)>2 else "13"
    VUE="""async([s,d,pl])=>{const P=__periph,T=P.THREE_,K=P.track,E=P.events||P.game.events,q={};E.nextAt=1e9;const s0=s-d;if(P._s!==s0){P.player.s=s0;P.world.prebuild(s0);await P.world.attendre(s0,4);P._s=s0;P.ambience.startDay(HEURE,'soleil');P.ambience.update(.1,P.player.bundle.group.position,false)}
      P.traffic.npcs.forEach(n=>P.traffic.release(n.bundle));P.traffic.npcs=[];if(pl){P.traffic.reset(s0);P.step(2);P.traffic.npcs.forEach((n,i)=>{n.s=s0+pl[i%pl.length]+Math.floor(i/pl.length)*400;n.lat=K.centre(n.s,[1,2,0][i%3]);});P.traffic.syncAll?.()}
      const c=P.camera.clone(),w=(x,l,y)=>{K.pointAt(x,q);return new T.Vector3(q.x+q.rx*l,q.y+y,q.z+q.rz*l)};const L=K.centre(s0,1);P.player.bundle.group.visible=false;
      for(let i=0;i<14;i++){const x=s0-(13-i)*.33;if(pl)P.traffic.npcs.forEach((n,j)=>{const g=n.bundle.group;const z=s0+pl[j%pl.length]+Math.floor(j/pl.length)*400-(13-i)*.33;const a=w(z,K.centre(z,[1,2,0][j%3]),0);g.position.copy(a);g.rotation.set(0,Math.atan2(q.tx,q.tz),0);g.updateMatrixWorld(true)});c.position.copy(w(x,L,2.6));c.lookAt(w(x+40,K.centre(x+40,1),2.2));c.fov=62;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.fleet.update(0,c);P.present(P.scene,c)}return P.traffic.npcs.length}""".replace('HEURE',HE)
    for s,d in PAN:
        pg.evaluate(VUE,[s,d,None]); pg.screenshot(path='/tmp/v.png'); i=cv2.imread('/tmp/v.png'); H,W=i.shape[:2]; w,h=(560,300) if d>50 else (800,430); c=i[max(0,int(H*.47)-h+int(h*.25)):int(H*.47)+int(h*.25),W//2-w//2:W//2+w//2]; c=cv2.resize(c,(840,450),interpolation=cv2.INTER_NEAREST); cv2.putText(c,f'{s} a {d} m',(8,26),0,.8,(0,0,255),2); R.append(c)
    print(pg.evaluate(VUE,[16500,0,[11,16,23,32,40,60]])); pg.screenshot(path='/tmp/v.png'); i=cv2.imread('/tmp/v.png'); H,W=i.shape[:2]; c=i[int(H*.42):int(H*.42)+450,W//2-420:W//2+420]; R.append(c)
    b.close()
while len(R)%3: R.append(R[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]),[1,93])
