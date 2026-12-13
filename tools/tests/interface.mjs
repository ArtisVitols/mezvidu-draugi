import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
const browser=await chromium.launch({executablePath:process.env.CHROME,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
const page=await browser.newPage({isMobile:true,hasTouch:true,viewport:{width:390,height:844}});
const errors=[];
page.on('pageerror',e=>errors.push(e.message));
await page.addInitScript(()=>localStorage.setItem('mezvidi_gfx','lowest'));
await page.goto(process.env.URL);
await page.evaluate(()=>document.fonts.ready);
for(const step of ['name','char','room']){
  for(const [width,height] of [[844,390],[390,844]]){
    await page.setViewportSize({width,height});
    await page.waitForTimeout(500);
    await page.screenshot({path:process.env.SHOTS+'/'+step+width+'.jpg'});
    assert(await page.isVisible('#scr-'+step));
  }
  if(step==='name')await page.fill('#in-name','Marta');
  if(step!=='room')await page.click('#btn-'+step+'-ok');
}
if(process.env.PLAY){
  page.setDefaultTimeout(600000);
  await page.setViewportSize({width:740,height:360});
  await page.tap("#btn-solo");
  await page.waitForFunction(()=>window.__game && !__game.zoneBusy);
  // Freeze 3D rendering after the first frame while testing real panel interactions on software WebGL.
  await page.evaluate(()=>{__game.renderFrame=()=>{}});
  for(const id of ["hud","menu","bag"]){
    if(id!=="hud") await page.tap("#btn-"+id);
    await page.screenshot({path:process.env.SHOTS+"/"+id+".jpg"});
    if(id!=="hud") await page.tap("#panel-close");
  }
}
await browser.close();
assert.deepEqual(errors,[]);
