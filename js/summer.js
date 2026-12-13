import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as T from 'three';
import { VERSION } from './version.js?v=2.7.0';
import { mulberry32 } from './noise.js?v=2.7.0';
import { windTime } from './util.js?v=2.7.0';

export const gardenSun=new T.Vector3(.39,.49,.78).normalize();
const url = file => 'assets/garden/' + file + '?v=' + VERSION;
function texture(file) {
  const map = new T.TextureLoader().load(url(file));
  map.colorSpace = T.SRGBColorSpace;
  map.wrapS = map.wrapT = T.RepeatWrapping;
  return map;
}

// tools/garden.py: milimetri, normāle, UV, virsotnē iecepta gaisma un AO.
async function packed(file) {
  const response = await fetch(url(file));
  if (!response.ok) throw Error(response.statusText);
  let bytes = await response.arrayBuffer();
  if (new Uint8Array(bytes)[0] === 31) {
    const raw = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    bytes = await new Response(raw).arrayBuffer();
  }
  return bytes;
}

async function villageMeshes() {
  const bytes = await packed('village.bin.gz');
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
  const [[house,mill,sails,lantern], model] = await Promise.all([villageMeshes(),
    packed('homestead.glb.gz').then(bytes=>new GLTFLoader().parseAsync(bytes,''))
      .catch(e=>console.warn('Jaunā mājiņa nav pieejama',e))]);
  const timber=model?.scene.getObjectByName('TimberCottage');
  if (timber) {
    timber.material.map.wrapS=T.RepeatWrapping;
    timber.material.map.anisotropy=4;
    timber.material.map.needsUpdate=true;
    // Atstarotā debesu gaisma zem pārkarēm un vēsāka stikla atblāzma.
    timber.material.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader
        .replace('#include <roughnessmap_fragment>',`
          #include <roughnessmap_fragment>
          float glazed=1.-step(.038,vMapUv.y);
          float glass=glazed*step(vColor.r,vColor.b);
          roughnessFactor=mix(roughnessFactor,.115,glass);
        `)
        .replace('#include <metalnessmap_fragment>',`
          #include <metalnessmap_fragment>
          metalnessFactor=mix(metalnessFactor,.54,glass);
        `)
        .replace('#include <emissivemap_fragment>',`
          #include <emissivemap_fragment>
          totalEmissiveRadiance+=diffuseColor.rgb*vec3(.265,.294,.336);
          totalEmissiveRadiance+=glass*vec3(.026,.046,.06)+(glazed-glass)*vec3(1.7,.69,.14);
        `);
    };

  }
  w.plantMeadow(model?.scene.getObjectByName('Wildflowers')?.geometry);
  paintShade(w,w.treePositions);
  delete w.plantMeadow;
  delete w.treePositions;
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
    if (timber) {
      const home=b.roof.parent;
      b.interior=home.children.filter(o=>o!==b.roof);
      for(const o of b.interior) o.visible=false;
      home.remove(b.roof);
      b.roof=timber.clone();
      b.roof.name='gardenFacade';
      b.roof.castShadow=b.roof.receiveShadow=true;
      home.add(b.roof);
    } else {
      const facade=make(house);
      facade.name='gardenFacade';
      b.roof.add(facade);
    }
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

// Viena iepriekš aprēķināta koku un ēku ēnu karte zālei, zemei un ceļiem.
// Pie augstas kvalitātes tā papildina saules dinamiskās ēnas ārpus kameras.
function groundLight(w) {
  if (w.gardenLight) return w.gardenLight;
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=1024;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='white';
  ctx.fillRect(0,0,1024,1024);
  ctx.setTransform(5,0,0,5,512,512);
  const texture=new T.CanvasTexture(canvas);
  texture.flipY=false;
  w.gardenLight={ctx,texture};
  return w.gardenLight;
}

