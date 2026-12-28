// node --experimental-default-type=module tools/banc-trafic.mjs
const R=new URL('../js/',import.meta.url).href, F=process.argv[2]||'traffic.js';
const {Track}=await import(R+'track.js'); const {Ramps}=await import(R+'ramps.js'); const {Traffic}=await import(R+F); const {loopDelta,wrap}=await import(R+'utils.js');
const track=new Track(); track.ramps=track.ramps||new Ramps(track);
const fleet={add:()=>({group:{position:{set(){},x:0,y:0,z:0},rotation:{set(){}}},brake:{visible:false}}),remove(){}};
const nm=['fluide','chargé','pointe','dense']; const L=track.length,dt=1/60;
for(const lv of [0,1,3,2]){
  const T=new Traffic({},null,track,{},fleet); T.level=lv; T.hour=14; const pl={s:6000,lat:5,v:10,len:4.3,wid:1.8,laneIndex:1}; T.reset(pl.s);
  let big=0,ts=0,n=0,v=0,j=0,hard=0,vhard=0,lc=0,ab=0,ov=0,cl=0,stop=0,cpu=0,osc=0,npc=0,ent=[],brk=0,fl=0; const pa=new Map(), en=new Map(), pb=new Map(); const vl=[[0,0],[0,0],[0,0],[0,0]];
  const sl=T.startLaneChange.bind(T); T.startLaneChange=(a,b)=>{lc++;return sl(a,b)}; const al=T.abortLaneChange.bind(T); T.abortLaneChange=a=>{ab++;return al(a)};
  const ro=T.resolveOverlaps.bind(T); T.resolveOverlaps=o=>{const m=T.npcs.map(q=>[q.s,q.lat]); ro(o); T.npcs.forEach((q,i)=>{if(Math.abs(q.s-m[i][0])>1e-6||Math.abs(q.lat-m[i][1])>1e-6)ov++; if(Math.abs(q.s-m[i][0])>.05||Math.abs(q.lat-m[i][1])>.05)big++})};
  for(let k=0;k<60*300;k++){
    const nb=T.npcs.filter(q=>Math.abs(q.lat-pl.lat)<2); let g=1e9,ld=null; for(const q of nb){const d=loopDelta(q.s,pl.s,L)-(q.len+4.3)/2; if(d>-2&&d<g){g=d;ld=q}}
    const vt=Math.min(14,ld?ld.v+(g-6-pl.v*1.0)*.4:14); pl.v=Math.max(0,pl.v+Math.max(-6,Math.min(2.5,(vt-pl.v)*1.5))*dt); pl.s=wrap(pl.s+pl.v*dt,L);
    const a=performance.now(); T.update(dt,pl,null); cpu+=performance.now()-a; npc+=T.npcs.length;
    for(const q of T.npcs){ n++; v+=q.v; const d=(q.acc-(pa.get(q)??q.acc))/dt; j+=Math.abs(d); pa.set(q,q.acc); if(q.acc<-3.5)hard++; if(q.acc<-6)vhard++; if(q.v<.3)stop++; if(q.mode==='lane'&&q.laneT>=1&&vl[q.lane]){vl[q.lane][0]+=q.v;vl[q.lane][1]++}
      const b=q.acc<-.9; const B=q.bundle.brake.visible; if(pb.has(q)&&pb.get(q)!==B)fl++; pb.set(q,B);
      if(q.mode==='enter'){en.set(q,(en.get(q)||0)+(q.v<1?dt:0))} else if(en.has(q)){ent.push(en.get(q));en.delete(q)} }
  }
  for(const w of en.values()) if(w>1) ent.push(w); ent.sort((a,b)=>a-b); const mn=n/60/60; // véhicule-minutes
  console.log(nm[lv].padEnd(8),'véh',(npc/18000).toFixed(0),'v',(v/n*3.6).toFixed(1),'arrêt%',(100*stop/n).toFixed(1),'jerk',(j/n).toFixed(2),'dur%',(100*hard/n).toFixed(2),'urg%',(100*vhard/n).toFixed(3),'chgt/véh.min',(lc/mn).toFixed(2),'renonce',(ab/Math.max(1,lc)*100).toFixed(0)+'%','calage/min',(ov/5).toFixed(0),"saut>5cm/min",(big/5).toFixed(1),'feux/véh.min',(fl/mn).toFixed(1),'entrées',ent.length,'att.moy',(ent.reduce((a,b)=>a+b,0)/Math.max(1,ent.length)).toFixed(1),'max',(ent.at(-1)||0).toFixed(1),'voies',vl.map(q=>(q[0]/Math.max(1,q[1])*3.6).toFixed(0)).join('/'),'ms',(cpu/18000).toFixed(3));
}
