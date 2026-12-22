#!/usr/bin/env python3
"""Regroupe tout le code du jeu en UN fichier (dist/app-NN.js) : c'est lui que charge la version en ligne.
Usage : python3 tools/build.py   (NN lu dans index.html, PERIPH_V ; esbuild 0.24.2 via npx ou $ESBUILD)
À relancer après TOUTE modification de js/ avant de publier. En local (127.0.0.1) la page charge js/main.js sans build ; ?bundle force le fichier groupé."""
import os, re, subprocess, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
h = open('index.html', encoding='utf-8').read(); v = re.search(r"PERIPH_V = '(\d+)'", h).group(1)
for f in glob.glob('dist/app-*.js'): os.remove(f)
out = f'dist/app-{v}.js'
esb = [os.environ['ESBUILD']] if os.environ.get('ESBUILD') else ['npx', '-y', 'esbuild@0.24.2']
subprocess.run(esb + ['js/main.js', '--bundle', '--minify', '--format=iife', '--target=safari15', '--charset=utf8', '--legal-comments=none',
  '--alias:three=./vendor/three.module.min.js', '--outfile=' + out, '--log-level=warning'], check=True)
n = os.path.getsize(out); h = re.sub(r"PERIPH_SIZE = \d+", f"PERIPH_SIZE = {n}", h); open('index.html', 'w', encoding='utf-8').write(h)
s = open('sw.js', encoding='utf-8').read(); assert f"V = '{v}'" in s, 'sw.js : V différent de PERIPH_V'
print(out, n)