export function paintShade(w, trees) {
  const {ctx,texture}=groundLight(w);
  const random=mulberry32(812);
  function pool(x,z,r,alpha) {
    const grad=ctx.createRadialGradient(x,z,0,x,z,r);
    grad.addColorStop(0,'rgba(0,0,0,'+alpha+')');
    grad.addColorStop(.64,'rgba(0,0,0,'+alpha*.65+')');
    grad.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=grad;
    ctx.fillRect(x-r,z-r,2*r,2*r);
  }
  // Vienā saules virzienā projicē žogus, vainagus, stumbrus un jumtus.
  const dx=-gardenSun.x/gardenSun.y, dz=-gardenSun.z/gardenSun.y;
  function line(a,b,width,alpha) {
    ctx.strokeStyle='rgba(0,0,0,'+alpha+')';
    ctx.lineWidth=width;
    ctx.beginPath();
    ctx.moveTo(...a);
    ctx.lineTo(...b);
    ctx.stroke();
  }
  for(const [x,z,,s] of trees) {
    pool(x,z,s*2.35,.43);
    line([x,z],[x+dx*4.3*s,z+dz*4.3*s],.31*s,.56);
    for(let i=0;i<60;i++) {
      const a=random()*6.28, d=Math.sqrt(random())*2.85;
      const h=3.6+random()*3.05;
      pool(x+s*(d*Math.cos(a)+dx*h),z+s*(d*Math.sin(a)+dz*h),s*(.24+random()*1.04),.41);
    }
  }
  for (const [x0,z0,x1,z1] of w.fenceSpans) {
    for(const h of [.45,.85]) {
      line([x0+h*dx,z0+h*dz],[x1+h*dx,z1+h*dz],.135,.38);
    }
    line([x0,z0],[x0+dx,z0+dz],.19,.47);
  }
  for (const b of w.yardBuildings) {
    const point=(x,z,h)=>[b.x+x*Math.cos(b.ry)+z*Math.sin(b.ry)+dx*h,
      b.z-x*Math.sin(b.ry)+z*Math.cos(b.ry)+dz*h];
    const corners=(x,h,d)=>[point(-x,-d,h),point(x,-d,h),point(x,d,h),point(-x,d,h)];
    const base=corners(3.2,0,2.3), eaves=corners(3.78,2.27,2.81);
    const ridge=corners(3.78,4.63,.02);
    ctx.beginPath();
    const poly=points=>{
      const area=points.reduce((sum,[x,z],i)=>sum+x*points[(i+1)%points.length][1]-z*points[(i+1)%points.length][0],0);
      if(area<0) points.reverse();
      ctx.moveTo(...points[0]);
      for(const q of points.slice(1)) ctx.lineTo(...q);
      ctx.closePath();
    };
    poly(base.slice());
    poly(eaves.slice());
    for(const [lo,hi] of [[base,eaves],[eaves,ridge]]) for(let i=0;i<4;i++) {
      const j=(i+1)%4;
      poly([lo[i],lo[j],hi[j],hi[i]]);
    }
    ctx.fillStyle='rgba(0,0,0,.68)';
    ctx.fill();
    pool(b.x,b.z,5.1,.38);
  }
  texture.needsUpdate=true;
}

