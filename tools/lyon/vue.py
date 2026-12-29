import sys,json,time,numpy as np
from playwright.sync_api import sync_playwright
from axe import S,N
X0,Y0,H0=841700.0,6516900.0,165.0
def pt(ax,s):
    P,d,_=S if ax=='S' else N; return np.array([np.interp(s,d,P[:,0])-X0,np.interp(s,d,P[:,2])-H0,-(np.interp(s,d,P[:,1])-Y0)])
def cams(L):  # 'S5000' ou 'S5000:yaw'
    o=[]
    for q in L:
        ax=q[0]; s,_,y=q[1:].partition(':'); s=float(s); a=pt(ax,s); b=pt(ax,s+30); a[1]+=1.5; b[1]=a[1]+.6
        t=np.radians(float(y or 0)); v=b-a; v=np.array([v[0]*np.cos(t)-v[2]*np.sin(t),v[1],v[0]*np.sin(t)+v[2]*np.cos(t)]); o.append((list(a),list(a+v)))
    return o
def shots(d,C,out,w=1280,h=720,f=60):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':w,'height':h}); pg.on('pageerror',lambda e:print('ERR',e))
        pg.goto(f'http://127.0.0.1:8820/v.html?d={d}&w={w}&h={h}'); pg.wait_for_function('window.ok',timeout=200000)
        for k,(a,t) in enumerate(C): print(pg.evaluate('([a,t,f])=>shot(a,t,f)',[[float(x) for x in a],[float(x) for x in t],f])); pg.screenshot(path=f'{out}{k}.png')
        b.close()
