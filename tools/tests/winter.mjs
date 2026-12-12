// Palaist blakus vietējam HTTP serverim ar playwright-core un Chromium.
// URL=http://127.0.0.1:8765/ CHROME=/path/to/chrome node tools/tests/winter.mjs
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
    if (m.type()==='error' || /Winter models/.test(m.text())) errors.push(m.text());
  });
  const level = process.env.LEVEL || 'lowest';
  await page.addInitScript(q=>localStorage.setItem('mezvidi_gfx',q),level);
  page.on('pageerror',console.error);
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
  // Start at the winter plaza via the saved-position path.
  await page.route('**/js/main.js*',async route=>{
    const response=await route.fetch();
    const source=(await response.text()).replace('const g = new Game(', "save.zone='n'; save.pos={x:95,z:245}; const g = new Game(");
    await route.fulfill({response,body:source});
  });
  await page.goto(process.env.URL);
  await page.fill('#in-name','Anna');
  for(const id of ['name-ok','char-ok','solo']) await page.tap('#btn-'+id);
  await page.waitForFunction(()=>window.__game && __game.zone==='n' && !__game.zoneBusy);
  const views={
    sled:[87,1.56,114,84,.69,118],chalet:[101,4.1,97,112,2.7,84],plaza:[83,5,245,95,6,225],
    lift:[57,5,79,42,4,62],summit:[25,6,-224,42,4,-238],
    arena:[-182,3,190,-170,1.5,181],ski:[15,3,-189,5,2,-150]
  };
  for(const [name,view] of Object.entries(views)){
    const shot=await page.evaluate(([x,y,z,tx,ty,tz])=>{
      const g=__game,w=g.terr,c=g.camera,r=g.renderer;
      g.me.pos.set(x,w.getHeight(x,z),z);
      c.position.set(x,g.me.pos.y+y,z);
      c.lookAt(tx,w.getHeight(tx,tz)+ty,tz);
      g.updateSun(.016);
      w.updateVisibility(x,z);
      w.update(.016,g);
      w.weather(g,18,.15);
      w.snowfall.visible=false;
      r.shadowMap.needsUpdate=true;
      r.render(g.stage,c);
      return r.domElement.toDataURL('image/jpeg',.95).split(',')[1];
    },view);
    if(process.env.SHOTS)await writeFile(process.env.SHOTS+'/'+level+'-'+name+'.jpg',Buffer.from(shot,'base64'));
    console.log(name);
  }
  const result=await page.evaluate(()=>{
    const g=__game,w=g.terr;
    const names=new Set();
    if(!Object.values(g.vehs).some(v=>v.obj?.root.userData.blender==='sled'))throw Error('Missing snowmobile');
    w.group.traverse(o=>{if(o.geometry?.name.startsWith('Winter-'))names.add(o.geometry.name)});
    g.startLift();g.updateLift(1);
    const chair=g.avatar.liftChair.geometry===w.chairs.geometry;
    g.updateLift(25);
    const ski=!!g.me.ski&&!g.me.lift;
    w.tracks(g.me);g.me.pos.z+=1;w.tracks(g.me);
    const tracks=w.group.getObjectByName('SkiTracks').geometry.drawRange.count;
    g.stopSki(true);
    const target=w.targets[1],hits=g.snowStats.hits;
    g.spawnBall([target.x,target.y+1.35,target.z+.42],[0,0,-1],g.myId);
    g.stepBalls(.02);
    if(target.wob<=0||g.snowStats.hits!==hits+1) throw Error('Snowman hit');
    return {names:[...names],chair,ski,tracks,chairs:w.chairs.count,targets:w.targets.length,deer:w.deer.length,level:g.qLevel};
  });
  console.log(result);
  assert.equal(result.names.length,17);
  assert.ok(result.chair&&result.ski&&result.tracks>0);
  assert.equal(result.chairs,28);assert.equal(result.targets,3);assert.equal(result.deer,8);
  assert.equal(result.level,level);
  assert.deepEqual(errors,[]);
}finally{await browser.close()}
