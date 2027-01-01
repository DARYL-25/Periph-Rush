# vl2.py "s s s" : vue conducteur, piquets rouges = limite dure, jaunes = bas-côté ; lat caméra = près du bord droit
import sys,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
V=[float(x) for x in sys.argv[1].split()]; I=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':760,'height':400}); pg.set_default_timeout(200000); pg.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})")
    for s in V:
        pg.evaluate("""async(s)=>{const P=__periph,T=P.THREE_,K=P.track,R=K.ramps,E=P.events||P.game.events;E.nextAt=1e9;P.player.s=s;P.world.prebuild(s);await P.world.attendre(s,11);P.ambience.startDay(13,'soleil');P.traffic.npcs.forEach(n=>P.traffic.release(n.bundle));P.traffic.npcs=[];
          if(window._g)P.scene.remove(_g);const g=window._g=new T.Group(),M=[new T.MeshBasicMaterial({color:0xffdd00}),new T.MeshBasicMaterial({color:0xff0022})],q={},B=new T.BoxGeometry(.07,.7,.07);for(let d=-10;d<70;d+=1.5)for(const dr of[true,false]){const l=R.libre(s+d,dr);K.pointAt(s+d,q);const m=new T.Mesh(B,M[l.dur?1:0]);m.position.set(q.x+q.rx*l.lat,q.y+.35,q.z+q.rz*l.lat);g.add(m)}
          for(const k of R.list){const a=Math.max(s-10,k.n);for(let d=a;d<Math.min(s+70,k.s1);d+=1.5){const o=R.at(d,K.elevationAt(d)).find(x=>x.r===k);if(!o)continue;const L=R.limites(d,0,o);K.pointAt(d,q);for(const[w,c]of[[L.min-.14,L.minDoux],[L.max+.14,L.maxDoux]]){const m=new T.Mesh(B,new T.MeshBasicMaterial({color:c?0x22ff88:0x00aaff}));m.position.set(q.x+q.rx*w,o.hr+.35,q.z+q.rz*w);g.add(m)}}}P.scene.add(g);
          const w=(d,x,y)=>{K.pointAt(s+d,q);return new T.Vector3(q.x+q.rx*x,q.y+y,q.z+q.rz*x)},c=P.camera.clone(),e=K.ligne(s,K.lanesAt(s));c.position.copy(w(-12,e-1.5,3.4));c.lookAt(w(25,e+1.5,.3));c.fov=62;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.player.bundle.group.visible=false;P.fleet.update(0,c);P.present(P.scene,c);P.present(P.scene,c)}""",s); pg.screenshot(path='/tmp/v.png'); i=cv2.imread('/tmp/v.png'); cv2.putText(i,str(int(s)),(8,30),0,1,(0,0,255),2); I.append(i)
    b.close()
while len(I)%3: I.append(I[-1]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),[1,86])
