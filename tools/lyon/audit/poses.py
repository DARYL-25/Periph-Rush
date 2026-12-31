# toutes les voitures visibles (périphérique, bretelles, routes voisines, sens opposé), 4 fois par seconde
import time,sys,json
from playwright.sync_api import sync_playwright
A,B,LV=map(int,sys.argv[1:4])
JS="""([A,B,LV])=>{const P=__periph,T=P.traffic,Q=P.quai,q=P.player,K=P.track;P.world.update=()=>{};T.level=LV;window.S={A,B};window.D=A;const LL=K.length;q.s=A%LL;q.v=22;T.reset(A%LL);Q.dernier=null;let id=0;const ids=new Map(),prev=new Map(),R=[],E=[];window.R=R;window.E=E;window.f=0;const p={};
 window.go=(n)=>{for(let i=0;i<n&&D<B;i++){window.f++;const g=K.glissement(q.s,q.s+22/60);D+=22/60;q.s=(q.s+22/60)%LL;q.lat=5;T.update(1/60,q,null);P.game.peage?.update(1/60,{player:q,ui:{popup(){}},runId:1,state:'x',audio:{}});Q.update(1/60,q.s);
  if(f%6)continue;K.pointAt(q.s,p);const cur=new Map();
  const add=(o,b,ty,s,lat,L,W,vis,ex)=>{if(!ids.has(o))ids.set(o,++id);const G=b.group.position,r=b.group.rotation;const dx=G.x-p.x,dz=G.z-p.z,av=dx*p.tx+dz*p.tz,la=dx*p.rx+dz*p.rz;const e=[ids.get(o),ty,+s.toFixed(1),+lat.toFixed(2),+G.x.toFixed(2),+G.y.toFixed(2),+G.z.toFixed(2),+r.y.toFixed(3),L,W,+av.toFixed(0),+la.toFixed(0),vis?1:0,ex,Math.round(D)];if(vis)cur.set(o,e);if(f%12===0&&vis&&av>-60&&av<420)R.push(e)};
  for(const n of T.npcs)add(n,n.bundle,'N'+(n.mode==='branche'?'b:'+n.br.nom:n.mode),n.s,n.lat,n.len,n.wid,true,n.laneT<1||n.gl?1:0);
  Q.voies.forEach((v,i)=>{for(const c of v.cars)add(c,c.b,'Q'+i,0,c.d,c.L,1.85,true,0)});
  for(const o of T.oncoming)add(o,o.bundle,'O',o.s,o.lane,o.len,1.85,o.bundle.group.visible,0);
  if(f>12){for(const[o,e]of cur)if(!prev.has(o))E.push(['+',...e]);for(const[o,e]of prev)if(!cur.has(o))E.push(['-',...e])}prev.clear();for(const[o,e]of cur)prev.set(o,e)}return D>=B}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':300,'height':150}); pg.set_default_timeout(500000); pg.on('pageerror',lambda e:print(str(e)[:300])); pg.goto('http://127.0.0.1:8814/?test&ville=lyon')
    while not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
    pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2);__periph.renderer.setAnimationLoop(null)")
    pg.evaluate("__periph.renderer.setAnimationLoop(null)"); pg.evaluate(JS+"",[A,B,LV])
    while not pg.evaluate("go(1200)"): pass
    json.dump({'R':pg.evaluate('R'),'E':pg.evaluate('E')},open(f'poses{LV}.json','w')); print(len(pg.evaluate('E')))
    b.close()
