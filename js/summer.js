import * as T from 'three';
import { VERSION } from './version.js?v=2.0.0';
import { mulberry32 } from './noise.js?v=2.0.0';
import { windTime } from './util.js?v=2.0.0';

const url = file => 'assets/garden/' + file + '?v=' + VERSION;
function texture(file) {
  const map = new T.TextureLoader().load(url(file));
  map.colorSpace = T.SRGBColorSpace;
  map.wrapS = map.wrapT = T.RepeatWrapping;
  return map;
}

// tools/garden.py: milimetri, normāle, UV, virsotnē iecepta gaisma un AO.
async function villageMeshes() {
  const response = await fetch(url('village.bin.gz'));
  if (!response.ok) throw Error(response.statusText);
  let bytes = await response.arrayBuffer();
  if (new Uint8Array(bytes)[0] === 31) {
    const raw = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    bytes = await new Response(raw).arrayBuffer();
  }
  const view = new DataView(bytes);
  let off = 0;
  return ['cottage','mill','sails','lantern'].map(name => {
    const n = view.getUint32(off,true), count = view.getUint32(off+4,true);
    off += 8;
    const g = new T.BufferGeometry();
    g.name = name;
    const p = new Float32Array(3*n), normal = new Int8Array(3*n);
    const uv = new Float32Array(2*n), color = new Uint8Array(3*n);
    const c = new T.Color();
    for (let i=0; i<n; i++,off+=16) {
      c.setRGB(view.getUint8(off+13)/255,view.getUint8(off+14)/255,view.getUint8(off+15)/255,T.SRGBColorSpace);
      for (let j=0;j<3;j++) {
        p[3*i+j] = view.getInt16(off+j*2,true)*.001;
        normal[3*i+j] = view.getInt8(off+6+j);
        color[3*i+j] = Math.round([c.r,c.g,c.b][j]*255);
      }
      uv[i*2] = view.getInt16(off+9,true)/1024;
      uv[i*2+1] = view.getInt16(off+11,true)/1024;
    }
    g.setAttribute('position',new T.BufferAttribute(p,3));
    g.setAttribute('normal',new T.BufferAttribute(normal,3,true));
    g.setAttribute('color',new T.BufferAttribute(color,3,true));
    g.setAttribute('uv',new T.BufferAttribute(uv,2));
    g.setIndex(new T.BufferAttribute(new Uint16Array(bytes,off,count),1));
    off += count*2;
    return g;
  });
}

