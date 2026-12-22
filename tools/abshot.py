"""Vues « Street View » : caméra à 2,5 m sur la voie, à des abscisses ABSOLUES de la piste.
Usage : python3 tools/abshot.py prefix s1,s2[:yawdeg[:pitch[:fov]]] ...   (env : LATC=4, HC=2.5, HOUR=11, WX=soleil, SIZE=1200x675, HI=1)
"""
import base64, os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.environ.get
W, H = map(int, E("SIZE", "1200x675").split("x"))
out = E("OUT", os.path.join(ROOT, "tools", "snaps")); os.makedirs(out, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": W, "height": H})
    logs = []
    pg.on("console", lambda m: logs.append(f"[{m.type}] {m.text[:1500]}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: logs.append(f"[pageerror] {e}"))
    t0 = time.time()
    pg.goto("http://127.0.0.1:8814/?test" + E("Q", ""), wait_until="load")
    for _ in range(600):
        pg.wait_for_timeout(500)
        if pg.evaluate("!!(window.__periph && window.__periph.step)"): break
    else: print("\n".join(logs)); raise SystemExit("boot timeout")
    pg.evaluate("document.getElementById('m-play').click()"); pg.evaluate("window.__periph.step(3)")
    print("boot", round(time.time() - t0, 1))
    for spec in sys.argv[2].split("@@" if "@@" in sys.argv[2] else ","):
        f = spec.split(":"); s = float(f[0]); yaw = float(f[1]) if len(f) > 1 else 0; pit = float(f[2]) if len(f) > 2 else 5; fov = float(f[3]) if len(f) > 3 else 60
        r = pg.evaluate("""([s, yaw, pit, fov, latc, hc, hour, wx, tl, ev, W0]) => {
          const P = window.__periph, t = P.track; P.player.bundle.group.visible = true;
          P.player.s = s; P.player.lat = 7; P.player.v = 0; P.traffic.level = tl; P.world.trafficLevel = tl; P.traffic.reset(s);
          P.ambience.startDay(hour, wx); P.game._night = null; P.game.applyNight();
          for (const [k, c] of P.world.chunks) P.scene.remove(c.group);
          P.world.chunks.clear(); P.world.prebuild(s); P.step(4);
          const pg = P.player.bundle.group; pg.visible = false;
          const p = {}; t.pointAt(s, p); const cam = P.camera; cam.fov = fov; cam.updateProjectionMatrix();
          cam.position.set(p.x + p.rx * latc, p.y + hc, p.z + p.rz * latc);
          const a = Math.atan2(-p.rx, p.rz);
          const q = {}; t.pointAt(s + 30, q);
          const h = Math.atan2(q.x - p.x, q.z - p.z) - yaw * Math.PI / 180, e = pit * Math.PI / 180;
          cam.lookAt(cam.position.x + Math.sin(h) * Math.cos(e), cam.position.y + Math.sin(e), cam.position.z + Math.cos(h) * Math.cos(e));
          if (ev) (0, eval)(ev); if (P.pipe) { P.pipe.reset = true; for (let i = 0; i < 10; i++) P.present(P.scene, cam, { dt: i ? .016 : 9 }); } else P.renderer.render(P.scene, cam);
          const i = P.renderer.info.render, m = P.renderer.info.memory, o = { calls: P.pipe ? P.pipe.info.calls : i.calls, tris: P.pipe ? P.pipe.info.tris : i.triangles, tex: m.textures, geo: m.geometries, img: P.snap(W0, 0.85) };
          return o;
        }""", [s, yaw, pit, fov, float(E("LATC", "4")), float(E("HC", "2.5")), float(E("HOUR", "11")), E("WX", "soleil"), float(E("TL", "0.3")), f[4] if len(f) > 4 and f[4] else E("EV", ""), W])
        data = r.pop("img")
        n = f"{sys.argv[1]}_{int(s)}" + (f"_{int(yaw)}" if yaw else "") + (f[5] if len(f) > 5 else "")
        open(os.path.join(out, n + ".jpg"), "wb").write(base64.b64decode(data.split(",", 1)[1])); print(n, r)
    for l in logs[:20]: print(l)
    b.close()
