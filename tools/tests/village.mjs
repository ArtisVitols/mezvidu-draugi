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
  await page.goto(url);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  const shots=await page.evaluate(async()=>{
    const T=await import('three'), A=await import('./js/assets.js');
    await A.catalogueReady;
    const renderer=new T.WebGLRenderer({antialias:true});
    renderer.setSize(840,560);
    renderer.shadowMap.enabled=true;
    renderer.shadowMap.type=T.PCFSoftShadowMap;
    const car=A.buildCar('#9b3820'), deer=A.buildNPC('stirna'), stag=A.buildNPC('briedis');
    const station=A.buildStop({icon:'',name:'Mežvidi'});
    const greenhouse=A.buildGreenhouse();
    if(greenhouse.colliders.some(([x,z,r])=>z>5 && Math.abs(x)-r<.51))throw Error('door');
    const shrubs=['mellene','avene','dzervene'].map(k=>A.buildBerryBush(k));
    if(car.wheels.length!==4 || car.seats.length!==4 || car.steer.length!==2)throw Error('car');
    for(const obj of [car.root,deer.root,stag.root,station,greenhouse.obj,...shrubs.flatMap(s=>[s.root,s.berries])]){
      if(!obj.userData.blender)throw Error(obj.name);
      obj.traverse(m=>{
        if(!m.isMesh)return;
        const {attributes:a,index}=m.geometry;
        if(!a.position.array.every(Number.isFinite)||index?.array.some(i=>i>=a.position.count))throw Error('buffer');
        if(m.isSkinnedMesh && a.skinIndex.array.some(i=>i>=m.skeleton.bones.length))throw Error('skin');
      });
    }
    const shots={};
    function draw(id,objects,w,y,dir) {
      const scene=new T.Scene();
      const camera=new T.OrthographicCamera(-w/2,w/2,w/3,-w/3,.01,60);
      camera.position.set(...dir); camera.position.y+=y; camera.lookAt(0,y,0);
      const sun=new T.DirectionalLight('#fff1dd',2.45);
      sun.position.set(4,7,3); sun.castShadow=true;
      sun.shadow.mapSize.set(1024,1024); sun.shadow.normalBias=.008;
      scene.add(sun,new T.HemisphereLight('#ffffff','#dbccc2',1.45),...objects);
      const floor=new T.Mesh(new T.PlaneGeometry(90,90),new T.MeshStandardMaterial({color:'#aaa791'}));
      floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; scene.add(floor);
      scene.background=new T.Color('#c7d7de');
      renderer.render(scene,camera);
      shots[id]=renderer.domElement.toDataURL().split(',')[1];
    }
    // Check an actual skinned vertex at every wheel and knee.
    function motionProbe(root, name, count) {
      const mesh=root.userData.mz.meshes.find(m=>m.isSkinnedMesh);
      const indices=mesh.geometry.attributes.skinIndex;
      const samples=[];
      root.updateMatrixWorld(true);
      mesh.skeleton.bones.forEach((b,j)=>{
        if(b.name!==name)return;
        let i=0;
        while(i<indices.count && indices.getX(i)!==j)i++;
        if(i===indices.count)throw Error('Unused '+name);
        const point=()=>mesh.getVertexPosition(i,new T.Vector3());
        const initial=point();
        samples.push(()=>initial.distanceTo(point()));
      });
      return ()=>{
        root.updateMatrixWorld(true);
        if(samples.length!==count||samples.some(d=>!(d()>.00001)))throw Error('Motion '+name);
      };
    }
    const checkWheels=motionProbe(car.root,'wheel',4);
    const checkLegs=motionProbe(deer.root,'knee',4);
    car.steer.forEach(o=>o.rotation.y=.27);
    car.wheels.forEach(o=>o.rotation.x=.4);
    checkWheels();
    draw('car',[car.root],6.9,1.12,[5,3,6]);
    draw('stop',[station],5.8,1.43,[3,1.8,7]);
    draw('greenhouse',[greenhouse.obj],12.6,1.45,[7,3,10]);
    draw('doors',[greenhouse.obj],6.9,1.44,[0,1.8,11]);
    deer.root.position.set(.13,0,1.04); stag.root.position.set(0,0,-.96);
    deer.animate(.06,true);
    checkLegs();
    draw('deer',[deer.root,stag.root],4.1,1.12,[8,1,2.4]);
    shrubs.forEach((s,i)=>s.root.position.x=(i-1)*1.1);
    draw('berries',shrubs.map(s=>s.root),3.7,.54,[1,2.7,6]);
    shrubs.forEach(s=>s.berries.visible=false);
    draw('picked',shrubs.map(s=>s.root),3.7,.54,[1,2.7,6]);
    return shots;
  });
  assert.deepEqual(errors,[]);
  assert.notEqual(shots.berries,shots.picked);
  if(process.env.SHOTS)for(const [id,data] of Object.entries(shots))
    (await import('node:fs')).writeFileSync(process.env.SHOTS+'/'+id+'.png',Buffer.from(data,'base64'));
  console.log('Passed',Object.keys(shots));
} finally { await browser.close(); }
