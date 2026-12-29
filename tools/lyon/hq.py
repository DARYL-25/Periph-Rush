from sols import *
for l in (12,14,16.3,19,22,25,28,31,34,36.5): print(l,[round(float(v),1) for v in (lambda s:(lambda X,Z,tx,tz: val(SPL,X-tz*l,Z+tx*l))(*frame(G,s)))(np.arange(340,3300,80.))])
i=np.arange(340,3300,80); print('hS',T['hS'][i].round(1).tolist()); print('SR',T['SR'][i].round(1).tolist())
