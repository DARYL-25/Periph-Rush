# voir.py fichier.pkl "nom:u ..." : boîtes de la taille d'une voiture tous les 7 m sur le chemin, caméra derrière et au-dessus
import sys,time,cv2,pickle,numpy as np,json
from monde import dens,sl
from playwright.sync_api import sync_playwright
C=pickle.load(open(sys.argv[1],'rb')); V=[]
rec,haut=(float(q) for q in (sys.argv[3] if len(sys.argv)>3 else '20,9').split(','))
for a in sys.argv[2].split(' '):
    n,u=a.rsplit(':',1); u=float(u); Q,t=dens(C[n],1.); i=min(int(u),len(Q)-3); g=lambda j:Q[np.clip(int(j),0,len(Q)-1)]; j0=max(0,i-6); d=g(min(i+4,len(Q)-1))-g(max(i-4,0)); d/=np.hypot(d[0],d[2])+1e-9
    B=[[*g(k).tolist(),float(np.arctan2(*(g(k+2)-g(k-2))[[0,2]]))] for k in range(i-28,i+50,7) if 0<=k<len(Q)]
    c=g(i); s,l=sl(np.array([c[0]]),np.array([c[2]])); V.append((a,float(s[0]),float(l[0]),B,(c-d*rec+[0,haut,0]).tolist(),(c+d*12+[0,.5,0]).tolist()))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':560,'height':340}); pg.set_default_timeout(200000); pg.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
    I=[]
    for a,s,l,B,e,t in V:
        pg.evaluate("""async([s,B,e,t])=>{const P=__periph,T=P.THREE_;s=Math.max(5,Math.min(17700,s-60));P.player.s=s;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,4);P.ambience.startDay(14.5,'soleil');P.step(2);
        if(window.gB)P.scene.remove(gB);window.gB=new T.Group();B.forEach((q,i)=>{const m=new T.Mesh(new T.BoxGeometry(1.85,1.1,4.4),new T.MeshBasicMaterial({color:i%2?0xff2040:0x20c0ff}));m.position.set(q[0],q[1]+.75,q[2]);m.rotation.y=q[3];gB.add(m)});P.scene.add(gB);
        const c=P.camera.clone();c.position.set(...e);c.lookAt(...t);c.fov=62;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.present(P.scene,c);P.present(P.scene,c)}""",[s,B,e,t])
        pg.evaluate("document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})");pg.screenshot(path='/tmp/v.png'); im=cv2.imread('/tmp/v.png'); cv2.putText(im,f'{a} s{int(s)} l{int(l)}',(8,24),0,.7,(0,0,0),4); cv2.putText(im,f'{a} s{int(s)} l{int(l)}',(8,24),0,.7,(255,255,255),2); I.append(im)
    b.close()
NC=int(sys.argv[4]) if len(sys.argv)>4 else 4
while len(I)%NC: I.append(I[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+NC]) for k in range(0,len(I),NC)]),[1,86])
