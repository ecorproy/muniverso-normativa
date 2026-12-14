import { pipeline } from '@huggingface/transformers';
const ext = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{dtype:'q8'});
console.log(JSON.stringify(Array.from((await ext('query: '+process.argv[2],{pooling:'mean',normalize:true})).data).map(x=>+x.toFixed(5))));
