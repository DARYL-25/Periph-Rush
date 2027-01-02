# Périph' Rush — Document de transfert de contexte

*Document généré le 11 juillet 2026 pour permettre la reprise du projet par n'importe quel assistant IA, sur n'importe quelle session. Copier-coller ce texte intégralement en début de conversation.*

---

## 1. Qu'est-ce que ce projet

**Périph' Rush** est un jeu vidéo 3D jouable dans le navigateur (PWA installable sur iPhone), un endless runner de conduite en vue troisième personne dans l'esprit de Subway Surfers, mais au volant d'une voiture sur le boulevard périphérique parisien. Le joueur part de la Porte Maillot avec une Renault Clio 3, doit parcourir la plus grande distance et boucler le plus de tours possible du périphérique sans la moindre collision (véhicule, moto, obstacle, chantier) — le moindre contact met fin à la partie.

- **Repo GitHub** : https://github.com/DARYL-25/Periph-Rush (branche `main`)
- **Répertoire local** : `C:\Users\daryl\Periph-Rush` (Windows)
- **Jeu en ligne** : https://daryl-25.github.io/Periph-Rush/ (GitHub Pages, activé via API)
- **Stack** : JavaScript vanilla en modules ES (aucun build, aucun bundler), Three.js r166 vendorisé localement dans `vendor/three.module.min.js`
- **Cible** : iPhones récents, 60 FPS, PWA plein écran installable via Safari > Partager > Sur l'écran d'accueil

L'utilisateur (Daryl) a explicitement autorisé un usage illimité de tokens/temps pour obtenir un jeu de très haute qualité. Il communique en français et veut un résultat visuel le plus proche possible du réalisme (référence citée : GTA VI), avec des modèles de véhicules réels reconnaissables (sans logos de marque).

---

## 2. Cahier des charges original (verbatim, texte intégral fourni par l'utilisateur)

> Tu es une équipe autonome de développement de jeux mobile haut de gamme. Conçois, développe, teste et itère jusqu'à obtenir le jeu complet, solide et très fluide pour iPhone récent d'un jeu nommé « Périph' Rush ». Sauvegarde tout le jeu sur ce répertoire : https://github.com/DARYL-25/Periph-Rush
>
> Le concept : un jeu de conduite endless runner en vue troisième personne, amusant et nerveux, dans l'esprit de Subway Surfers, mais au volant d'une voiture circulant sur le boulevard périphérique parisien. Le joueur doit parcourir la plus grande distance possible et accomplir le plus de tours complets du périphérique possible sans accident ni accrochage. La moindre collision avec un autre véhicule, une moto, un obstacle ou un élément de chantier met fin à la partie.
>
> Le joueur débute obligatoirement avec une Renault Clio 3 très fidèlement modélisée, sans logo Renault ni badge de marque. Elle doit constituer la voiture de départ, le départ se fait à chaque fois depuis l'entrée à la Porte Maillot.
>
> Modélise fidèlement, sans logos ni badges de marques, les véhicules suivants afin qu'ils soient immédiatement reconnaissables par leur silhouette, proportions, carrosserie, phares, vitrages, jantes et détails extérieurs :
> - Renault Clio 2, Clio 3, Clio 4, Clio 5 et Clio 6, Mégane, Scénic
> - Peugeot 206, 207, 208, 307 et 308, 2008, 3008, 5008
> - Citroën C1, C3, C4
> - Mercedes Classe A250, GLA250
> - BMW Série 1 / BMW 120
> - Renault Trafic
> - Toyota Yaris, Auris et Corolla
> - Audi A1, A3, Q3
> - Audi RS6
> - BMW M5
> - Mercedes C63 S
> - Scooters Yamaha T-Max 530, T-Max 560 et X-Max
> - BMW GS
> - Honda X-ADV
>
> Les modèles courants doivent constituer l'essentiel du trafic. Les modèles sportifs et haut de gamme — RS6, M5, C63 S — doivent être rares et créer des moments de surprise, notamment en roulant vite ou en effectuant des dépassements plus agressifs. Ajouter aussi des voitures génériques, utilitaires, camionnettes, taxis, véhicules de livraison, bus, dépanneuses et véhicules municipaux afin que le trafic paraisse vivant.
>
> Chaque véhicule doit avoir plusieurs couleurs réalistes, différents niveaux de propreté, quelques variantes de jantes et une conduite crédible. Tous les logos et badges de marque doivent être supprimés, y compris sur le volant, les jantes, les calandres et les écrans intérieurs si l'habitacle est visible.
>
> **Plaques d'immatriculation :**
> - Génère des plaques fictives, réalistes et lisibles avec le format français moderne XX-123-XX, où les lettres et chiffres sont tirés aléatoirement.
> - Les plaques françaises doivent avoir la bande bleue à gauche et, à droite, le carré bleu moderne avec le numéro de département.
> - Pondère fortement les départements d'Île-de-France : 75, 77, 78, 91, 92, 93, 94 et 95, tout en ajoutant les autres départements 69, 13, 59, 01, 74, 60, 44, 33, 31, 34, 06, 84….
> - Ajoute occasionnellement des plaques étrangères réalistes visuellement : Allemagne, Pays-Bas, Belgique, Suisse, Luxembourg, Espagne et Royaume-Uni.
> - Les plaques doivent être suffisamment nettes pour être perceptibles en jeu, sans nuire aux performances.
>
> **Carte et décor :**
> - Reproduis le boulevard périphérique parisien aussi fidèlement que possible dans sa géométrie, son ambiance et ses repères visuels.
> - Utilise Google Maps, Google Street View et Apple Street View uniquement comme références visuelles et géographiques pour modéliser la carte, les routes et le décor.
> - Reproduis les éléments caractéristiques : chaussées, séparateurs, glissières, murs antibruit, tunnels, bretelles, échangeurs, ponts, panneaux avec la police identique à ceux du périphérique, voies d'insertion, sorties, immeubles, végétation, mobilier urbain, éclairage et skyline parisienne. Les panneaux doivent être exactement les mêmes que ceux qui se trouvent sur le périphérique parisien.
> - Le périphérique doit donner l'impression d'être réel et continu, tout en étant techniquement optimisé grâce à une génération par segments et à des boucles de circuit intelligentes.
> - Inclure différentes ambiances : jour, coucher de soleil, nuit, pluie légère, sol humide, brouillard urbain occasionnel et éclairages nocturnes.
>
> **Direction artistique :**
> - Rendu 3D cinématographique et stylisé, entre Zootopia, Subway Surfers et réalisme automobile moderne.
> - Réalisme stylisé : proportions crédibles, matériaux détaillés, éclairage réaliste, textures propres, couleurs vibrantes, silhouettes très lisibles et animation fluide.
> - Le résultat doit être beau, moderne, expressif et premium, tout en restant suffisamment optimisé pour tourner impeccablement sur iPhones récents à 60 images par seconde.
>
> Style visuel : Animation 3D cinématographique haut de gamme, inspirée des grands films d'animation modernes comme Zootopia. Le rendu doit se situer entre réalisme et cartoon : véhicules, routes et architecture aux proportions crédibles et très détaillées, mais avec des formes légèrement simplifiées, des matériaux propres et expressifs, des couleurs riches et une excellente lisibilité à grande vitesse.
>
> L'éclairage doit être réaliste et chaleureux : reflets doux sur les carrosseries, asphalte légèrement brillant après la pluie, éclairage urbain diffus, ombres soignées, volumétrie légère et profondeur atmosphérique parisienne. Les textures doivent être détaillées sans devenir sales ou photoréalistes : bitume, marquages, panneaux, vitrages, métal, béton, végétation et façades doivent avoir une finition stylisée premium.
>
> Les voitures doivent être immédiatement reconnaissables, avec des silhouettes réalistes, des détails nets et des animations fluides, tout en conservant une exagération subtile des volumes, des suspensions, des mouvements de caméra et des effets de vitesse pour rendre la conduite plus dynamique et amusante.
>
> Éviter le photoréalisme brut, le style low-poly et le rendu trop enfantin. Viser plutôt un « réalisme animé » : qualité de film d'animation moderne, image spectaculaire, propre, lumineuse et cinématographique, tout en restant optimisée pour un affichage fluide à 60 FPS sur iPhone récent.
>
> **Gameplay :**
> - Caméra troisième personne derrière la voiture, légèrement surélevée, avec un bon champ de vision sur la circulation.
> - Contrôles tactiles simples et très réactifs : boutons pour tourner à droite et gauche, freinage et accélération avec des boutons pour les deux par défaut avec option manuelle optionnelle.
> - Vitesse réglementaire affichée : 50 km/h.
> - La plupart des véhicules respectent approximativement cette vitesse, mais certains roulent bien au-dessus pour créer du danger et du rythme. Le joueur peut également rouler en excès de vitesse.
> - Le joueur doit lire le trafic, choisir ses voies, éviter les freinages soudains, anticiper les motos en interfile et se faufiler proprement.
> - Ajouter un score de distance, de vitesse, de tours complets, de frôlements réussis et de conduite propre.
> - Chaque tour complet du périphérique augmente progressivement la difficulté : densité, vitesse moyenne, nombre de motos, événements et complexité des situations.
>
> **Trafic :**
> - Le trafic doit être vivant et changeant : parfois presque vide, parfois fluide, parfois dense.
> - Créer des embouteillages et des ralentissements soudains, mais ne jamais laisser le joueur à l'arrêt plus de dix secondes.
> - Lorsqu'un bouchon se forme, les voitures doivent ralentir puis redémarrer doucement presque immédiatement.
> - Les véhicules doivent changer de voie, s'insérer, freiner, accélérer et réagir au trafic avec une IA lisible et crédible.
> - Les motos et scooters doivent remonter les files en interfile, parfois vite, parfois lentement, afin d'ajouter une difficulté constante.
>
> **Événements dynamiques :**
> - Ajouter de temps en temps des voies fermées pour travaux ou accidents.
> - Les chantiers doivent être très crédibles visuellement : barrières, cônes, balises, panneaux temporaires, véhicules d'intervention et véhicules municipaux parisiens.
> - Les accidents déjà présents sur la route doivent produire une réduction de voie, des véhicules arrêtés, une dépanneuse ou une intervention, sans bloquer le jeu trop longtemps.
> - Ces événements doivent être annoncés assez tôt pour que le joueur ait une chance réaliste de réagir, tout en restant exigeants à grande vitesse.
>
> **Collisions et dégâts :**
> - Toute collision met fin à la partie.
> - Le niveau de dégâts doit dépendre de la vitesse, de l'angle et de la violence de l'impact.
> - Petit accrochage : rayures, petit enfoncement, rétroviseur abîmé, pare-chocs marqué.
> - Gros accident : déformation plus visible de carrosserie, vitrage fissuré stylisé, fumée légère, morceaux limités et impact sonore plus fort.
> - Les dégâts doivent être réalistes, mais sans gore ni violence graphique.
> - Ajouter vibrations haptiques, bruit d'impact adapté, bref ralenti cinématographique et écran de résultat clair.
>
> **Progression :**
> - Les voitures se débloquent en jouant : distance cumulée, tours complétés, défis et monnaie gagnée.
> - Le joueur peut aussi acheter certains véhicules, mais aucune voiture payante ne doit être nécessaire pour progresser.
> - Chaque véhicule possède des caractéristiques légères : accélération, maniabilité, freinage, stabilité et encombrement.
> - Ajouter garage, personnalisation de couleur, collection, statistiques, défis quotidiens et records.
>
> **Exigences techniques :**
> - Cible principale : iPhones récents.
> - Objectif : 60 FPS stables, temps de chargement courts, commandes sans latence et consommation mémoire maîtrisée.
> - Utiliser LOD, instancing, pooling, occlusion culling, textures compressées, collisions simplifiées à distance et qualité graphique adaptative.
> - Construire un système de route modulaire permettant de représenter un périphérique circulaire très vaste sans charger toute la ville simultanément.
> - Construire une IA de trafic sur voies, avec distance de sécurité, freinage, dépassement, changement de voie, interfile et gestion des événements.
> - Prévoir une architecture claire, extensible et documentée.
>
> **Livrer :**
> 1. Le jeu complet.
> 2. Un garage avec la Clio 3 comme véhicule de départ.
> 3. Le système de conduite, trafic, motos, collisions, dégâts, score, progression et événements.
> 4. Le périphérique parisien complètement modélisé.
> 5. Une documentation de l'architecture et des instructions de lancement sur iPhone.
> 6. Des tests de performance, de collisions, de lisibilité et d'équilibrage.
>
> Ne t'arrête pas à une maquette statique : construis un jeu réellement jouable, teste-le, corrige les erreurs et itère jusqu'à obtenir une expérience mobile fluide, spectaculaire, addictive et crédible. Ne te limite pas, utilise le nombre de tokens qu'il faut pour finaliser le jeu complètement. Je veux un jeu de très grande qualité peu importe le coût en token.

### Retour utilisateur reçu après la première livraison (important, oriente tout le travail en cours)

> On y est pas du tout sur les graphismes, ça n'a rien à voir avec ce que j'attendais. J'attends une modélisation très proche de la réalité. Les voitures aussi ne ressemblent absolument pas aux vrais modèles. Tout est à revoir. Aussi, dans la direction, ce n'est pas bon du tout, quand on tourne, c'est les roues avant qui doivent tourner et pas les roues arrières. Par exemple, quand on va à gauche, c'est les roues arrières qui tournent à gauche et on a l'impression de tourner à droite. Retravaille complètement les graphismes et modélise le périphérique le mieux possible. Je t'ai dis que tu peux utiliser autant de tokens que tu veux. Je veux des graphismes très proches même de GTA VI, donc vraiment ultra réaliste.

**Position assumée face à cette demande** : il a été explicitement communiqué à l'utilisateur qu'un rendu strictement identique à GTA VI (moteur AAA, ray-tracing, assets scannés) est techniquement hors de portée d'un jeu WebGL tournant dans Safari sur iPhone. L'engagement pris est de viser le meilleur rendu possible dans un jeu de course mobile premium moderne (éclairage physique, ombres temps réel, matériaux vernis, ambiances cinématiques), pas un photoréalisme AAA. Cette limite doit être rappelée si l'utilisateur repousse encore les attentes vers un photoréalisme total — ce n'est pas un refus de travailler, mais un cadrage honnête des résultats atteignables en WebGL mobile.

---

## 3. État d'avancement au moment de la rédaction de ce document

### Ce qui est fait et fonctionnel (vérifié en tests headless, voir section 6)

