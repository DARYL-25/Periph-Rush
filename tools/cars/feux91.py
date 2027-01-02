import json,sys; sys.path.insert(0,'/home/claude/periph-rush/tools/cars'); import cars, modeles
FX='/home/claude/periph-rush/assets/cars58/feux.json'; J=json.load(open(FX))
for n in ('v6','v12'):
    S=cars.shape(modeles.MODELS[n](cars)); S.update(lod=1,hero=False,feux_seuls=1); J[n]=cars.build(S); print(n,{k:len(v['f'])//3 for k,v in J[n].items()})
json.dump(J,open(FX,'w'),separators=(',',':'))
