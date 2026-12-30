# géométrie réelle du jeu : triangles par tronçon (classe : 0 route axe, 1 enrobé quai, 2 autre sol quai, 3 terrain, 4 muret/mur/métal/béton, 5 immeuble, 6 photomaillage, 7 instancié)
import time,sys,base64,numpy as np
from playwright.sync_api import sync_playwright
K0,K1=int(sys.argv[1]),int(sys.argv[2])
JS="""async(k)=>{const P=__periph,W=P.world,T=P.THREE_; W.construire(k);const c=W.chunks.get(k);await c.pret;c.group.updateMatrixWorld(true);
const out=[],cl=[];const v=new T.Vector3(),p={};P.track.pointAt(k*100+50,p);const y0=p.y;
c.group.traverse(o=>{if(!o.isMesh||!o.geometry)return;if(o.parent&&!1)return;const g=o.geometry,A=g.attributes.position,I=g.index,M4=g.attributes.mat4c;let base=o===c.bat?6:o===c.imm?5:o.userData.q?1:o.material===c.route?0:o.material.customProgramCacheKey&&o.material.customProgramCacheKey()==='lysol'?3:4;
 const mats=o.isInstancedMesh?Array.from({length:o.count},(_,i)=>{const m=new T.Matrix4();o.getMatrixAt(i,m);return m.premultiply(o.matrixWorld)}):[o.matrixWorld];if(o.isInstancedMesh){base=7;let q=o;while(q){if(q.visible===false&&q!==c.group){return}q=q.parent}}
 const n=I?I.count:A.count;for(const m of mats)for(let t=0;t<n;t+=3){const a=[];let lo=1e9;for(let j=0;j<3;j++){const i=I?I.getX(t+j):t+j;v.fromBufferAttribute(A,i).applyMatrix4(m);a.push(v.x,v.y,v.z);lo=Math.min(lo,v.y)}
  if(lo>y0+14||Math.abs(a[0]-p.x)+Math.abs(a[2]-p.z)>330)continue;let C=base;if(base===1&&M4){C=Math.floor(M4.getW(I?I.getX(t):t)*6.375+.5)<.5?1:2;if(Math.floor(M4.getW(I?I.getX(t):t)*6.375+.5)>4.5)C=8}
  for(const q of a)out.push(q);cl.push(C)}});
W.oter(c);W.chunks.delete(k);const f=new Float32Array(out),u=new Uint8Array(f.buffer),h=new Uint8Array(cl);const b64=(u)=>{let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};return [b64(u),b64(h)]}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(300000); pg.on('pageerror',lambda e:print(str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    for k in range(K0,K1):
        a,c=pg.evaluate(JS,k); T=np.frombuffer(base64.b64decode(a),'f4').reshape(-1,3,3); C=np.frombuffer(base64.b64decode(c),'u1'); np.savez(f'geo/{k}.npz',t=T,c=C)
        if k%10==0: print(k,len(C),np.bincount(C,minlength=9),flush=True)
    b.close()