export function gardenGround(w,source,road=false) {
  const mat=source.clone();
  const moss=w.moss || (w.moss=texture('moss.webp'));
  if (!w.loam) {
    w.loam=new T.TextureLoader().load('assets/tex/dirt_c.jpg');
    w.loam.colorSpace=T.SRGBColorSpace;
    w.loam.wrapS=w.loam.wrapT=T.RepeatWrapping;
    w.loam.anisotropy=4;
  }
  mat.customProgramCacheKey=()=> 'meadow-'+road+source.customProgramCacheKey();
  mat.onBeforeCompile=(sh,r)=>{
    source.onBeforeCompile(sh,r);
    Object.assign(sh.uniforms,{moss:{value:moss},loam:{value:w.loam},orchardLight:{value:groundLight(w).texture}});
    sh.vertexShader='varying vec2 lawn;\n'+sh.vertexShader.replace('#include <project_vertex>',
      'lawn=(modelMatrix*vec4(transformed,1.)).xz;\n#include <project_vertex>');
    sh.fragmentShader='varying vec2 lawn; uniform sampler2D moss,loam,orchardLight;\n'+sh.fragmentShader.replace('#include <alphatest_fragment>',`
      #include <alphatest_fragment>
      vec2 yardPos=abs(lawn);
      float verge=min(yardPos.x,yardPos.y);
      float outer=max(yardPos.x,yardPos.y);
      vec3 mossTex=texture2D(moss,lawn*.19).rgb;
      float spotted=texture2D(moss,lawn*.039).g;
      vec3 flecks=texture2D(loam,lawn*.91).rgb;
      float patches=texture2D(moss,lawn*.012+vec2(.34,.53)).g;
      vec3 soilTex=texture2D(loam,lawn*.225).rgb;
      float occlusion=texture2D(orchardLight,lawn/204.8+.5).r;
      float field=1.-smoothstep(80.,94.,outer);
      ${road ? `
        float lateral=abs(vMapUv.x-.5+.056*(spotted-.25));
        float rut=abs(lateral-.205+.026*(mossTex.g-.2));
        float track=1.-smoothstep(.028,.127,rut+.075*(mossTex.g-.2));
        float crossing=1.-smoothstep(1.3,3.8,outer);
        vec3 earth=soilTex*vec3(1.37,1.22,1.08)+vec3(.052,.031,.013);
        earth*=.83+.47*spotted+flecks.r*.53;
        earth=mix(earth,earth*vec3(.73,.68,.59),track*(1.-crossing));
        float strip=(1.-smoothstep(.021,.119,lateral))*smoothstep(.07,.38,spotted)*(1.-crossing);
        float edge=smoothstep(.33,.51,lateral+.13*(mossTex.g-.28));
        diffuseColor.rgb=mix(earth,mossTex*vec3(.74,.82,.59),max(strip*.84,edge));
        diffuseColor.a*=smoothstep(.004,.116,min(vMapUv.x,1.-vMapUv.x)+.14*(mossTex.g-.27));
      ` : `
        float margin=min(abs(verge-9.),abs(outer-81.));
        float shade=(1.-smoothstep(.15,2.4,margin+mossTex.g*2.))*smoothstep(5.,9.,verge);
        float path=abs(outer-66.+.42*sin(verge*.46)+.79*(spotted-.25));
        float trail=(1.-smoothstep(.41,1.4,path+1.15*(mossTex.g-.21)+.36*(flecks.g-.23)))*smoothstep(11.,16.,verge);
        vec3 lawnColor=diffuseColor.rgb*vec3(1.09,1.04,.91);
        lawnColor=mix(lawnColor,mossTex*vec3(.81,.8,.67),.24+.47*shade);
        lawnColor*=mix(vec3(.69,.78,.81),vec3(1.38,1.09,.77),smoothstep(.085,.44,patches));
        lawnColor*=.81+.69*spotted;
        lawnColor=mix(lawnColor,lawnColor*vec3(1.65,1.23,.82),smoothstep(.32,.54,spotted));
        vec3 earth=(soilTex*vec3(1.39,1.2,1.04)+vec3(.062,.04,.02))*(.84+.54*flecks.g);
        vec3 meadow=mix(lawnColor,earth,trail*.93);
        diffuseColor.rgb=mix(diffuseColor.rgb,meadow,field*smoothstep(1.9,3.8,verge));
      `}
      diffuseColor.rgb*=mix(vec3(.26,.33,.46),vec3(1.),occlusion);
    `);
  };
  return mat;
}

export function blades() {
  const p = [];
  for (let i=0;i<9;i++) {
    const a=i*2.4, x=Math.cos(a), z=Math.sin(a), r=.14+.31*(i%4)/3;
    const h=.104+.123*Math.sin(i*1.72+1)**2+.039*(i%3);
    p.push(x*r-z*.020,0,z*r+x*.020, x*r+z*.020,0,z*r-x*.020, x*(r+.14),h,z*(r+.14));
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
    swarm.visible = w.mode!=='farm' || Math.max(Math.abs(p.x),Math.abs(p.z))<91 && !w.yardBuildings.some(b=>b.inside);
    geo.setDrawRange(0,3*Math.floor(vertices.length/9*(w.detailScale || 1)));
    for(const rotor of w.rotors || []) rotor.rotation.x += dt*.36;
  };
}

// Break up repeated ground tiles without changing road, cliff or water colours.
export function woodlandGround(source) {
  const mat=source.clone(), moss=texture('moss.webp');
  mat.customProgramCacheKey=()=> 'woodland-'+source.customProgramCacheKey();
  mat.onBeforeCompile=(sh,r)=>{
    source.onBeforeCompile(sh,r);
    sh.uniforms.lichen={value:moss};
    sh.vertexShader='varying vec2 forestXZ;\n'+sh.vertexShader.replace('#include <project_vertex>',
      'forestXZ=(modelMatrix*vec4(transformed,1.)).xz;\n#include <project_vertex>');
    sh.fragmentShader='varying vec2 forestXZ; uniform sampler2D lichen;\n'+sh.fragmentShader.replace('#include <alphatest_fragment>',`
      #include <alphatest_fragment>
      vec3 mossDetail=texture2D(lichen,forestXZ*.215).rgb;
      float shade=texture2D(lichen,forestXZ*.029).g;
      float green=smoothstep(.0,.08,diffuseColor.g-diffuseColor.b);
      vec3 understory=mix(diffuseColor.rgb,mossDetail*vec3(.76,.83,.62),.26);
      understory*=mix(vec3(.64,.73,.68),vec3(1.34,1.10,.88),smoothstep(.10,.43,shade));
      diffuseColor.rgb=mix(diffuseColor.rgb,understory,green);
    `);
  };
  return mat;
}
