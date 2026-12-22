#!/usr/bin/env python3
"""Regroupe tout le code du jeu en UN fichier (dist/app-NN.js) : c'est lui que charge la version en ligne.
Usage : python3 tools/build.py   (NN lu dans index.html, PERIPH_V ; esbuild 0.24.2 via npx ou $ESBUILD)
À relancer après TOUTE modification de js/ avant de publier. En local (127.0.0.1) la page charge js/main.js sans build ; ?bundle force le fichier groupé."""
import os, re, subprocess, glob, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
h = open('index.html', encoding='utf-8').read(); v = re.search(r"PERIPH_V = '(\d+)'", h).group(1)
for f in glob.glob('dist/app-*.js'): os.remove(f)
out = f'dist/app-{v}.js'
esb = [os.environ['ESBUILD']] if os.environ.get('ESBUILD') else ['npx', '-y', 'esbuild@0.24.2']
W = 'build-tmp'; shutil.rmtree(W, ignore_errors=True)
subprocess.run(['node', 'tools/pack-data.mjs', W], check=True)
subprocess.run(esb + [W + '/main.js', '--bundle', '--minify', '--format=iife', '--target=safari15', '--charset=utf8', '--legal-comments=none',
  '--alias:three=./vendor/three.module.min.js', '--outfile=' + out, '--log-level=warning'], check=True)
shutil.rmtree(W)
n = os.path.getsize(out); h = re.sub(r"PERIPH_SIZE = \d+", f"PERIPH_SIZE = {n}", h); open('index.html', 'w', encoding='utf-8').write(h)
s = open('sw.js', encoding='utf-8').read(); assert f"V = '{v}'" in s, 'sw.js : V différent de PERIPH_V'
print(out, n)
# contrôle iPhone : le moteur de Safari (jsc, paquet webkit2gtk) avec une pile de 256 Ko (iPhone : 1 Mo) doit lire tout le fichier
if shutil.which('jsc'):
    open('/tmp/pre.js', 'w').write("globalThis.window=globalThis;window.PERIPH_V='0';")
    r = subprocess.run(['bash', '-c', 'ulimit -s 256; jsc /tmp/pre.js ' + out + ' 2>&1'], capture_output=True, text=True).stdout
    assert 'call stack' not in r and 'document' in r, 'PILE IPHONE DÉPASSÉE : ' + r[:300]
    print('pile iPhone : OK')
else: print('ATTENTION : jsc absent, pile iPhone NON contrôlée')
