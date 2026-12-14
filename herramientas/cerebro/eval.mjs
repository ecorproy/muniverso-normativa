// Evalúa una función de búsqueda con entradas fijas (banco_entradas.json). Uso: node eval.mjs fn [cuantos] [--sin-frases] [--sin-vector]
import fs from 'node:fs';
const T = fs.readFileSync('.token_prueba', 'utf8').trim();
const E = JSON.parse(fs.readFileSync('banco_entradas.json', 'utf8'));
const fn = process.argv[2] || 'cerebro_buscar_v4', n = Number(process.argv[3] || 36);
const sf = process.argv.includes('--sin-frases'), sv = process.argv.includes('--sin-vector');
let mrr = 0, en8 = 0, en24 = 0, ms = 0; const fila = [];
for (const x of E) {
  const extra = process.env.EXTRA ? JSON.parse(process.env.EXTRA) : {}; const args = { consulta: x.q, frases: sf ? [] : x.frases, consulta_emb: sv ? null : JSON.stringify(x.vec), cuantos: n, solo_fuente: null, ...extra };
  const r = await fetch('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-sonda', { method: 'POST', headers: { 'content-type': 'application/json', 'x-prueba': T }, body: JSON.stringify({ fn, args }) });
  const d = await r.json(); ms += d.ms || 0;
  const p = (d.titulos || []).findIndex((t) => new RegExp(x.e).test(t)) + 1;
  if (p) mrr += 1 / p; if (p && p <= 8) en8++; if (p && p <= 24) en24++;
  fila.push(d.error ? 'ERR' : (p || '—'));
}
console.log(fn, process.env.EXTRA || '', sf ? 'sin-frases' : '', sv ? 'sin-vector' : '', '| puestos', fila.join(' '), `| MRR ${(mrr / E.length).toFixed(3)} · ≤8: ${en8} · ≤24: ${en24} · ms ${Math.round(ms / E.length)}`);
