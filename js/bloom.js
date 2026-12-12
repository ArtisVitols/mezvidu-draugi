// Ziedošā sēta. Kopīga ģeometrija visām alejām, dobēm un mīkstajām ēnām.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VERSION } from './version.js?v=2.6.0';
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './noise.js?v=2.6.0';
import { canvasTexture, natureMaterial } from './util.js?v=2.6.0';

function model() {
  const parts = [];
  function part(g, tint, x, y, z, tilt = 0, yaw = 0) {
    if (g.index) g = g.toNonIndexed();
    g.rotateZ(tilt).rotateY(yaw).translate(x, y, z);
    const p = g.attributes.position, rgb = new Float32Array(p.count * 3);
    const c = new T.Color(tint);
    for (let i = 0; i < p.count; i++) {
      const light = 0.78 + 0.22 * g.attributes.normal.getY(i) + 0.19 * Math.min(1, p.getY(i));
      c.clone().multiplyScalar(light).toArray(rgb, i * 3);
    }
    g.setAttribute('color', new T.BufferAttribute(rgb, 3));
    parts.push(g);
  }
  return { part, finish: () => mergeGeometries(parts) };
}

// Izmantojam Blender modeļu lokālās koordinātas, nevis izkārtojumu priekšskatā.
async function plantTrees(batch, birches, oaks) {
  const {scene} = await new GLTFLoader().loadAsync('assets/garden/orchard.glb?v='+VERSION);
  for (const [type,list] of [['Birch',birches],['Oak',oaks]]) {
    for (const leaves of [false,true]) {
      const name = type + (leaves ? 'Leaves' : 'Wood');
      const {geometry, material} = scene.getObjectByName(name);
      const mat = new T.MeshStandardMaterial({
        map:material.map, roughness:1, side:leaves ? T.DoubleSide : T.FrontSide,
        alphaTest:leaves ? .32 : 0, color:leaves && type==='Oak' ? '#b1c59a' : '#ffffff',
      });
      if (leaves) {
        const {position, normal} = geometry.attributes;
        const n = new T.Vector3();
        for (let i=0;i<position.count;i++) {
          n.fromBufferAttribute(position,i);
          n.y = (n.y - (type==='Oak'?4.5:5.7))*.55+1.4;
          n.normalize();
          normal.setXYZ(i,n.x,n.y,n.z);
        }
      }
      natureMaterial(mat,{wind:.011,flutter:leaves ? .038 : 0,keepNormals:leaves,translucent:leaves ? .23 : 0});
      const sway=mat.onBeforeCompile;
      mat.onBeforeCompile = shader => {
        sway(shader);
        shader.vertexShader=shader.vertexShader.replace('#include <project_vertex>',`
          vec3 treeCenter=(modelMatrix*instanceMatrix*vec4(0.,3.8,0.,1.)).xyz;
          if(distance(treeCenter,cameraPosition)<3.7) transformed=vec3(0.);
          #include <project_vertex>
        `);
      };
      mat.customProgramCacheKey=()=> 'orchard-'+name;
      const trees=batch(geometry,mat,list);
      trees.name=name;
      trees.castShadow=trees.receiveShadow=true;
    }
  }
}

function flowerBed(random) {
  const { part, finish } = model();
  for (let j = 0; j < 6; j++) {
    const x = random() * 1.55 - .78, z = random() * .76 - .38, h = .35 + random() * .25;
    part(new T.CylinderGeometry(.009,.014,h,3), '#517932',x,h/2,z);
    for(let i=0;i<5;i++) {
      const yaw=i*2.4+j;
      part(new T.OctahedronGeometry(.21).scale(.32,1,.13),i%2?'#497331':'#748f36',
        x+.12*Math.cos(yaw),h*.43,z-.12*Math.sin(yaw),-.8,yaw);
    }
    const color = ['#fff8dd','#ffb320','#ff5475'][j % 3];
    for (let k = 0; k < 5; k++) {
      const a = k * Math.PI * .4;
      part(new T.OctahedronGeometry(.074).scale(1,.38,1), color, x + .063 * Math.cos(a), h, z + .063 * Math.sin(a), .28, a);
    }
    part(new T.OctahedronGeometry(.044), '#ffac22', x, h + .022, z);
  }
  return finish();
}

