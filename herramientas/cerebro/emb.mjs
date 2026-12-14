import { pipeline } from '@huggingface/transformers';
import fs from 'fs';
const docs = fs.readFileSync('docs.jsonl','utf8').trim().split('\n').map(JSON.parse);
const done = new Set(fs.existsSync('emb.jsonl')? fs.readFileSync('emb.jsonl','utf8').trim().split('\n').filter(Boolean).map(l=>JSON.parse(l).ruta):[]);
const ext = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{dtype:'q8'});
const out = fs.createWriteStream('emb.jsonl',{flags:'a'});
const todo = docs.filter(d=>!done.has(d.ruta)); console.log('pendientes',todo.length);
for (let i=0;i<todo.length;i+=16){
  const b=todo.slice(i,i+16);
  const r=await ext(b.map(d=>d.emb_txt),{pooling:'mean',normalize:true});
  const a=r.tolist();
  b.forEach((d,j)=>out.write(JSON.stringify({ruta:d.ruta,e:a[j].map(x=>+x.toFixed(5))})+'\n'));
  if(i%800===0) console.log(i,new Date().toISOString());
}
out.end(); console.log('fin');