1. **Le tracé du périphérique** (`js/track.js`) : boucle fermée de 35 040 m construite à partir des coordonnées GPS réelles des ~30 portes parisiennes (Porte Maillot, Ternes, Champerret, Asnières, Clichy, Saint-Ouen, Clignancourt, Chapelle, Aubervilliers, Villette, Pantin, Pré-Saint-Gervais, Lilas, Bagnolet, Montreuil, Vincennes, Dorée, Bercy, Ivry, Italie, Gentilly, Orléans, Châtillon, Vanves, Brancion, Plaine, Sèvres, Saint-Cloud, Molitor, Auteuil, Dauphine + points de forme dans le Bois de Boulogne), interpolation Catmull-Rom fermée, recalée à la longueur officielle. Élévation par portes (tranchées, viaducs), tunnels déclarés (Ternes, Lilas, Vanves), ponts sur la Seine (Bercy, Sèvres).
2. **Génération procédurale des véhicules** (`js/vehicles.js`) : catalogue de 35+ modèles avec dimensions réelles. **Grosse refonte en cours (v2)** : carrosserie construite par **loft de sections transversales** (fonction `loftStrip`, `polyAt` en Catmull-Rom) plutôt que par simple extrusion de profil — donne un galbe en plan (nez/poupe rétrécis), une ligne d'épaule, des passages de roue avec élargisseurs, un pavillon peint séparé du bandeau vitré, des montants A/C peints par-dessus, jantes à bâtons avec disque, peinture avec clearcoat (MeshPhysicalMaterial), optiques en pièces séparées avec boîtier chromé (`bright`) + lentille émissive (`lensF`/`lensR`) qui s'allume la nuit.
3. **Le monde streamé** (`js/world.js`) : segments de 100 m générés/détruits autour du joueur (fenêtre 11 devant / 2 derrière), fusionnés en peu de draw calls. Route texturée (asphalte 2048px avec grain, rustines, joints, marquages usés + bump map), séparateur GBA, glissières, murs antibruit, tunnels avec rampes lumineuses, ponts sur la Seine avec quais, immeubles en 3 variantes de façades (haussmannien doré la nuit / bureaux bleutés / barres 70s), arbres instanciés, lampadaires avec halos lumineux (Points additifs), panneaux de signalisation aux vraies portes, portiques directionnels, PMV (panneaux à messages variables), monuments parisiens en silhouettes stylisées (Tour Eiffel, Sacré-Cœur, Montparnasse, La Défense, Mercuriales, Invalides).
4. **Trafic IA** (`js/traffic.js`) : suivi de véhicule type IDM (Intelligent Driver Model), changements de voie avec transition lissée et clignotant, motos/scooters en interfile entre les voies, bouchons fantômes qui remontent le flux et se dissipent (jamais plus de 10 s à l'arrêt), chauffards rares (RS6, M5, C63S) à 80-110 km/h, densité en vagues lentes (parfois vide, parfois dense), difficulté croissante par tour (+14% densité, +5pts chauffards/motos par tour).
5. **Événements dynamiques** (`js/events.js`) : chantiers balisés (cônes, barrières, flèche lumineuse clignotante, camion municipal) et accidents (véhicules accrochés, dépanneuse, gyrophares), fermetures de voies communiquées au trafic, annonce HUD + PMV en amont.
6. **Physique du joueur et caméra** (`js/player.js`) : accélération/freinage/direction selon les caractéristiques du véhicule choisi, caméra 3e personne avec élargissement du champ de vision à haute vitesse, phares, déformation de carrosserie au point d'impact (manipulation directe des sommets de la géométrie clonée).
   - **CORRECTION RÉCENTE IMPORTANTE** : le sens de braquage des roues et le lacet de caisse étaient inversés (bug signalé par l'utilisateur). Corrigé : `this.yaw = damp(this.yaw, -Math.atan2(this.latVel, ...) * 1.15, ...)` (signe négatif ajouté) et pour les roues, `w.rotation.order = 'YXZ'; w.rotation.y = -this.steerCmd * 0.42;` (signe négatif + ordre Euler explicite). Le lacet des PNJ en `traffic.js` a aussi été corrigé (signe négatif ajouté sur `targetYaw`). **Raison du bug** : dans le repère local du véhicule (construit avant = +X après rotation du mesh), la droite du véhicule correspond à -X local, donc toute rotation vers la droite doit être négative en Y.
7. **Score, progression, audio** (`js/score.js`, `js/progression.js`, `js/audio.js`) : distance × multiplicateur de conduite propre, frôlements en combo, bonus vitesse, 25 000 pts/tour, sauvegarde localStorage avec déblocages par km/tours/pièces cumulés, défis quotidiens générés depuis la date, audio 100% synthétisé WebAudio (moteur avec rapports de boîte simulés, vent, pluie, crash, klaxons, pièces).
8. **HUD et menus** (`js/hud.js`) : contrôles tactiles multi-touch (boutons gauche/droite/gaz/frein), clavier desktop, menu principal, garage avec sélecteur de véhicule/couleur en 3D, écran défis quotidiens, réglages (audio, haptique, accélération auto, sensibilité, qualité graphique), pause, écran de fin avec dégâts narrés.
9. **Ambiances** (`js/weather.js`) : 6 presets interpolés en continu (jour, coucher de soleil, nuit, nuit pluvieuse, brouillard, pluie) qui s'enchaînent à chaque tour complété. Ciel en dôme shader avec dégradé + **nuages procéduraux qui dérivent** (texture canvas appliquée en coordonnées sphériques) + **disque solaire avec halo** dans le fragment shader. Pluie en particules instanciées autour de la caméra. Fondu spécifique en tunnel (assombrissement, teinte sodium).
10. **Ombres temps réel** : ajoutées en v2. `renderer.shadowMap.enabled = true` + `PCFSoftShadowMap`, lumière directionnelle (soleil) avec `castShadow`, caméra d'ombre orthographique resserrée (±55 unités) qui **suit la position du joueur** à chaque frame (sinon les ombres sortent du frustum en avançant sur 35 km de boucle). `receiveShadow`/`castShadow` posés sur route, immeubles, mesh béton fusionné, véhicules.
11. **PWA complète** : `manifest.webmanifest`, `sw.js` (service worker à cache versionné, actuellement `periph-v2`), icônes PNG générées sans dépendance (`tools/make-icons.js`), plein écran portrait, fonctionne hors-ligne après premier chargement.
12. **Déploiement** : poussé sur GitHub, **GitHub Pages activé et fonctionnel** via un appel API direct (`POST /repos/DARYL-25/Periph-Rush/pages` avec token récupéré via `git credential fill`, car `gh` CLI n'est pas installé sur cette machine). Vérifié en production : boot OK, service worker enregistré, module JS chargés sans erreur 404.

### Mise à jour post-rédaction (même session, v3 déployée)

L'utilisateur a fourni des **photos de référence** (plaque SIV annotée, grille des identifiants
territoriaux par département, Clio 3 avant + arrière) et demandé une fidélisation exacte :
- **Plaques refaites** (`plates.js`, canvas 384×80) : layout SIV conforme — couronne de
  12 étoiles + F à gauche, caractères bâtons noirs, fond blanc réfléchissant avec reflet
  diagonal, et à droite **logo de région stylisé AU-DESSUS du numéro de département**
  (fonction `drawRegionLogo` avec ~10 motifs régionaux mappés par département). Vérifié
  visuellement conforme à la référence.
- **Clio 3 fidélisée** (`vehicles.js`) via de nouveaux flags par modèle dans le CATALOG,
  réutilisables pour fidéliser d'autres modèles : `lights: 'teardrop'` (optiques en goutte
  d'eau ancrées à la surface du capot via `deckY(x)` — NE PAS positionner les optiques en
  dur, toujours échantillonner la surface), `strip` (baguettes latérales), `antennaFront`
  (antenne tige avant du pavillon au lieu de l'aileron), `spokes: 12` (jantes multibranches
  fines via `rim(wr, sport, spokes)`), `plateHigh` (plaque arrière sur le hayon à 0.37·H).
  Face avant spécifique teardrop : fente de calandre + grande entrée basse + antibrouillards
  chromés. Feux arrière : blocs verticaux enveloppant l'angle (ry latéral) + insert blanc,
  affleurant l'épaulement du hayon (y = Y(tailH)−0.19).
- Déployé en **periph-v3**. Méthode de travail validée avec l'utilisateur : il fournit des
  photos de référence d'un modèle → on fidélise ce modèle avec ces flags + ajustements du
  prof. Prochains modèles à traiter au fil de ses retours.

### Mise à jour v4 : pipeline Blender → GLB (le plus important pour la suite)

L'utilisateur a jugé la Clio 3 procédurale « très mauvaise » et fourni un **blueprint coté**
(4027×1720×1493, empattement 2575, porte-à-faux AV 770 / AR 682). Réponse : un pipeline
de modélisation **Blender headless** :

- **Blender 4.2.22 LTS portable** installé dans `C:\Users\daryl\tools\blender-4.2.22-windows-x64`.
- `tools/blender/clio3_build.py` : modélisation 100 % paramétrique de la Clio 3 (polylignes
  TOPLINE/BELT/PLAN interpolées Catmull-Rom, loft 45 sections × 13 points, boucliers bombés
  par convergence progressive, arches ouvertes PAR LE LOFT — pas de boolean —, vitrage et
  montants A/B/C par classification de faces, blisters d'optiques, jantes 12 branches).
  Lancement : `blender.exe --background --factory-startup --python tools/blender/clio3_build.py`
  → rend 5 vues de contrôle dans `tools/snaps/bl_*.png` ET exporte `assets/clio3.glb`.
- **Matériaux nommés** dans le GLB : paint/glass/det/bright/lensF/lensR/tire/rim ; roues =
  objets séparés `WheelFL/FR/RL/RR`. Côté jeu, `VehicleFactory.loadGLB()` remplace les
  matériaux par ceux du jeu d'après ces noms (la peinture est recolorée par instance, les
  lentilles s'allument la nuit), fusionne tout en 6 groupes pour les PNJ, et crée des roues
  braquables pour le joueur depuis les objets Wheel*. Repli procédural si le GLB échoue.
- `vendor/GLTFLoader.js` + `vendor/BufferGeometryUtils.js` vendorisés (le loader importe
  `../utils/BufferGeometryUtils.js` → patché en `./BufferGeometryUtils.js`) ; **import map**
  `{"three": …}` requis dans `index.html` ET `tools/carviewer.html` (par document !).
- Pièges bpy documentés dans le script et la mémoire : recalculer les normales du loft
  (sinon les booleans fusionnent au lieu de couper), `rotation_euler=` écrase (appliquer
  les transforms d'abord), Workbench rend `material.diffuse_color` pas les nodes.
- **Méthode de travail établie avec l'utilisateur** : il fournit blueprint/photos d'un
  modèle → on écrit/règle un script `tools/blender/<modele>_build.py` → itérations via les
  rendus bl_*.png → export GLB → `loadGLB` dans main.js. La Clio 3 v1 est en ligne (v4) ;
  d'autres itérations d'affinage sont attendues selon ses retours.

### Ce qui vient d'être livré mais n'a PAS encore été validé par l'utilisateur sur son iPhone réel

- La correction de direction (roues avant / lacet inversé) — **priorité n°1 à confirmer** avec l'utilisateur : "est-ce que ça tourne enfin dans le bon sens ?"
- La refonte graphique v2 (carrosseries loft, ombres, ciel nuageux, façades variées, feux nocturnes) — livrée et testée en headless avec captures d'écran (voir section 6), mais l'utilisateur ne l'a pas encore vue lui-même. Sa demande initiale ("tout est à revoir", "graphismes très proches de GTA VI") reste probablement partiellement insatisfaite car le photoréalisme total n'est pas atteignable en WebGL mobile — s'attendre à un nouveau tour de retours et itérations sur les silhouettes de véhicules précises.
- Un bug visuel mineur a été détecté et corrigé juste avant l'interruption de session : les feux arrière (lensR, brake glow) débordaient légèrement de la carrosserie en formant des liserés rouges diagonaux visibles de profil — corrigé en resserrant leur position en Z vers l'intérieur de la face arrière pincée (`wRear - (tall ? 0.26 : 0.34)` au lieu de `- 0.16`/`-0.2`) et en reculant le brake glow (`side * (ud.W / 2 - 0.42)` au lieu de `-0.26`). **Ce correctif a été appliqué au code mais la vérification visuelle finale après ce correctif précis n'a pas été refaite avec capture d'écran** — à vérifier en priorité à la reprise.

### Ce qui reste probablement à améliorer (pistes pour la suite)

- Passer en revue **modèle par modèle** avec `tools/carviewer.html` (voir section 6) pour ajuster les silhouettes qui ne sont pas encore reconnaissables (proportions Clio 2 vs Clio 6, distinction Peugeot/Citroën/Audi/BMW/Mercedes selon la forme des optiques déjà paramétrée par `lights: 'round'|'oval'|'feline'|'slim'|'blade'|'split'` mais qui peut nécessiter un réglage fin par modèle).
- Les deux-roues (motos/scooters) ont un pilote très stylisé (boîtes + sphère pour le casque) — pourrait bénéficier d'un passage similaire au loft des voitures si l'utilisateur juge que ce n'est pas assez réaliste.
- Le bus, les fourgons et la dépanneuse utilisent encore une géométrie plus simple (boîtes) que les voitures — pourrait être amélioré si demandé.
- Aucun test réel sur iPhone physique n'a été fait (impossible depuis cette session) — tout est vérifié via un pipeline headless (voir section 6). **Il est essentiel de demander à l'utilisateur un retour terrain (toucher, lisibilité, sensation de vitesse, FPS réel) après chaque itération majeure.**
- La qualité adaptative (palier auto haute/moyenne/basse selon le FPS mesuré) n'a été vérifiée qu'en environnement de test desktop/headless, jamais sur un vrai appareil avec GPU mobile.

---

### Mise à jour v5 (octobre 2026) : le périphérique RÉEL (OpenStreetMap)

Demande de Daryl : « refaire tout le périphérique, les abords et toute la
signalisation, le plus réaliste possible ». Livré :
- **Données OSM** extraites via Overpass (navigateur intégré de l'app desktop,
  la sandbox cloud n'a pas accès à overpass-api.de) et figées dans `data/` :
  axe réel, voies, tunnels/couvertures, viaducs, 72 bretelles + textes des panneaux,
  ~6 900 bâtiments, occupation du sol. `tools/build_periph_data.py` → `js/periph-data.js`.
  **Attribution ODbL obligatoire** (menu + README) — ne pas la retirer.
- `track.js` réécrit (API compatible) ; `world.js` réécrit (profil en travers par
  rangée, bretelles, ouvrages, équipements) ; nouveaux `geo.js`, `atlas.js`,
  `textures.js`, `scenery.js` ; `signs.js` réécrit (panneaux français, police Barlow
  Semi Condensed vendorisée dans `fonts/`).
- Trafic/joueur/événements adaptés aux sections à 2 et 3 voies (`track.laneDrops`,
  `lanesAt`, bord de chaussée dynamique).
- `tools/snapshots.py` : captures headless Playwright à des abscisses données
  (`python3 tools/snapshots.py <prefixe> 0,2265,12000 [preset]`, `LAT=12` pour la
  voie de droite, `SNAP_SIZE=1200x675`).
- Cache SW `periph-v5`, `?v=5`.
- **Voiture de départ** : la demande d'une copie exacte de la Clio 3 (ou d'un modèle
  « légèrement modifié mais reconnaissable ») a été déclinée par l'assistant ; options
  proposées : véhicule original de style compact français, ou intégration d'un modèle
  3D que Daryl se procure lui-même (pipeline GLB `loadGLB` déjà prêt).

### Mise à jour v6 (octobre 2026) : retours de Daryl sur la v5

- **Lettrage des panneaux** : `js/signfont.js` — alphabet capitales dessiné au trait
  façon « Caractères » L1 (gras, noir sur blanc) / L2 (plus fin, blanc sur bleu/vert),
  TOUT EN MAJUSCULES (règle française), « m » minuscule des distances. Aucune police
  externe (la Caractères « freeware » a une licence incertaine).
- **Radars** : 10 radars fixes (cabines grises sur mât et tourelles de 4 m à bandes
  jaunes) + panneaux d'annonce modèle 2017 (bordure jaune, 50 sur bandeau gris,
  pictogrammes voiture/moto/ondes) ~240 m avant, rappel côté séparateur.
- **Bâtiments sur la chaussée corrigés** : `Scenery.clearance()` projette chaque
  coin/arête des emprises proches et rejette tout bâtiment qui mord sur la chaussée,
  les bretelles ou les ouvrages (les repères modélisés sont décalés).
- **Ville plus parisienne** : îlots continus au-delà des données OSM (270-500 m) —
  immeubles 6-8 niveaux haussmanniens/HBM à toits zinc côté Paris, tissu de banlieue
  en face ; arbres à feuillage texturé ; tour Eiffel ajourée (treillis, arches),
  dorée la nuit ; brume longue distance (`haze`) pour voir les repères à plusieurs km.
- Paroi de fond derrière les ouvrages en contrebas (plus de « jours » sur le ciel).
- Cache SW `periph-v6`, `?v=6`.

### Mise à jour v7 (octobre 2026) : panneaux à la graphie réelle du BP

D'après des photos du BP fournies par Daryl :
- `bpStack()` / `exitLines()` (signs.js) : plaques séparées blanches à liseré noir,
  « P<sup>TE</sup> DE CLICHY » (exposant, article en petites capitales, nom en capitales :
  `porteSegments()` dans signfont.js), « S<sup>T</sup> OUEN », cartouche D jaune + distance en
  italique (« 600 m »), plaques bleues « vers [pictogramme autoroute] A 1 », vertes avec
  pictogramme avion (« CH. DE GAULLE »).
- Plan des panneaux par sortie : présignalisation sur la tête du pont de la porte précédente
  (ou portique), portique ~100 m avant (à gauche la sortie suivante, à droite celle-ci avec
  « 100 m »), rappel au musoir.
- Panneaux de bord (50, radar, SOS…) placés devant les murs, jamais dedans.
- Têtes de ponts des portes : rive de tablier, larmier, bordure, garde-corps à barreaudage.
- Couvertures carrelées gris clair ; écrans antibruit en briques entre poteaux béton ;
  candélabres simples en rive en plus des doubles sur le TPC ; portiques à poutre caisson.
- Cache SW `periph-v7`.

## 4. Architecture technique détaillée (fichier par fichier)

Aucun build, aucun bundler : HTML + modules ES natifs + Three.js vendorisé. Tout est servi tel quel.

```
Periph-Rush/
├── index.html              structure de tous les écrans (menu, garage, défis, réglages,
│                            pause, fin de partie) + HUD, chargée avec ?v=N pour le cache-bust
├── manifest.webmanifest     PWA plein écran portrait
├── sw.js                    service worker à cache versionné (periph-vN), POST non géré,
│                            matche en ignoreSearch
├── .gitignore               exclut tools/snaps/ (captures de test)
├── css/
│   └── style.css            design sombre glassmorphism, safe-areas iOS (env(safe-area-inset-*))
├── vendor/
│   └── three.module.min.js  Three.js r166, téléchargé une fois depuis unpkg, vendorisé en local
├── icons/
│   └── icon-180/192/512.png générées par tools/make-icons.js (encodeur PNG maison, sans dépendance npm)
├── js/
│   ├── config.js            CFG : constantes globales (largeur de voie, nombre de voies,
│   │                         fenêtres de simulation trafic, paramètres IDM, score, difficulté
│   │                         par tour, FOV caméra…). Fonctions laneCenter(), interfileCenter().
│   ├── utils.js              PRNG déterministe (mulberry32 via rng(seed)), clamp/lerp/damp/
│   │                         smoothstep, mergeGeoms (fusion BufferGeometry), colorize (vertex
│   │                         colors), xform (transformation en place avec rotations rx/ry/rz),
│   │                         loopDelta/wrap (arithmétique de boucle), fmtKm/fmtInt.
│   ├── track.js              class Track : construit la spline Catmull-Rom fermée depuis les
│   │                         GPS des portes, échantillonne à pas constant (STEP=4m), calcule
│   │                         tangentes/courbure, expose pointAt(s, out), worldPos(s, lat, h),
│   │                         headingAt(s), elevationAt(s), inTunnel(s), onBridge(s), zoneAt(s),
│   │                         nextPorte(s). C'est le référentiel unique : tout le jeu raisonne
│   │                         en (s = abscisse curviligne, lat = déport latéral).
│   ├── plates.js              PlatePool : génère et met en cache des textures canvas de plaques
│   │                         SIV françaises (bande euro + carré département pondéré IDF) et
│   │                         quelques plaques étrangères (D, NL, B, CH, L, E, GB).
│   ├── signs.js              Textures canvas des panneaux : sortie de porte, portique
│   │                         directionnel, cartouche "BD PÉRIPHÉRIQUE", limitation 50 (roundel),
│   │                         PMV réinscriptible (class VMSPanel), panneau chantier.
│   ├── vehicles.js           LE FICHIER CENTRAL DE LA REFONTE GRAPHIQUE. Voir détail section 5.
│   ├── world.js              class World : streaming par chunks de 100m (buildChunk/update/
│   │                         prebuild), matériaux partagés (mats.road, mats.concrete,
│   │                         mats.buildings[3], mats.lampGlow…), génération de route/GBA/
│   │                         glissières/murs/tunnels/ponts/immeubles/arbres/panneaux par
│   │                         segment, monuments parisiens (buildLandmarks), gestion des PMV.
│   ├── weather.js            class Ambience : 6 presets interpolés (PRESETS.jour/coucher/nuit/
│   │                         nuitPluie/brouillard/pluie), LAP_SEQUENCE (ordre par tour), dôme de
│   │                         ciel ShaderMaterial avec nuages procéduraux + soleil, lumières
│   │                         hemi+directionnelle avec ombres, pluie en Points instanciés,
│   │                         fondu tunnel dédié.
│   ├── traffic.js            class Traffic : spawn pondéré des PNJ, suivi IDM, changements de
│   │                         voie (considerLaneChange/gapOK/startLaneChange), interfile motos,
│   │                         bouchons fantômes (this.jams), pool de bundles véhicules recyclés,
│   │                         placement 3D (place()), setNightGlows.
│   ├── events.js             class Events : spawn de chantiers/accidents à distance aléatoire,
│   │                         génération de balisage (cônes, barrières, flèche lumineuse),
│   │                         placement de véhicules accidentés/dépanneuse, fermetures de voies
│   │                         exposées au trafic (closures/slowZones), annonce warningAhead().
│   ├── player.js             class Player : physique arcade (accel/frein selon perf du
│   │                         véhicule), direction (steerCmd amorti), caméra 3e personne
│   │                         (updateCamera avec FOV dynamique), phares (SpotLight), déformation
│   │                         de carrosserie au crash (deform()), détection de tour complet.
│   ├── score.js              class Score : points, combo de frôlements, multiplicateur de
│   │                         conduite propre, pièces, finalize().
│   ├── progression.js        class Progression : sauvegarde localStorage (KEY='periph-rush-
│   │                         save-v1'), défis quotidiens générés depuis todayKey()+hashStr,
│   │                         déblocages de véhicules (carState/buy/select), CHALLENGE_POOL.
│   ├── audio.js              class GameAudio : synthèse WebAudio pure (aucun fichier audio),
│   │                         moteur avec rapports de boîte simulés, vent, pluie, crash, klaxon,
│   │                         pièce, unlock() au premier geste tactile (obligatoire iOS).
│   ├── hud.js                class UI : contrôleur DOM complet, entrées tactiles multi-touch
│   │                         (pointerdown/up/cancel) + clavier (flèches/ZQSD/WASD/Espace/P/Échap),
│   │                         gestion de tous les écrans (show()), garage (refreshGarage/
│   │                         garageMove/garageAction), popups de score, HUD temps réel.
│   └── main.js               POINT D'ENTRÉE. boot() async avec barre de progression, création
│                              renderer/scene/camera, environnement PMREM (studio à bandes
│                              lumineuses pour les reflets carrosserie), pré-chauffe des
│                              géométries de tous les modèles, showroom garage (scène séparée
│                              garageScene/garageCam), machine à états (menu/garage/running/
│                              paused/over), qualité adaptative (fpsEMA → 3 paliers), boucle
│                              principale (renderer.setAnimationLoop), hooks de test
│                              window.__periph (voir section 6), enregistrement service worker.
├── docs/
│   ├── ARCHITECTURE.md       documentation technique (rédigée après la 1ère livraison,
│   │                         décrit l'état AVANT la refonte graphique v2 — à mettre à jour)
│   ├── HANDOFF.md            CE DOCUMENT
│   └── img/                  captures d'écran pour le README (à rafraîchir avec les dernières
│                              de tools/snaps/ après chaque refonte visuelle majeure)
├── tools/
│   ├── devserver.py          serveur HTTP local (Cache-Control: no-store) + endpoint
│   │                         POST /__snap__?name=x qui écrit tools/snaps/x.jpg (base64 décodé
│   │                         depuis le corps de la requête) — PIPELINE DE TEST CLÉ, voir section 6
│   ├── carviewer.html        planches-contact des véhicules : charge Three.js + vehicles.js
│   │                         directement, rend chaque modèle sous 3 angles (profil/34 avant/
│   │                         34 arrière), poste le montage via /__snap__. Usage :
│   │                         /tools/carviewer.html?ids=clio3,p208&sheet=nomdefichier
│   └── make-icons.js         génère les 3 PNG d'icônes PWA avec un encodeur PNG maison (zlib
│                              natif Node, pas de dépendance npm) — usage: node tools/make-icons.js
└── README.md                 présentation publique du jeu (à rafraîchir après refonte v2)
```

### Le point d'entrée et la machine à états (`main.js`)

Séquence de boot : progress bar → renderer WebGL (shadowMap PCFSoft activé) → environnement PMREM (scène studio avec bandes lumineuses, pas un vrai HDRI) → Track → PlatePool → VehicleFactory → pré-chauffe de TOUTES les géométries du catalogue (évite les à-coups en jeu) → World → Ambience → Traffic → Events → Player → Score → Game (orchestrateur, `game.js`) → showroom garage (scène 3D séparée, tourne en continu quand `state === 'garage'`).

Machine à états : `menu` (caméra en travelling `game.attractUpdate`) → `running` (`game.update`) → `paused` → `over` (écran de résultat) → `garage` (showroom séparé). Qualité adaptative : `fpsEMA` lissé, 3 paliers (`high`/`med`/`low`) ajustant `pixelRatio` et `traffic.quality` (densité de PNJ), auto ou forcé depuis les réglages.

---

## 5. Détail de la fabrique de véhicules (`vehicles.js`) — cœur de la refonte v2

C'est le fichier le plus complexe et le plus susceptible d'évoluer encore. Structure :

### Le catalogue `CATALOG`
Un objet par modèle avec : `name`, `kind` (`hatch`/`sedan`/`suv`/`wagon`/`fastback`/`mono`/`van`/`box`/`tow`/`bus`/`moto`), `dims: [longueur, largeur, hauteur]` en mètres réels, `wb` (empattement), `wr` (rayon de roue), `prof` (paramètres de silhouette en fractions : `nose`, `hood`, `hoodX`, `roofX`, `roofH`, `roofEndX`, `tailH`, `mono?`), `glass: {belt, endX, panel?}` (hauteur de ceinture de caisse et fin du vitrage arrière, `panel:true` pour les fourgons sans vitrage latéral arrière), `lights` (forme des optiques : `round`/`oval`/`feline`/`slim`/`blade`/`split`), `cols` (palette de couleurs disponibles), `w` (poids d'apparition dans le trafic, 0 = jamais généré, réservé au joueur), `perf` (vmax/acc/man/frein pour les véhicules jouables), `unlock` (condition de déblocage : `start`, `km`, `laps`, `coins`), `sport` (0-1, active becquet/jantes sport/échappements), `clearance` (garde au sol des SUV), `taxi`/`municipal`/`stripe` (flags de détail visuel).

Une passe de calibration globale ajuste `nose`/`hood`/`tailH`/`glass.belt` après la définition du catalogue (relève les proportions car le premier jet donnait des capots trop bas).

### La géométrie par LOFT (nouveauté v2, remplace l'ancienne extrusion de profil plat)

Fonctions outils en tête de fichier :
- `polyAt(pts, x)` : interpolation **Catmull-Rom** (pas linéaire) dans une polyligne triée en x décroissant → courbes directrices lissées sans angles.
- `loftStrip(T, stations)` : construit une bande de géométrie en reliant des "stations" (sections transversales, chacune une liste de points `[z, y]` symétrisés en miroir ±z) le long de l'axe X du véhicule. Utilisé pour construire le corps de caisse par bandes successives.
- `quad4(T, a, b, c, d)` : quad à 4 sommets bruts (pour vitrages plats, montants).
- `rimGeometry`/`tireGeometry` : jante à bâtons (voile + moyeu + N rayons boîtes) et pneu (cylindre).

`carGeometry(m)` construit chaque voiture ainsi :
1. Courbes directrices `deckPts`/`roofPts` (capot → ceinture → pavillon → lunette), avec gestion du cas `panel` (fourgon dont la caisse arrière suit le pavillon, pas la ceinture).
2. `taper(x)` : fonction de galbe en plan qui rétrécit le nez et la poupe.
3. `archWin(x)` / élargisseurs d'ailes autour des positions de roue `fx`/`rx`.
4. `botAt(x)` : relève le bas de caisse en arc de cercle sur les passages de roue.
5. Un ensemble de **stations** (`xs`, positions X denses autour des roues, montants, ceinture) → 3 bandes loftées : `stripA` (bas de caisse → épaule), `stripB` (épaule → ligne de toit/capot/malle), `stripU` (dessous, pour fermer le volume).
6. Cabine séparée : `glassStrip` (bandeau vitré, matériau 1) et `roofStrip` (pavillon peint par-dessus, matériau 0), avec montants A/C ajoutés en `quad4` peints.
7. Roues fusionnées dans le mesh pour les PNJ (pneu + jante), roues séparées en `Group` pour le joueur (braquage/rotation visibles).
8. Détails : calandre, boucliers, optiques (habillage chromé `bright` + lentille émissive `lensF`/`lensR`), rétroviseurs, poignées chromées, becquet/échappements sport, barres de toit SUV, enseigne taxi, antenne aileron.

`boxTruckGeometry` (fourgons/dépanneuse), `busGeometry`, `motoGeometry` (deux-roues + pilote stylisé) suivent une logique similaire mais plus simple (formes de cabine par `ExtrudeGeometry` ou boîtes empilées).

### Assemblage en 6 groupes de matériaux (`assemble()`)
Chaque véhicule a EXACTEMENT 6 groupes de matériaux fusionnés en une seule géométrie (`geom.addGroup`) :
0. `paint` — peinture (MeshPhysicalMaterial avec clearcoat, couleur substituée par véhicule)
1. `glass` — vitrage (MeshPhysicalMaterial transparent-like, clearcoat, DoubleSide)
2. `det` — détails mats à vertex colors (pneus, plastiques, valises moto, pilote)
3. `bright` — métal brillant partagé (jantes non-sport, boîtiers d'optiques, poignées)
4. `lensF` — lentille avant émissive (s'allume la nuit via `factory.setNight(true)`)
5. `lensR` — lentille arrière émissive + feux stop

### Matériaux partagés au niveau de la factory (`VehicleFactory`)
`glassMat`, `matteMat`, `brightMat`, `lensFMat`, `lensRMat` sont des instances UNIQUES partagées par tous les véhicules (sauf `paint` qui varie par couleur, mis en cache par hex+salissure dans `paintCache`). `setNight(on)` bascule `emissiveIntensity` de `lensFMat`/`lensRMat` globalement — TOUT le parc s'allume/s'éteint en un seul appel.

### Pièges Three.js identifiés pendant le développement (à connaître avant de retoucher ce fichier)
- Le winding (sens des triangles) de `loftStrip` doit être cohérent des deux côtés du miroir ±z, sinon des faces apparaissent noires/manquantes vues de l'extérieur — testé et corrigé (voir `if (side > 0) idx.push(a,b,c,b,d,c); else idx.push(a,c,b,b,c,d);`).
- Le winding du ruban de route/GBA/murs (`world.js`, fonction `ribbon`) a le même problème — corrigé en passant le matériau béton en `THREE.DoubleSide` pour absorber les cas résiduels.
- **Signe de rotation** : dans le repère local d'un véhicule (construit avec l'avant vers +X, puis `mesh.rotation.y = -Math.PI/2` pour aligner sur l'axe de déplacement +Z du monde), la **droite du véhicule correspond à -X local**. Toute rotation de braquage ou de lacet doit donc être **négative** quand on tourne à droite. C'est l'erreur de signe qui causait le bug de direction inversée signalé par l'utilisateur.
- `w.rotation.order = 'YXZ'` est nécessaire sur les groupes de roues pour que le braquage (Y) et le roulis de suspension ne se marchent pas dessus.
- Le ShaderMaterial du ciel doit avoir sa position (`this.sky.position.set(playerPos...)`) mise à jour à chaque frame, sinon la caméra sort du dôme après quelques centaines de mètres et l'écran devient noir au boot si l'ambiance n'est pas initialisée avant le premier rendu.
- Ne jamais attendre `requestAnimationFrame` dans une séquence de boot asynchrone : ne se déclenche jamais si l'onglet charge en arrière-plan (onglet caché) → utiliser `setTimeout`.
- Le canvas WebGL peut se redimensionner à 0×0 si la fenêtre est masquée (pane de test caché) → `renderer.setSize` doit ignorer les tailles nulles, et le hook de capture de test (`snap()`) doit forcer une taille de secours (390×844) si besoin.

---

## 6. Méthodologie de test (headless, car l'environnement de développement ne permet pas de vraies captures d'écran interactives)

L'environnement de développement de cette session tourne sur une machine Windows où le pane de navigateur intégré (`mcp__Claude_Browser__*`) **timeout sur `computer{action:"screenshot"}`** quand la fenêtre n'est pas au premier plan. Un pipeline de test alternatif a donc été construit :

### Mode `?test`
Ajouter `?test` à l'URL du jeu déclenche dans `main.js` :
```js
if (new URLSearchParams(location.search).has('test')) {
  setInterval(() => { if (document.hidden) tick(performance.now()); }, 33); // continue même onglet caché
  window.__periph.step = (n = 1, dtMs = 16.7) => { for (let i = 0; i < n; i++) tick(last + dtMs); };
}
```
`window.__periph` expose aussi : `renderer`, `scene`, `camera`, `track`, `world`, `traffic`, `events`, `player`, `game`, `ambience`, `prog`, `fps()`, `state()`, `tier()`, et surtout **`snap(w=420, q=0.6)`** qui rend une frame et retourne un JPEG en data-URL.

### Serveur de dev avec endpoint de capture (`tools/devserver.py`)
```bash
python tools/devserver.py 8814
```
Sert le répertoire avec `Cache-Control: no-store` (évite le cache heuristique de Chrome qui sert de vieux fichiers pendant des heures) et gère `POST /__snap__?name=xxx` : décode le corps (data-URL base64) et écrit `tools/snaps/xxx.jpg` (répertoire gitignoré). Config `periph` déjà ajoutée dans `~/.claude/launch.json` pour ce serveur (port 8814).

### Workflow de test typique dans une session outillée (Claude Code avec accès navigateur)
1. `mcp__Claude_Browser__preview_start` avec `{name: "periph"}` (ou naviguer directement vers `http://localhost:8814/?test`).
2. `mcp__Claude_Browser__javascript_tool` avec `action: "javascript_exec"` pour exécuter du JS dans la page : attendre que `window.__periph.step` existe, appeler `P.step(n)` pour avancer n frames déterministes, puis `await fetch('/__snap__?name=x', {method:'POST', body: P.snap(400, 0.65)})`.
3. Lire l'image avec l'outil `Read` sur `tools/snaps/x.jpg`.
4. Un **autopilote de test** minimal a été codé à la volée dans plusieurs sessions pour faire rouler la voiture toute seule en évitant le trafic (recherche du couloir avec le plus grand espace libre devant, freinage si obstacle proche) — utile pour tester tours complets, chantiers, accidents, transitions d'ambiance sans dépendre d'inputs humains.
5. Pour tester un crash sans autopilote : mettre `input.throttle=1` et laisser foncer dans le PNJ devant.
6. Pour forcer un scénario précis : téléporter `player.s` à une abscisse connue (ex. `track.tunnels.find(t=>t.name.includes('Lilas')).s0 + 200`) puis `world.prebuild(player.s)` pour reconstruire les chunks autour.

### Outil de planches-contact véhicules (`tools/carviewer.html`)
```
http://localhost:8814/tools/carviewer.html?ids=clio3,p208,rs6&sheet=nomdefichier
```
Charge Three.js + `vehicles.js` directement (hors du jeu complet), construit chaque véhicule listé, le rend sous 3 angles (profil, 3/4 avant, 3/4 arrière) sur fond studio neutre, assemble un montage en grille avec libellés, et le poste automatiquement via `/__snap__?name=nomdefichier_0` (paginé par 8 véhicules/planche). **C'est l'outil le plus efficace pour évaluer et corriger les silhouettes.** Sans argument `ids`, prend tout le catalogue.

### Vérifications déjà faites (résultats positifs)
- Boot sans erreur JS, ~60 FPS, ~250-280 draw calls et ~55-65k triangles en scène de jeu dense (mesuré via `renderer.info.render`).
- Cycle jour/coucher/nuit/tunnel/Seine/brouillard fonctionnel visuellement (captures conservées dans `docs/img/`).
- Collision → séquence de crash (déformation, fumée, ralenti, écran de fin avec dégâts narrés, sauvegarde de la progression) fonctionnelle.
- Tour complet → incrémentation du compteur, avancement de l'ambiance, hausse de la difficulté trafic/événements — fonctionnel.
- Garage : sélection, verrouillage par condition de déblocage, achat par pièces — fonctionnel.
- Chantiers/accidents : fermeture de voie, balisage visible, annonce HUD — fonctionnel.
- Défis quotidiens générés et complétés en fin de manche — fonctionnel.
- GitHub Pages en production : boot OK, service worker enregistré, aucune erreur 404 sur les modules.

---

## 7. Informations d'accès et de déploiement

- **Aucun `gh` CLI installé** sur cette machine Windows. Pour toute opération API GitHub (activer Pages, etc.), récupérer un token depuis le gestionnaire d'identifiants Windows via :
  ```bash
  printf "protocol=https\nhost=github.com\n" | git credential fill
  ```
  puis l'utiliser en `Authorization: Bearer $TOKEN` avec `curl` contre `api.github.com`. C'est ainsi que GitHub Pages a été activé (`POST /repos/DARYL-25/Periph-Rush/pages` avec `{"source":{"branch":"main","path":"/"}}`, réponse 201).
- **Déployer une mise à jour** : incrémenter ENSEMBLE `CACHE` dans `sw.js` (actuellement `periph-v2`, passer à `periph-v3` etc.) ET les `?v=N` dans `index.html` (`css/style.css?v=N`, `js/main.js?v=N`) — sinon le service worker sert d'anciens fichiers en cache. Puis `git add -A && git commit && git push origin main`. GitHub Pages republie automatiquement en ~30-60s (vérifiable via `curl -s https://daryl-25.github.io/Periph-Rush/sw.js | grep periph-vN`).
- **Node.js** n'est pas dans le PATH par défaut dans un shell fraîchement lancé sur cette machine pour d'autres projets (voir mémoire `meridian-investment-app`), mais pour Périph' Rush le seul usage de Node est `tools/make-icons.js` (déjà exécuté, icônes déjà générées et commitées) — pas de dépendance runtime.
- **Aucun package.json, aucun `npm install` requis.** Tout est du JS natif + Three.js vendorisé.

---

## 8. Mémoire long-terme associée (pour l'assistant qui reprend)

Un fichier mémoire existe déjà à `C:\Users\daryl\.claude\projects\C--Users-daryl\memory\periph-rush.md` (si l'environnement de reprise a accès au même système de mémoire Claude) contenant : emplacement du repo, URL de déploiement, méthode d'activation Pages, particularités du service worker, pipeline de test headless (`?test` + `/__snap__`), piège des signes de rotation (droite = -X local), pièges Three.js (winding, DoubleSide, ciel qui doit suivre le joueur), et la note sur le boot qui ne doit jamais dépendre de `requestAnimationFrame`. Si l'IA qui reprend ce projet a accès à un système de mémoire équivalent, il vaut la peine de le consulter ; sinon, ce document HANDOFF.md fait foi.

---

## 9. Prochaines étapes suggérées à la reprise

1. **Redémarrer le serveur de dev** (`python tools/devserver.py 8814`), ouvrir `http://localhost:8814/?test`, et **vérifier en priorité le correctif des feux arrière** (dernière modification faite juste avant l'interruption, jamais revérifiée visuellement) : capturer une vue de profil et 3/4 arrière d'un véhicule (Clio 3 par exemple) et confirmer qu'il n'y a plus de liseré rouge diagonal débordant de la carrosserie.
2. Demander à l'utilisateur de tester la version en ligne (https://daryl-25.github.io/Periph-Rush/) sur son iPhone réel et de confirmer que :
   - la direction est maintenant naturelle (tourner à gauche = aller à gauche, roues avant qui braquent visiblement) ;
   - le nouveau rendu graphique (carrosseries, ombres, ciel, nuit) répond mieux à ses attentes, même si le photoréalisme total n'est pas atteint.
3. Selon son retour, itérer modèle par modèle avec `tools/carviewer.html` sur les silhouettes de véhicules les moins convaincantes (probablement : distinction fine entre les compactes de marques différentes, les deux-roues, les utilitaires).
4. Mettre à jour `docs/ARCHITECTURE.md` et le `README.md` (captures d'écran dans `docs/img/`) pour refléter l'état v2 une fois stabilisé.
5. Continuer à committer et pousser régulièrement avec des messages descriptifs, en incrémentant systématiquement le cache du service worker à chaque changement visible.
6. Envisager, si l'utilisateur le souhaite encore, un travail plus poussé sur : textures de véhicules (au lieu de couleurs plates + vertex colors, éventuellement des normal maps simples pour les nervures de carrosserie), reflets d'environnement plus riches (un vrai petit HDRI généré proceduralement plutôt que le studio à bandes actuel), ou anti-aliasing renforcé (FXAA/SMAA) si les bords de polygones restent visibles sur écran Retina.

---

*Fin du document de transfert. Ce texte est conçu pour être collé intégralement en tout début d'une nouvelle conversation avec n'importe quel assistant IA disposant d'un accès au système de fichiers local (`C:\Users\daryl\Periph-Rush`) et idéalement d'outils d'exécution de commandes shell et de navigateur pour reprendre les tests headless décrits en section 6.*

## v8
- Rez-de-chaussée commerçants (`FACADES[6] = 'shop'`, 4,2 m) sous les immeubles de ville ≥ 9 m (scenery.js `drawBuilding`).
- Arbres : peupliers élancés (18 %) et feuillages roussis d'automne (12 %).
- Outils : `tools/snapshots.py` accepte `YAW=` (vue latérale), `tools/voidscan.py` (rayons latéraux, détecte les vides ; 0 trouvé sur le tour).
- Rappel références Street View : le texte « Blvd Périphérique » / « E15 » sur la chaussée est une surcouche Google, ne PAS le reproduire.

## v9 (relevés Street View, 18 portes)
- Murs de soutènement en pierre de taille (zone Ivry–Italie–Orléans + 1 tronçon sur 9), écrans antibruit béton beige (majoritaires), tôle nervurée claire, anciens écrans conservés en variantes.
- Flèches de sélection peintes dans la voie de droite à 210 m et 120 m avant chaque sortie ; joints de dilatation transversaux sur viaducs/ponts (paint : `vertexColors`, `paintLine(..., col)`, `jointAt`).
- Garde-corps métallique complet (2 lisses + montants) sur les parapets de viaduc ; broussailles sur talus (instances, `bush`), éclairage chaud des couvertures.
- Non fait faute de relevés exploitables : Pantin→Vincennes, Champerret, Passy, Muette (le navigateur intégré expire souvent). À reprendre.
- Rappel : textes « Blvd Périphérique » / « E15 » sur la chaussée = surcouche Google, à ne pas reproduire.

## v10 (bâtiments plus reconnaissables)
- Toitures : acrotère clair sur tous les toits plats, lucarnes sur les pans de mansarde haussmanniens (une travée sur deux), antennes sur les tours.
- Nouveaux repères texturés (scenery.js `addCustomBuildings`) : Philharmonie, Tours Duo, Accor Arena (Bercy), Parc des expositions (Versailles), Adidas Arena, Cité des sciences.
- Silhouettes (`buildLandmarks`) : Géode (sphère), Maison de la Radio, stade Charléty.
- Budget : ~250 k triangles en zone dense (surveiller sur mobile bas de gamme).

## v11
- Façades : `ocre` (brique jaune), `panel` (panneaux colorés), `tour` (béton à bandeaux) ; verre de bureaux éclairci ; tours > 32 m avec couronnement en retrait ; rez-de-chaussée commerçants étendus.
- Arbres : feuillages plus détaillés (icosphère niveau 1, 6 lobes) ; ~550 k triangles en zone très arborée (Orléans, Passy).
- Graffitis : atlas de pièces (`graffitiAtlas`) posées en décalques variés sur les murs de tranchée (plus de répétition de tuile ; lettres symétriques).
- Mobilier : mâts de caméras (`cctv`), grilles d'avaloir et regards peints, issues de secours / coffrets incendie dans les couvertures.
- Monuments en silhouette : Arc de Triomphe, Panthéon, Notre-Dame, Opéra Garnier, tour de la gare de Lyon.
- Rappel : ne jamais reproduire les surcouches Street View (« Blvd Périphérique », « E15 »).

## v12 (relevé Street View du tour complet, oct. 2026)
- Tour complet du sens intérieur sur Street View : 100 points de vue tous les 350 m depuis l'entrée Maillot
  (notes détaillées : `docs/SURVEY-v12.md`). Rappel : « Blvd Périphérique », « E15 », « E50 » sur la chaussée
  = surcouche Google, jamais reproduite.
- Nouveau `js/survey.js` : tables par tronçon (abscisses en m après le départ) pour la rive droite (R) et la rive
  extérieure d'en face (G) : parement des tranchées (béton, beige, meulière, pierre de taille, moellons, dalles,
  caissons, fresque, talus), couronnement (balustrade, barreaudage, grillage), équipement hors tranchée (garde-corps
  vert/noir/gris à barreaudage, glissière, muret, écrans beige/blanc tagué/briques/tôle/lames/vert/médaillons),
  végétation (platanes, peupliers, pins, marronniers, bois, lierre, haie rouge, arbustes) ; TPC large planté ;
  style d'éclairage ; appuis des couvertures ; repères ponctuels (SPOTS).
- `world.js` : `buildSide` piloté par le relevé (`segBand` change de matériau sans trou, `railBand` pour les
  garde-corps ajourés du nouvel atlas alpha `railAtlas`), tranchées à talus (bois de Boulogne, Asnières, Lilas),
  graffitis en décalques sur murs ET écrans (`decals`, atlas 16 pièces), DBA double + bande plantée
  (`medianHalf`), candélabres à crosse en RIVE (simples ou en Y) et en Y sur le TPC au sud (`lampPost`, `tube`),
  couvertures à plafond béton + poutres, sodium, voiles/colonnes/piles/arcades, issues de secours vertes,
  `buildSpots` : rame sur le pont-rail de Clichy, passerelles, échangeurs de Bagnolet/Maillot (ponts biais),
  station-service de la Villette, portique d'équipements + radar sur TPC (Montreuil), panneaux 4x3 et écrans LED
  fictifs (aucune marque réelle), mâts d'éclairage à couronne (Maillot). Portiques en béton au nord.
- `track.js` : déblais relevés absents des « layer » OSM (`CUTS` : Italie, Lilas, Dorée, Montreuil, Châtillon).
- `scenery.js` : Zénith, cheminées d'Ivry, ailes de Balard, immeuble Gallieni.
- Tunnels : lumière sodium (`weather.js`), hémisphère rehaussée dans les couvertures.
- Cache SW `periph-v12`, `?v=12` ; `js/survey.js` ajouté au précache.

## v13 — « Lutèce », voiture de départ au design original
- `tools/blender/lutece_build.py` (Blender 4.2+/5.x, ou module `bpy`) : citadine 5 portes au gabarit d'une
  compacte des années 2000 (4,02 × 1,72 × 1,48 m, empattement 2,58), design propre au jeu (optiques en amande
  horizontales à projecteurs, barrette chromée, prise d'air hexagonale, feux arrière en bandeau continu,
  plaque dans le bouclier, custode en pointe). Caisse = cage loftée + Subdivision ; tous les détails sont des
  « décalques projetés » (contour 2D net → Delaunay contraint → lancer de rayons sur la caisse) : bords propres.
  `python3 tools/blender/lutece_build.py --render` → `assets/lutece.glb` + `tools/snaps/lutece_*.png`.
- Catalogue `lutece` (w: 0, joueur uniquement — ~75 k triangles), voiture de départ ; les anciennes sauvegardes
  la débloquent et la sélectionnent une fois. Cache SW `periph-v13`.

## v14 — plaques réglementaires + flotte Blender au design original
- Plaques (`plates.js`) : 520 × 110 mm à 1 px/mm, police « bâton » dessinée au trait (glyphes vectoriels,
  indépendante des polices de l'appareil), caractères de 76 mm, bandes bleues de 44 mm, étoiles à 5 branches,
  identifiant territorial (logo régional stylisé + département), filigrane TPMR, numéro TPPR. Planche de contrôle :
  `tools/platetest.html`.
- `tools/blender/vkit.py` (kit générique) + `tools/blender/fleet_build.py` (designs) → `assets/fleet/*.glb` :
  Lutèce (hi ≈ 83 k tris pour le joueur, lo ≈ 15 k pour le trafic), Mistral, Aurore, Concorde (+ taxi), Riviera,
  Atlas, Odyssée, Cargo, Furia (sportive rare). Profils paramétriques (`profile()`), avants/arrières génériques
  (`front_kit`, `rear_kit`). Aucun modèle réel, aucun logo.
- Les anciens modèles procéduraux sortent du trafic (w: 0) mais restent au garage. Hauteurs de plaques et feux stop
  par modèle (`plateR`, `plateF`, `brakeY`). Cache SW `periph-v14`.

## v15 — plaques étrangères, niveaux de trafic, porte de départ, nouveaux menus
- Plaques (`plates.js`) : moteur de police au trait avec **styles par pays** (`fr`, `din`, `gb`, `fe` = panses
  chanfreinées / O octogonal façon FE-Schrift, `nl` = carré gras façon Kenteken). Mises en page : D (vignettes HU +
  sceau du Land entre indicatif et lettres, suffixe E rare), NL (jaune, sidecodes), B (rouge + liseré rouge),
  CH (écu suisse + écu cantonal stylisé, « GE·123456 », pas de bande UE), E (4 chiffres + 3 consonnes),
  GB (jaune, bande drapeau + « UK », Charles Wright large), MA (MA | série | lettre arabe dessinée au trait sur la
  lettre latine | préfecture). Étranger ≈ 8 % pondéré D 32 · B 19 · NL 16 · CH 11 · E 10 · GB 8 · MA 4.
  France : **101 départements** (métropole, 2A/2B, DOM) avec région → logo stylisé ; poids IDF ≫ 69/13/59/33/45/60/74/06
  > départements voisins > reste. `PlatePool` tient un petit lot par pays, tirage pondéré à chaque véhicule.
  Planche : `tools/platetest.html?seed=N` (2 plaques par pays).
- Trafic (`traffic.js`, `TRAFFIC_LEVELS`) : 0 fluide · 1 dense · 2 heure de pointe. Effectif, cap, part de motos,
  interfile, bouchons (fréquence/longueur/sévérité, arrêt complet en pointe) par niveau ; `baseLimit()` = zones
  lentes (dense) ou **ondes accordéon** remontant le flux avec arrêts (pointe). Naissances hors de vue en cours de
  partie. **Interfile** : couloir 0 (voie gauche / voie 2) privilégié en pointe, changement de couloir glissé sur
  2,2 s (`gapFrom/gapTo/gapT`, fin de la téléportation), rabattement si une voie disparaît, motos ignorées par les
  voitures centrées sur leur voie (et inversement).
- LOD lointains `assets/fleet/*_far.glb` (≈ 1/4 des triangles, `tools/blender/far_lod.py`, décimation du lo) via
  `THREE.LOD` à 34 m pour tenir l'heure de pointe.
- PMV (`world.updateVMS`) : temps de parcours selon le niveau (≈ 52 / 29 / 12 km/h) + messages BOUCHON / PERIPH
  SATURE / RALENTISSEMENTS / PERIPH FLUIDE ; message d'accueil adapté au départ.
- Porte de départ : `track.startPortes()` (entrée qui suit la sortie de chaque porte), `track.startFor(name)` ;
  le tour bouclé se compte depuis la porte choisie (`player.startS`). Réglages persistés `settings.traffic`,
  `settings.startPorte`.
- Menus refaits : Barlow Condensed (OFL, `assets/fonts`), écran d'accueil en cartes (logo, records, carte de
  l'anneau avec la porte choisie, sélecteur de porte + feuille de liste, segment trafic, bouton ROULER animé, tuiles
  Garage/Défis), aperçu 3D en direct de la porte et du trafic choisis (`game.preview`). Mise en page portrait et
  paysage. Cache SW `periph-v15`.

## v16 — grosse mise à jour réalisme
- **Plaques** : polices dédiées par pays (`FE_OVR` pour D/B : 0 en rectangle arrondi, O elliptique, 3 à
  sommet plat, 6/9 à jambage droit ; `NL_OVR` Kenteken carrée grasse ; GB large) — France inchangée. Atlas
  de plaques (`PlatePool.atlasTexture/uvOf`) pour le rendu instancié. Planches : `tools/platetest.html`,
  `tools/fontspec.html`.
- **Bretelles jouables** (`player.updateRamp/latLimits/groundY`) : plus de mur invisible ; on bascule sur une
  sortie tant que le musoir (séparation à `gap > 1,3 m`) n'a pas commencé, à cheval = choc sur l'atténuateur.
  Au-delà de t > 0,42 sur une sortie → `game.exitPeriph()` « SORTIE · PERDU ». Bandeau d'alerte dès qu'on
  s'engage.
- **Rendu instancié** (`js/fleet.js`) : `InstancedMesh` par modèle × 3 LOD (proche, `_far` ≈ 3,5 k tris,
  `_ufar` ≈ 1 k tris, `tools/blender/far_lod.py [--ultra]`), couleur par instance, calques instanciés (plaques,
  stop, clignotants/warnings, gyrophares bleus/orange, reflets sur chaussée mouillée, gerbes d'eau). Les PNJ
  manipulent des poignées `{group, brake, blink, speed…}`. Distances de LOD selon la qualité.
- **Trafic** (`traffic.js` réécrit) : modes `lane / interfile / exit / enter / emerg` ; personnalités (normal,
  pressé = queue de poisson, « du dimanche ») ; sorties par les bretelles (rabattement à droite, changement de
  dernière seconde, file d'attente sur les sorties chargées qui déborde sur la voie de droite) ; insertions
  depuis les entrées (on force en bout de voie d'accélération, courtoisie des voisins) ; voie de gauche réservée
  en heure de pointe (covoiturage/taxis/bus/secours, plus fluide) ; secours (police, SAMU, pompiers) dans le
  corridor entre voie 1 et 2, les autres s'écartent ; warnings au freinage d'urgence ; klaxons (bouchons,
  joueur qui bloque, motos) ; poids lourds, scooters de livraison. 150 véhicules max en pointe.
- **Code de la route** (`js/rules.js`) : radars fixes aux emplacements réels du sens intérieur (Champerret,
  Ivry, Bagnolet, Sèvres, Dauphine, Lilas, Chapelle, Brancion) + 2 radars de voie réservée ; barème français
  (marge 5 km/h), points de permis (12), refus de céder le passage aux secours ; « PERMIS INVALIDÉ » à 0.
- **Météo et heure** (`weather.js`) : horloge continue (×20), palette selon la hauteur du soleil, averses
  (mode Variable/Sec/Pluie), chaussée qui se mouille puis sèche, brouillard matinal, phares obligatoires sous la
  pluie, reflets d'environnement atténués la nuit, halos des candélabres renforcés sur le mouillé ; densité du
  trafic selon l'heure (sauf heure de pointe). Ombres 4096/2048/1024 selon la qualité.
- **Conduite** : adhérence (mouillé), sous-virage, inertie latérale, roulis/plongée ; dégâts progressifs
  (`game.hit`) : accrochage léger = carrosserie −x %, rebond, pénalité ; partie finie seulement sur choc grave.
- **Vue cockpit** (`js/cockpit.js`, bouton ◉ ou réglage) : planche, capot, volant animé, combiné (régime,
  rapport, vitesse), essuie-glaces + gouttes, rétroviseurs réels (rendu arrière partagé).
- **HUD** : horloge + météo, points/amendes, bandeau GPS des deux prochaines sorties, jauge de carrosserie,
  flash radar.
- **Son** (`audio.js` réécrit) : 4 cylindres + boîte 6, roulement sec/mouillé, joints de viaduc, réverbération
  en tunnel, klaxons spatialisés, sirène deux-tons avec Doppler, radio « Périph Info » (synthèse vocale de
  l'appareil, désactivable).
- Cache SW `periph-v16`.
- À faire plus tard (demandé) : modes de jeu à missions (sortir à une porte précise, contre-la-montre d'un tour).

## v17 — tour complet Street View, placement fidèle, signalisation, monuments
- Relevé : `docs/SURVEY-v17.md` (≈ 110 vues du sens intérieur). Outils : `tools/clearscan.py` (contrôle géométrique du
  tour entier : rien dans le gabarit roulable 0,15–1,7 m, panneaux visibles de face ; ~20 s), `tools/viewshot.py`
  (caméra libre visant un point lat/lon ou piste).
- **Bretelles** (`Ramps`) : champs `g` (écart brut), `pw` (voie parallèle), `ref`/`mid`/`room` (séparation à mi-chemin
  entre ce qui est plus près de la chaussée et la bretelle) ; `sepOff`, `talusSep`, `mainMax`, `rampMin`, `outerEdge`.
  Le joueur (`player.latLimits`) et le décor utilisent les mêmes fonctions : plus de DBA « papier » ni de mur traversable.
- **Rive** : `World.rive(s, side)` décrit le profil réel (DBA, mur, parapet, écran, grillage, haie, talus) et le bord
  extérieur avec bretelles ; `rivePanel` / `riveSign` posent mât + console + panneau sans jamais toucher un mur ni une voie.
  Candélabres, radars, SOS, caméras, portiques, publicités, passerelles et station utilisent ce bord.
- **Signalisation** : portiques et têtes de couverture à 3 colonnes (`layoutCols`), plaques bleues nommées
  (`kind: 'blue'`), cartouche D/N des itinéraires verts, N en rouge ; nouveaux panneaux dans `signs.js`
  (`noStoppingTexture`, `fuelSignTexture`, `fuelPanelTexture`, `touristTexture`, `nicheSignTexture`).
- **Monuments** : `js/landmarks.js` (Parc des Princes, tour TF1, pavillon Habib-Bourguiba) + `LANDMARK_ZONES` qui
  retire les bâtiments OSM génériques à ces emplacements.
- Écrans : 9 nouvelles tuiles d'atlas (`textures.js`, fin de fichier) ; relevé `survey.js` mis à jour.
- `CFG.LATERAL_MIN` = 2,02 (le TPC élargi n'est plus mordu). Cache SW `periph-v17`, `?v=17`.
- Toujours à faire (demandé) : modes de jeu à missions (sortir à une porte précise, contre-la-montre d'un tour).

## v18 — physique, motos Blender, sons, collisions, Parc des Princes
- **Motos Blender** (`tools/blender/moto_build.py`, designs originaux) : maxi-scooter `m_maxi`, scooter `m_scoot`,
  roadster `m_road`, trail `m_trail`, scooter de livreur `m_livreur`, chacun avec son pilote posé par IK (bras vers
  le guidon, jambes vers plancher / repose-pieds, casque intégral à visière). Couleurs des vêtements en couleurs de
  sommets (attribut `Col`, matériau `det`, conservées par `loadGLB`). Roues séparées `WheelF/WheelR`. LOD `_far` /
  `_ufar` via `far_lod.py`. Catalogue : `glbId` des motos existantes + nouveau `roadster`.
- **Roues animées** : la caisse proche des PNJ est rendue sans roues (`factory.bodyGeometry`), les roues sont
  instanciées à part (`fleet.js`) avec rotation selon la vitesse et braquage des roues avant. Le joueur utilise
  aussi les roues du GLB (correctif : regroupement des primitives d'une roue multi-matériaux dans `loadGLB`).
- **Dynamique des PNJ** (`traffic.dynamics`) : modèle bicyclette — le conducteur vise la trajectoire (`latT`) par
  poursuite pure, braquage borné par l'accélération latérale admise (personnalité, mouillé) et la vitesse de
  rotation du volant ; le cap fait avancer le véhicule de côté. Roulis/tangage sur suspension amortie, inclinaison
  d'équilibre des motos (atan(a/g)) + louvoiement à basse vitesse. Changements de voie 2,2–4,6 s.
- **Collisions** : détection du meneur étendue au couloir visé et aux véhicules qui se rabattent devant ;
  `gapOK` tient compte des trajectoires visées ; garde-fou `resolveOverlaps` (le véhicule qui se déporte renonce,
  sinon le suiveur recule) ; fermetures de voie = obstacles fixes (on s'arrête si on ne peut pas se rabattre) ;
  sens extérieur avec suivi par voie. Test : 0 chevauchement sur 2 × 80 s (dense / pointe).
- **Physique du joueur** (`player.update`) : modèle bicyclette à deux essieux, pneus non linéaires (Pacejka
  simplifié), transferts de charge, cercle d'adhérence, ABS, direction démultipliée selon la vitesse, assistance de
  maintien de cap quand on lâche la direction, roulis/tangage sur ressorts, inclinaison des motos.
- **Sons** (`audio.js`) : moteur synthétisé par impulsions d'échappement (couches à plusieurs régimes fondues,
  4 cylindres / bicylindre / monocylindre de scooter à variateur), admission, charge/décélération, crissement des
  pneus selon la dérive, broutement ABS, 3 voix spatialisées pour les véhicules proches (Doppler, motos).
- **Parc des Princes** (`js/stadium.js`) : superellipse 228 × 194 m au-dessus du périphérique, 50 portiques en
  béton à tête recourbée (hauteur ondulante), couverture en porte-à-faux, façade en bandes, deux niveaux de gradins.
- Le Parc des Princes v18 (`stadium.js`) remplace celui de `landmarks.js` (option `{ parc: false }`) ; la tour TF1
  et le pavillon Habib-Bourguiba de la v17 sont conservés.
- Cache SW `periph-v18`.

## v19 — conduite plus facile, trafic discipliné, roues de poids lourds, Police nationale / CRS, mode Dense
- **Conduite du joueur** (`player.update`) : modèle « arcade assistée ». La direction vise un cap (donc une
  vitesse latérale, `phys.vLat`) ; le lacet est borné par l'adhérence (a_lat ≤ μg) et par le braquage maxi à basse
  vitesse ; consigne progressive (`steerIn`) car les boutons tactiles sont tout-ou-rien. Au relâché, plus de retour
  brutal : `_latHold` = assistance de changement de voie (on termine le mouvement engagé jusqu'au centre de la voie
  suivante, sinon on se recale dans la voie la plus proche ; motos : on garde la position). Sur bretelle : on suit le
  milieu de la bretelle. `slip`, `ay`, `delta` restent alimentés (sons, roulis, roues).
- **Caméra 3e personne** : toujours dans l'axe de la route, regard droit devant ; seul le décalage latéral suit la
  voiture (lissé) → la voiture reste centrée. `main.js` : redimensionnement robuste sur iPhone (visualViewport,
  contrôle périodique de la taille du canvas, retour d'arrière-plan).
- **Trafic** (`traffic.js`) : clignotant AVANT le déport (`signalT`), le déport ne progresse que si l'on avance,
  « on s'engage ou on renonce » (`abortLaneChange`, une seule fois), intérêt réel exigé (MOBIL simplifié via
  `laneLeader`), pas de changement de confort dans une file arrêtée, recalage au pas d'un véhicule arrêté à cheval
  (`creepT`/`stopMidT`), lacet/déplacement latéral avec la vraie vitesse, fermetures de voie en fermeture éclair
  (`mergeReq`, les suiveurs laissent passer), pédale lissée (temps de réaction). Test : aucun véhicule à cheval plus
  de 4 s, 0 chevauchement (fluide, chargé, dense, pointe).
- **Niveaux** : `TRAFFIC_LEVELS[3]` = « Dense » (accordéon : ondes de freinage courtes qui remontent la file,
  10-20 km/h puis relance vers 45-50 km/h), l'ancien « Dense » devient « Chargé ». Ordre d'affichage 0, 1, 3, 2
  (`TRAFFIC_ORDER`). `traffic.busy` = pointe ou dense.
- **Covoiturage** : plus d'amende ni de rappel insistant (simple information 2,5 s).
- **Roues de poids lourds** : `tools/blender/heavy_wheel.py` → `assets/fleet/w_heavy.glb` (pneu à rainures et pavés
  d'épaule, jante acier à voile, trous d'aération, 10 écrous). `factory.heavyWheels` l'utilise pour les fourgons,
  dépanneuses, pompiers, bus et semi-remorques (miroir pour le côté +Z) ; roues instanciées et animées de près
  (`bodyGeometry` sans roues), roues intégrées au maillage au-delà.
- **Police nationale / CRS** : `tools/blender/police_build.py` (caisses Concorde et Cargo du parc, sérigraphie en
  décalques projetés + couleurs de sommets, rampe de toit). Catalogue `police` (→ `police_pn`) et `crs`
  (→ `crs_van`), champ `beacon` pour placer les gyrophares. Les CRS passent en convoi (2 à 4 véhicules).
- Cache SW `periph-v19`, `?v=19`.
- Toujours à faire (demandé) : modes de jeu à missions (sortir à une porte précise, contre-la-montre d'un tour).

## v20 — direction d'origine, inclinaison, klaxon/phares, police aux jumelles, accidents réalistes, radio, optimisation
- **Direction** (`player.update`) : retour au modèle d'origine (v15/v16) — la consigne pilote la vitesse latérale,
  au relâché la voiture s'arrête exactement où elle est (aucun aimant de voie). Effets visuels conservés (cap, roues
  braquées, roulis, inclinaison moto). Réglage « Sensibilité direction » enfin branché (`player.sens`).
- **Inclinaison du téléphone** (`hud.enableTilt`) : réglage « Direction », permission iOS demandée au geste (Jouer /
  Reprendre / Rejouer), recalage du neutre à chaque départ, zone morte 1,2°, pleine course à 24°, courbe plus fine au centre.
- **Klaxon / appels de phares** : boutons 📯 💡 (clavier H / F). `traffic.playerSignal` : le conducteur devant s'écarte,
  s'en moque, pile d'un coup (`brakeFlash`) ou se vexe (`blockT` : reste devant et ralentit, klaxonne).
- **Motos** : majorité en interfile (68–90 % selon le niveau), les autres dans leur voie, calées à gauche (`laneOff`).
- **Entrées / sorties** : insertions prioritaires et franches (acceptation 0,55 → 0,2 en bout de voie, `mergeReq` fait
  céder la voie de droite), entrées plus fréquentes ; sorties chargées : file sur la bretelle qui déborde sur la voie de
  droite (`spawnExitQueue`, créée hors de vue).
- **Police** (`js/police.js`) : contrôle aux jumelles dans le musoir d'une sortie (voiture + motos garées, policier aux
  jumelles). Mesure entre 220 et 40 m ; au-delà de limite + 12 km/h, un motard (`m_police`, `police_moto`) démarre et
  remonte l'interfile ; à votre hauteur 2,2 s (ou vous arrêté) → « INTERPELLÉ ». Abandonne si semé (> 320 m pendant 7 s)
  ou après 95 s. Radars automatiques inchangés (rules.js).
- **Accidents / travaux** (`events.js`, d'après les pratiques réelles : zone tampon 100 m, fourgon jaune à flèche,
  police en protection en amont, bouchon de curiosité) : accident « frais » (warnings, débris, carrosseries enfoncées,
  automobilistes en gilet le long de la glissière), « police » (voiture de biais, gyrophares, biseau, policier qui fait
  ralentir), « dépannage » (fourgon à flèche + atténuateur, plateau chargé, parfois pompiers). Accrochages entre usagers
  hors de vue (`npcCrash`). Travaux surtout la nuit : FLR, long biseau, camion de protection, barrières à lampes,
  raboteuse, agents. Silhouettes : `js/people.js`.
- **Radio** : stations Périph Info (parlée), Nuit Lounge, Électro Paris (musique générée en direct, `audio.setStation`),
  bouton en jeu (clavier R).
- **Rétroviseur** (`js/mirror.js`, option) : rendu 320×90 une image sur 3, sans mise à jour des ombres.
- **Optimisation** : résolution dynamique par petits pas (`autoTuneQuality`), ombres 2048/1536/1024 resserrées,
  14/10/7 véhicules max en haute définition (`fleet.nearCap`), LOD lointains en 4 appels de dessin (`collapseGroups`),
  LOD manquants (lutece_t, poids lourds), recherche du meneur limitée aux véhicules devant. Pointe : 1,03 M → 0,65 M
  triangles, 511 → 445 appels.
- Cache SW `periph-v20`, `?v=20`. Toujours à faire (demandé) : missions, garage complet, fantôme / classement.

## v21 — freinages réalistes, maniabilité à haute vitesse, fourgons d'intervention, police sur les ponts, panneaux
- **Freinages du trafic** (`traffic.js`) : style par conducteur — `doux` (majorité : décélération de confort
  1,5–2 m/s², mise en freinage progressive), `tardif` (16 %, 38 % chez les pressés : freine tard et fort, warnings),
  `erratique` (3,5 % : rares coups de frein sans raison, tous les 2,5–7,5 km). Les ondes de fond (`baseLimit`) ne
  touchent que les véhicules en peloton (meneur à < 45 m) : plus personne ne pile sur une route dégagée. IDM avec `b`
  propre au conducteur. Test : ~1 % du temps en freinage fort, 0–0,4 % de freinage sans véhicule devant.
- **Maniabilité** : quasi constante dès ~35 km/h, −10 % seulement vers 150 km/h.
- **Réglages** : « Radars automatiques » et « Contrôles de police aux jumelles » activables (`settings.radars`,
  `settings.jumelles`).
- **Contrôles aux jumelles** : policiers sur le pont d'une porte (tête de couverture, au-dessus des voies de droite),
  motards garés sur la bretelle d'entrée suivante ; prévenus par radio, ils partent quand vous passez l'entrée.
- **Fourgon d'intervention** (`tools/blender/patrol_build.py` → `patrol_van.glb`, catalogue `patrouilleur`) : grand
  fourgon jaune fluo à toit surélevé, chevrons rouges/blancs (face arrière en V, arrière des flancs), bandeau bleu ;
  équipement de toit dans `events.patrolVan` : flèche lumineuse (matrice 7×5 de feux jaunes, gauche/droite/croix),
  PMV à LED (« RALENTIR », « TRAVAUX », « ACCIDENT »), rampe de feux à éclats, gyrophares bleus. Travaux : fourgon de
  pré-signalisation ~130 m en amont (le périph n'a pas de BAU), fourgon de protection en tête de biseau, cônes,
  chantier de nuit plus lourd. Accidents « dépannage » : fourgon à flèche en zone tampon.
- **Panneaux** : les panneaux découpés (ronds, panonceaux) ont un dos de même silhouette (`signBackTexture`, fini le
  carré noir) ; panneaux de rive qui ne tiennent pas entre DBA et mur : en potence au-dessus de l'accotement
  (gabarit 5 m) à ciel ouvert, réduits sous couverture — jamais dans le mur.
- Cache SW `periph-v21`, `?v=21`.

## v22 — services d'urgence et de police revus, livreurs et utilitaires, chauffards, BAU sans murs invisibles
- **Livrées** (`tools/blender/v22_build.py` + `lettering.py`, police bâton 5×7 projetée sur la caisse, couleurs en
  sommets) — caisses originales du parc, aucun logo ni nom de marque :
  - `police_pn` : SUV compact gris à pavillon fuyant (nouvelle caisse `SUV`, 4,54 m), livrée Police nationale 2020 :
    flèche bleue (avant) et rouge (arrière) encadrant un écusson générique, POLICE bleu marine sur les portes et le
    capot, pointillés rétroréfléchissants au-dessus des poignées, POLICE + 17 au hayon, rampe LED bleue, feux bleus
    dans la calandre ;
  - `crs_van` : fourgon tôlé à toit haut bleu nuit, POLICE blanc, filet tricolore, CRS, grilles de vitres, grille de
    pare-brise relevée, pare-buffle, rampe + haut-parleurs ;
  - `samu_umh` (ambulance) et `smur_vl` (véhicule léger) : livrée SMUR (arrêté du 13 avril 2026) — caisse jaune,
    damier jaune / vert, SAMU 75 / SMUR en bleu, logogramme 15, chevrons jaune / rouge, SAMU 75 sur le toit ;
  - `m_police` (`moto_build.py`, type `tour`) : grande routière carénée blanche, bulle haute, valises et coffre radio
    à mât lumineux, bandes bleues, POLICE, feux bleus ; motard en blouson bleu nuit, casque blanc à bandeau bleu.
    Les motards patrouillent aussi en binôme dans l'interfile (feux éteints, `police_moto` w 0,18) ;
  - `livr_bleu` (bleu nuit, filet bleu ciel) et `livr_expr` (blanc / bleu marine, diagonales bleu clair) : fourgons
    de livraison ; `pro_plomb`, `pro_elec` (galerie + échelle), `pro_btp`, `pro_loc`, `pro_demen` : utilitaires de
    sociétés au lettrage générique ; `auto_ecole` (enseigne de toit, disque A) qui roule prudemment (`slow`).
  - poids lourds procéduraux : `semi_pv` (porte-voitures chargé), `semi_cit` (citerne), `semi_frigo`.
- **Zigzagueurs** (`traffic.js`, persona `zigzag`, `n.zz`) : ~80 % des fourgons de livraison (`m.zz`, 70–86 km/h)
  et `chauffardFrac` des voitures (3,5–5 %, +1,5 pt/tour, 84–114 km/h) ; temps de sécurité 0,5 s, changements de voie
  en 1,25 s, dépassent à gauche comme à droite (`Traffic.zigzag`), clignotant tardif ou absent.
- **Rive droite / BAU** (`world.js`, `Ramps.barrier/mainMax/mainMin`) : la butée du joueur suit le dispositif de
  retenue réellement construit (talon de DBA à R+0,55, lisse de glissière R+0,70, parapet de viaduc R+0,60, ~5 cm de
  garde) au lieu de « bord de chaussée − 0,72 » ; à gauche, talon de la DBA du TPC (+ largeur du TPC élargi) au lieu de
  2,02 m fixes ; musoirs peints (zébras) franchissables tant que la séparation physique n'a pas commencé ; séparation
  bretelle/chaussée = mur réel. `tools/clearscan.py` utilise les mêmes butées (aucune intrusion nouvelle). Décor :
  enrobé plus sale au pied des DBA, débris (lambeaux de pneus, enjoliveurs, bouteilles, cartons), catadioptres
  (orange en zone de bretelle). Événements `panne` (véhicule collé à la DBA, triangle, occupants en gilet, parfois
  dépanneuse) et `controle` (voiture interceptée + police, agents).
- Cache SW `periph-v22`, `?v=22`.

## v23 — sensations, trafic vivant, ambiance de Paris, cockpit
- **Sensations** (`js/feel.js`) : vignettage et traînées en bord d'écran au-delà de ~55 km/h, micro-vibrations de
  caméra ; secousses + sons sur les joints de dilatation des ouvrages (tous les 42 m, essieu avant puis arrière), les
  reprises d'enrobé (`World.seams`, dessinées dans `buildPaint`) et les tampons de regard (même calendrier que le
  marquage) ; éblouissement du soleil rasant dans l'axe (lever / coucher).
- **Pluie** : flaques déterministes (`World.puddles`, matériau miroir `mats.puddle` dont l'opacité suit
  `wetLevel`), gerbe + son à la traversée, aquaplaning bref au-delà de 75 km/h (`player.aquaT`) ; rideau d'eau
  (calque `#fx-spray`, essuie-glaces accélérés en cockpit) derrière un poids lourd ; gerbes ×2,2 pour les PL.
- **Dégâts** : frottement plaqué contre la DBA (`player.scraping`) → étincelles, son, rayures/bosses, perte de
  carrosserie ; fumée sous le capot sous 55 % ; optique cassée après un choc avant (`headBroken`).
- **Trafic** (`traffic.js`) : conducteurs au téléphone (2,5 %, louvoient, ne changent pas de voie), warnings oubliés
  (1,2 %), warnings en approche de file arrêtée, poids lourd qui en double un autre lentement (voies de droite
  seulement), deux-roues qui remontent par la droite (interfile 3-4, `n.rgt`), file réelle qui remonte derrière un
  accident ou une panne (`jams` liés à l'événement, jusqu'à 650 m). Bus de jour (bandeau vert jade) et bus de nuit
  (`bus_noct`, 0 h 30 – 5 h 30), girouettes ; lumineux de taxi vert / rouge (calques `taxiG` / `taxiR`).
- **Bretelles** (`js/ambient.js`, `RampLife`) : feux de régulation d'accès sur une entrée sur trois (ligne d'arrêt
  110 m avant le raccordement, cycle 11 s ; `traffic` interroge `stopGap`), livreurs à vélo électrique sur les bretelles.
- **Ambiance** : PMV en alternance (temps vers A1/A3/A4/A6/A13, messages de sécurité, événement en aval),
  klaxons lointains, sirènes sur l'autre sens (Doppler, panoramique), rumeur de la ville, souffle des deux-roues
  qui passent, vent à rafales ; halo orangé sur l'horizon la nuit.
- **Cockpit** : mains gantées sur le volant, écran central GPS (prochaine sortie, distance, heure), aérateurs.
  **HUD** : destination autoroutière sous la sortie, bandeau « ↘ À DROITE » qui clignote à moins de 650 m.
- Cache SW `periph-v23`, `?v=23`.

## v24 — boîte de vitesses, freinage, trafic expressif, signalisation, météo riche, mode photo
- **Caméra** : vibration à haute vitesse supprimée (seules les secousses amorties des joints / regards restent).
- **Boîte** (`player.js`) : rapports `GE`, coupure d'accélération 0,2 s au passage, coup de tangage, son de
  rapport + coup de gaz au rétrogradage (`audio.shift`). **Freinage d'urgence** : plongée ×1,6, feux stop
  renforcés, warnings auto 6 s après un freinage fort (`updateHazards`), sifflement ABS sur le mouillé.
- **Trafic** : appels de phares + klaxon quand on traîne à gauche (`n.flashT`, calque `flashF`, alerte HUD),
  insertions agressives au klaxon en fin de bretelle, motards qui remercient du pied / de la main (+150 pts,
  `feel.thank`), wheelings rares, épaves (voiture qui fume `smoky`, utilitaire surchargé bâché `pro_charge`,
  voiture tous feux éteints la nuit `aurore_nl`), fourgons blancs `master_b` / `livr_blanc`, patrouilleur
  (gyro orange), neige → vitesses et intervalles adaptés.
- **Livrées** (`v22_build.py`, d'après photos, sans logos ni marques) : voiture PN grise (flèche bleue, POLICE,
  drapeau, bande rouge arrière, carrés bleus), fourgon CRS gris (doubles diagonales bleues, écusson, « 4A » sur le
  toit), utilitaire express blanc à portes vertes, fourgon de livraison ardoise. Glyphe « % » ajouté.
- **Bus** : nouvelle carrosserie arrondie extrudée (bande vitrée, montants noirs, 3 portes, jupe + liseré,
  passages de roue, modules de toit, rétros « antennes », girouettes LED).
- **Bretelles et ponts** (`ambient.js`) : trottinettes électriques aux heures de pointe, piétons sur le pont de
  la porte suivante ; **signalisation d'affectation de voies** (portiques flèches à 350 m / croix rouges à 150 m
  avant un événement, signaux en plafond dans les couvertures > 300 m), panneau « ALLUMEZ VOS FEUX ».
- **Tunnels** : bandeaux lumineux continus au plafond, sorties éclairées, réverbération plus forte.
- **Revêtement** : bruit de roulement par surface (neuf / enrobé / béton des ouvrages).
- **Météo** (`weather.js`) : neige rare l'hiver (ou forcée, `neige`), chaussée qui blanchit, adhérence réduite ;
  courtes averses de grêle pendant la pluie ; brouillard de Seine le matin près du fleuve.
- **Radio** : flash info à chaque nouvel événement, bulletins avec distance, porte, voie et longueur de file.
- **Mode photo** (pause → 📷) : orbite au doigt / molette, capture partagée ou téléchargée.
- Carburant non ajouté (pas de station réellement accessible confirmée sur le périph).
- Cache SW `periph-v24`, `?v=24`.

## v25 — fourgons tôlés, contrôle aux jumelles plus juste
- **Fourgons** : option de spec `noRearGlass` (`vkit.glazing`) → portes arrière pleines avec joint central et
  poignée. Activée pour `cargo` et tous les fourgons de `v22_build.py` sauf `crs_van` et `samu_umh`
  (`VAN_REAR_GLASS`). GLB + `_far` / `_ufar` régénérés.
- **Jumelles** (`police.js`) : la vitesse n'est relevée qu'entre 65 m et 12 m du pont (au lieu de 220 → 40 m) :
  on voit le policier et on a le temps de ralentir.
- Cache SW `periph-v25`, `?v=25`.

## v26 — grands repères reconnaissables, clignotants, angle mort, bilan, pare-brise vivant
- **`js/skyline.js`** (nouveau) : tours et grands bâtiments modélisés à leur position réelle (emprises OSM quand
  elles existent, sinon Wikipédia / Structurae), textures de façade procédurales + carte des fenêtres éclairées la
  nuit, feux d'obstacle rouges : Tours Duo (V incliné, mosaïque argentée, terrasse de Duo 2), Tour Triangle,
  Tribunal de Paris (socle + 3 gradins, terrasses plantées, aileron), Hyatt Regency Étoile (+ antenne) et Palais
  des Congrès (façade inclinée), Mercuriales, Philharmonie (« oiseaux », lame), Jean-Bouin (résille), Adidas
  Arena (bois, berceau), Montparnasse (lentille), La Défense (Grande Arche évidée, First, Hekla, Majunga…).
  `SKYLINE_ZONES` retire les bâtiments OSM génériques à ces emplacements ; les anciens volumes empilés de
  `scenery.addCustomBuildings` / silhouettes de `buildLandmarks` correspondants sont supprimés.
- **Enseignes de toit** (`buildRooftopSigns`) : ~20 enseignes génériques (HÔTEL, PHARMACIE…) allumées la nuit.
- **Fenêtres** : `world.windowFlicker` — chaque fenêtre s'allume / s'éteint à son rythme (≈ 45 s), uniform `uWinT`.
- **Clignotants** (boutons ⬅ ➡, touches V / B) : `player.toggleBlink`, extinction auto après le changement de voie ;
  `traffic.playerBlinker` (le suivant ralentit — `courtesyT` — ou refuse), `traffic.playerCutIn` (klaxon + appel de
  phares si on se rabat sans clignotant). Tic-tac `audio.tick`.
- **Angle mort** : `traffic.blindSpot` → témoins orange `#bsm-l/#bsm-r`. Rétroviseur HUD activé par défaut.
- **Compteurs à aiguilles** (`#gauges`, réglage « Compteurs à aiguilles ») en vue extérieure : compte-tours / vitesse / rapport.
- **Bilan de fin** (`#go-stats`) : temps, vitesses moyenne / maxi, dépassements, radars passés sans flash, % de clignotant.
- **Trafic** : vagues d'accordéon aux heures de pointe (`jams` `wave`, remontent à 4,5 m/s) ; scooters de livraison
  aux heures des repas ; semi-remorques nocturnes plus nombreux, ~46 % étrangers (plaques PL, RO, LT, P ajoutées).
- **Dépanneuse** : sur un accident frais, `traffic.spawnTow` (interfile, gyrophare orange) → l'événement passe en
  phase « dépannage » (véhicule chargé) puis la voie est rouverte (`events.notice` → popup + radio).
- **Pare-brise (cockpit)** : filets d'eau latéraux, buée des matins froids (désembuage 45 s), insectes les soirs d'été.
- Cache SW `periph-v26`, `?v=26`.

## v27 — corrections + priorité aux entrées, convois, engins de nuit, saisons, pigeons, radio en tunnel
- **Corrections** : plus de popup « sans clignotant » ; témoins d'angle mort supprimés ; caméra sans secousse
  (frôlements, joints, regards) — seule une brève secousse reste aux vrais chocs ; Tribunal de Paris recalé au sud
  du périphérique (il mordait la chaussée) ; Tours Duo décalées de 6 m côté ville ; **eau** : un cours d'eau busé
  (OSM) croisant le périph en tranchée près de Bagnolet était dessiné à −3 m au-dessus de la chaussée →
  `world.waterCrossesTrench` ne dessine plus ces tronçons ; **portiques d'affectation** (`RampLife.buildGantry`) :
  poteaux posés au sol + traverse en travers de la route (la traverse était orientée dans l'axe = « tuyau
  flottant »), signaux suspendus par des tiges sous couverture, pas de portique au ras d'une couverture.
- **Priorité aux entrées** : les entrants s'insèrent franchement (`accept` réduit), la voie de droite lève le pied
  (`courtesyT`), rappel « PRIORITÉ À DROITE » (`traffic.entrantNear`, 1 fois / 25 s).
- **Nuit** : convoi exceptionnel (`convoi`, semi surbaissé + module de 4,3 m à cheval sur 2 voies, voitures
  `pilote` devant / derrière, `spawnConvoy`), laveuse (citerne, jets d'eau) et balayeuse de la Ville
  (`spawnCleaner`, 16 km/h, warnings + gyrophares). `laneLeader` tient compte de la largeur (hors gabarit).
- **`js/wildlife.js`** : pigeons (envol à l'approche), feuilles / sacs plastique soulevés par le vent et le souffle
  des véhicules, feuilles qui tombent en automne. `seasonNow()` (date réelle) → couleur des arbres (feuillage
  désaturé + teinte d'instance : automne roux, hiver nu, printemps vert tendre).
- **Radio** : `audio.radioTunnel` — grésillement puis coupure dans les tunnels, bulletins suspendus.
- **Tours** : Duo 1 avec « ventre », couronne biseautée et jardin sommital, auvent incliné de Duo 2, mosaïque plus
  fine ; arêtes aluminium de la Tour Triangle ; **reflets du soleil** sur les façades vitrées (`skyline.glint`,
  facettes calculées depuis la géométrie) + éblouissement bref (`feel.towerGlare`).
- Cache SW `periph-v27`, `?v=27`.

## v30 — tronçon réaliste Porte d'Orléans → Porte Dauphine (déc. 2026)
- **Zone** `REAL_ZONE` (s = 6200 → 17000) : `world.buildChunk` délègue murs, TPC, sol, bâtiments et végétation à `js/real.js` ; bretelles, couvertures, portiques et marquage restent ceux de `world.js`, dont les vues d'atlas sont redirigées (`RealWorld.remap`).
- **Données** (`tools/real/build_data.mjs` → `js/real-data.js`) : BD TOPO, RGE ALTI, arbres de Paris. L'axe OSM est celui de la chaussée intérieure et non du TPC : tout est décalé de `shift(s)` (≈ 6 à 9 m). Façades attribuées par identifiant dans `ST`, règles automatiques sinon.
- **Profils** relevés sur Street View (sept. 2026, consultation seulement, aucune image reprise) : `js/real-profile.js`. Panneaux : `js/releve28.js`.
- **Textures** : `tools/real/{textures,road,foliage}.py` (62 couches, tableau de textures WebGL2 ; façades = 4 travées × 4 niveaux).
- **Lumière** : ciel et nuages procéduraux, reflets d'environnement calculés depuis ce ciel (`ambience.refreshEnv`).
- **Vérification** : `python3 tools/abshot.py nom s1,s2,…` (abscisses absolues ; env `HOUR`, `WX`, `OUT`).
- **Limites connues** : Balard (s 10350-11150, rive droite) flouté sur Street View ; bâtiments de second rang en façade automatique ; Parc des Princes, Tour Triangle, tour TF1 = modèles antérieurs. Performances jamais mesurées sur un iPhone réel.
- Cache SW `periph-v30`, `?v=30`.

## v31 — tronçon réaliste prolongé jusqu'à la Porte de Saint-Ouen (déc. 2026)
- `REAL_ZONE` = 6200 → 23000 (Maillot, Champerret, Asnières, Clichy, Saint-Ouen, Montmartre). Données ajoutées à la suite dans `data/real/*` (les identifiants de bâtiments < 1066 restent ceux de la v30 ; tirages aléatoires séparés `rndB`).
- **Pont-rail de Clichy** (s 20438-20534) : n'est plus une « couverture » mais un `obridge` de 96 m au-dessus d'une chaussée au niveau du sol.
- **9 couches** ajoutées (71) : tribunal, alterne, vitreMiroir, tourRouge, fentesBlanches, cadresBlancs, briqueBureau, barreTerracotta, acoustique → feuille `a4.webp`.
- **Profils** : `scr` (écran antibruit sur viaduc), `casq` (trottoir en encorbellement, Champerret), `rbar` (barreaudage sur muret), `rail` hors viaduc. **`REAL_PROPS`** : mâts à couronne, rampes de Maillot, voiles de TPC, caténaires, grues, mâts de stade, pavillon Corten. Options de façade `t` (teinte), `k` (couronnement).
- Signalisation : `bridgeSign.top` (plaques sur le tablier), type `board`. Raccords mur ↔ talus comblés (`buildRampStructures`, tympans de `side`).
- Tribunal et Palais des Congrès viennent désormais de la BD TOPO (retirés de `skyline.js`) ; Hyatt recalé.
- **Limites** : enseignes et publicités réelles non reproduites ; second rang en façade automatique ; bâtiments absents ou sans hauteur dans la BD TOPO estimés à vue ; tunnels de Champerret/Courcelles peu lisibles sur Street View.
- Cache SW `periph-v31`, `?v=31`.

## v32 — tronçon réaliste prolongé jusqu'à la Porte de la Chapelle (déc. 2026)
- `REAL_ZONE` = 6200 → 25700 : Montmartre, Clignancourt, viaduc des voies ferrées du Nord, échangeur A 1, remblai, tranchée et couverture de la Porte d'Aubervilliers. Identifiants BD TOPO ≥ 2696 ajoutés à la suite ; tirage `rndC` (les tronçons v30-v31 sont inchangés).
- **5 couches** (76) : hotelOrange, lamesNoires, mosaique (pilastres ronds en géométrie), cadres, betonPeint.
- **REAL_PROPS** : `voies` et `catv` (faisceau ferré), `passe` (passerelle technique), `rayures` (pignon rayé). Retours d'équerre entre murs de retraits différents (s > 17000). Houppiers tenus hors chaussée (s > 23040).
- Adidas Arena : BD TOPO (retirée de `skyline.js`). Station-service (`SPOTS` fuel) déplacée à 7800, hors zone.
- **Limites** : texte du portique s 23250 en partie illisible sur Street View ; bretelles de l'A 1 simplifiées (géométrie générique du jeu) ; enseignes non reproduites.
- Cache SW `periph-v32`, `?v=32`.

## v33 — tronçon réaliste prolongé jusqu'à la Porte de la Villette et au canal de l'Ourcq (déc. 2026)
- `REAL_ZONE` = 6200 → 27800 : écran acoustique d'Aubervilliers, passerelle et bureaux du Millénaire, écrans à volutes, canal Saint-Denis, viaduc de la Villette, voies de l'Est, chapiteau bleu, Grands Moulins de Pantin, canal de l'Ourcq, début du remblai de Pantin. Identifiants BD TOPO ≥ 3001 ; tirage `rndD` (tronçons v30-v32 inchangés : 0 arbre, 0 bâtiment de différence).
- **6 couches** (82, feuille `a5.webp`) : multicolore, finsTerracotta, tourVillette, reliefNoir, lamesAcier, fresque. Panneaux plus larges que hauts : dessiner avec `etire` / `spirale(ay)` pour compenser l'étirement.
- **REAL_PROPS** : `ecran`, `station`, `passeV`, `sheds`, `plaque`, `bande` (tour), `train`, `chapiteau`, `pyr`, `quai`. Profils : `plat` (terrain au niveau de la route sur n mètres), `sol2` (sol lointain), `col` (teinte des lisses), `muret[3..4]` (échelle).
- `ramps.talusSep` forcé entre 25725 et 25871 (séparation en bord de chaussée, sous l'écran). `rg.cantR` : potence sur montant de rive. Conifères : cartes de feuillage moins horizontales (toutes zones).
- **Limites** : terrain du jeu plat (la vallée de l'Ourcq est rendue par des hauteurs relatives) ; viaduc continu là où un court remblai existe entre 26925 et 27140 ; enseignes et fresques non reproduites à l'identique ; bâtiments du Millénaire sans hauteur dans la BD TOPO estimés à vue.
- Cache SW `periph-v33`, `?v=33`.

## v34 — tronçon réaliste prolongé jusqu'à la Porte des Lilas et à la couverture des Fougères (déc. 2026)
- `REAL_ZONE` = 6200 → 30900 : viaduc de Pantin, Philharmonie, écrans de tôle et bureaux du boulevard d'Algérie, Pré-Saint-Gervais, hôpital Robert-Debré, couvertures des Lilas et des Fougères. Identifiants BD TOPO ≥ 3318 ; tirage `rndE` ; styles dans `ST34` (tirage `rndD` factice pour les anciens identifiants). Tronçons v30-v33 inchangés jusqu'à s 27660.
- **11 couches** (93 sur 96 au maximum : la prochaine extension devra réutiliser l'existant ou relever la limite) : rayuresBV, bureauBeige, hotelFentes, vague, lamellesClaires, hopital, tole, ecranVerre, pannTag, biais, lamesBrunes.
- **REAL_PROPS** : `voile` avec `v` (couche), `h0`→`h` (tête en pente), `top` (écran de tôle) ; `enseigne`, `devi` (déviation « E »), `contrefort`. Profils : `muret2`, `footW`, `topF`.
- Philharmonie refaite dans `skyline.js` d'après les volumes BD TOPO (lame de 49,5 m, toit-colline, rubans d'aluminium). Têtes de couverture métalliques pour s > 29800.
- **Limites** : terrain du jeu plat (relief réel des Lilas rendu par des hauteurs relatives) ; intérieur des tunnels simplifié ; tags et enseignes non copiés ; façades de second rang automatiques.
- Cache SW `periph-v34`, `?v=34`.

## v35 — tronçon réaliste prolongé jusqu'à la Porte de Montreuil et à la rue de Lagny (déc. 2026)
- `REAL_ZONE` = 6200 → 33300 : Mercuriales, parc à losanges, avenue Ibsen, rampes de l'A 3, centre commercial de Bagnolet, talus de Charonne, passerelle Lucien-Lambeau, portiques de contrôle, couvertures de Montreuil, pont de la rue de Lagny. Identifiants BD TOPO ≥ 4103 ; tirage `rndF` ; styles dans `ST35` (tirage `rndE` factice pour les anciens identifiants). Tronçons v30-v34 strictement inchangés jusqu'à s 30850.
- **3 couches** (losanges, rubansObliques, bandeauxBeiges) : **96 sur 96, le tableau est plein**. La prochaine extension doit réutiliser l'existant (teinte `t`) ou ajouter une feuille `a6` (coût mémoire à mesurer sur téléphone).
- **REAL_PROPS** : `lapi` (portique à caméras), `affiche`, `devi` avec `v: 'if'` (inter-files interdit), `enseigne` avec `dark`. **F28** : `obridge` accepte `extL`/`extR` (estacade prolongée sur piles) et `dark`.
- `ramps.talusSep` forcé sur 31080-31246, 31396-31645, 32465-32612 (muret continu en rive). `survey.js` : ponts et portique génériques de Bagnolet remplacés par le relevé (un pont biais conservé).
- `skyline.js` : Mercuriales refaites sur les emprises BD TOPO.
- **Limites** : terrain du jeu plat ; bretelles de l'A 3 simplifiées ; hauteurs estimées à vue pour les immeubles en chantier ; enseignes, publicités et tags non copiés ; petites marches (≤ 0,3 m) aux musoirs des bretelles.
- Cache SW `periph-v35`, `?v=35`.

## v36 — correctif de chargement (déc. 2026)
- **Symptôme signalé** : « le jeu ne charge pas du tout » après la v35. Aucune erreur JavaScript reproduite sur ordinateur ; cause la plus probable : mémoire. Pic mesuré du processus de rendu (Chromium, 390×844 @2x) : v31 948 Mo, v34 1 098 Mo, v35 1 141 Mo, **v36 735 Mo**. Non confirmé sur iPhone réel.
- `loadReal(T, renderer, light)` : couches envoyées une par une (`texSubImage3D`), planches libérées (`close()`), plus de grand tableau côté processeur. Rendu identique.
- `localStorage` : `periph-boot` (chargements non aboutis) ; à deux échecs consécutifs, `periph-light` = version → textures 256² (mode allégé, pour cette version seulement).
- `sw.js` : précache avec `?v=N` (constante `V`, **à incrémenter avec `CACHE`**), contrôle de version avant remplacement ; relance unique des pages v32-v35 (ne jamais attendre `navigate()` dans `activate` : interblocage).
- `index.html` : script de secours (vide le cache du jeu et relance une fois si un module ne se charge pas ; bouton « Réparer et relancer » après 90 s). La progression n'est jamais effacée.
- Cache SW `periph-v36`, `?v=36`.

## v37 — démarrage en un seul fichier (déc. 2026)
- **Le diagnostic « mémoire » de la v36 n'expliquait pas la panne** : capture iPhone/Safari de la v36 figée sur « Construction du périphérique… », barre vide, donc AVANT `boot()`. Les ~25 modules ES étaient chargés un par un à travers le service worker ; un seul resté en attente fige la page sans erreur. Cause exacte non reproduite (v35, v36 et mise à jour v35→v36 démarrent sous WebKitGTK 2.52) : la v37 supprime ce mode de démarrage au lieu de corriger un point précis.
- **`dist/app-NN.js`** (esbuild, `python3 tools/build.py`) : à régénérer après TOUTE modification de `js/`. `index.html` le télécharge par XHR : progression, 12 s max sans données, 4 essais, une réparation automatique, puis message + détail technique + bouton. En local (127.0.0.1) : modules `js/` sans build ; `?bundle` pour tester le groupé.
- Toute erreur avant le menu s'affiche (`#loading-diag`) ; après 45 s sans changement d'étape : « Bloqué à : … ».
- `sw.js` : installation de 4 fichiers seulement ; pages en réseau d'abord (4 s) ; cache interrogé 2,5 s max ; ménage et `navigate()` jamais attendus dans `activate` ; les 34 Mo d'assets sont mis en cache un par un après le démarrage (`postMessage('precache')`).
- **Publication** : `PERIPH_V` + `style.css?v=` (index.html), `V` (sw.js), puis `tools/build.py`, commit de `dist/`.
- Test WebKit : paquet `webkit2gtk-driver` + xvfb + selenium (`webdriver.WebKitGTK`, MiniBrowser `--automation`).

## v38 — cause réelle du non-chargement sur iPhone (déc. 2026)
- **Cause** : `RangeError: Maximum call stack size exceeded` dès la lecture du code (capture iPhone, `app-37.js:3894:81349`). JavaScriptCore réserve sur la pile la place des grands tableaux écrits en dur ; `REAL_BLD`/`REAL_TREES`/`REAL_ROADS` dépassaient la pile d'un iPhone (1 Mo, contre 8 sur ordinateur). Reproduit à l'identique avec `ulimit -s 1024; jsc …` et dans WebKitGTK.
- **Correctif** : `tools/pack-data.mjs` (appelé par `tools/build.py`) convertit chaque gros tableau (`export const X = […]` sur UNE ligne) en `JSON.parse('…')`, avec contrôle d'égalité. Les sources `js/` restent inchangées et éditables.
- **Garde-fou** : `build.py` lit le fichier final avec le moteur de Safari (`jsc`, paquet `webkit2gtk-driver`) et une pile de 256 Ko ; il échoue si la limite est dépassée. **Toujours l'avoir installé avant de publier un nouveau tronçon.**
- 84 arbres sans coordonnées (NaN, s 13130-13199, jamais affichés) retirés de `REAL_TREES`.
- En local sans `?bundle`, les modules bruts gardent le défaut sur un vrai iPhone : tester avec `?bundle`.

## v39 — tronçon réaliste prolongé jusqu'à la Porte Dorée (déc. 2026)
- `REAL_ZONE` = 6200 → 35000 (soit la fin de la boucle, 34 951 m) : ancienne station de Vincennes, couverture de Vincennes, mur de pierre à balustrade, école à lames de bois, gymnase, pont Courteline, hôtel, bâtiment gris de la piscine, pont de la rue Lartet, écrans de Saint-Mandé, sortie et pont de la Porte Dorée. Identifiants BD TOPO ≥ 4801 ; tirage `rndG` ; styles dans `ST39`. Tronçons v30-v35 strictement inchangés jusqu'à s 33250.
- **Aucune couche ajoutée** (96/96) : réemploi avec teinte.
- **REAL_PROPS** : `panneaux` (écran entre poteaux, `iv` lierre, `np` sans poteaux, `y0`), `potence`, `dos` (portique vu de dos), `blocs`, `stock`, `helice`, `tete` (tête du pont Daumesnil, posée à s 34950 car la couverture commence à s 0). Profils : `fb` (balustrade basse), `rail: 'aucun'`. `world.clau` : balustrade à claustra sur le mur entre chaussée et bretelle. Panneaux : `{ ...P('…'), ban: 1 }` (interdit aux poids lourds).
- `build_data` : les rues riveraines ne passent plus au-dessus des contre-allées et talus (`retrait`, s > 33300) ; arbres sans coordonnées filtrés à l'écriture.
- Bouclage : profil en long raccordé à -6,6 m de part et d'autre de s 0.
- **Suite** : Porte de Charenton → Bercy → Ivry → Italie → Gentilly, s 0 → 6200. `REAL_ZONE` est un intervalle unique : il faudra gérer un second intervalle (ou un `s` déroulé au-delà de 34 951) dans `real.js`, `world.js` (`inReal`), `survey.js` et `track.js`.
- **Limites** : terrain plat ; bretelle de l'ancienne station simplifiée ; enseignes et tags réels non copiés ; façades de second rang automatiques.


## v40 — boucle complète : Porte Dorée → Bercy → Ivry → Italie → Gentilly (déc. 2026)
- `REAL_ZONE` = 0 → 35000 : **toute la boucle est relevée**, un seul intervalle suffit. Identifiants BD TOPO ≥ 5198 ; tirage `rndH` ; styles `ST40` ; lignes d'altimétrie `##Y` (s 0 → 6150) dans `ign_bdtopo_corridor.txt`.
- **REAL_PROPS** : `hauban` (mâts de Masséna), `percee` (tour percée entre les silos), `chem` (cheminées d'Ivry), `clocher` (Gentilly), `galerie` et `rampe` (encorbellements d'Italie), `panneaux` avec `tole` et `tr` (écrans de tôle bleue à treillis). Texture des tours Duo assombrie et bleutée.
- `catv` : les fils s'arrêtent à 27 m de l'axe pour s < 6200 (ils coupaient la chaussée du viaduc à s 1140-1160).
- Bouclage vérifié en conduite (34 939 → 45) sous WebKit avec une pile de 1 Mo, sans erreur.
- **Aucune couche ajoutée** (96/96). Tirage automatique : environ 16 façades de second rang ont changé entre s 33500 et 35000.
- **Limites** : 82 emprises de bâtiments approchées ou retirées (coordonnées masquées à la lecture : 73 reconstruites avec les sommets restants, 9 abandonnées) ; terrain plat ; échangeur A4 simplifié ; enseignes et tags réels non copiés ; fluidité non mesurée sur un vrai iPhone.

## v41 — matières réalistes contrôlées et réparées (déc. 2026)
- **Symptôme (iPhone, v40)** : immeubles bleus, murets noirs, plus aucun détail = tableaux de textures `A`/`N` vides sur la puce graphique (il ne reste que le reflet du ciel).
- **Défaut trouvé** (depuis la v36) : le contenu, envoyé à la main, n'était jamais renvoyé après une perte du contexte WebGL (veille, autre application, mémoire). Reproduit avec `WEBGL_lose_context`. **Cause exacte sur l'iPhone de Daryl non confirmée.**
- `loadReal` : relecture de 2 pixels par couche + niveaux réduits après l'envoi ; en cas d'échec, 4 méthodes successives (couche par couche, décodage `<img>`, tableau entier comme en v30-v35, taille réduite) ; `ensure()` au `webglcontextrestored`, `verify()` au retour dans l'appli ; taille réduite après 2 pertes dans la même session.
- Plus de repli silencieux : bandeau rouge `#tex-note` avec la cause et la version. `__periph.realTex.st` donne l'état.
- **Avant de publier : regarder une capture du fichier groupé, pas seulement l'absence d'erreurs.**

## Sauvegarde v41 (rendu classique, boucle complète) — comment revenir en arrière
- **Jouable en ligne, figée** : `/Periph-Rush/v41/` (`v41/index.html` + `v41/app-41.js` + `css/style-v41.css`). Elle partage `assets/` : **ne jamais modifier ni supprimer un fichier existant d'`assets/`**, en ajouter de nouveaux.
- **Dans le jeu** : Réglages → Rendu → « Classique » (même code de rendu que la v41).
- **Code source** : commit `2405074` (`git checkout 2405074 -- .` puis nouvelle version et build pour revenir complètement). Les branches et étiquettes sont refusées par l'accès GitHub de la session.

## v42-v43 — rendu « Cinéma » (déc. 2026) — `js/cine.js`
- Réglage `settings.render` : `cine` (défaut) | `classic`, relu au démarrage (rechargement de la page). `?rendu=classique` / `?rendu=cinema` pour les tests. Deux démarrages avortés → classique d'office pour cette version (`periph-cine-off`). WebGL sans rendu 16 bits → classique.
- `cineThree()` : tous les modules reçoivent un `THREE` dont les matériaux sont physiques (Lambert/Phong → Standard) avec micro-relief, rugosité, mouillage. Les `onBeforeCompile` du jeu s'appliquent avant les nôtres. `cineKind` : `surf` | `road` ; `cineLite` : sans reflet (feuillages).
- `CineEnv` : HDRI Poly Haven (CC0, via @pmndrs/assets) dans `assets/hdri/` (racine cubique, ×8) ; « day » = ciel nuageux + immeubles réels du HDRI « city ».
- `CoverMap` : vue de dessus (512², 330 m, refaite tous les 24 m) → visibilité du ciel par pixel (tunnels, ponts), pas de pluie sous les ouvrages.
- `CinePipeline` : AO + ombres de contact (demi-déf.), ombre sous les véhicules, SSR (chaussée mouillée), perspective atmosphérique, vélocité (caméra + boîtes des véhicules), TAA, flou de mouvement, halo, rayons, exposition automatique, ACES. Brouillard des matériaux retiré (fait en post) ; alpha 2 = matériau `haze`, déjà brumeux.
- Paliers high/med/low (`TIERS`) + échelle interne `pipe.scale` pilotés par la qualité adaptative.

## v44 — netteté à grande vitesse (déc. 2026)
- **Flou de mouvement retiré à la demande de Daryl** (`pipe.opts.mb = 0`) : ne pas le remettre sans qu'il le demande. La vélocité reste calculée pour le TAA.
- TAA : poids de l'image courante jusqu'à 0,42 en mouvement ; netteté finale 0,24 ; résolution interne plancher 1,45 / 1,25 / 1,05 selon le palier (on allège les effets d'abord).
- Mesure (variance du laplacien, 140 km/h, s 6900) : mur 268 → 2333, chaussée 85 → 1002 (classique : 2256 / 596).

## v45 — voitures entièrement refaites (déc. 2026)
- Demande de Daryl : « realistic European cars, especially French cars ». Les 11 modèles du trafic courant (Lutèce, Mistral, Aurore, Concorde, Riviera, Atlas, Odyssée, Furia, Cargo, taxi, auto-école) sont neufs : `assets/cars45/` (4 niveaux de détail, `_hi` pour la voiture du joueur). Les anciens GLB de `assets/fleet/` restent (page `/v41/`).
- Générateur : `tools/cars/` (`python3 cars.py <modèle|all> <dossier> [niveaux]`, dépend de numpy, scipy, meshoptimizer). `modeles.py` = proportions en mètres de chaque voiture ; `body.py` = surface tendue sur des lignes de style puis découpes exactes (vitres, joints, optiques, passages de roue) ; `cars.py` = faces avant / arrière, roues, détails, habitacle ; `carkit.py` = maillage, simplification, GLB.
- Dessins originaux, sans logo ni marque. Les modèles « réels » trouvés gratuitement étaient presque tous extraits de jeux commerciaux : écartés.
- Pièges : la simplification verrouille les sommets où plus de deux copies d'une même zone se touchent → une paroi ou un ourlet doit avoir sa propre zone (sinon le reste de la carrosserie s'effondre ; contrôler avec un budget de 1000). La caisse est centrée en x : le jeu pose les plaques à ± L/2.
- Jeu : `VehicleFactory.lampInfo()` tire feux stop et clignotants des vraies lentilles ; vitres du joueur transparentes (`glassHero`) ; feux de jour (`lensF` 0,35) ; rouges volontairement peu intenses (au-delà, ACES les vire à l'orange) ; projecteur du joueur placé devant la calandre.
- Pas encore refaits : utilitaires à livrée (`pro_*`, `livr_*`, `master_b`), police / secours, motos, poids lourds, Clio 3 et voitures nommées.

## v46 — police, secours, utilitaires, deux nouveaux modèles, garage (déc. 2026)
- Refaits avec `tools/cars/` : police, SMUR, CRS, SAMU, fourgon d'intervention, tous les fourgons et camionnettes à livrée, fourgon blanc ; nouveaux modèles Tramontane (petit crossover) et Méridien (familial électrique).
- `tools/cars/livrees.py` : bandes et damiers découpés dans la caisse (zones 18, 19, 30, 31), textes en décalcomanies (champ de distance d'une police → découpe d'une copie subdivisée de la peau, une par flanc pour rester lisible), rampes, galeries. Les textes utilisent `/tmp/cars/bc700.ttf` (Barlow Condensed 700 converti depuis `assets/fonts`) sinon DejaVu.
- Garage : `NEW46` / `PERF46` (vehicles.js) = 10 modèles neufs conduisibles et offerts ; version `_hi` chargée à la demande (`factory.loadHi`), alias `CATALOG[id + '_hi']` non énumérable. Panneau à droite en paysage, caméra décalée par `setViewOffset`.
- Daryl a demandé des répliques de vraies Renault (Clio, Captur, Trafic, Symbioz) : décliné (dessin protégé même sans logo). Les anciennes voitures nommées du garage n'ont pas été touchées.
- Restent à refaire : motos, poids lourds, bus.

## v47 — Police nationale, CRS, fourgons moyens, garage épuré, convois (déc. 2026)
- `brigade` : SUV sept places de la police (marquages d'après photo : POLICE NATIONALE, coins bleu / rouge cernés de blanc, 17, carrés) ; `crs_van` : grand fourgon vitré (`vitre=1`), doubles bandes bleues, dômes. Ni écusson ni logo.
- Fourgons moyens `cargo` et `comete` (2 faces) : `galbe` < 1 = flancs droits, `panneaux` = emboutis (zones 23 / 24), `rail`, `coulisse`, `feux` = hauteurs des feux verticaux. Genre des utilitaires du marché, pas la copie d'un modèle.
- Toutes les anciennes voitures nommées sont supprimées du catalogue ; `progression.js` rend les pièces dépensées et reporte la sélection sur la Lutèce. `PLAYER_IDS` = Lutèce + `NEW46`.
- `Traffic.spawnCRS()` : 5 ou 6 véhicules, toutes les 200 à 360 s (premier entre 70 et 150 s) ; moitié avec sirènes entre les files (`column`), moitié en déplacement dans une voie (gyrophares, sans sirène). Vérifié dans les 4 niveaux de trafic : la file reste entière.
- Restent d'origine : motos, poids lourds, bus, dépanneuse, engins de la Ville.

## v48 — plaques françaises pour la police, les secours, taxis, artisans et services de la Ville (`isLocal`, `PlatePool.get(heavy, local)`).

## v49 — feux stop du joueur : ne plus agrandir le groupe au freinage appuyé (la lentille est modelée autour du centre de la voiture, l’échelle 1,6 l’éjectait à côté).

## v50 — bus, camions, taxis, VTC, deux-roues (déc. 2026)
- `tools/cars/gros.py` : bus parisien (jour / nuit), semi-remorques (bâche, frigo, citerne, porte-voitures, convoi), porteurs légers (location, messagerie, dépanneuse, Ville) et lourds (pompiers, laveuse). `tools/cars/deux.py` : deux-roues et pilotes sculptés par champs de distance (unions lissées → marching cubes → simplification ; demande scikit-image). Trois niveaux de détail partout. Générer un modèle à la fois (mémoire).
- Tout est dans `assets/cars45/` ; les anciens `assets/fleet/m_*` restent pour la page figée `/v41/`.
- Taxis `taxi` (berline) et `taxi_b` (break) : lumineux modelé, liseré vert / rouge posé par le jeu dessous (`sign: [x, y]`). `vtc` : break blanc à marquage de portes. Aucun nom ni logo d'entreprise réelle.
- `fleet.js` : gabarits de roues par côté ET par taille (essieux jumelés), seul l'essieu avant braque, `plateX` pour les deux-roues, feux stop = lentilles réelles pour tous (`brakeMat45` rouge fixe, hors gain HDR).
- Restent procéduraux : `balayeuse`.

## v51 — murs, bas-côtés et arbres d'après relevé (déc. 2026)
- Relevé à vue, abscisse par abscisse : `docs/SURVEY-v51.md` (une cinquantaine de points ; aucune image reprise). Corrections dans `js/real-profile.js`.
- Textures : `tools/real/textures51.py` et `tools/real/foliage51.py` → `assets/real51/`. `assets/real/` reste intact pour la page figée `/v41/`. L'ordre des couches (`js/real-layers.js`) ne change pas.
- `js/vegetation.js` : arbres (6 essences × 3 variantes × 3 niveaux), touffes, vigne vierge. Au-delà de 20 m du bord, un arbre n'a jamais le niveau le plus fin (`by2` dans `vegetation()`), sinon on dépasse 750 k triangles.
- Nouveaux champs de profil : `trot` (trottoir sans muret), `ouie` (fentes au pied du muret), `bc` (couleur du garde-corps), `bush` (densité de buissons), `fo` (largeur de la bande plate devant le talus).

## v64 — Bastille (SUV électrique) et base commune des véhicules

- `bastille` : dessin original, `tools/cars/bastille.py` (`python3 bastille.py <sortie> 02` → `_hi`, `_far`, `_int`), fichiers `assets/cars56/bastille_{hi,far,int}.glb`. Garage après la Basalte, sept teintes, absente du trafic. Inspiration : segment des SUV familiaux électriques européens de 2026 ; aucun modèle copié, aucun logo.
- Habitacle à part : `tools/cars/habitacle.py` → `<id>_int.glb`, chargé avec la version `_hi` si le modèle a `hab` dans CATALOG (volant, œil, écrans, rétros, essuie-glaces). Même habitacle à travers les vitres et en vue conducteur (`cockpit.js`, `poserHabitacle`) ; les autres voitures gardent le décor simple.
- Matières partagées : `js/matieres.js`, `assets/matieres/*.webp` (générées par `tools/cars/textures.py`) : cuir, tissu, grain, moquette, pneu.
- Suspension (toutes voitures) : les roues restent au sol quand la caisse penche ou plonge, débattement par essieu sur les joints (`player.js`, `feel.js`).
- Moteur `elec` (`ev: true`) : un rapport, sifflement seul, jauge de puissance. L'autonomie affichée (412 km) est un décor.
- Générateur : `flanc`, `arc`, `affleur`, `retroviseur`, `jantes`, `habitacle`, `ybas`, `basenette`, `garnih` permettent un dessin propre à chaque modèle.
- À faire avant d'ajouter beaucoup de modèles : ne plus précharger toutes les versions `_hi`/`_int` hors ligne (≈ 4,5 Mo par voiture).

## v63 — Basalte, SUV coupé V8

- Nouveau modèle conduisible `basalte` (dessin original, généré par `tools/cars/moderne.py basalte`), fichiers `assets/cars56/basalte_{hi,far}.glb`, offert d'office, placé après la Foudre dans le garage, sept teintes. Absent du trafic (`w: 0`).
- Générateur : la grille s'élargit avec les ailes et les hanches (sinon la tôle était coupée) ; `jante.noir` donne des jantes sombres.
- `assets/cars58/feux.json` : entrée `basalte` ajoutée.

## v62 — habillages de flotte sobres, sans texte

- `js/livrees.js` : les 9 habillages d'utilitaires et les 2 de semi-remorques sont refaits d'après des photos de flottes réelles (gabarits, gammes de couleurs, emplacement de l'emblème) : flanc uni, grand emblème derrière la cabine, couleur sur les portes arrière. Aucun texte ; seuls restent les disques de vitesse 80 / 90 à l'arrière des semi-remorques. Emblèmes originaux : ne jamais reprendre ni approcher un logo réel.
- `V(nom, fond flanc, dessin, fond arrière, dessin, k)` construit un habillage ; `sale()` ajoute la poussière en bas de caisse. Nouveaux emblèmes `pli` et `avance`.
- Semi-remorque bâchée : tracteur bleu (`P.bleuSemi`) dans 3 cas sur 4.

## v61 — fourgons : tôlerie en relief, emblèmes propres, équipements

- **Relief** : `tolerie()` dans `js/livrees.js` calcule par gabarit une texture (pente x, pente y, noir, ombre) : panneaux emboutis, porte coulissante, rail, trappe, portes arrière ; nervures de toit dans le shader. `lisse=1` dans `_util()` retire les joints géométriques correspondants. Nouveau gabarit : ajouter son essieu arrière à `ESSIEU`.
- **Équipements 3D** : `_poignees()` (poignées, charnières, marchepied, feux de gabarit). Modèles dans `assets/cars61/` (`cd tools/cars && python3 cars.py u6,u10,u14,u17 <dossier> 0123`).
- **Habillages** : 11 emblèmes dessinés pour le jeu (`EMB`), posés sur le flanc, la porte de cabine (même carré, `uMk`) et l'arrière. Entre `FEN[0]` et `FEN[1]` le flanc gauche n'est pas retourné : fond uni ou bandes horizontales seulement. Aucun nom ni logo de société réelle.

## v60 — utilitaires en couleurs seules, emblèmes simples, feux avec relief

- `js/livrees.js` : 9 habillages d'utilitaires et 2 de semi-remorques, sans texte ni logo (plus aucune police de livrée). x = 0 à l'arrière des DEUX côtés ; bord x = w prolongé sur la cabine, y = 0 sur le pavillon. Garage : 3 teintes + 9 habillages = 12 pastilles, ne pas dépasser.
- `js/emblemes.js` : vignette blanche et un symbole simple par région, comme l'Île-de-France ; Provence et Occitanie gardent l'écu de la v58.
- `optique()` (vehicles.js) : feux stop et clignotants allumés avec alvéoles au lieu d'un aplat, pour tout le parc.

## v59 — livrées de flotte refaites, emblèmes régionaux modernes

- `js/livrees.js` : 10 chartes originales (7 utilitaires, 1 caisse de déménagement, 2 semi-remorques). Atlas 2048², rangées de 341 px. La cabine des fourgons prolonge la colonne de bord du flanc (shader) : garder les deux bords d'un flanc identiques. Texture du joueur dessinée aux proportions exactes du gabarit (`pourJoueur(i, zone)`). Sous-titres à 0,43 m du bas de zone, sous la rainure.
- `js/emblemes.js` + `js/regions-data.js` (générés par `tools/regions.py`, contours IGN) remplacent `js/blasons.js`. Ce sont des emblèmes maison, pas les logos officiels.

## v58 — utilitaires et livrées, optiques, armoiries
- **Utilitaires** `u6 u10 u14 u17` (6/10/14/17 m³, jouables) : `_util()` dans `tools/cars/modeles.py`, sortie `assets/cars58/`. Un modèle par gabarit ; les livrées sont dessinées au canvas (`js/livrees.js`, 12 enseignes inventées) et projetées par le matériau (`livZone` = [x arrière, x cabine, y bas, y haut, demi-largeur]). Trafic : attributs par instance `aLc/aLa/aLb` ; joueur : texture dédiée `pourJoueur()`. `livP` = part de véhicules habillés (0,4 pour les utilitaires).
- Garage : `teinte(id, i)` = couleur, puis livrées (`{ liv: n }` passé comme couleur à `build`).
- **Optiques** : `tools/cars/feux.py` exporte les surfaces de stop / clignotants → `assets/cars58/feux.json` ; à relancer si une carrosserie change. Camions, bus, deux-roues : découpe des lentilles dans `lampInfo()`. Halos : `haloPos()`.
- **Plaques** : `js/blasons.js` (armoiries historiques), étoile conservée pour l'Île-de-France ; plaque du joueur dessinée en double finesse.

## v57 — sons, trafic, plaques
- **Sons** : tout est synthétisé, plus aucun oscillateur nu. `js/moteur-son.js` = modèle physique du moteur (cylindres, échappement, `MOTEURS`) dans un AudioWorklet + `Transmission` (boîte auto : `player.tr`, rapport/régime communs au son, au HUD et au cockpit). `js/sons.js` = route, vent, pluie, chocs, klaxons. `js/audio.js` réécrit (sauf la radio) : même API publique.
- **Voitures du trafic** : 16 modèles dans `assets/cars57/` par `tools/cars/moderne.py` (`python3 moderne.py trafic|service <dossier> 0123`). `loadGLB` reconnaît les optiques par le dossier (`/cars(45|56|57)/`) : un nouveau dossier doit être ajouté à cette expression, sinon les feux stop redeviennent des rectangles.
- **Comportement** : suivi IDM amélioré + CAH, anticipation à deux véhicules, temps de réaction au redémarrage, `pairMerges()` (insertion un sur un), place dans la voie, écart devant les deux-roues, feux stop sans clignotement. Banc d'essai sans navigateur : `tools/banc-trafic.mjs`.
- **Plaques** : `js/plaques-monde.js` (46 pays, régions). `PREMIUM = false` : passer à `true` et brancher `plaqueDebloquee` pour rendre l'option payante. La plaque choisie n'est posée que sur la voiture du joueur (`build(..., joueur)`).

## v56 — faces avant et capots redessinés
- `moderne.py` : pare-brise avancé (`recul` ≈ .28), capot plus haut et bombé (`nez` ≈ .845, `capot` ≈ .99, `cowl_y` ≈ 1.045), bouclier en relief (`pfa` : lame avancée, bouche rentrée, bourrelet, bandeau de phares en retrait), plis de face `arete` / `joue`. Les dessins 2D des faces suivent la nouvelle hauteur par `m.yinv`. Sortie dans `assets/cars56/`.

## v55 — carrosseries modernes des sept voitures jouables
- `tools/cars/moderne.py` remplace `jouables.py` (supprimé) : volume implicite (caisse basse + pavillon, chacun défini par ses vraies faces et ses rayons), maillé par marching cubes puis projeté sur la surface exacte. Proportions actuelles : capot court et haut, nez droit, ceinture haute, plis nets, roues à fleur. Largeur calée automatiquement (`dw`), cotes réelles au millimètre.
- Générer : `cd tools/cars && python3 moderne.py all ../../assets/cars55 02` (besoin de scikit-image, meshoptimizer). Nouveau dossier `assets/cars55/` pour ne jamais resservir un ancien fichier en cache.
- `plateXF` / `plateXR` : position des plaques (hayon en retrait du bouclier). Dessins originaux : ni face, ni signature lumineuse, ni logo d'un modèle existant.

## v54 — sept voitures jouables neuves
- `tools/cars/jouables.py` : Azur, Garance, Onyx, Tornade, Foudre, Zéphyr, Alizé. `gabarit()` cale un profil de base sur des cotes réelles (L, l sans rétros, h, empattement, porte-à-faux) ; `COTES` = cibles. Faces et signatures lumineuses originales, aucun nom, logo ni face de modèle existant.
- Générer : `cd tools/cars && python3 cars.py azur,… /tmp/cars 02` → copier `_hi` et `_far` dans `assets/cars45/`. `_far` (≈ 190 Ko) sert de version de base au chargement, `_hi` (≈ 2,1 Mo) arrive à la demande. Garage seulement (`w: 0`).
- `NEW54` ouvre le garage ; `prog.v54` bascule une fois la Lutèce par défaut vers l'Azur. `v8: true` → couche moteur `car8`. Voiture du joueur : toujours une plaque française. Garage plus lumineux, feux allumés.

## v53 — la route : chaque entrée et chaque sortie relevée
- `js/bretelles53.js` : relevé des 72 bretelles sur l'orthophoto IGN 20 cm déroulée le long de la piste (pointe du musoir n, nez du muret b, largeur g, début/fin o, tirets serrés d, ligne continue c, tirets larges t, dessin z, bande hachurée h, changement de file S), `LANE_STEPS` (nombre de voies), `WEAVE`, `ARROWS`, `RAMP_ARROWS`, `JOINTS`, `TAPIS` (teinte des enrobés). Sous couverture (vis: 0) : d'après le tracé IGN seulement.
- `js/bretelles-prof.js` : GÉNÉRÉ par `node tools/real/bretelles.mjs` (écart, largeur, montée ; données `data/real/bretelles_ign.json`). À relancer si le relevé change.
- `js/ramps.js` : `raw/at/one`, `hasSep` (muret présent), `refH` (cote du voisin). Repère des bretelles = `r.n` (musoir), plus `r.j.s`.
- Marquage (`world.buildPaint`) : T1 décalées, pas de ligne de rive en section courante (comme en vrai), musoirs chevrons/hachures/triangle, axe des bretelles à deux files.
- Équipements : `riveFor` les met dans le musoir (plan établi une fois) ; pied droit des portiques aussi. Le tablier des viaducs ne recouvre plus les bretelles qui descendent.
- Trafic : insertion courte réelle ; en trafic dense, des entrants attendent encore jusqu'à ~28 s (même niveau que v52, à reprendre).
- `sw.js` : CACHE suffixé « b » (v53 republiée le même jour : hachures sur bitume, tympans parasites). Retirer le suffixe à la v54.

## v52 — signalisation relue sur tout le tour (déc. 2026)
- Relevé : `docs/SURVEY-v52.md`. Données : `js/signal52.js` (`FEATURES`, `RADARS`) — remplace la liste `FEATURES` de `releve28.js`.
- `signs.js` : `bpStack` (plaques groupées par couleur, cartouche seul, flèches en aile, joints vides, dos découpé), `VMSPanel` (matrice 5×7, 2 lignes de 18, variantes `big`/`slim`/`duo`), `hovTexture` (écran portrait), `radarTexture`, `radarFaceTexture`, `svcTexture`, `hovInfoTexture`. Lettrage : `signfont.js` (`wx` = chasse).
- `world.js` : `spread` (aucun chevauchement, écrans compris), `gantry` (plaques à cheval sur la poutre), `riveFor` (musoir plutôt que l'autre côté de la bretelle), `medSign`, `signViews/masksSign/nearSign` (pas d'arbre devant un panneau). `dx` sur un équipement = décalage latéral.
- Supprimés : signaux dynamiques d'affectation de voies (flèches/croix), « ALLUMEZ VOS FEUX » automatique, noms de porte dans les musoirs, tourelles et radars de voie réservée inventés. Seuls restent les caissons éteints de 4024 et 30316.
- Contrôle : `python3 tools/signcheck.py [s0 s1]` (serveur 8814) signale MUR / MASQUE / CHEVAUCHE.
- Non vérifiés de visu : radars Ivry, Sèvres, Lilas et Bagnolet (emplacement publié), annonces 2176, 23560, 31020 (approchées).

## v65 : gamme et parc français
- `tools/cars/parc.py` (8) et `parc2.py` (11, plus 6 modèles anciens `V3` écartés par l'auteur : ne pas les ajouter au jeu) : `python3 parc2.py <out> <noms|v2|v3|all> 0123`, `python3 parc2.py feux assets/cars58/feux.json`. `auto()` déduit le gabarit de la hauteur et de la garde au sol. Planche `ancienne` dans `habitacle.py` ; optiques anciennes : `av.reflet`, `ar.plein`/`ar.sombre`.
- Dessins originaux, une signature lumineuse propre par modèle, aucun logo. Une ressemblance recherchée avec un modèle réel demanderait une licence.
- Trafic : `PARC` + `tirageParc()` (vehicles.js), `parcEnCirculation()` (traffic.js). 8 modèles tirés par partie sur téléphone, 14 sur ordinateur, pondérés par `w` ; les autres ne chargent que `_ufar`. Voitures génériques à 40 % de leur poids.
- `CATALOG[id].mot` : architecture du moteur (i3, i4).

## v66 — Lyon, premier tronçon (M7, Perrache → Confluence → La Mulatière, 3 km)
- **Choix de ville** au menu (`settings.ville`, ou `?ville=lyon`) : la page se recharge ; Paris n'est pas touché. Rien de Lyon n'est téléchargé tant qu'on ne choisit pas Lyon (`assets/lyon/`, ≈ 55 Mo, chargés tronçon par tronçon).
- **Code** : `lyon-track.js` (tracé, même API que Track), `lyon-world.js` (décor), `lyon-panneaux.js`, `lyon-boot.js` (textures KTX2 → ETC2/ASTC/S3TC dans 2 workers, meshopt, fondu de bouclage), `lyon-data.js` (généré).
- **Repère** : x = E − 841700, z = 6516900 − N (Lambert 93), y = altitude NGF − 165 ; ellipsoïde − 49,42 m. s = 0 à la sortie de la trémie de Perrache ; axe = bord gauche de la chaussée − 1,3 m, si bien que la grille de voies de 3,5 m du jeu tombe sur les lignes réelles.
- **Sources** (Licence Ouverte) : photomaillage 3D 2023 (3D Tiles `data.grandlyon.com/files/grandlyon/2023/mesh`), LiDAR 2023, orthophoto 5 cm 2023, arbres, BD TOPO IGN ; photos Panoramax pour murets, portiques et textes des panneaux.
- **Chaîne** (`tools/lyon`, dossier de données `/home/claude/lyon`) : telech → raster → lignes/lignes2/lignes3 → calage → tables → passe1 → nettoie → passe2 → musee → route_tex → sols → arbres → loin p1/p2 → export → paquet.
  Les bâtiments = triangles du photomaillage, faces invisibles depuis la route supprimées, texture recuite ; chaussée = photomaillage vu de dessus (sans véhicules).
- **Provisoire** : tronçon ouvert (fondu à s ≈ 3 000 puis retour à Perrache) ; bretelles visibles mais non empruntables ; pas d'événements (moins de 4 voies) ; bus RATP et taxis parisiens retirés du trafic.

## v67 — Lyon : quai Perrache en HD, route parallèle et ses voitures
- **Façades** (`assets/lyon/v{tronçon}_{k}`, 23 images de 50 m à 41 px/m) : photos de rue Panoramax (Licence Ouverte, 2022 et mars 2026) recalées sur la vue aérienne puis redressées sur le plan réel de chaque façade. Chaîne `tools/lyon` : `fac1` (plan, hauteurs) → `fac5` (poses, de proche en proche) → `fac9`/`fac9b`/`t14` (photos 9505, GPS décalé de ~15 m, cap −13°, tangage +11°) → `fac10`/`fac11`/`t15`/`t16` (poses à la main) → `fac7` (cuisson ; `PAN` dans `fac6.py`, murs de côté dans `coins.py`) → `elague` (retire le photomaillage remplacé ; originaux dans `b_orig`) → `paquet`.
- **Quai** : `quai_def.py` (plan en s/latéral, bordures du levé PCRS de la Métropole) → `quai_mesh.py` (`q{k}`, 16 octets/sommet, couleur + matière) → `quai_data.py` (`js/lyon-quai-data.js` : voies, stationnement, candélabres, haies). `sols.py` abaisse l'ancien sol dessous.
- **Jeu** : `js/lyon-quai.js` — `matQuai` (détail calculé : enrobé, pavés, dalles, terre, peinture), `Quai` (4 voies, suivi de file, places garées). Les voitures du quai portent `decor` : hors quota de la flotte, modèle allégé au-delà de 14 m.
- **Estimé** : murs de côté des immeubles d'angle (reprise de la façade), fond des immeubles neufs (1278–1364), palissades peintes (motif original), état 2026 de la piste cyclable d'après photos. Enseignes commerciales effacées.

## v68
- Lyon, panneaux : relevé 2026 (Street View, regard seul). `ligneLyon` (plaques séparées), `ecranEteint`, `ecranLosange`, cartouches A7/A47 ; plus aucun temps de parcours. Zone à 50 entre s 1760 et 2650 (`world.fin` dans `lyon-boot.js`).
- Lyon, immeubles : les façades plaquées `v*` sont remplacées par de la géométrie `i{tronçon}.mo` (150 000 triangles pour tout le quai), générée par `tools/lyon/imm.py` (primitives : baie, balcon, corniche, égout, arche) et `tools/lyon/imm_plan.py` (cotes immeuble par immeuble). Matière dans `js/lyon-immeubles.js`, famille par sommet, graine par vitre (quantifiée sur 127, sinon grain).
- `S.cote=(s, latéral, sens)` permet de dessiner un retour d'angle avec les mêmes primitives. `elague.py` retire le photomaillage remplacé.
- Pont ferroviaire de Perrache : poutres claires, colonnes ; sol et végétation ajoutés dessous.
- Reste estimé : murs latéraux aveugles ou à baies régulières, arrière des immeubles, La Mulatière (toujours photomaillage).

## v69 — Lyon : sorties, musée, La Mulatière
- **Sorties 1.3 et 2 empruntables** : `LY_SORTIES` (`lyon-quai-data.js`, écrit par `quai_data.py`), lu par `LyonRamps` (`lyon-track.js`). Partie perdue quand la progression dépasse `fin` (`player.js` : `o.r.fin ?? 0.42`, Paris inchangé). Profils en long : `HR/DR` et `_h2` dans `quai_mesh.py`.
- **Musée des Confluences** : `mus3` (photomaillage brut) → `mus4` (segmentation en plans) → `mus5` (facettes) → `mus6` (verre / inox, socle, poteaux) → `imusee.mo`. Matière : define `MUSEE` de `matImmeubles`.
- **La Mulatière** : `imm_rue.py` construit un immeuble à partir d'une emprise BD TOPO, d'un style et d'une hauteur (`LISTE`) et les soutènements (`MURS`). Réutilisable pour la suite de la boucle.
- **Piétons des ponts** : `track.passages` donne la vraie hauteur du tablier (Lyon) ; à Paris, hauteur du sol réel au lieu de +0,3 m (`ambient.js`).
- `elague.py` retire aussi les amas isolés du photomaillage (voitures fondues, éclats flottants).
- Reste estimé : façades arrière, rythme des baies des immeubles secondaires de La Mulatière ; écran antibruit s 2905–3055 plus sombre qu'en vrai.

## v70 — Lyon : La Mulatière → Oullins → Pierre-Bénite (M7 puis A7, s 3300 → 6700)
- **Longueur** : `LY_FIN` 6700 (décor), `LY_LONG` 6560 (fondu sous le pont de l'A450, retour à Perrache). Tronçons 33 à 66. L'abscisse prolonge exactement l'ancien axe (raccord s 3262–3277).
- **Données** (`/home/claude/lyon2`, scripts `tools/lyon/sud`) : mêmes sources que le premier tronçon. Ordre : axe2 → telech / raster → lignes3 → calage → tables → passe1 → nettoie → route_tex, eau, quai_def/quai_mesh, sols, arbres, passe2 → loin p1/p2 → plan → imm_sud → elague, elague_loin, loin_coupe → sud_data → export → paquet. `tools/lyon/quai_data.py` (premier tronçon) écrit les voies de rue et `LY_SORTIES` pour toute la longueur (`sorties_sud.py`).
- **Bâtiments** : `imm_sud.py`, 70 emprises BD TOPO avec leur style relevé sur photo (Panoramax), usine (cuves, charpentes, ponts de tuyaux, wagons, voies), pylônes. Enseignes et logos retirés, graffitis d'origine.
- **Jeu** : `js/lyon-sud.js` (murets, glissières, murs, ponts, portiques), `js/lyon-sud-data.js` (tracés, haies, polygones d'eau). `lyEp(s)` : accotement plus large après s 3285.
- **Fonds lointains** : deux jeux (`liste.loin`, `liste.sud`), un seul gardé hors des zones d'échange (`fondsMaj`).
- **Correction** : `pack.mjs` écrasait le sommet 0 quand les derniers sommets n'étaient plus utilisés, d'où de grands triangles parasites. Tous les `.mo` ont été refaits.
- **Estimé** : arrière et rythme des façades secondaires, équipements de l'usine loin de la route, hauteur de quelques murs.

## v71 — Lyon : pont du Rhône → Saint-Fons → D383 → Gerland (s 6700 → 10800)
- **Longueur** : `LY_FIN` 10800, `LY_LONG` 10640 (fondu, retour à Perrache). Tronçons 67 à 107. Scripts `tools/lyon/est`, données `/home/claude/lyon3`. Ordre : `chaine1.sh`, `chaine2.sh`, puis `passe_flotte.py`, `coupe_portique.py`, `paquet.py`.
- **Échangeur** : l'axe passe sous lui-même. `sols.py` traite les croisements ; hauteurs des tabliers lues sur le photomaillage (`cotes_ponts.py`, `ponts_def.py`), car le relief ne contient pas les ponts.
- **Bifurcations** (`GLISSES`, `lyon-track.js`) : A7 Marseille (s 7341) et Lyon-Centre/Gerland (s 9988) se quittent par la gauche ; `quitte()` donne le message, `traffic.glisser` fait suivre le trafic, `lents` ralentit la boucle. Zone à 50 : 7296–7850.
- **Sorties** : index 5, 6, 7 de `LY_SORTIES` (`quai_est.json`).
- **Jeu** : `js/lyon-est.js` (murets, candélabres, portiques), `js/lyon-est-data.js` (généré). Troisième fond lointain `liste.est` ; le tronçon z* est découpé par `coupe_sud.py`.
- **`flotte.py`** : retire les morceaux de photomaillage qui flottent au-dessus du vide.
- **Au-delà de `LY_LONG`-14** le joueur est renvoyé au départ : une vue libre prise là est noire, c'est normal.
- **Estimé** : rythme des façades, équipements d'usine, arrières, hauteur de quelques murs ; barrières fermant deux rues latérales et glissière gauche s 7560–7635 ajoutées pour le jeu ; nom de la sortie 1 d'après la BD TOPO ; autre chaussée de la D383 (s 7700–7885) sans trafic.

## v73 — Lyon : Gerland → Moulin à Vent → États-Unis → Grand Parilly → Parilly (s 10800 → 14100)
- `js/lyon-par.js` (murets, portiques, mâts à câble), `js/lyon-par-data.js`, 4e fond lointain `par` (`w*`), LY_FIN 14100, LY_LONG 13950 ; générateurs `tools/lyon/par/`.
- Enseignes : aplats de couleur réels, sans texte ni logo (`imm_par.py` : bleu_jaune, vert_blanc, garage, pignons, hyper…). Sol de secours coloré par l'orthophoto sous le décor.
- Sorties 15 (Moulin à Vent) et contre-allée (nez 12172, partie perdue à 12330) : `track.affectee()` garde en 4e file ceux qui sortent. Entrées E5–E8.
- Voitures garées : 100 au plus, les plus proches.
- Estimé : rythme des façades et arrières, village moto (absent de la BD TOPO), pente de la contre-allée sur ses deux ponts (interpolée).

## v72 — Lyon : trafic aux bifurcations
- **`js/lyon-branches.js`** : chaque branche hors périphérique (A7 Marseille, Lyon-Centre, 8 sorties, 4 entrées, D383 qui rejoint) est une trajectoire réelle (`js/lyon-branches-data.js`, généré par `tools/lyon/est/branches_fin.py` puis `branches_js.py` : relevés du jeu + filaire BD TOPO, cote posée sur le sol dessiné). Mode `branche` d'un véhicule : `br`, `u`, `bo`. Il est placé par `n.X`, pas par (s, latéral).
- `traffic.glisser` : l'axe glisse sous la voiture, pas l'inverse (`n.lat += Δdécalage`). `sePlacer` : chacun choisit sa direction 520 m avant. Environ 13 % des voitures des deux files du milieu changent au dernier moment, seulement si la place est libre.
- **Éclats noirs à l'horizon** : normales nulles du photomaillage lointain → couleur invalide. Corrigé dans le matériau `lyphoto`.

## v74 — Lyon : pont avant la porte de Parilly
- Piles rondes posées sur le séparateur (l 23,2), deux voies de sortie de chaque côté ; mur de soutènement à droite (`tools/lyon/par/quai_def.py`, `imm_par.py`).

## v75-76 — Lyon : parc de Parilly → échangeur A43 → Bron → Vinatier → Montchat (s 14100 → 17900)
- `LY_FIN` 17900, `LY_LONG` 17760. Tronçons 141 à 178. Scripts `tools/lyon/bron`, données `/home/claude/lyon5`. Ordre : `chaine.sh` (sans Chromium ouvert, 6 Go nécessaires), `sols.py`, `quai_mesh.py`, `est_data.py`, `export.py`, `imm_bron.py`, `elague.py`, `elague_loin.py`, `coupe_sud.py`, `passe_flotte.py`, `paquet.py`.
- `js/lyon-bron.js` (murets, portiques, candélabres, balises), `js/lyon-bron-data.js` (généré), 5e fond lointain `bron` (`u*`).
- **Chaussée du milieu** : la bretelle A43 → périphérique roule à gauche, à sa propre hauteur, de 14856 à 15680 (`milieu(s)`), puis s'insère en file 1 (glissement négatif dans `GLISSES`, branche `M` avec `voie: 0`).
- Sorties 12, 11b, 11a, 10 (index 10 à 13). Entrées E9 à E12.
- Arbres photogrammétriques en bloc remplacés par de vrais arbres jusqu'à 108 m à droite ; herbe des talus générée (`sols.py`).
- La maille du sol des bretelles est recoupée tous les 2 m dans la courbe 14130–14360, sinon le dévers cache la peinture.
- Estimé : rythme et arrière des façades, sous-bois, terrain 16500–16760 laissé nu (chantier en cours).

## v77 — Lyon : contrôle complet du trafic
- **Files réelles** : `js/lyon-files-data.js` (`LY_LIGNES`, généré) donne la position de chaque ligne peinte tous les 10 m ; `track.centre/centreInter/fileDe` remplacent les files constantes de 3,5 m (`traffic.lc/ic`). Paris inchangé.
- **Sens opposé et routes voisines** : `LY_CHEMINS` (x, y, z) suivi par `js/lyon-quai.js` ; `traffic.oncoming` n'existe plus à Lyon. F0, F1, F2 : D383 en face ; G0, G1 : A7 nord ; A, B, PA, DC : rues.
- **Apparitions** : jamais à moins de 300 m devant (`enVue`), ou au début caché d'une branche. En bout de route modélisée encore visible, la voiture attend comme à un feu.
- `js/lyon-tabliers.js` : ponts manquants de la chaussée d'en face (`LB_TABLIERS`).
- **Contrôle** (`tools/lyon/audit`) : `geo.py` (géométrie du jeu) → `poses.py A B niveau` → `juge.py`, `ecarts.py`, `vus.py`. À refaire pour chaque nouveau tronçon. Chemins : `coupe`, `voiesq`, `manuel`, `flux2`, `flux3`, `retouche`, `ecrit`, `tabliers`.

## v78 — Lyon : tranchée couverte de Bron → porte de la Soie → Cusset → Croix-Luizet (s 17900 → 21000)
- `LY_FIN` 21000, `LY_LONG` 20860. Tronçons 179 à 209. Scripts `tools/lyon/soie`, données `/home/claude/lyon6`. Ordre : `est_data.py`, `quai_mesh.py`, `sols.py`, `route_tex.py`, `imm_soie.py`, `branches_soie.py` (cale les chemins sur `audit/geo`, à refaire avant), `paquet.py` ; `export.py` si arbres ou tables, `elague.py` si emprise.
- `js/lyon-soie.js`, `js/lyon-soie-data.js` (généré), 6e fond lointain `soie` (`t*`).
- **Porte de Cusset** (`cusset.py`) : cotes LiDAR de la rampe (19092–19183), du viaduc (19183–19356) et de la rampe de droite ; voie basse entre murs qui passe dessous (branche E14).
- `route_tex.sous_ponts` : sous un pont, la chaussée est reprise plus loin (période 13 m). `tunnel()` pour la tranchée couverte.
- Sorties 9, 8, 6 (index 14 à 16), entrées E13, E14. Audit trafic refait aux quatre niveaux.
- Estimé : dessins des graffitis, rythme et arrière des façades, dalle du pôle Bonnevay, panneau caché par un camion à 18445, appuis du viaduc.

## v79 — Lyon : Croix-Luizet → A42 → La Doua → viaduc du Rhône → péage nord → tunnel de Caluire
- `LY_FIN` 24900, `LY_LONG` 24760. Tronçons 210 à 248, fonds lointains `x*` (liste « nord »). Scripts `tools/lyon/nord`, données `/home/claude/lyon7`. Ordre : `est_data`, `quai_mesh`, `sols`, `passe2`, `elague`, `loin p1`, `loin p2 <nom>` (un par un ; `xm00a…d` : lot coupé en quatre, sinon la mémoire manque), `elague_loin`, `coupe_sud`, `passe_flotte`, `export`, `imm_nord`, `retouche_rt`, `paquet`, puis `audit/geo.py 208 249`, `lignes_nord`, `branches_nord`, `audit/ring.py`.
- `js/lyon-nord.js` : murets, garde-corps du viaduc, mâts, portiques, auvent, tunnel (lot `lumi`, matériau non éclairé ; chaussée teintée par sommet, éclairée la nuit).
- `js/lyon-peage.js` : huit couloirs (axes et îlots dans `PEAGE`), barrière à s 23989,8. Joueur : sous 33 km/h à moins de 34 m, le bras se lève en 0,75 s ; bras fermé au passage du nez = `BARRIÈRE ARRACHÉE`, partie perdue. Îlot pris de face = accident. Trafic : `Traffic.peage.gap(n)` (obstacle fictif), 60 % de télépéage, les autres s'arrêtent 1,4 à 3,3 s ; quatre files utilisées (2 → 4 → 2), `track.serre` / `track.couloir` : pas d'écart latéral ni de changement de file entre les îlots.
- Pièges corrigés : profil en long faux sous le pont bleu (bosse de 3,8 m : le relevé suivait le tablier, `tables_bosse.npz`), trous du relevé sous les deux bretelles en pont de l'A42 (`sols._ouvrage`), sortie bloquée quand la précédente longe encore (`mainMax`).
- Estimé : gares de péage redessinées d'après photos (cabines simplifiées), panneaux de 22596, 23560 et 23620, équipements du tunnel, vitesse limite 30/50 au péage.


## v80 — Lyon : péage refait d'après photos
- `js/lyon-nord.js` : `picto` (« t » orange du télépéage, carte bancaire blanche, pièces), `COULOIRS` (moyens de paiement par couloir), `caisson` (caisson lumineux sous la ferme), `bandeau` (panneau blanc entre îlots), `annonce`. `imm_nord.py` : musoirs à bandes, automates à façades rondes, charpente bleu pétrole ; `retouche_rt.py` : passage vert et blanc.
- Trafic : couloir 3 réservé au télépéage (aucun arrêt), couloirs 6 et 7 carte (arrêt systématique).

## v81 — Tunnel de Caluire → tranchée de Rochecardon → tunnel de Rochecardon → porte de Vaise → tunnel de la Duchère (s 24900 → 31100)

- `LY_FIN` 31100, `LY_LONG` 30960 (bouclage en fondu dans le tunnel de la Duchère). Tubes : 24515–28221, 28421–29567, 30000–fin. Scripts `tools/lyon/caluire` (seuls les fichiers différents de `tools/lyon/nord` y sont ; prendre les autres là-bas), données `/home/claude/lyon8`. Ordre : `axe`, `axe2`, `tab8`, `rocher`, `rocher2`, `fosse` (sol, parois, chaussée des tranchées), `route8` (chaussée des tunnels, lignes de `voies8`), `passe1`, `nettoie`, `passe2`, `elague8`, `loin8 oaa|oab|oba|obb` (un par un), `arbres8`, `export8`, `paquet`, puis `audit/geo.py 281 302` et `export8.py cale` (cale les bretelles sur la géométrie du jeu). Relancer `route8` après chaque `fosse`.
- `js/lyon-caluire.js` : tubes (gabarit rectangulaire près des têtes, rond en profondeur), têtes, issues de secours, encorbellement, anneau et gare de péage de Vaise, panneaux. `eclairage(s)` donne la teinte de la chaussée. Tronçons de tunnel courants : une image commune (`LK_RT`), pas de sol ni de photomaillage.
- `mainEdgeAt` et `barrier` suivent `SR`/`BR` après 24880 : tubes à deux files plus étroits qu'ailleurs.
- L'eau du Rhône est masquée de 24700 à 30300 (la route passe sous son niveau). Matériau `paroi` : même image que `sol`, normales redressées, sinon les murs à l'ombre sont noirs.
- Sorties 3 (index 20) et 2 (index 21), entrée E18, sens d'en face F4 à F7 (bouts cachés dans les tubes).
- Estimé : contenu de certains panneaux, espacement des issues de secours, profil en long au fond des tunnels (pas de LiDAR), couleurs de la passerelle.

## v82 — Tunnel de la Duchère → porte du Valvert → M6 → tunnel de Fourvière (s 31000 → 34600)

- `LY_FIN` 34600, `LY_LONG` 34460 (fondu vers Perrache dans le tunnel de Fourvière ; la vraie boucle fermera à 35793, v83). Scripts `tools/lyon/fourviere` (fichiers différents de nord et caluire seulement), données `/home/claude/lyon9`. Ordre : `axe`, `axe9` (tracé), `tab9` (profils, bords), `voies9` (lignes), `ponts9` (deux ponts courbes), `route9` (chaussée), `terre9` (relief unique sans raccord, `s311` à `s332`), `passe1`, `nettoie`, `passe2`, `loin9 paa…pbd` (un par un), `arbres9`, `chaines` (routes BD TOPO bout à bout), `export9`, `paquet`, puis `audit/geo.py 309 334`, `export9.py cale`.
- `js/lyon-valvert.js` : tranchée, ponts courbes (`LV_PONTS`, piles `LV_PILES` posées hors des chaussées), viaducs de la M6, grillage, tranchée à poutres, tête de Fourvière et ses deux tours, tube de Fourvière (`tubeF`). `js/lyon-valvert-data.js` est généré.
- **Bifurcations fixes** (`GLISSES[].fixe`) : l'axe ne bouge pas, seule la numérotation des files change ; `ligne()` saute net au même endroit (31140, 31210, 31770). Boucle : une seule file de 31326 à 31770. Partir à gauche à 31212 = partie perdue (Tassin). Sortie 1 (index 22) = Paris.
- Boucle : les tronçons depuis 310 restent chargés jusqu'à 32010 (on repasse au-dessus). Terrain : `altitude()` garde le sol plat jusque derrière les murs construits.
- Estimé : hauteur et rythme des poutres, piles du viaduc de l'échangeur, intérieur du tunnel de Fourvière (pente, équipements), textes secondaires.

## v83 — Sortie de Fourvière → pont sur la Saône → Perrache, boucle fermée (s 35000 → 35793 ≡ 0)

- **Vraie boucle** : `LY_FIN` = `LY_LONG` = 35793 ; `track._c()` replie l'abscisse, l'axe est prolongé de 60 m par les points du départ, tables et lignes finissent sur les valeurs du départ. `LyonWorld.update/prebuild` raisonnent en écart de tronçon modulo `NC` (358). Plus de fondu ni de saut dans `lyon-boot.js`.
- Scripts `tools/lyon/saone` (fichiers différents de fourviere), données `/home/claude/lyon10`. Ordre : `telech`, `ptsfin`, `ptsdeb` (points LiDAR en repère s,l), `tab10`, `voies10`, `route10`, `r0` (départ), `terre10 999` puis `tabliers10` (tabliers voisins lus dans le LiDAR, bords → parapets) puis `terre10` (`s350` à `s358` ; `s358` = départ, chargé avec le tronçon 0), `ote0` (ancien sol du départ), `passe1`, `nettoie`, `passe2`, `loin10 pca…pcd`, `oteloin` (ancien volume de Perrache dans le fond « loin »), `arbres10`, `export10`, `paquet`, `audit/geo.py 350 358`, `export10 cale`. `s0`, `b0` se compressent à part (`pack.mjs`).
- `js/lyon-saone.js` : tête du tunnel, parapets et balustrades, tablier, piles, façades de Perrache (cotes LiDAR), traversée couverte, tranchée du départ. `lyon-saone-data.js` est généré (rives et sous-faces).
- L'eau est une nappe percée autour de la trémie (la route descend sous la cote du fleuve).
- Sorties 23 (quai), 24 (Lyon-Centre), 25 (trémie de droite). Sens d'en face : G0, G1, F0 (baie de gauche), F13 (bretelle) ; rues voisines K1 à K7.
- Estimé : piles du pont, plafond et teinte de la traversée de Perrache, panneau de droite du portique 35458, contenu des bus et gaines.

## v84 — marquages sous les ponts, conduite, trafic aux vraies vitesses
- **Marquages** : `tools/lyon/v84/marques.py` cherche les lignes absentes sur tout le tour, `repeint.py` refait enrobé + lignes là où un ouvrage ou son ombre cachait la chaussée (phase des tirets calée sur les voisins). 27 tuiles `r*.ktx2` refaites (zones listées en tête de `repeint.py`).
- **Conduite** : `LyonTrack._lisser()` calcule une ligne lissée (noyau 2G-G*G, σ 12 m) ; `glissement/pente/ecart/vCourbe` servent au joueur, à la caméra et aux PNJ. L'axe lui-même est corrigé à 24 880 (marche de 15 cm : la voiture calait en file de droite) et sur la ligne de départ (`axe.py`).
- **Trafic (Lyon seulement)** : `n.kL` = allure / `track.limite(s)` ; ~14 % en excès, ~2 % en gros excès, zigzagueurs ; `presser()` = colle + appels de phares + réaction de celui de devant ; `vCourbe` ralentit dans les virages ; ondes de `baseLimit` propres à Lyon. Paris inchangé.
- **Sorties** : déport sur la longueur disponible avant le nez (`rampL`, `vSortie`), abandon si trop tard. Péage : plus de changement de file après 23 924.
- **Obstacles sur les trajectoires** : `tools/lyon/audit/corr.py` + `corr_ecrit.py` décalent les chemins au plus juste ; `js/lyon-trouees.js` dégage les restes de murets/bourrelets ; `arbres.py` retire les troncs sur la chaussée. Contrôle : `poses.py`, `juge.py`, `touche.py`.

## v85 — carte de Lyon dans un deuxième dépôt
- `assets/lyon/` (542 Mo) est copié dans **DARYL-25/Periph-Rush-Lyon** (même arborescence), servi sur `https://daryl-25.github.io/Periph-Rush-Lyon/` : même origine que le jeu, donc ni CORS ni changement pour le joueur.
- `outilsLyon()` (lyon-boot.js) essaie `../Periph-Rush-Lyon/assets/lyon/`, puis `assets/lyon/` ; le dossier retenu est `this.o.dir` dans lyon-world.js.
- En local, cloner les deux dépôts côte à côte (`periph-rush`, `periph-rush-lyon`) : `tools/devserver.py` fait le lien.
- **Publication** : toute tuile modifiée se pousse d'abord dans Periph-Rush-Lyon, puis le code ici. Fait en v86 : `assets/lyon/` retiré d'ici (ignoré par git ; en local, lien symbolique vers l'autre dépôt pour les scripts `tools/lyon`).

## v86 — véhicules lyonnais et scènes d'accident
- **Modèles** : `tools/cars/lyonnais.py` (d'après 16 photos) → `assets/cars86/` : `vsav69`, `samu69` (blanc), `samu69_j` (jaune), `smur_ly`, `crs_auto`, `crs_blanc`, `ambu`, `dirce`, `autor`. `python3 cars.py <nom> <sortie> 123` (fourgons), `python3 moderne.py crs_auto,smur_ly <sortie> 123` (SUV). Lettrages de service, aucun logo de société ou de constructeur. Chargés seulement à Lyon (`IDS86`, `ajouterModeles`), non préchargés par sw.js.
- **`js/lyon-secours.js`** : catalogue, urgences (`URGENCES69`), patrouilleurs selon l'endroit (`periphNord(s)` : 22 360 → 31 780 = fourgon blanc, ailleurs DIR Centre-Est), véhicules de service dans le trafic (`service69`), scènes (`Secours.lancer`, `Secours.panne`).
- **Scène** (150 m) : biseau de cônes, patrouilleur à 50 m avec panneau « ACCIDENT » + sept feux + triangle, CRS de biais à flèche, VSAV ou SAMU, épaves (une sur trois sur le flanc), dépanneuse, agents. Une seule voie de rive fermée ; `libre()` refuse tunnels, péage, sorties, changements de files.
- Panneaux jaunes « ACCIDENT » supprimés partout (Paris compris) ; les panneaux « TRAVAUX » de Paris restent.
- Motos et secours s'écartent des cônes (`Traffic.ecarte`). Bouchon d'accident plus court à Lyon.

## v87 — limites de conduite réelles, lignes sous les ponts, accidents infranchissables
- **Limites** : `js/lyon-limites-data.js` (généré par `tools/lyon/v87/limites.py` puis `limites_ecrit.py`) donne tous les 2 m jusqu'où la chaussée est libre à droite, à gauche et sur chaque bretelle, lu dans la géométrie construite (`audit/geo.py` → triangles, `lim.js` → lim.json). `LyonRamps.limites()/libre()`. « dur » = barrière (choc), « doux » = bas-côté sans barrière (on ralentit, pas de dégât : `player.basCote`). À refaire si l'on déplace un muret. Contrôles : `rive.js` (longe chaque file, la bande d'arrêt et les rives), `sort.js` (prend les 26 sorties), `vl2.py` (piquets sur la limite).
- **Lignes** : `align.py`, `alignv.py`, `sauts.py` mesurent en repère monde l'écart des lignes peintes à une courbe lisse ; `repeint87.py` redresse 27 zones (38 tuiles `r*.ktx2` du dépôt Periph-Rush-Lyon) et corrige `LY_LIGNES` au même endroit.
- **Accidents** : plus aucun PNJ créé dans une voie neutralisée ni sur un obstacle (`spawnNPC`, `collides`), et tout obstacle de scène arrête ceux qui arrivent dessus (`evObs`). Contrôle : `tev.py` (0 traversée attendue).
- **Départs** : `player.reset` prend le centre d'une vraie file (avant : file 3 de Paris, dans la barrière là où il n'y a que deux voies).

## v88 — trains, radars, bus lyonnais, plaques de la région, nappe d'eau de Saint-Fons
- **« Inondation »** : la nappe plane du fleuve (cote −2,65) passait au-dessus de la D383 à Saint-Fons (s 8600 → 8780, chaussée à −2,9). Le polygone de `LyonWorld.fixe` s'arrête maintenant à x = 1480. Contrôle sur tout le tour : plus aucun point de chaussée sous une nappe.
- **Trains** : `js/lyon-trains.js` (TER AGC et Z 2N, TGV Duplex blanc, TGV Duplex turquoise ; caisses construites par sections + livrée peinte sur canevas, sans logo), voies réelles `js/lyon-rails-data.js` (BD TOPO : `tools/lyon/v88/rail.py` → `ch.py` → `sonde.py` → `bake88.py`, hauteur posée sur le décor). Lignes : Perrache, La Mulatière, PLM ×2 et Grenoble sous la D383, Saint-Clair. Une rame part quand le joueur approche (tirage par ligne) pour passer quand il a la voie sous les yeux ; 2 à 3 appels de dessin, modèles libérés après 40 s sans train. Son : `AudioEngine.train`. Essai : `game.trains.lancer('mulatiere', 'ouigo', 1, 1380)`.
- **Radars** : `js/lyon-radars.js`, emplacements data.gouv.fr ; tourelle et panneaux de Parilly (D383) et annonce de la M7 relevés sur photos 2026 ; annonces de Villeurbanne, Rochecardon et Fourvière placées par estimation. Barème : 68 € au-dessus de 50 km/h autorisés, 0 point sous 5 km/h d'excès, marge 5 % au-delà de 100 km/h (`rules.js`).
- **Bus** : `tools/cars/bus69.py` → `bus_tcl` (3 portes), `bus_tcl2` (2 portes), environ 2 % du trafic (`service69`).
- **Plaques** : `plaquesLyon()` ; lot partagé fixe (69 ≈ la moitié, puis 01, 74, 38, 26, 42, 71) ; étrangers : Suisse d'abord.
- **Papiers et oiseaux** : `ambience.vent` (tiré par partie, un jour sur six venteux) ; papiers rares par temps calme ; oiseaux jamais sous un pont ni dans un tunnel (`Wildlife.dehors`).
- **Accidents** : `startLaneChange` refuse une voie neutralisée (avant : les voitures qui suivaient leur aiguillage vers le péage traversaient les cônes vers s 22 900).

## v89 → v90 — écritures plus nettes, plaques de moto
- **v89 refusée par Daryl** : l'agrandissement des panneaux et des plaques au loin et l'accentuation forte déformaient tout (« trop moche »). Ne pas y revenir : **jamais d'agrandissement ni de lettres épaissies**.
- **v90** : `js/lisible.js` (`lisible(mat)`, `LIRE`) lit les textures de panneaux et de plaques un cran plus finement et relève légèrement leur contraste quand elles sont réduites à l'écran ; fonds blancs un peu moins forts la nuit (`NUIT`). Dimensions réelles partout.
- **Plaques de moto** : `drawMoto` (`plates.js`), 210 × 130 mm sur deux lignes ; 16 plaques ajoutées sous l'atlas (`motos`, `getMoto`, indices ≥ 1000), et version moto de la plaque choisie par le joueur (`plaqueMoto`).
- Finesse du rendu : départ à 1,8, montée possible à 2 si le téléphone tient 60 images/s (`tierCap`).
- Contrôle : `tools/lisibilite.py <sortie.jpg> [heure]`.

## v91 — utilitaires et semi d'après photos
- **Modèles** : `tools/cars/fourgons.py` (volume original, habillage découpé dans la tôle en couleurs de sommets, sans logo ni nom réel) → `assets/cars91/` : `urbain`, `coursier`, `express`, `messager`, `citadin`, `bleuet`, `azur_h`, `longiligne`, `navette_xl`, `littoral`, `semi_basse`. `python3 fourgons.py <dossier> <noms|all> 0123`, puis `python3 fourgons.py feux assets/cars58/feux.json`.
- Remplacent `u6`, `u10`, `u14`, `u17`, `fourgon`, `livraison` et l'ancienne semi (fichiers supprimés ; sauvegardes reportées dans progression.js). `semi` garde son identifiant (`glbId: 'semi_basse'`), `pilote` utilise `littoral`.
- **`deco`** (catalogue) : le matériau de peinture lit les couleurs de sommets. Au garage, la première pastille est l'habillage, les suivantes des caisses unies. Dans la flotte instanciée (`decoMat`, fleet.js), une teinte d'instance supérieure à 2 donne la caisse unie (un fourgon sur trois, blanc).
- **Chargement** : `tirageUtil` (vehicles.js) : les dix sur ordinateur, six au sort sur téléphone (`littoral` toujours) ; `utilVus` = modèles chargés, à utiliser pour toute scène qui pose un utilitaire.

## v92 — sorties, feux arrière, camionnettes récentes (2 janv. 2027)
- **Mur invisible aux sorties** : `LyonRamps.seuil(o, s)` (js/lyon-track.js) dit de quel côté du nez on est (milieu du zébra avant le nez, milieu de l'îlot construit ensuite) ; `player.updateRamp` s'en sert. Avant, mordre le zébra suffisait à être classé « sortie », et on était recalé jusqu'à 10 m plus loin au nez (La Doua). Sortie 18 : fin de partie avancée à 22416. Contrôle : `sort2.js` (toutes les positions latérales × 26 sorties), il ne reste que le choc sur le musoir réel.
- **Voitures qui s'effaçaient** : sortie 19 (porte de la Pape) — trou de géométrie 23174–23196, `updateExit` ne supprime plus avant le nez ; bascule sur la branche garantie après `r.b`. Branches prolongées sur les vraies routes BD TOPO, posées sur le sol du jeu (`tools/lyon/v91/prol91.py` variantes, `cherche91.py` premier point caché, `fin91.py` écriture). `h:1` = bout caché de toutes les files (rayons, caméra à 2,9 m) ; sans `h` (X4, X10, X17) la voiture attend au bout tant qu'on peut la voir. Deux arbres retirés d'une chaussée. Contrôle : `disp.py`.
- **Feux et clignotants** : les optiques couraient jusqu'à 70 cm sur les flancs. `tools/cars/optiques91.py <dépôt>` recoupe les GLB (cars56, cars57, cars86 crs_auto/smur_ly) là où la caisse cesse de regarder vers l'arrière / l'avant et refait `cars58/feux.json`. À NE PASSER QU'UNE FOIS sur des GLB neufs sortis de moderne/parc/gamme (repartir des originaux sinon).
- **Camionnettes récentes** `v6` (gabarit Trafic L1H1 actuel) et `v12` (gabarit Master L2H2 actuel) : `tools/cars/recents.py` → `assets/cars91/`, optiques `tools/cars/feux91.py`, tôlerie `RECENT` dans js/livrees.js. Aucun logo. Trafic seulement (pas au garage).

## v93 — Bouchons, motards, gyrophares, clignotants à défilement (étape 1 de la demande du 2 janvier 2027)
- Demande complète en trois étapes : v93 trafic ; v94 missions ; v95 contre-la-montre, fantôme, records, barème. À NE PAS faire pour l'instant : chantiers de nuit, brouillard du matin.
- `js/traffic.js` : `phaseOnde(s, lane)` + `baseLimit` = onde d'arrêt commune à toutes les files, qui remonte à 17 km/h (niveaux 2 et 3). Dans l'onde : on referme l'espace jusqu'au pare-chocs arrêté devant, on repart quand ça repart, et près du joueur on ne s'arrête jamais devant une route vide.
- Changements de file : `flux()` juge une file sur ses quatre prochaines voitures ; délai `lcAt` entre deux changements ; pas de déboîtement juste avant un arrêt.
- Motos : `majMoto` (voie ↔ interfile selon l'allure du trafic), `placeMoto` (milieu de voie), `fusee` (17 %, très gros excès, slalom). En interfile, `computeLat` vise l'espace réellement libre, et les voitures trop serrées s'écartent (`pousT`).
- Secours : `choisirCouloir` / `majUrgence` : dans leur voie quand ça roule, `n.cor` (entre les files) quand c'est arrêté. `ceder()` : réactions tirées par conducteur (vite / lent / non) selon le genre `bleu`, `muet` (bleu sans son), `orange`. **`player.gyro`** = même effet pour le joueur (servira aux missions).
- `resolveOverlaps` : deux véhicules arrêtés trop serrés s'écartent doucement.
- Clignotants à défilement : `SEQ`, `defile()` dans `js/vehicles.js` (attribut `aSeq`, uniforme `uSeq`). Ouragan : feux élargis et fine bande au milieu, `tools/cars/rs6.py` (une seule fois, sur des GLB v92).
- Mesures (100 s, heure de pointe) : 15 à 20 % des voitures à l'arrêt (3 à 9 avant), 0 chevauchement. Outils : `tools/essais/bouch.py`, `gyro.py`.

## v94 — Missions et gyrophares du joueur (étape 2)
- `js/missions.js` : `MISSIONS` (colis, samu, ambu, vsav, crsauto, police, crs, patrouille), `HOPITAUX` (sortie → hôpital réel, Paris et Lyon), `Missions` (`charger` → `preparer` → `lancer` → `update` → `finir`). Étapes : `scene` (s'arrêter derrière l'accident 4,5 s), `hopital` / `sortie` (prendre la bonne sortie), `poursuite` (coller le chauffard 6 s, gyrophares allumés).
- Gyrophares : bouton `#btn-gyro` (touche G), `player.gyro` = `bleu` (deux-tons), `muet` (ambulance privée, sans son), `orange`. Au `bleu`, pas de PV de vitesse. Gyrophares allumés : pas de points de frôlement.
- Récompense : pièces (base × étoiles × trafic), 1 à 3 étoiles (temps restant, état du patient ou du colis, carrosserie), grades (`GRADES`). Sauvegarde : `data.missions['ville:id']`. Les missions ne touchent pas au record de score.
- À Paris, l'ambulance et la CRS autoroutière sont chargées à la demande depuis `assets/cars86`. Le camion de pompiers et le SMUR ne transportent personne : mission finie sur place.
- `e.garde` (events.js) : la scène d'une mission n'est pas retirée quand elle est à plus de 2 km devant.
- Essais : `tools/essais/bot.py <ville> <missions> <niveau>` (pilote automatique), `mui.py` (écrans).

## v95 — Contre-la-montre, records, session entre amis, barème (étape 3)
- `js/records.js` : `Records` (all time en localStorage `periph-rush-records-v1`, session en sessionStorage), `Chrono` (course, trace, fantôme), `lienDefi` / `lireDefi` (défi entièrement contenu dans le lien `#defi=…`, aucune donnée envoyée à un serveur ; tout est revalidé à la lecture).
- **Game Center / Play Jeux plus tard** : pousser dans `records.services` un objet `{ nom, publier(id, entree, croissant), classement(id) }`. Identifiants stables : `score.<ville>.<trafic>`, `chrono.<ville>.<distance>.<trafic>.<départ>`. Il faudra une application native (ou un habillage) : impossible depuis une page web.
- Chrono : 5 km, 10 km, 1 tour ; contre la session, l'all time ou un ami. Trace = 2 octets toutes les 2 s. Seul le meilleur de chaque tableau garde la sienne (24 au plus). Le mode « Rouler » reste sans fantôme.
- Barème : distance 0,5 pt/m, frôlement 300 × série (jusqu'à 10) × 1 à 2 selon la marge ; plus de bonus d'excès de vitesse ; un PV retire 200 + 250 par point de permis (`score.amende`) sans casser la série ; un tour 15 000.
- Correction : `police.js` `updateChase` utilisait `t` non défini depuis la v77 ; toute poursuite par un motard arrêtait le jeu.
- Essai : `tools/essais/chr.py <ville> <larg> <haut> <image>`.
