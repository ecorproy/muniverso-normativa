// Banco grande: preguntas por subtema de las líneas jurisprudenciales de la skill Muniverso.
// Relevante = cualquier resolución o dictamen clasificado en ese subtema. Mide: acierto (≥1 entre las elegidas) y precisión.
// Uso: node banco3.mjs [desde] [hasta]
import fs from 'node:fs';
const T = fs.readFileSync('.token_prueba', 'utf8').trim();
const L = JSON.parse(fs.readFileSync('lineas_banco.json', 'utf8'));
const A = { i: 'tca-apelacion-por-inadmision.md', v: 'tca-veto-y-jerarquia-impropia.md', n: 'tca-nexuspj-apelaciones-acuerdos-y-funcionarios.md', p: 'pgr-11-empleo-publico-municipal.md' };
const Q = JSON.parse(fs.readFileSync('banco3.json', 'utf8'));
const [ini, fin] = [Number(process.argv[2] || 0), Number(process.argv[3] || Q.length)];
const num = (t) => (t.match(/C-\d{3}-\d{4}|\d+-\d{4}/) || [''])[0];
let ac = 0, prec = 0, n = 0, pool = 0;
for (const [k, q] of Q.slice(ini, fin)) {
  const [f, s] = k.split(':'); const rel = new Set(L[A[f]][s].docs);
  const r = await fetch('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-responder', { method: 'POST',
    headers: { 'content-type': 'application/json', 'x-prueba': T }, body: JSON.stringify({ pregunta: q, solo_buscar: true, modo: process.env.MODO }) });
  const d = await r.json(); if (d.error) { console.log(k, 'ERROR', d.error); continue; }
  const el = (d.hallados || []).filter((t) => !/norma base/.test(t)); const h = el.filter((t) => rel.has(num(t))).length;
  const hp = (d.conjunto || []).slice(0, 24).filter((t) => rel.has(num(t))).length;
  n++; if (h) ac++; prec += el.length ? h / el.length : 0; if (hp) pool++;
  console.log(k.padEnd(5), `${h}/${el.length}`, `conjunto ${hp}/24`, '|', q.slice(0, 70));
}
console.log(`ACIERTO ${ac}/${n} · precisión ${(prec / n).toFixed(2)} · en los 24 candidatos ${pool}/${n}`);
