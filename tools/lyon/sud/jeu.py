import sys,time,json
from playwright.sync_api import sync_playwright
def run(S,st=3,out='/tmp/j',w=1180,h=545,hour=14.5,q='',cam=None,extra='',dt=0):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':w,'height':h}); pg.set_default_timeout(150000)
        pg.on('pageerror',lambda e:print('ERR',str(e)[:600])); pg.on('console',lambda m:print('C',m.type,m.text[:400]) if m.type in('error','warning') and 'GL Driver' not in m.text else None); pg.on('response',lambda r:print(r.status,r.url) if r.status>=400 else None)
        pg.goto('http://127.0.0.1:8814/?test&ville=lyon'+q); t=time.time()
        while time.time()-t<260 and not pg.evaluate('!!(window.__periph&&window.__periph.step)'): time.sleep(1)
        print('boot',round(time.time()-t)); pg.evaluate("__periph.renderer.setAnimationLoop(null);document.getElementById('m-play').click();__periph.step(2)")
        if extra: print(pg.evaluate(extra))
        for k,s in enumerate(S):
            c=None
            if isinstance(s,(list,tuple)): s,c=s
            pg.evaluate("async(s)=>{const P=__periph;P.player.s=s;P.player.lat=5;P.player.v=22;P.world.prebuild(s);P.traffic.reset(s);await P.world.attendre(s,11);}",s)
            pg.evaluate("([h,st])=>{const P=__periph;P.ambience.startDay(h,'soleil');P.game._night=null;P.game.applyNight?.();P.step(st||3)}",[hour,st])
            if c: pg.evaluate("(c)=>{const P=__periph;P.vue(c)}",c)
            pg.screenshot(path=f'{out}{k}.png'); print(s,pg.evaluate("(()=>{const i=__periph.renderer.info;return [i.render.calls,i.render.triangles,i.memory.textures,i.memory.geometries]})()"),flush=True)
        b.close()
if __name__=='__main__': run([float(a) for a in sys.argv[1:]])
