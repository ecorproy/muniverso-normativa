// Carga vectores de EmbeddingGemma 2 (vía cerebro-vectores) para docs y fragmentos. Reanudable (hecho_emb2.txt).
// Uso: node emb2.mjs [segundos máximos]
import fs from 'node:fs';
const T = fs.readFileSync('.token_prueba', 'utf8').trim();
const MAX = Number(process.argv[2] || 540) * 1000, t0 = Date.now();
const hecho = new Set(fs.existsSync('hecho_emb2.txt') ? fs.readFileSync('hecho_emb2.txt', 'utf8').split('\n').filter(Boolean) : []);
const out = fs.createWriteStream('hecho_emb2.txt', { flags: 'a' });
const items = [];
const sinPref = (s) => s.replace(/^passage:\s*/, '');
for (const l of fs.readFileSync('docs.jsonl', 'utf8').split('\n')) { if (!l) continue; const d = JSON.parse(l);
  const k = 'D|' + d.ruta; if (!hecho.has(k)) items.push({ k, ruta: d.ruta, titulo: d.titulo, texto: sinPref(d.emb_txt) }); }
for (const f of ['frag_tca.jsonl', 'frag_sc.jsonl', 'frag_pgr.jsonl', 'frag_resto.jsonl'].filter((x) => fs.existsSync(x))) for (const l of fs.readFileSync(f, 'utf8').split('\n')) { if (!l) continue; const d = JSON.parse(l);
  const k = 'F|' + d.ruta + '|' + d.o; if (hecho.has(k)) continue;
  const t = sinPref(d.t); const i = t.indexOf(' | ');
  items.push({ k, ruta: d.ruta, orden: d.o, ini: d.i, fin: d.f, titulo: i > 0 ? t.slice(0, i) : 'none', texto: i > 0 ? t.slice(i + 3) : t }); }
console.log('pendientes', items.length);
const LOTE = 50; let i = 0, err = 0, escritos = 0;
async function trabajador() {
  while (i < items.length && Date.now() - t0 < MAX) {
    const lote = items.slice(i, i + LOTE); i += LOTE;
    for (let intento = 0; intento < 3; intento++) {
      const r = await fetch('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-vectores', { method: 'POST',
        headers: { 'content-type': 'application/json', 'x-prueba': T }, body: JSON.stringify({ items: lote.map(({ k, ...x }) => x) }) }).catch((e) => ({ ok: false, text: async () => String(e) }));
      if (r.ok) { const j = await r.json(); escritos += j.escritos; lote.forEach((x) => out.write(x.k + '\n')); break; }
      err++; const t = await r.text(); if (err < 6) console.log('error', r.status, t.slice(0, 200)); await new Promise((s) => setTimeout(s, 3000));
    }
  }
}
await Promise.all([1, 2, 3, 4, 5, 6].map(trabajador));
out.end(); console.log('enviados hasta', i, 'de', items.length, '| escritos', escritos, '| errores', err, '|', Math.round((Date.now() - t0) / 1000), 's');
