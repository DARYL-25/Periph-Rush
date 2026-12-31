# vues le long d'une trajectoire : clé,abscisse[,recul]  (eye 3 m au-dessus, 22 m avant)
import sys,json,time,cv2,numpy as np
from playwright.sync_api import sync_playwright
J='/home/claude/periph-rush/js/'; tf=open(J+'lyon-files-data.js').read(); i=tf.index('LY_CHEMINS = ')+13; CH=json.loads(tf[i:tf.index(';\n',i)]); tb=open(J+'lyon-branches-data.js').read(); ib=tb.index('LY_BRANCHES = ')+14; BR={q['nom']:q for q in json.loads(tb[ib:tb.index(';',ib)])}
G=np.array(json.load(open('/home/claude/l84/geom.json')))
def pt(k,u):
    p=np.array(BR[k[2:]]['P']).reshape(-1,3)[:,[0,2,1]] if k[:2]=='b:' else np.cumsum(np.array(CH[k]).reshape(-1,3),0)/100.; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,2]],axis=0).T))]; return [float(np.interp(u,d,p[:,j])) for j in range(3)]
V=[]
for a in sys.argv[1].split():
    q=a.split(','); k,u=q[0],float(q[1]); r=float(q[2]) if len(q)>2 else 22; hh=float(q[3]) if len(q)>3 else 3; e=pt(k,max(0,u-r)); t=pt(k,u+3); e[1]+=hh; t[1]+=.6; s=int(np.hypot(G[:,0]-t[0],G[:,1]-t[2]).argmin()); V.append((s,e,t))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':900,'height':500}); pg.set_default_timeout(200000); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);document.querySelectorAll('body>*').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.display='none'})"); I=[]
    for v in V:
        pg.evaluate("""async([s,e,t])=>{const P=__periph,T=P.THREE_;P.player.s=s;P.player.lat=5;P.player.v=20;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);P.ambience.startDay(14.5,'soleil');P.game._night=null;P.game.applyNight?.();P.step(4);const c=P.camera.clone();c.position.set(...e);c.lookAt(...t);c.fov=55;c.near=.3;c.updateProjectionMatrix();c.updateMatrixWorld(true);P.player.bundle.group.visible=false;P.world.update?.(s);P.renderer.setRenderTarget(null);P.renderer.render(P.scene,c)}""",[v[0],v[1],v[2]])
        pg.evaluate("document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'})"); pg.screenshot(path='/tmp/v.png'); I.append(cv2.imread('/tmp/v.png'))
    b.close()
if len(I)%2: I.append(I[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),[1,88])
