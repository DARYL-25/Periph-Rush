// ============================================================
// Périph' Rush — service worker (précache versionné)
// À CHAQUE déploiement : incrémenter CACHE (periph-vN).
// Les requêtes matchent en ignoreSearch (les ?v=N de index.html).
// ============================================================

const CACHE = 'periph-v36', V = '36';
const ASSETS = [
  '.',
  'index.html',
  'manifest.webmanifest',
  'css/style.css',
  'vendor/three.module.min.js',
  'js/main.js', 'js/config.js', 'js/utils.js', 'js/track.js', 'js/plates.js',
  'js/signs.js', 'js/vehicles.js', 'js/world.js', 'js/weather.js', 'js/traffic.js',
  'js/events.js', 'js/player.js', 'js/score.js', 'js/progression.js',
  'js/audio.js', 'js/hud.js', 'js/game.js',
  'js/periph-data.js', 'js/geo.js', 'js/atlas.js', 'js/textures.js', 'js/scenery.js', 'js/signfont.js', 'js/survey.js', 'js/releve28.js', 'js/landmarks.js', 'js/fleet.js', 'js/rules.js', 'js/cockpit.js', 'js/stadium.js', 'js/people.js', 'js/police.js', 'js/mirror.js', 'js/feel.js', 'js/ambient.js', 'js/skyline.js', 'js/wildlife.js',
  'fonts/barlow-semi-condensed-latin-500-normal.woff2', 'fonts/barlow-semi-condensed-latin-600-normal.woff2',
  'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png',
  'vendor/GLTFLoader.js', 'vendor/BufferGeometryUtils.js', 'assets/clio3.glb',
  'assets/fleet/lutece_hi.glb', 'assets/fleet/lutece.glb', 'assets/fleet/mistral.glb', 'assets/fleet/aurore.glb', 'assets/fleet/concorde.glb', 'assets/fleet/taxi.glb', 'assets/fleet/riviera.glb', 'assets/fleet/atlas.glb', 'assets/fleet/odyssee.glb', 'assets/fleet/cargo.glb', 'assets/fleet/furia.glb',
  'assets/fleet/lutece_far.glb', 'assets/fleet/mistral_far.glb', 'assets/fleet/aurore_far.glb', 'assets/fleet/concorde_far.glb', 'assets/fleet/taxi_far.glb', 'assets/fleet/riviera_far.glb', 'assets/fleet/atlas_far.glb', 'assets/fleet/odyssee_far.glb', 'assets/fleet/cargo_far.glb', 'assets/fleet/furia_far.glb',
  'assets/fleet/lutece_ufar.glb', 'assets/fleet/mistral_ufar.glb', 'assets/fleet/aurore_ufar.glb', 'assets/fleet/concorde_ufar.glb', 'assets/fleet/taxi_ufar.glb', 'assets/fleet/riviera_ufar.glb', 'assets/fleet/atlas_ufar.glb', 'assets/fleet/odyssee_ufar.glb', 'assets/fleet/cargo_ufar.glb', 'assets/fleet/furia_ufar.glb',
  'assets/fleet/m_maxi.glb', 'assets/fleet/m_maxi_far.glb', 'assets/fleet/m_maxi_ufar.glb', 'assets/fleet/m_scoot.glb', 'assets/fleet/m_scoot_far.glb', 'assets/fleet/m_scoot_ufar.glb', 'assets/fleet/m_road.glb', 'assets/fleet/m_road_far.glb', 'assets/fleet/m_road_ufar.glb', 'assets/fleet/m_trail.glb', 'assets/fleet/m_trail_far.glb', 'assets/fleet/m_trail_ufar.glb', 'assets/fleet/m_livreur.glb', 'assets/fleet/m_livreur_far.glb', 'assets/fleet/m_livreur_ufar.glb',
  'assets/fleet/police_pn.glb', 'assets/fleet/police_pn_far.glb', 'assets/fleet/police_pn_ufar.glb', 'assets/fleet/crs_van.glb', 'assets/fleet/crs_van_far.glb', 'assets/fleet/crs_van_ufar.glb', 'assets/fleet/w_heavy.glb', 'assets/fleet/m_police.glb', 'assets/fleet/m_police_far.glb', 'assets/fleet/m_police_ufar.glb', 'assets/fleet/patrol_van.glb',
  'assets/fleet/smur_vl.glb', 'assets/fleet/smur_vl_far.glb', 'assets/fleet/smur_vl_ufar.glb', 'assets/fleet/samu_umh.glb', 'assets/fleet/samu_umh_far.glb', 'assets/fleet/samu_umh_ufar.glb', 'assets/fleet/livr_bleu.glb', 'assets/fleet/livr_bleu_far.glb', 'assets/fleet/livr_bleu_ufar.glb', 'assets/fleet/livr_expr.glb', 'assets/fleet/livr_expr_far.glb', 'assets/fleet/livr_expr_ufar.glb', 'assets/fleet/pro_plomb.glb', 'assets/fleet/pro_plomb_far.glb', 'assets/fleet/pro_plomb_ufar.glb', 'assets/fleet/pro_elec.glb', 'assets/fleet/pro_elec_far.glb', 'assets/fleet/pro_elec_ufar.glb', 'assets/fleet/pro_btp.glb', 'assets/fleet/pro_btp_far.glb', 'assets/fleet/pro_btp_ufar.glb', 'assets/fleet/pro_loc.glb', 'assets/fleet/pro_loc_far.glb', 'assets/fleet/pro_loc_ufar.glb', 'assets/fleet/pro_demen.glb', 'assets/fleet/pro_demen_far.glb', 'assets/fleet/pro_demen_ufar.glb', 'assets/fleet/auto_ecole.glb', 'assets/fleet/auto_ecole_far.glb', 'assets/fleet/auto_ecole_ufar.glb', 'assets/fleet/master_b.glb', 'assets/fleet/master_b_far.glb', 'assets/fleet/master_b_ufar.glb', 'assets/fleet/pro_charge.glb', 'assets/fleet/pro_charge_far.glb', 'assets/fleet/pro_charge_ufar.glb', 'assets/fleet/patrol_van_far.glb', 'assets/fleet/patrol_van_ufar.glb',
  'js/ramps.js', 'js/real.js', 'js/real-data.js', 'js/real-layers.js', 'js/real-profile.js',
  'assets/real/a0.webp', 'assets/real/a1.webp', 'assets/real/a2.webp', 'assets/real/a3.webp', 'assets/real/a4.webp', 'assets/real/a5.webp', 'assets/real/bark.webp', 'assets/real/g0.webp', 'assets/real/leaves.webp', 'assets/real/n0.webp', 'assets/real/noise.webp', 'assets/real/road.webp', 'assets/real/roadn.webp',
  'assets/fonts/barlow-condensed-latin-600-normal.woff2', 'assets/fonts/barlow-condensed-latin-700-normal.woff2', 'assets/fonts/barlow-condensed-latin-800-italic.woff2', 'assets/fonts/barlow-condensed-latin-900-italic.woff2',
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) =>
      // v36 : ?v= pour ne jamais mélanger deux versions servies par le CDN, puis contrôle avant de remplacer l'ancienne
      c.addAll(ASSETS.map((a) => new Request(a + '?v=' + V, { cache: 'reload' })))
        .then(() => c.match('index.html', { ignoreSearch: true })).then((r) => r.text())
        .then((t) => { if (!t.includes('main.js?v=' + V)) return caches.delete(CACHE).then(() => { throw new Error('version incomplète'); }); })
    ).then(() => self.skipWaiting())
  );
});

let old = false;
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => { old = keys.some((k) => /^periph-v3[2-5]$/.test(k)); return keys; }).then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
      // v36 (une seule fois) : une page v32-v35 restée bloquée au chargement repart d'elle-même sur la version corrigée
      // (sans attendre navigate() : la page rechargée attend elle-même la fin de l'activation)
      .then(() => { if (old) self.clients.matchAll({ type: 'window' }).then((l) => l.forEach((w) => { w.navigate(w.url).catch(() => {}); })); })
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(
      (hit) => hit || fetch(e.request)
    )
  );
});