// Neregulārs bruģakmens ar slīpu, nedaudz nodilušu malu.
function fieldstone(random) {
  const pos=[], uv=[], col=[];
  const base=[], rim=[], top=[];
  const tri=(a,b,c,light)=>{
    for (const [x,y,z] of [a,b,c]) {
      pos.push(x,y,z);
      uv.push(x*.29+.46,z*.29+.45);
      col.push(light,light,light);
    }
  };
  for(let i=0;i<11;i++) {
    const a=2*Math.PI*i/11, r=.83+random()*.21;
    const x=r*Math.cos(a), z=r*Math.sin(a), h=.33+random()*.19;
    base.push([x,-.64,z]);
    rim.push([x,h-.23,z]);
    top.push([x*.83,h,z*.83]);
  }
  for(let i=0;i<11;i++) {
    const j=(i+1)%11;
    tri([0,.53,0],top[j],top[i],1);
    tri(top[i],top[j],rim[i],.91);
    tri(rim[i],top[j],rim[j],.84);
    tri(rim[i],rim[j],base[i],.57);
    tri(base[i],rim[j],base[j],.47);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setAttribute('color',new T.Float32BufferAttribute(col,3));
  geo.computeVertexNormals();
  return geo;
}

export function plantBorders(world, rotate) {
  const random = mulberry32(735);
  const birches = [], oaks = [], beds = [], bedShade = [], shade = [], stones = [];
  const flowers = natureMaterial(new T.MeshStandardMaterial({vertexColors:true, roughness:1}),
    {wind:.048,flutter:.014,translucent:.19});
  function batch(geometry, material, list) {

    const node = new T.Object3D();
    const setup = (mesh, [x,z,yaw,w,h=w,d=w,y=0], i) => {
      node.position.set(x, world.getHeight(x,z) + y, z);
      node.rotation.y = yaw;
      node.scale.set(w,h,d);
      node.updateMatrix();
      mesh.setMatrixAt(i,node.matrix);
    };
    if (list === beds || list === bedShade) {
      world.chunked(geometry, material, list.map(row => ({x:row[0],z:row[1],row})),
        (mesh,item,i) => setup(mesh,item.row,i), 110, {receiveShadow:list === beds});
      return;
    }
    const mesh = new T.InstancedMesh(geometry, material, list.length);
    list.forEach((row,i) => setup(mesh,row,i));
    world.group.add(mesh);
    return mesh;
  }
  for (let slot = 0; slot < 4; slot++) {
    const pt = (x,z) => rotate(x,z,slot);
    const tree = (p, birch, s) => {
      (birch ? birches : oaks).push([...p, random()*6.28, s]);
      shade.push([...p,0,8*s,1,8*s,.026]);
    };
    const bed = (p, s=1) => {
      beds.push([...p, random()*6.28,s*(.75+random()*.43)]);
      bedShade.push([...p,0,2.9*s,1,2.9*s,.028]);
    };
    // Koki uz žoga līnijas, ārpus spēlētāja lauciņiem un pieturām.
    bed(pt(-8.8,-8.8),1.25);
    for (const flip of [false,true]) {
      const edge = (a,b) => flip ? pt(-b,-a) : pt(-a,-b);
      for (const a of [16,28,47,61,75]) tree(edge(a,9),a===16 || a===47,.78+random()*.36);
      for (const a of [15,30,49,66,79]) tree(edge(a,81),a===30,1+random()*.35);
      for (const a of [8,10,12,19,21,24,29,31,32,43,44,46,59,61,72,74]) {
        bed(edge(a,8.35),.78+random()*.46);
      }
      for (const a of [6,14,16,25,27,45,57,65,66,76]) bed(edge(a,4.1+random()*.55),.5+random()*.34);
    }
    for (const s of [-1,1]) {
      for (let i=0;i<5;i++) bed(pt(-74.6+i*1.3,-22+s*2.7));
      for (const dx of (s>0 ? [-3.1,-1.96,1.96,3.1] : [-2,-.6,.8,2.2])) {
        bed(pt(-72+dx,-49+s*5.72),s>0 ? .79 : 1);
      }
    }
    for (let i=0;i<4;i++) stones.push([...pt(-66.86+i*.87,-22+.16*Math.sin(i)),random()*6,.47,.09,.48,.022]);
    shade.push([...pt(-72,-22),slot*Math.PI/2,12,1,9,.028]);
    // No siltumnīcas durvīm līdz takai, ārpus puķu dobēm.
    for (let i=0;i<8;i++) {
      const x=-72+Math.max(0,i-1)*.86;
      stones.push([...pt(x,-43.32+Math.min(i,2)*.49),i*.76,.49,.08,.51,.025]);
    }
    shade.push([...pt(-72,-49),slot*Math.PI/2,11,1,17,.028]);
  }
  world.orchardReady=plantTrees(batch,birches,oaks).catch(e=>console.warn('Alejas koki nav pieejami',e));
  world.treePositions=[...birches,...oaks];
  world.plantMeadow=geometry=>{
    if (geometry) geometry.name='DaisiesAndLupines';
    flowers.side=T.DoubleSide;
    batch(geometry || flowerBed(random),flowers,beds);
  };
  const stoneMap=new T.TextureLoader().load('assets/tex/rock_c.jpg');
  stoneMap.colorSpace=T.SRGBColorSpace;
  const rockMat=new T.MeshStandardMaterial({map:stoneMap,roughness:.92,vertexColors:true});
  const geology=mulberry32(87);
  for(const [x,z] of stones) shade.push([x,z,0,1.51,1,1.48,.018]);
  // Oļi gar risēm, arī pie māju takām. Zemes augstums nosaka katra oļa pamatni.
  for(let k=0;k<4;k++) {
    for(let i=0;i<138;i++) {
      const t=geology()*78+3;
      const edge=geology()<.68?2.45:.93;
      const [x,z]=rotate(t,(geology()<.5?1:-1)*(edge+.73*(geology()-.5)),k);
      const r=.026+.091*geology()**3;
      stones.push([x,z,geology()*6.28,r,r*.75,r*.79,.047]);
    }
    for(let i=0;i<48;i++) {
      const t=13+geology()*54;
      const [x,z]=rotate(-66+.42*Math.sin(t*.46)+(geology()-.5)*2.62,-t,k);
      const r=.028+geology()*.092;
      stones.push([x,z,geology()*6.28,r,r*.47,r*.71,.008]);
    }
  }
  const rockMesh=batch(fieldstone(geology),rockMat,stones);
  rockMesh.receiveShadow=true;
  rockMesh.name='GardenStones';
  for(let i=0;i<stones.length;i++) {
    rockMesh.setColorAt(i,new T.Color('#f6dfc7').multiplyScalar(.69+geology()*.66));
  }
  const map = canvasTexture(64,64,ctx=>{
    const g=ctx.createRadialGradient(32,32,0,32,32,32);
    g.addColorStop(0,'rgba(24,22,44,.68)');
    g.addColorStop(.55,'rgba(24,21,43,.34)');
    g.addColorStop(1,'rgba(24,21,43,0)');
    ctx.fillStyle=g; ctx.fillRect(0,0,64,64);
  });
  const plane = new T.PlaneGeometry().rotateX(-Math.PI/2);
  const shadow = new T.MeshBasicMaterial({map, transparent:true, depthWrite:false});
  batch(plane, shadow, shade);
  batch(plane, shadow, bedShade);
}
