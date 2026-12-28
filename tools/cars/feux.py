# Optiques seules de tous les modèles → assets/cars58/feux.json (stop, clignotants) ; python3 feux.py <sortie>
import json, sys, cars, moderne, modeles
out = {}
for n, f in moderne.MODELES.items(): out[n] = moderne.construire(dict(f(), feux_seuls=1), 1, False); print(n, {k: len(v['f']) // 3 for k, v in out[n].items()}, flush=True)
for n in ('u6', 'u10', 'u14', 'u17', 'crs_van', 'samu_umh', 'patrol_van'):
    S = cars.shape(modeles.MODELS[n](cars)); S.update(lod=1, hero=False, feux_seuls=1); out[n] = cars.build(S); print(n, {k: len(v['f']) // 3 for k, v in out[n].items()}, flush=True)
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