export async function village(w, rotate) {
  const [house,mill,sails,lantern] = await villageMeshes();
  const mat = new T.MeshStandardMaterial({map:texture('grain.webp'),vertexColors:true,roughness:.84});
  const make = g => {
    const mesh = new T.Mesh(g,mat);
    mesh.castShadow = mesh.receiveShadow = true;
    return mesh;
  };
  const lights = new T.InstancedMesh(lantern,mat,16);
  lights.material = mat.clone();
  lights.material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>',`
      #include <emissivemap_fragment>
      totalEmissiveRadiance += vec3(.83,.46,.09)*smoothstep(.38,.55,vColor.g)*step(.5,vColor.r);
    `);
  };
  lights.castShadow = lights.receiveShadow = true;
  const matrix = new T.Matrix4();
  w.rotors = [];
  for (const b of w.yardBuildings) {
    // Jumts pazūd kopā ar fasādi, kad spēlētājs ieiet mājiņā.
    const facade = make(house);
    facade.name = 'gardenFacade';
    b.roof.add(facade);
    const points = [[-12,-9],[-31,-9],[-9,-31],[-9,-44]];
    points.forEach(([a,d],i)=>{
      const [x,z] = rotate(a,d,b.slot);
      lights.setMatrixAt(4*b.slot+i,matrix.makeTranslation(x,w.getHeight(x,z),z));
    });
    if (b.slot === 0 || b.slot === 3) {
      const [x,z] = rotate(-88,-88,b.slot);
      const tower = make(mill), rotor = make(sails);
      tower.position.set(x,w.getHeight(x,z)-.23,z);
      tower.rotation.y = Math.atan2(z,-x);
      tower.scale.setScalar(1.34);
      rotor.position.set(3.01,7.36,0);
      rotor.rotation.x = .33;
      tower.add(rotor);
      w.group.add(tower);
      w.rotors.push(rotor);
      w.addCollider(x,z,3.98);
    }
  }
  w.group.add(lights);
}

// Sūnas pie žogiem un izmīdītas taciņas starp dobēm un ēkām.
export function gardenGround(w, source) {
  const mat = source.clone();
  const moss = w.moss || (w.moss = texture('moss.webp'));
  mat.customProgramCacheKey = () => 'summer-' + source.customProgramCacheKey();
  mat.onBeforeCompile = (sh,r) => {
    source.onBeforeCompile(sh,r);
    sh.uniforms.moss = {value:moss};
    sh.vertexShader = 'varying vec2 lawn;\n'+sh.vertexShader.replace('#include <project_vertex>',
      'lawn=(modelMatrix*vec4(transformed,1.)).xz;\n#include <project_vertex>');
    sh.fragmentShader = 'varying vec2 lawn; uniform sampler2D moss;\n'+sh.fragmentShader.replace('#include <alphatest_fragment>',`
      #include <alphatest_fragment>
      vec2 a=abs(lawn);
      float fence=min(abs(a.x-9.),abs(a.y-9.));
      vec3 mossSample=texture2D(moss,lawn*.19).rgb;
      float shade=(1.-smoothstep(.0,2.4,fence+mossSample.g*2.))*smoothstep(5.,9.,min(a.x,a.y));
      float yard=1.-smoothstep(81.,84.,max(a.x,a.y));
      float path=abs(max(a.x,a.y)-66.+.42*sin(min(a.x,a.y)*.46));
      float trail=(1.-smoothstep(.55,1.3,path+mossSample.r))*smoothstep(11.,16.,min(a.x,a.y));
      vec3 grass=diffuseColor.rgb*vec3(1.03,1.19,1.07);
      grass=mix(grass,grass*vec3(.88,1.22,1.06)+vec3(.006,.055,.009),smoothstep(3.,6.,min(a.x,a.y)));
      grass=mix(grass,mossSample,.75*shade);
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(grass,vec3(.46,.29,.135)*(.68+mossSample.g),trail*.86),yard);
    `);
  };
  return mat;
}

export function blades() {
  const p = [];
  for (let i=0;i<9;i++) {
    const a=i*2.4, x=Math.cos(a), z=Math.sin(a), r=.14+.31*(i%4)/3;
    const h=.16+.073*Math.sin(i*1.72+1)**2+.056*(i%3);
    p.push(x*r-z*.031,0,z*r+x*.031, x*r+z*.031,0,z*r-x*.031, x*(r+.14),h,z*(r+.14));
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  g.computeVertexNormals();
  return g;
}

export function summerClouds(w) {
  const map = texture('cloud.webp'), random=mulberry32(78);
  w.clouds = new T.Group();
  for(let i=0;i<18;i++) {
    const sp = new T.Sprite(new T.SpriteMaterial({map,transparent:true,opacity:.83,depthWrite:false,fog:false,toneMapped:false}));
    const size = 68+random()*84;
    sp.scale.set(size,size*.47,1);
    sp.position.set((random()-.5)*410,42+random()*43,(random()-.5)*410);
    w.clouds.add(sp);
  }
  w.group.add(w.clouds);
}

// Viens zīmēšanas izsaukums visiem tauriņiem, bitēm, ziedputekšņiem un ziedlapiņām.
export function gardenLife(w) {
  const random = mulberry32(612), vertices=[], colors=[], seeds=[];
  for(let i=0;i<156;i++) {
    const kind = i%12, seed = [random()*24-12,random()*24-12,random()*6.28,kind];
    function triangle(hex,...points) {
      const col = new T.Color(hex);
      for(const v of points) {
        vertices.push(...v);
        colors.push(col.r,col.g,col.b);
        seeds.push(...seed);
      }
    }
    if(kind===0) {
      for(const s of [-1,1]) {
        const tip=[s*.17,0,-.106], back=[s*.114,0,.1];
        triangle('#52274b',[0,0,-.056],tip,back);
        triangle(i%24?'#ff9b20':'#49dfff',[0,.004,-.046],[s*.14,.004,-.086],[s*.089,.004,.084]);
        triangle('#ffda71',[0,0,0],back,[s*.05,0,.145]);
      }
    } else if(kind===1) {
      triangle('#683b1b',[-.044,0,0],[.044,0,0],[0,.067,0]);
      triangle('#ffbd24',[-.044,0,0],[.044,0,0],[0,-.037,0]);
      for(const s of [-1,1]) triangle('#fffdea',[0,0,0],[.04*s,.054,0],[.078*s,0,0]);
    } else {
      const a = kind<6?.056:.014, tint=kind<6?'#ffb8cb':'#fff7b2';
      triangle(tint,[-a,0,0],[0,a*.6,0],[a,0,.01]);
      triangle(tint,[-a,0,0],[0,-a*.6,0],[a,0,.01]);
    }
  }
  const geo=new T.BufferGeometry();
  for (const [name,data,size] of [['position',vertices,3],['color',colors,3],['seed',seeds,4]])
    geo.setAttribute(name,new T.Float32BufferAttribute(data,size));
  const focus = new T.Vector3();
  const mat = new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});
  mat.onBeforeCompile = sh=>{
    Object.assign(sh.uniforms,{time:windTime,focus:{value:focus}});
    sh.vertexShader = 'uniform float time; uniform vec3 focus; attribute vec4 seed;\n'+sh.vertexShader.replace('#include <begin_vertex>',`
      float t=time+seed.z*11.;
      vec2 p=seed.xy+vec2(sin(t*.9),cos(t*.66))*1.6;
      float y=.98+.42*sin(t*1.6);
      vec3 transformed=position;
      if(seed.w<1.5) {
        float flap=sin(t*(seed.w<.5?23.:49.));
        transformed.y+=abs(position.x)*flap;
        transformed.x*=1.-.56*abs(flap);
      } else {
        float phase=fract(seed.z-time*(seed.w<5.5?.104:.038));
        p.x+=phase*2.;
        y=phase*5.;
        transformed.xy*=smoothstep(.0,.14,min(phase,1.-phase));
        transformed.x*=cos(t*3.);
      }
      p+=24.*floor((focus.xz-p)/24.+.5);
      transformed*=1.-smoothstep(8.,11.9,distance(p,focus.xz));
      transformed+=vec3(p.x,focus.y+y,p.y);
    `);
  };
  const swarm = new T.Mesh(geo,mat);
  swarm.frustumCulled=false;
  w.group.add(swarm);
  w.updateLife = (p,dt)=>{
    focus.set(p.x,w.getHeight(p.x,p.z),p.z);
    swarm.visible = Math.max(Math.abs(p.x),Math.abs(p.z))<91 && !w.yardBuildings.some(b=>b.inside);
    geo.setDrawRange(0,3*Math.floor(vertices.length/9*(w.detailScale || 1)));
    for(const rotor of w.rotors || []) rotor.rotation.x += dt*.36;
  };
}
