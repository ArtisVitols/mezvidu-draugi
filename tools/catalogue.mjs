// node tools/catalogue.mjs /path/to/three.module.mjs /tmp/models
import fs from 'node:fs';
import path from 'node:path';
const [, , three, dir] = process.argv;
fs.mkdirSync(dir,{recursive:true});
const src = fs.readFileSync('js/assets.js','utf8').replace("'three'", JSON.stringify(path.resolve(three)));
fs.writeFileSync(dir+'/kit.mjs',src);
const ctx = new Proxy({}, {get:(_,key)=>key==='measureText'?()=>({width:210}):()=>ctx});
globalThis.document = {createElement:()=>({getContext:()=>ctx})};
const library = await import(path.resolve(dir,'kit.mjs'));
let row;
const seen = new Set();
globalThis.captureKit = (id,name,B)=>{
  row.parts.push(id);
  if(seen.has(id)) return;
  seen.add(id);
  const floats = a=>Buffer.from(new Float32Array(a).buffer);
  fs.writeFileSync(dir+'/'+id+'.bin',Buffer.concat([floats(B.pos),floats(B.nor),floats(B.pbr), floats(B.col),Buffer.from(new Uint32Array(B.idx).buffer)]));
  fs.appendFileSync(dir+'/list', [id,name||'mz',B.pos.length/3].join(' ')+'\n');
};
fs.writeFileSync(dir+'/list','');
const rows=[];
const fieldSrc = fs.readFileSync('js/field.js','utf8').replace("'three'", JSON.stringify(path.resolve(three))).replace(/'[.][/]assets[.]js[^']*'/, "'./kit.mjs'");
fs.writeFileSync(dir+'/field.mjs',fieldSrc);
const field = await import(path.resolve(dir,'field.mjs'));
for(const e of [...library.catalogue(),...field.fieldCatalogue()]){
  row={category:e.cat,id:e.id,parts:[]};
  e.build();
  rows.push(row);
}
fs.writeFileSync(dir+'/coverage.json',JSON.stringify(rows,null,2));
console.log(rows.length,seen.size,rows.filter(r=>!r.parts.length));
