import * as T from 'three';
import { toyMaterial, registerParts } from './assets.js?v=2.7.0';
import { VERSION } from './version.js?v=2.7.0';
import { mulberry32 } from './noise.js?v=2.7.0';

export const winterSun = new T.Vector3(-.69,.49,.52).normalize();
const models = new Map();
let loading, material, needles;
async function load() {
  const response=await fetch('assets/winter.json.gz?v='+VERSION);
  if (!response.ok) throw Error(response.status);
  const bytes=await response.arrayBuffer();
  const stream=new Blob([bytes]).stream();
  const data=await new Response(new Uint8Array(bytes)[0]===31 ?
    stream.pipeThrough(new DecompressionStream('gzip')) : stream).json();
  const map=await new T.TextureLoader().loadAsync('assets/spruce.webp?v='+VERSION);
  map.colorSpace=T.SRGBColorSpace;
  needles=toyMaterial({side:T.DoubleSide,own:true});
  needles.map=map; needles.alphaTest=.36;
  registerParts({sled:data.sled});
  delete data.sled;
  material=toyMaterial({side:T.DoubleSide,own:true});
  for(const [id,groups] of Object.entries(data)) {
    const uv=[],pos=[],nor=[],col=[],pbr=[],sway=[],indices=[];
    const fir=['a','b','alo','blo'].includes(id);
    for(const [,hex,rough,metal,mode,v,f] of groups) {
      const color=new T.Color('#'+hex), start=pos.length/3;
      const spray=mode==='spray';
      for(let j=0;j<v.length;j+=spray?9:7) {
        if(fir) uv.push(spray?v[j+7]/1000:.03,spray?v[j+8]/1000:.03);
        const ao=spray ? .52+.48*v[j+6]/255:v[j+6]/255;
        pos.push(v[j]/10000,v[j+1]/10000,v[j+2]/10000);
        nor.push(v[j+3]/127,v[j+4]/127,v[j+5]/127);
        col.push(color.r*ao,color.g*ao,color.b*ao);
        pbr.push(rough,metal,mode==='light'||hex==='ffb554'?1.4:0);
        sway.push(fir ? Math.max(0,v[j+1]/90000)*.61 : mode==='twig' ? Math.max(0,v[j+1]/16000) : 0);
      }
      for(const i of f) indices.push(i+start);
    }
    const geo=new T.BufferGeometry();
    for(const [name,array] of Object.entries({position:pos,normal:nor,color:col,pbr,sway}))
      geo.setAttribute(name,new T.Float32BufferAttribute(array,name==='sway'?1:3));
    if(fir) geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    geo.setIndex(indices);
    geo.name='Winter-'+id;
    models.set(id,geo);
  }
}
export function prepareWinter() {
  if(!loading) loading=load().catch(e=>{ console.warn('Winter models',e); loading=null; });
  return Promise.race([loading,new Promise(resolve=>setTimeout(resolve,6500))]);
}
export function alpine(id) {
  if (!models.has(id)) return null;
  const mesh=new T.Mesh(models.get(id),models.get(id).attributes.uv?needles:material);
  mesh.name=mesh.geometry.name;
  mesh.castShadow=!id.endsWith('lo');
  mesh.receiveShadow=true;
  return mesh;
}
export function winterSky(w) {
  const random=mulberry32(125);
  const distant=new T.Group();
  w.group.add(distant);
  const tex=new T.TextureLoader().load('assets/garden/cloud.webp?v='+VERSION);
  tex.colorSpace=T.SRGBColorSpace;
  const clouds=new T.Group();
  distant.add(clouds);
  for(let i=0;i<14;i++){
    const s=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,opacity:.68,depthWrite:false,fog:false,toneMapped:false}));
    const a=2.4*i,r=.45+.19*random();
    s.position.set(Math.sin(a)*r,.101+.18*random(),Math.cos(a)*r);
    s.scale.set(.42,.147,1);
    clouds.add(s);
  }
  // Render the baked mountain panorama behind the play area.
  const peaks=new T.TextureLoader().load('assets/ridges.png?v='+VERSION);
  peaks.colorSpace=T.SRGBColorSpace;
  peaks.wrapS=T.RepeatWrapping;
  const ridge=new T.Mesh(new T.CylinderGeometry(.82,.82,.62,96,1,true),
    new T.MeshBasicMaterial({map:peaks,transparent:true,side:T.BackSide,depthWrite:false,
      fog:false,toneMapped:false}));
  ridge.renderOrder=-5;
  distant.add(ridge);
  const smoke=[];
  for(let i=0;i<7;i++){
    const s=new T.Sprite(new T.SpriteMaterial({map:tex,depthWrite:false,transparent:true,color:0xc2c9cf}));
    smoke.push(s);w.group.add(s);
  }
  const bulbs=new T.BufferGeometry(),pts=[];
  for(let i=0;i<160;i++){
    const t=i/160,a=t*44,r=3.41*(1-t*.84);
    pts.push(Math.sin(a)*r,2.4+t*10.54,Math.cos(a)*r);
  }
  bulbs.setAttribute('position',new T.Float32BufferAttribute(pts,3));
  const lights=new T.Points(bulbs,new T.PointsMaterial({color:0xffcb74,size:.151,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
  lights.position.copy(w.lights);w.group.add(lights);
  w.weather=(game,t,amt)=>{
    const camera=game.camera.position;
    distant.position.copy(camera);
    distant.scale.setScalar(game.Q.far);
    ridge.position.y=-.071-Math.max(0,camera.y-3)*.00077;
    ridge.material.opacity=.86-amt*.62;
    clouds.rotation.y=t*.002;
    clouds.position.y=-camera.y*.00032;
    lights.material.opacity=.79+.2*Math.sin(t*2.7);
    for(let i=0;i<smoke.length;i++){
      const s=smoke[i],f=(t*.18+i/smoke.length)%1;
      s.position.set(w.smoke.x+f*f*3,w.smoke.y+f*4,w.smoke.z+f*.7);
      s.scale.setScalar(.52+f*2.8);
      s.material.opacity=.29*Math.sin(Math.PI*f);
      s.visible=s.position.distanceToSquared(camera)<6400;
    }
    game.sun.intensity=3.65-amt*1.6;
  };
}

// A small dynamic ribbon pool. Each section follows the actual ski trajectory.
export function skiTracks(w) {
  const capacity=144, data=new Float32Array(capacity*36);
  const geo=new T.BufferGeometry();
  const attr=new T.BufferAttribute(data,3).setUsage(T.DynamicDrawUsage);
  geo.setAttribute('position',attr);
  geo.setDrawRange(0,0);
  const mesh=new T.Mesh(geo,new T.MeshBasicMaterial({color:'#7893ac',transparent:true,opacity:.32,
    depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,side:T.DoubleSide}));
  mesh.frustumCulled=false; mesh.name='SkiTracks';w.group.add(mesh);
  let prev=null, count=0;
  return me=>{
    const p=me.pos;
    if(!me.ski||me.lift||!me.onGround){prev=null;return;}
    const d=prev?Math.hypot(p.x-prev.x,p.z-prev.z):0;
    if(prev&&d<.31)return;
    const a=me.ski.heading;
    const next={x:p.x,z:p.z,c:Math.cos(a),s:Math.sin(a)};
    if(prev&&d<4){
      let j=(count++%capacity)*36;
      for(const side of [-.157,.157]) {
        for(const [q,sign] of [[prev,-1],[prev,1],[next,1],[prev,-1],[next,1],[next,-1]]){
          const x=q.x+q.c*(side+sign*.044),z=q.z-q.s*(side+sign*.044);
          data[j++]=x;data[j++]=w.getHeight(x,z)+.035;data[j++]=z;
        }
      }
      geo.setDrawRange(0,Math.min(capacity,count)*12);attr.needsUpdate=true;
    }
    prev=next;
  };
}
