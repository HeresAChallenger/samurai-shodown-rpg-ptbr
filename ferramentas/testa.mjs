import fs from 'fs';import zlib from 'zlib';
// executa o script da página com um DOM mínimo e o arquivo real
const h=fs.readFileSync('../out/samurai-rpg-ptbr-beta4-aplicador.html','utf8');
const js=h.match(/<script>([\s\S]*)<\/script>/)[1];
const el={};const mk=()=>({textContent:'',append(...x){this.filhos=x}});
globalThis.document={getElementById:i=>el[i]??=mk(),createElement:()=>mk()};
let saida;URL.createObjectURL=b=>{saida=b;return 'blob:x'};
new Function(js)();
for(const p of ['../en/t1.bin','../out/t1.bin']){
 saida=null;const f=await fs.openAsBlob(p);f.name='t';
 await el.f.onchange({target:{files:[f]}});
 let ok='';if(saida){const a=Buffer.from(await saida.arrayBuffer());ok=a.equals(fs.readFileSync('../out/t1.bin'))}
 console.log(p,'| erro:',el.erro.textContent,'| ok:',el.ok.textContent.slice(0,40),'| igual:',ok)}
