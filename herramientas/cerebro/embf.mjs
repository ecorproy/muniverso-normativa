import { pipeline } from '@huggingface/transformers';
import fs from 'fs';
const [inp, outp] = process.argv.slice(2);
const items = fs.readFileSync(inp,'utf8').trim().split('\n').map(JSON.parse);
const done = new Set(fs.existsSync(outp)? fs.readFileSync(outp,'utf8').trim().split('\n').filter(Boolean).map(l=>{try{const j=JSON.parse(l);return j.ruta+'#'+j.o}catch{return ''}}):[]);
const ext = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{dtype:'q8'});
const out = fs.createWriteStream(outp,{flags:'a'});
const todo = items.filter(x=>!done.has(x.ruta+'#'+x.o)); console.log('pendientes',todo.length);
for (let i=0;i<todo.length;i+=16){
  const b=todo.slice(i,i+16);
  const a=(await ext(b.map(x=>x.t),{pooling:'mean',normalize:true})).tolist();
  b.forEach((x,j)=>out.write(JSON.stringify({ruta:x.ruta,o:x.o,i:x.i,f:x.f,e:a[j].map(v=>+v.toFixed(4))})+'\n'));
}
out.end(); console.log('fin');
