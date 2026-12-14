// Banco contra cerebro-responder en modo solo_buscar (cabecera x-prueba). Uso: node banco2.mjs [--detalle]
import fs from 'node:fs';
const T = fs.readFileSync(new URL('./.token_prueba', import.meta.url), 'utf8').trim();
const B = JSON.parse(fs.readFileSync(new URL('./banco.json', import.meta.url), 'utf8'));
const det = process.argv.includes('--detalle');
let suma = 0, top5 = 0, top8 = 0;
for (const [q, esp] of B) {
  const r = await fetch('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-responder', { method: 'POST',
    headers: { 'content-type': 'application/json', 'x-prueba': T }, body: JSON.stringify({ pregunta: q, solo_buscar: true }) });
  const d = await r.json(); const t = d.hallados || []; const pc = (d.conjunto || []).findIndex((x) => new RegExp(esp).test(x)) + 1;
  const p = t.findIndex((x) => new RegExp(esp).test(x)) + 1;
  if (p) suma += 1 / p; if (p && p <= 5) top5++; if (p && p <= 8) top8++;
  console.log(p || "—", "| conjunto:" + (pc || "—"), "| r:" + d.reordenado, '|', q.slice(0, 55), d.error ? '| ' + d.error : '');
  if (det) { console.log('   frases:', (d.frases || []).join(' ; ')); t.slice(0, 8).forEach((x, i) => console.log('   ', i + 1, x.slice(0, 90))); }
}
console.log(`MRR ${(suma / B.length).toFixed(3)} · 5 primeros: ${top5}/${B.length} · 8 primeros: ${top8}/${B.length}`);
