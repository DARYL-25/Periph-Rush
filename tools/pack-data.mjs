// Copie js/ dans un dossier de travail en remplaçant chaque gros tableau (« export const X = [...] » sur une ligne)
// par JSON.parse('...'). Safari/iPhone (pile de 1 Mo) déborde sur les grands tableaux écrits en dur : v31-v37 en ont souffert.
import fs from 'fs'; import path from 'path'; import assert from 'assert'; import { pathToFileURL } from 'url';
const out = process.argv[2]; fs.cpSync('js', out, { recursive: true });
for (const f of fs.readdirSync(out)) {
  const p = path.join(out, f), src = fs.readFileSync(p, 'utf8'); const names = [];
  const dst = src.split('\n').map((l) => {
    const m = l.length > 4000 && l.match(/^(export )?const (\w+) = ([[{].*[\]}]);?\s*(\/\/.*)?$/); if (!m) { assert(!/^(export )?const \w+ = [[{]/.test(l) || l.length <= 4000, 'gros tableau non converti : ' + l.slice(0, 60)); return l; }
    const v = (0, eval)('(' + m[3] + ')'), j = JSON.stringify(v); assert.deepStrictEqual(JSON.parse(j), v, f + ' ' + m[2]); names.push(m[2]);
    return `${m[1] || ''}const ${m[2]} = JSON.parse('${j.replace(/\\/g, '\\\\').replace(/'/g, "\\'")}');`;
  }).join('\n');
  if (names.length) { fs.writeFileSync(p, dst); console.log(f, names.join(' ')); }
}
