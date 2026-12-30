// ============================================================
// Périph' Rush — service worker (hors-ligne)
// À CHAQUE déploiement : incrémenter V (= PERIPH_V d'index.html), puis python3 tools/build.py.
// v37 : ne doit JAMAIS pouvoir bloquer le chargement — installation minuscule, page demandée au réseau
// d'abord, cache interrogé avec délai maximal, gros fichiers mis en cache après le démarrage du jeu.
// ============================================================

const V = '76', CACHE = 'periph-v' + V;
const CORE = ['./', 'index.html', 'css/style.css', 'dist/app-' + V + '.js'];
// v65 : les versions détaillées (_hi, _int : 3 à 4,5 Mo par voiture) ne sont plus téléchargées d'avance ; elles sont gardées hors ligne quand on choisit la voiture
const ASSETS = [
  '.',
  'index.html',
  'manifest.webmanifest',
  'css/style.css',
  'fonts/barlow-semi-condensed-latin-500-normal.woff2', 'fonts/barlow-semi-condensed-latin-600-normal.woff2',
  'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png',
  'assets/cars58/feux.json', 'assets/cars61/u6.glb', 'assets/cars61/u6_far.glb', 'assets/cars61/u6_ufar.glb', 'assets/cars61/u10.glb', 'assets/cars61/u10_far.glb', 'assets/cars61/u10_ufar.glb', 'assets/cars61/u14.glb', 'assets/cars61/u14_far.glb', 'assets/cars61/u14_ufar.glb', 'assets/cars61/u17.glb', 'assets/cars61/u17_far.glb', 'assets/cars61/u17_ufar.glb',
  
  'assets/cars57/lutece.glb', 'assets/cars57/mistral.glb', 'assets/cars57/aurore.glb', 'assets/cars57/concorde.glb', 'assets/cars57/taxi.glb', 'assets/cars57/riviera.glb', 'assets/cars57/atlas.glb', 'assets/cars57/odyssee.glb', 'assets/cars57/furia.glb', 'assets/cars57/tramontane.glb', 'assets/cars57/tramontane_far.glb', 'assets/cars57/tramontane_ufar.glb', 'assets/cars57/meridien.glb', 'assets/cars57/meridien_far.glb', 'assets/cars57/meridien_ufar.glb',
  'assets/cars57/lutece_far.glb', 'assets/cars57/mistral_far.glb', 'assets/cars57/aurore_far.glb', 'assets/cars57/concorde_far.glb', 'assets/cars57/taxi_far.glb', 'assets/cars57/riviera_far.glb', 'assets/cars57/atlas_far.glb', 'assets/cars57/odyssee_far.glb', 'assets/cars57/furia_far.glb',
  'assets/cars57/lutece_ufar.glb', 'assets/cars57/mistral_ufar.glb', 'assets/cars57/aurore_ufar.glb', 'assets/cars57/concorde_ufar.glb', 'assets/cars57/taxi_ufar.glb', 'assets/cars57/riviera_ufar.glb', 'assets/cars57/atlas_ufar.glb', 'assets/cars57/odyssee_ufar.glb', 'assets/cars57/furia_ufar.glb',
  'assets/cars45/m_maxi.glb', 'assets/cars45/m_maxi_far.glb', 'assets/cars45/m_maxi_ufar.glb', 'assets/cars45/m_scoot.glb', 'assets/cars45/m_scoot_far.glb', 'assets/cars45/m_scoot_ufar.glb', 'assets/cars45/m_road.glb', 'assets/cars45/m_road_far.glb', 'assets/cars45/m_road_ufar.glb', 'assets/cars45/m_trail.glb', 'assets/cars45/m_trail_far.glb', 'assets/cars45/m_trail_ufar.glb', 'assets/cars45/m_livreur.glb', 'assets/cars45/m_livreur_far.glb', 'assets/cars45/m_livreur_ufar.glb',
  'assets/cars57/police_pn.glb', 'assets/cars57/police_pn_far.glb', 'assets/cars57/police_pn_ufar.glb', 'assets/cars45/crs_van.glb', 'assets/cars45/crs_van_far.glb', 'assets/cars45/crs_van_ufar.glb', 'assets/fleet/w_heavy.glb', 'assets/cars45/m_police.glb', 'assets/cars45/m_police_far.glb', 'assets/cars45/m_police_ufar.glb', 'assets/cars45/patrol_van.glb',
  'assets/cars56/azur_far.glb', 'assets/cars56/garance_far.glb', 'assets/cars56/onyx_far.glb', 'assets/cars56/tornade_far.glb', 'assets/cars56/foudre_far.glb', 'assets/cars56/basalte_far.glb', 'assets/cars56/bastille_ufar.glb', 'assets/cars56/rivoli_ufar.glb', 'assets/cars56/auteuil_ufar.glb', 'assets/cars56/republique_ufar.glb', 'assets/cars56/madeleine_ufar.glb', 'assets/cars56/trocadero_ufar.glb', 'assets/cars56/passy_ufar.glb', 'assets/cars56/magma_ufar.glb', 'assets/cars56/ouragan_ufar.glb', 'assets/cars56/etoile_ufar.glb', 'assets/cars56/gambetta_ufar.glb', 'assets/cars56/jasmin_ufar.glb', 'assets/cars56/nation_ufar.glb', 'assets/cars56/vincennes_ufar.glb', 'assets/cars56/odeon_ufar.glb', 'assets/cars56/voltaire_ufar.glb', 'assets/cars56/opera_ufar.glb', 'assets/cars56/daumesnil_ufar.glb', 'assets/cars56/invalides_ufar.glb', 'assets/cars56/alesia_ufar.glb', 'assets/cars56/belleville_ufar.glb', 'assets/cars56/pigalle_ufar.glb', 'assets/cars56/lumiere_far.glb', 'assets/cars56/vauban_far.glb', 'assets/cars56/eclipse_far.glb', 'assets/cars56/kyoto_far.glb', 'assets/cars56/montana_far.glb', 'assets/cars56/mirage_far.glb', 'assets/matieres/cuir_n.webp', 'assets/matieres/cuir_v.webp', 'assets/matieres/tissu_n.webp', 'assets/matieres/tissu_v.webp', 'assets/matieres/grain_n.webp', 'assets/matieres/grain_v.webp', 'assets/matieres/moquette_n.webp', 'assets/matieres/moquette_v.webp', 'assets/matieres/pneu_n.webp', 'assets/matieres/pneu_v.webp', 'assets/cars56/zephyr_far.glb', 'assets/cars56/alize_far.glb',
  'assets/cars57/taxi_b.glb', 'assets/cars57/taxi_b_far.glb', 'assets/cars57/taxi_b_ufar.glb',
  'assets/cars57/vtc.glb', 'assets/cars57/vtc_far.glb', 'assets/cars57/vtc_ufar.glb',
  'assets/cars45/bus.glb', 'assets/cars45/bus_far.glb', 'assets/cars45/bus_ufar.glb',
  'assets/cars45/bus_noct.glb', 'assets/cars45/bus_noct_far.glb', 'assets/cars45/bus_noct_ufar.glb',
  'assets/cars58/semi.glb', 'assets/cars58/semi_far.glb', 'assets/cars58/semi_ufar.glb',
  'assets/cars58/semi_frigo.glb', 'assets/cars58/semi_frigo_far.glb', 'assets/cars58/semi_frigo_ufar.glb',
  'assets/cars45/semi_cit.glb', 'assets/cars45/semi_cit_far.glb', 'assets/cars45/semi_cit_ufar.glb',
  'assets/cars45/semi_pv.glb', 'assets/cars45/semi_pv_far.glb', 'assets/cars45/semi_pv_ufar.glb',
  'assets/cars45/convoi.glb', 'assets/cars45/convoi_far.glb', 'assets/cars45/convoi_ufar.glb',
  'assets/cars58/fourgon.glb', 'assets/cars58/fourgon_far.glb', 'assets/cars58/fourgon_ufar.glb',
  'assets/cars58/livraison.glb', 'assets/cars58/livraison_far.glb', 'assets/cars58/livraison_ufar.glb',
  'assets/cars45/depanneuse.glb', 'assets/cars45/depanneuse_far.glb', 'assets/cars45/depanneuse_ufar.glb',
  'assets/cars45/municipal.glb', 'assets/cars45/municipal_far.glb', 'assets/cars45/municipal_ufar.glb',
  'assets/cars45/pompiers.glb', 'assets/cars45/pompiers_far.glb', 'assets/cars45/pompiers_ufar.glb',
  'assets/cars45/laveuse.glb', 'assets/cars45/laveuse_far.glb', 'assets/cars45/laveuse_ufar.glb',
  'assets/cars57/smur_vl.glb', 'assets/cars57/smur_vl_far.glb', 'assets/cars57/smur_vl_ufar.glb', 'assets/cars45/samu_umh.glb', 'assets/cars45/samu_umh_far.glb', 'assets/cars45/samu_umh_ufar.glb', 'assets/cars57/auto_ecole.glb', 'assets/cars57/auto_ecole_far.glb', 'assets/cars57/auto_ecole_ufar.glb', 'assets/cars45/patrol_van_far.glb', 'assets/cars45/patrol_van_ufar.glb',
  'assets/hdri/day.webp', 'assets/hdri/overcast.webp', 'assets/hdri/evening.webp', 'assets/hdri/night.webp', 'assets/hdri/studio.webp',
  'assets/real51/a0.webp', 'assets/real51/a1.webp', 'assets/real51/a2.webp', 'assets/real51/a3.webp', 'assets/real51/a4.webp', 'assets/real51/a5.webp', 'assets/real51/g0.webp', 'assets/real51/leaves.webp', 'assets/real51/n0.webp', 'assets/real51/noise.webp', 'assets/real51/road.webp', 'assets/real51/roadn.webp',
  'assets/fonts/barlow-condensed-latin-600-normal.woff2', 'assets/fonts/barlow-condensed-latin-700-normal.woff2', 'assets/fonts/barlow-condensed-latin-800-italic.woff2', 'assets/fonts/barlow-condensed-latin-900-italic.woff2',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE.map((a) => new Request(a, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => {
    const old = keys.filter((k) => k !== CACHE);
    // ménage et relance NON attendus : tant que l'activation dure, toutes les requêtes de la page sont en attente
    old.forEach((k) => caches.delete(k));
    // une seule fois : une page v32-v37 bloquée au chargement repart d'elle-même sur cette version
    if (old.some((k) => /^periph-v3[2-7]$/.test(k))) setTimeout(() => self.clients.matchAll({ type: 'window' }).then((l) => l.forEach((w) => w.navigate(w.url).catch(() => {}))), 50);
    return self.clients.claim();
  }));
});

const wait = (p, ms) => Promise.race([p, new Promise((r) => setTimeout(r, ms))]).catch(() => undefined);
const lookup = (req) => caches.open(CACHE).then((c) => c.match(req, { ignoreSearch: true }));
const keep = (req, res) => { if (res.status === 200 && res.type === 'basic') { const k = res.clone(); caches.open(CACHE).then((c) => c.put(req, k)).catch(() => {}); } return res; };

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || req.headers.has('range') || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') {   // réseau d'abord, copie locale si rien au bout de 4 s
    const net = fetch(req);
    e.respondWith(wait(net, 4000).then(async (r) => r || (await wait(lookup(req), 2000)) || net));
    return;
  }
  e.respondWith(wait(lookup(req), 2500).then((hit) => hit || fetch(req).then((r) => keep(req, r))));
});

self.addEventListener('message', (e) => {
  if (e.data !== 'precache') return;
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    for (const a of ASSETS) { try { if (!(await c.match(a, { ignoreSearch: true }))) { const r = await fetch(a); if (r.status === 200) await c.put(a, r); } } catch (x) { return; } }
  })());
});
