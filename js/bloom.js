// Ziedošā sēta. Kopīga ģeometrija visām alejām, dobēm un mīkstajām ēnām.
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './noise.js?v=2.0.0';
import { canvasTexture, windTime } from './util.js?v=2.0.0';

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

function blossomTree(colors, random) {
  const { part, finish } = model();
  part(new T.CylinderGeometry(.16, .36, 3.8, 8), '#754631', 0, 1.8, 0, .055);
  for (let j = 0; j < 6; j++) {
    const a = j * 2.4, x = Math.cos(a), z = -Math.sin(a), h = 3.6 + j * .29;
    part(new T.CylinderGeometry(.07, .16, 2.45, 6), '#835239', x * .87, h - 1, z * .87, -.85, a);
    for (let k = 0; k < 5; k++) {
      const d = k ? 2.3 + random() * .55 : 1.45, angle = a + (random() - .5) * .85;
      const r = k ? .52 + random() * .54 : 1.74;
      part(new T.IcosahedronGeometry(r, k ? 0 : 1).scale(1, .77, 1),
        colors[k ? 1 + Math.floor(random() * 3) : 0], d * Math.cos(angle),
        h + (k ? random() - .55 : 0), -d * Math.sin(angle), angle, a);
    }
  }
  part(new T.IcosahedronGeometry(2, 1).scale(1,.74,1), colors[2], 0, 5.45, 0);
  const crown = finish();
  // No katra zara gala izaug lapu pāri. Lapu gali vējā kustas ātrāk.
  const positions=[], tones=[], bend=[];
  for (let i=0;i<96;i++) {
    const a=(i%6)*2.4+random()*.97-.48, radius=1.98+random()*.91;
    const h=3.52+(i%6)*.29+random()*.83;
    const color=new T.Color(colors[1+i%3]);
    const base = new T.Vector3(radius*Math.cos(a),h,radius*Math.sin(a));
    const tip = base.clone().add(new T.Vector3(.48*Math.cos(a),random()*.52-.31,.48*Math.sin(a)));
    const mid = base.clone().lerp(tip,.51);
    const side = new T.Vector3(-.145*Math.sin(a),.12,.145*Math.cos(a));
    const left=mid.clone().add(side), right=mid.clone().sub(side);
    for(const v of [base,left,tip,base,tip,right,tip,left,base,right,tip,base]) {
      positions.push(v.x,v.y,v.z);
      tones.push(color.r,color.g,color.b);
      bend.push(v===base ? 0 : v===tip ? 1 : .45);
    }
  }
  const leaves = new T.BufferGeometry();
  leaves.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  leaves.setAttribute('color',new T.Float32BufferAttribute(tones,3));
  leaves.computeVertexNormals();
  leaves.setAttribute('bend',new T.Float32BufferAttribute(bend,1));
  crown.deleteAttribute('uv');
  crown.setAttribute('bend',new T.BufferAttribute(new Float32Array(crown.attributes.position.count),1));
  return mergeGeometries([crown,leaves]);
}

function flowerBed(random) {
  const { part, finish } = model();
  for (let j = 0; j < 6; j++) {
    const x = random() * 1.55 - .78, z = random() * .76 - .38, h = .56 + random() * .14;
    part(new T.IcosahedronGeometry(.365).scale(1.3, .93, 1), j % 2 ? '#69af43' : '#328354', x, .2, z, j);
    const color = ['#fff8dd','#ffb320','#ff5475'][j % 3];
    for (let k = 0; k < 5; k++) {
      const a = k * Math.PI * .4;
      part(new T.OctahedronGeometry(.105).scale(1,.82,1), color, x + .087 * Math.cos(a), h, z + .087 * Math.sin(a), .28, a);
    }
    part(new T.OctahedronGeometry(.079), '#ffac22', x, h + .045, z);
  }
  return finish();
}

export function plantBorders(world, rotate) {
  const random = mulberry32(735);
  const pink = [], green = [], beds = [], bedShade = [], shade = [], stones = [];
  const mat = new T.MeshStandardMaterial({vertexColors:true, roughness:1});
  function foliage(shader, tree) {
    shader.uniforms.uWind = windTime;
    // Izkliedēta gaisma zem vainaga. Kamerai pietuvojoties, paslēpj visu koku.
    shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * .43;');
    shader.vertexShader = (tree ? 'attribute float bend;' : '') + 'uniform float uWind;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      vec3 center = (modelMatrix * instanceMatrix * vec4(0., 3.7, 0., 1.)).xyz;
      ${tree ? 'if (distance(cameraPosition, center) < 4.8) transformed = vec3(0.);' : ''}
      float phase = dot(instanceMatrix[3].xz, vec2(.37,.52));
      ${tree ? 'transformed.y += bend * .09 * sin(phase + uWind*4. + position.z*3.) * step(.1,transformed.y);' : ''}
      transformed.x += sin(uWind * 1.45 + phase + position.y) * transformed.y * .022;
    `);
  };
  const flowers = mat.clone();
  mat.onBeforeCompile = shader => foliage(shader, true);
  flowers.onBeforeCompile = shader => foliage(shader, false);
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
    mesh.castShadow = mesh.receiveShadow = material === mat;
    world.group.add(mesh);
  }
  for (let slot = 0; slot < 4; slot++) {
    const pt = (x,z) => rotate(x,z,slot);
    const tree = (p, rose, s) => {
      (rose ? pink : green).push([...p, random()*6.28, s]);
      shade.push([...p,0,8*s,1,8*s,.026]);
    };
    const bed = (p, s=1) => {
      beds.push([...p, random()*6.28,s]);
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
      for (let i=0;i<4;i++) bed(pt(-74+i*1.4,-49+s*5.6));
    }
    for (let i=0;i<6;i++) stones.push([...pt(-67.9+i*.89,-22+.16*Math.sin(i)),random()*6,.47,.09,.48,.022]);
    shade.push([...pt(-72,-22),slot*Math.PI/2,12,1,9,.028]);
    shade.push([...pt(-72,-49),slot*Math.PI/2,11,1,17,.028]);
  }
  batch(blossomTree(['#dc6e93','#ff93ab','#ffc8cf','#fff1e0'],random),mat,pink);
  batch(blossomTree(['#529541','#77ba43','#a5d944','#c3e764'],random),mat,green);
  batch(flowerBed(random),flowers,beds);
  batch(new T.CylinderGeometry(.87,1,1,7),new T.MeshLambertMaterial({color:'#e4c69b'}),stones);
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
