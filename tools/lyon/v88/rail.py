import json,numpy as np,subprocess,urllib.parse as U
A=np.array(json.load(open('ax.json'))); x0,x1=A[:,0].min()+841700-700,A[:,0].max()+841700+700; y0,y1=6516900-A[:,1].max()-700,6516900-A[:,1].min()+700
F=[];i=0
while 1:
    u='https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:troncon_de_voie_ferree&OUTPUTFORMAT=application/json&SRSNAME=EPSG:2154&COUNT=1000&STARTINDEX=%d&BBOX=%f,%f,%f,%f,EPSG:2154'%(i,x0,y0,x1,y1)
    r=json.loads(subprocess.run(['curl','-s','-m','120',u],capture_output=True).stdout); F+=r['features']; i+=1000
    if len(r['features'])<1000: break
json.dump(F,open('rail.json','w')); print(len(F)); import collections
print(collections.Counter((f['properties']['nature'],f['properties']['etat_de_l_objet'],f['properties']['usage'],f['properties']['nombre_de_voies']) for f in F)); print(F[0]['properties'],F[0]['geometry']['coordinates'][:2])
