// Uso: node consulta.mjs "pregunta" [cuantos] [--sin-vector]
import { pipeline } from '@huggingface/transformers';
const q = process.argv[2], n = Number(process.argv[3]||8), sinv = process.argv.includes('--sin-vector');
const K = 'sb_publishable_g47kbRUxaYVhXBCQBMcHbA_3fb_lvvF';
let vector = null;
if (!sinv) { const ext = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{dtype:'q8'});
  vector = Array.from((await ext('query: '+q,{pooling:'mean',normalize:true})).data); }
const r = await fetch('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-buscar',{method:'POST',
  headers:{apikey:K,Authorization:'Bearer '+K,'content-type':'application/json'},body:JSON.stringify({consulta:q,cuantos:n,vector})});
const d = await r.json();
if (!d.resultados) { console.log(d); process.exit(1); }
console.log('==', q, '|', d.modo_sentido);
for (const x of d.resultados) console.log(' -', x.fuente.slice(0,28), '|', x.titulo.slice(0,85), '|', (x.numero||'').slice(0,22), '| t', x.por_texto, 's', x.por_sentido);
