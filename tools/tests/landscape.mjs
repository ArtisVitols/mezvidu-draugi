// Palaist blakus vietējam HTTP serverim ar playwright-core un Chromium.
// URL=http://127.0.0.1:8765/ CHROME=/path/to/chrome node tools/tests/landscape.mjs
import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';

const browser = await chromium.launch({executablePath:process.env.CHROME,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try {
  const page = await browser.newPage({viewport:{width:540,height:304},isMobile:true,hasTouch:true});
  page.setDefaultTimeout(600000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => {
    if (m.type()==='error' || /Landscape/.test(m.text())) errors.push(m.text());
  });
  const level = process.env.LEVEL || 'lowest';
  await page.addInitScript(q=>localStorage.setItem('mezvidi_gfx',q),level);
  page.on('pageerror',console.error);
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
  await page.route('**/js/main.js*',async route=>{
    const response=await route.fetch();
    const source=(await response.text()).replace('const g = new Game(', "save.zone='e'; save.pos={x:5,z:5}; const g = new Game(");
    await route.fulfill({response,body:source});
  });
  await page.goto(process.env.URL);
  await page.fill('#in-name','Anna');
  for(const id of ['name-ok','char-ok','solo']) await page.tap('#btn-'+id);
  await page.waitForFunction(()=>window.__game && __game.zone==='e' && !__game.zoneBusy);
  for(const id of ['e','w','s']){
    console.log('Loading',id);
    const shot=await page.evaluate(async id=>{
      const g=__game,c=g.camera,r=g.renderer;
      if(g.zone!==id) await g.switchZone(id,{x:0,z:0},0);
      const w=g.terr;
      let x,z,tx,tz,h=2.4;
      if(id==='e'){
        const v=g.vendors[0].def;
        x=v.x*.55;z=v.z*.55;tx=v.x;tz=v.z;
      }else if(id==='w'){
        const a=w.trackPts[0],t=w.trackTan[0];
        x=a.x-t.x*18;z=a.z-t.z*18;tx=a.x;tz=a.z;h=3.8;
      }else{
        tx=x=w.bridgeCenter.x;tz=w.bridgeCenter.z+12;z=tz+7;
      }
      g.me.pos.set(x,w.getHeight(x,z),z);
      c.position.set(x,g.me.pos.y+h,z);
      c.lookAt(tx,w.getHeight(tx,tz)+1.85,tz);
      g.updateSun(.016);
      w.updateVisibility?.(x,z);
      r.shadowMap.needsUpdate=true;
      r.render(g.stage,c);
      return r.domElement.toDataURL('image/jpeg',.95).split(',')[1];
    },id);
    await writeFile(process.env.SHOTS+'/'+id+'.jpg',Buffer.from(shot,'base64'));
    console.log('Rendered',id);
  }
  assert.deepEqual(errors,[]);
} finally {await browser.close()}
