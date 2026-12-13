import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
const browser = await chromium.launch({executablePath:process.env.CHROME,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try {
  const page = await browser.newPage();
  const url = process.env.URL || 'http://127.0.0.1:8797/';
  await page.route(url,async route=>{
    const html = await (await route.fetch()).text();
    await route.fulfill({contentType:'text/html',body:html.replace(/<script type="module".*?<\/script>/g,'')});
  });
  await page.route('**/village.json.gz*',route=>route.abort());
  await page.route('**/landscape.json.gz*',route=>route.abort());
  await page.goto(url);
  const result = await page.evaluate(async () => {
    const THREE = await import('three');
    const kit = await import('./js/assets.js?v=2.7.0');
    await kit.catalogueReady;
    const expected = await (await fetch('./tools/coverage.json')).json();
    const seen = new Set(), missing=[];
    let active;
    const scene = new THREE.Scene();
    globalThis.captureKit = (id,name,B)=>{
      active.push({id,B,previous:B.pos.slice()});
    };
    for(let i=0;i<200;i++){
      active=[];
      kit.buildAnimal();
      if(active[0].previous.some((x,i)=>x!==active[0].B.pos[i])) break;
      await new Promise(resolve=>setTimeout(resolve,50));
    }
    const field = await import('./js/field.js');
    await import('./js/game.js?v=2.7.0');
    const catalogue = [...kit.catalogue(),...field.fieldCatalogue()];
    for(const [index,e] of catalogue.entries()){
      active=[];
      const obj = e.make ? e.make().obj : e.build();
      for(const {id,B,previous} of active) {
        seen.add(id);
        if(!expected[index].parts.includes(id)||!previous.some((x,i)=>x!==B.pos[i])) missing.push([e.id,id]);
        const size=B.pos.length/3;
        if(B.idx.some(x=>x>=size)||B.si.length!==size*4||B.sw.length!==size*4||
           B.col.length!==size*3||B.sway.length!==size||!B.pos.every(Number.isFinite)) throw Error(id);
      }
      const slot=['lapsa','lacis','kakis','zakis'].indexOf(e.id);
      if(slot>=0 && e.rig==='player'){
        obj.position.x=(slot-1.5)*.8;
        scene.add(obj);
      }
    }
    const renderer=new THREE.WebGLRenderer({antialias:true});
    renderer.setSize(1280,720);
    scene.background=new THREE.Color('#bac6bb');
    const sun=new THREE.DirectionalLight('#fff0d6',2.4);
    sun.position.set(-4,6,3);
    scene.add(sun,new THREE.HemisphereLight('#f0f7ff','#d6ba94',1.65));
    const camera=new THREE.OrthographicCamera(-1.72,1.72,.9675,-.9675,.01,20);
    camera.position.set(0,.92,6);
    renderer.render(scene,camera);
    return {shot:renderer.domElement.toDataURL(),entries:catalogue.length,models:seen.size,missing};
  });
  const {shot,...stats}=result;
  console.log(stats);
  if(process.env.SHOTS) (await import('node:fs')).writeFileSync(process.env.SHOTS+'/animals.png',Buffer.from(shot.split(',')[1],'base64'));
  assert.deepEqual(stats,{entries:234,models:225,missing:[]});
} finally { await browser.close(); }
