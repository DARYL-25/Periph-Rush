// Textures KTX2 (Basis ETC1S) : téléchargement et conversion au format de la puce graphique, hors du fil principal
importScripts('basis_transcoder.js');
let pret = null;
const init = () => pret || (pret = new Promise((ok) => { const M = { onRuntimeInitialized: () => { M.initializeBasis(); ok(M); } }; BASIS(M); }));
onmessage = async (e) => {
  const { id, url, fmt } = e.data;
  try {
    const [M, buf] = await Promise.all([init(), fetch(url).then((r) => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.arrayBuffer(); })]);
    const k = new M.KTX2File(new Uint8Array(buf)); if (!k.isValid()) { k.close(); k.delete(); throw new Error('KTX2 illisible ' + url); }
    if (!k.startTranscoding()) throw new Error('conversion ' + url); const n = k.getLevels(), mips = [];
    for (let l = 0; l < n; l++) { const i = k.getImageLevelInfo(l, 0, 0), d = new Uint8Array(k.getImageTranscodedSizeInBytes(l, 0, 0, fmt)); if (!k.transcodeImage(d, l, 0, 0, fmt, 0, -1, -1)) throw new Error('niveau ' + l); mips.push({ data: d, width: i.origWidth, height: i.origHeight }); }
    k.close(); k.delete(); postMessage({ id, mips }, mips.map((m) => m.data.buffer));
  } catch (x) { postMessage({ id, err: String(x && x.message || x) }); }
};
