// Palaist blakus vietējam HTTP serverim ar playwright-core un Chromium.
// URL=http://127.0.0.1:8765/ CHROME=/path/to/chrome node tools/tests/garden.mjs
import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';

const browser = await chromium.launch({executablePath:process.env.CHROME,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try {
  const page = await browser.newPage({viewport:{width:800,height:420},isMobile:true,hasTouch:true});
  page.setDefaultTimeout(300000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => {
    if (m.type()==='error' || /Sētas papildu|Jaunā mājiņa|Alejas koki/.test(m.text())) errors.push(m.text());
  });
  const level = process.env.LEVEL || 'lowest';
  await page.addInitScript(q=>localStorage.setItem('mezvidi_gfx',q),level);
  await page.goto(process.env.URL || 'http://127.0.0.1:8765/');
  await page.fill('#in-name','Anna');
  for(const id of ['name-ok','char-ok','solo']) await page.tap('#btn-'+id);
  await page.waitForFunction(()=>window.__game && __game.zone==='c' && !__game.zoneBusy);
  const views = {start:null,greenhouse:[-64,8,-39,-72,5.7,-49],gate:[-28,7,-1,-38,5,-11],house:[-61,7,-15,-72,5,-22],porch:[-63.7,6.35,-18.4,-71,6.02,-22],mill:[-70,10,-92,-88,13,-88]};
  for (const [view,pos] of Object.entries(views)) {
    const data = await page.evaluate(pos=>{
      const {farmW:w,camera:c,renderer:r,stage:s}=__game;
      if(pos) {
        c.position.set(...pos);
        c.lookAt(...pos.slice(3));
        const {sun,sunDir}=__game;
        sun.target.position.set(pos[3],w.getHeight(pos[3],pos[5]),pos[5]);
        sun.position.copy(sun.target.position).addScaledVector(sunDir,120);
        r.shadowMap.needsUpdate=true;
        w.updateVisibility(pos[0],pos[2]);
        w.grassCenter.set(pos[0],pos[2]);
      }
      r.info.reset();
      r.render(s,c);
      return r.domElement.toDataURL('image/jpeg',.92).split(',')[1];
    },pos);
    if(process.env.SHOTS) await writeFile(process.env.SHOTS+'/'+level+'-'+view+'.jpg',Buffer.from(data,'base64'));
  }
  const result = await page.evaluate(()=>{
    const g=__game, w=g.farmW, house=w.yardBuildings[0];
    if(w.group.children.filter(o=>o.userData.blender==='greenhouse').length!==4) throw Error('Missing greenhouses');
    const stops = Object.values(g.busStopGroups).flatMap(group=>group.children);
    if (!stops.length || stops.some(stop=>stop.userData.blender!=="busstop")) throw Error("Missing Blender shelters");
    if(!w.distCull.some(c=>c.mesh.geometry.name==='DaisiesAndLupines'))
      throw Error('Nav pļavas ziedu');
    if(!w.group.getObjectByName('GardenStones')?.isInstancedMesh || !w.fenceSpans.length) throw Error('Trūkst akmeņu vai žoga ēnu');
    const plots={t:[[-8,-8],[-8,-7,0,0,1]]};
    g.buildSoil(0,plots);
    const soil=g.farmRen[0].soil.geometry;
    const raised=soil.attributes.position.getY(6)>soil.attributes.position.getY(0);
    const wet=soil.attributes.color.getX(45)<soil.attributes.color.getX(0);
    g.buildSoil(0,null);
    const trees=['BirchWood','BirchLeaves','OakWood','OakLeaves'].map(name=>w.group.getObjectByName(name));
    if (!trees.every(m=>m?.isInstancedMesh && m.count>0) || trees[1].count+trees[3].count!==80) throw Error('Trūkst alejas koku');
    const pos=g.me.pos.clone(), rotor=w.rotors[0], angle=rotor.rotation.x;
    g.me.pos.set(house.x,house.y0,house.z);
    g.updateYardHouses();
    const hidden=!house.roof.visible && house.interior.every(o=>o.visible);
    g.me.pos.copy(pos);
    g.updateYardHouses();
    w.updateLife(pos,.1);
    return {raised,wet,hidden,shown:house.roof.visible && house.interior.every(o=>!o.visible), turning:rotor.rotation.x!==angle,
      mills:w.rotors.length, cottages:w.yardBuildings.filter(b=>b.roof.geometry?.name==='TimberCottage' || b.roof.material?.name==='TimberCottage').length,
      level:g.qLevel, grass:w.grassMesh.count};
  });
  console.log(result);
  assert.equal(result.level,level);
  assert.ok(result.raised && result.wet && result.shown && result.hidden && result.turning && result.grass>0);
  assert.equal(result.cottages,4);
  assert.equal(result.mills,2);
  assert.deepEqual(errors,[]);
} finally { await browser.close(); }
