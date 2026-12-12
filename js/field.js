import * as THREE from 'three';
import * as A from './assets.js?v=2.6.0';
const TAU = Math.PI*2;
const tplCache = {}, geoCache = {};
function kitTpl(key,fn) { return tplCache[key] ||= fn(); }
export function trailItem(kind) {
  return kitTpl('it-' + kind, () => {
    const k = new A.Kit(300 + kind.length); const G = A.G;
    switch (kind) {
      case 'malka':
        k.add(G.cyl(0.14, 0.15, 0.95, 10), '#6b4a2e', { r: [0, 0, Math.PI / 2], p: [0, 0.15, 0], rough: 0.95, fc: (c) => (Math.abs(c.x) > 0.46 ? '#dcb27a' : null) });
        k.add(G.cyl(0.03, 0.04, 0.22, 5), '#5a3c24', { p: [0.1, 0.27, 0], r: [0.4, 0, 0.3], rough: 0.95 });
        break;
      case 'rieksti':
        for (const [x, z, s] of [[0, 0, 1], [0.08, 0.05, 0.9], [-0.06, 0.07, 0.85]]) {
          k.add(G.sph(0.07 * s, 10, 8), '#9a6232', { p: [x, 0.07 * s, z], s: [1, 1.15, 1], rough: 0.5 });
          k.add(G.sph(0.045 * s, 8, 6), '#d8b880', { p: [x, 0.13 * s, z], s: [1.2, 0.5, 1.2], rough: 0.8 });
        }
        k.add(A.G.leaf(0.18, 0.09), '#5a9a34', { p: [0.02, 0.02, -0.04], r: [-1.4, 0.5, 0], rough: 0.8 });
        break;
      case 'zivs': // 1.45.0
        k.add(G.sph(0.1, 14, 10), '#7a9aa8', { p: [0, 0.07, 0], s: [0.5, 0.75, 1.7], rough: 0.35, metal: 0.25, fc: (c) => (c.y < 0.04 ? '#e8ecd8' : c.y > 0.12 ? '#4e6a7a' : null) });
        k.add(G.cone(0.08, 0.12, 6), '#5e7e8e', { p: [0, 0.07, -0.21], r: [-Math.PI / 2, 0, 0], s: [0.35, 1, 1], rough: 0.5 });
        k.add(G.cone(0.04, 0.07, 5), '#e07a4a', { p: [0, 0.15, 0.01], s: [0.3, 1, 1], rough: 0.5 });
        for (const sx of [-1, 1]) k.add(G.sph(0.016, 6, 5), '#111111', { p: [sx * 0.045, 0.09, 0.12], rough: 0.2 });
        break;
      case 'abols':
        k.add(G.sph(0.12, 14, 10), '#d8362a', { p: [0, 0.12, 0], s: [1, 0.92, 1], rough: 0.4, fc: (c) => (c.x > 0.05 && c.y > 0.12 ? '#f0c040' : null) });
        k.add(G.cyl(0.008, 0.01, 0.07, 4), '#5a3c24', { p: [0, 0.25, 0], rough: 0.9 });
        k.add(A.G.leaf(0.09, 0.045), '#4f9a38', { p: [0.03, 0.25, 0], r: [0, 0, -1.0], rough: 0.8 });
        break;
      case 'delis':
        k.add(G.rbox(0.3, 0.06, 1.7, 0.02), '#b47c48', { p: [0, 0.04, 0], rough: 0.85, fc: (c) => (Math.floor(c.z * 6) % 3 === 0 ? '#a26c3c' : null) });
        break;
      case 'gliemezis': {
        const fan = new THREE.SphereGeometry(0.13, 14, 8, 0, Math.PI, 0, Math.PI / 2);
        k.add(fan, '#f4d2bc', { p: [0, 0.02, 0], r: [-Math.PI / 2, 0, 0], s: [1, 1, 0.35], rough: 0.5, double: true, fc: (c) => (Math.floor((Math.atan2(c.x, c.y) + 3.2) * 4) % 2 ? '#e8a48a' : null) });
        k.add(G.rbox(0.06, 0.03, 0.04, 0.01), '#e8a48a', { p: [0, 0.02, -0.01], rough: 0.5 });
        break;
      }
    }
    return k.build({ name: 'trail-' + kind });
  });
}
function lowTree(kind) {
  return kitTpl('lo-' + kind, () => {
    const k = new A.Kit(400 + kind.length), G = A.G;
    if (kind === 'egle') { k.add(G.cyl(0.18, 0.24, 2, 5), '#5a3d28', { p: [0, 1, 0] }); k.add(G.cone(2.0, 7.6, 7), '#2c5e3c', { p: [0, 5.0, 0], grad: [0.6, 1.1] }); }
    else if (kind === 'priede') { k.add(G.cyl(0.14, 0.22, 7.2, 5), '#8a5232', { p: [0, 3.6, 0] }); k.add(G.ico(1.8, 0), '#2f5f34', { p: [0, 7.6, 0], s: [1.2, 0.6, 1.2], grad: [0.65, 1.1] }); }
    else if (kind === 'berzs') { k.add(G.cyl(0.08, 0.15, 5.2, 5), '#efece2', { p: [0, 2.6, 0] }); k.add(G.ico(1.7, 0), '#7fae3e', { p: [0, 5.4, 0], s: [0.9, 1.25, 0.9], grad: [0.7, 1.1] }); }
    else { k.add(G.cyl(0.3, 0.5, 3.2, 6), '#5e4430', { p: [0, 1.6, 0] }); k.add(G.ico(2.9, 0), '#3f6f2a', { p: [0, 5.4, 0], s: [1, 0.78, 1], grad: [0.6, 1.1] }); }
    return k.build({ name: 'lotree-' + kind });
  });
}
function underTpl(kind) {
  return kitTpl('un-' + kind, () => {
    const k = new A.Kit(500 + kind.length), G = A.G;
    if (kind === 'kr') { k.add(G.blob(0.75, 1, 0.2, 3), '#3f7a2e', { p: [0, 0.5, 0], s: [1.2, 0.8, 1.1], rough: 0.85, grad: [0.6, 1.1], sway: 0.25 }); k.add(G.blob(0.5, 1, 0.2, 5), '#4c8a34', { p: [0.5, 0.45, 0.3], rough: 0.85, sway: 0.25 }); }
    else if (kind === 'pa') {
      const lf = G.leaf(0.75, 0.2, { rows: 5, fold: 0.35, bend: 0.45 });
      for (let i = 0; i < 7; i++) k.add(lf, i % 2 ? '#4f8f2e' : '#5c9c38', { p: [0, 0.05, 0], r: [-0.75, i / 7 * TAU, 0], ro: 'YXZ', rough: 0.8, sway: (v) => Math.min(1, v.y * 1.6) });
    } else if (kind === 'ak') { k.add(G.dodeca(0.5), '#8a8a82', { p: [0, 0.18, 0], s: [1.3, 0.7, 1], rough: 0.95, jit: 0.08 }); }
    else if (kind === 'ni') { // niedres ar vālītēm
      for (let i = 0; i < 9; i++) {
        const a = i * 2.4, r = 0.08 + (i % 3) * 0.1, hh = 1.1 + (i % 4) * 0.25, x = Math.sin(a) * r, z = Math.cos(a) * r;
        k.add(G.cyl(0.012, 0.02, hh, 4), i % 2 ? '#6a8a3a' : '#7a9a44', { p: [x, hh / 2, z], r: [Math.sin(a) * 0.08, 0, Math.cos(a) * 0.08], sway: (v) => Math.min(1, v.y / hh) });
        if (i % 3 === 0) k.add(G.caps(0.035, 0.16, 3, 6), '#6a4026', { p: [x + Math.sin(a) * 0.08 * hh, hh + 0.08, z + Math.cos(a) * 0.08 * hh], rough: 0.9, sway: 1 });
        else k.add(G.leaf(0.5, 0.05), '#6f9440', { p: [x, 0.3, z], r: [-0.3, a, 0], ro: 'YXZ', sway: 0.6 });
      }
    } else if (kind === 'lp') { // ūdensroze (lapa uz ūdens, dažai zieds)
      const shape = new THREE.Shape(); shape.moveTo(0, 0); shape.absarc(0, 0, 0.4, 0.25, TAU - 0.25, false); shape.lineTo(0, 0);
      k.add(new THREE.ShapeGeometry(shape, 10), '#3f7a2e', { r: [-Math.PI / 2, 0, 0], rough: 0.4, double: true });
      k.add(new THREE.ShapeGeometry(shape, 8), '#4c8a36', { p: [0.55, 0.005, 0.2], r: [-Math.PI / 2, 0, 2], s: 0.65, rough: 0.4, double: true });
      k.add(A.flowerGeo(0.1, 8, 0.03, 0.5), '#fff4f6', { p: [0.1, 0.06, -0.1], r: [-Math.PI / 2, 0, 0], rough: 0.6 });
      k.add(G.sph(0.03, 6, 5), '#f2d040', { p: [0.1, 0.08, -0.1] });
    } else if (kind === 'sp') { // spilves (baltas pūkas)
      for (let i = 0; i < 6; i++) { const a = i * 1.1, r = 0.05 + (i % 2) * 0.1, hh = 0.45 + (i % 3) * 0.1; k.add(G.cyl(0.006, 0.008, hh, 3), '#7a8a4a', { p: [Math.sin(a) * r, hh / 2, Math.cos(a) * r], sway: 0.6 }); k.add(G.sph(0.045, 6, 5), '#fbfbf4', { p: [Math.sin(a) * r, hh + 0.03, Math.cos(a) * r], s: [1, 1.3, 1], rough: 1, sway: 1 }); }
      k.add(G.blob(0.25, 1, 0.2, 3), '#8a9a4a', { p: [0, 0.08, 0], s: [1, 0.4, 1], rough: 0.9 });
    } else if (kind === 'se') { // mušmires
      for (const [x, z, s] of [[0, 0, 1], [0.25, 0.15, 0.7]]) {
        k.add(G.cyl(0.035 * s, 0.05 * s, 0.22 * s, 7), '#f4f0e4', { p: [x, 0.11 * s, z] });
        k.add(G.hemi(0.12 * s, 12, 6), '#d8261e', { p: [x, 0.2 * s, z], s: [1, 0.7, 1], rough: 0.4, fc: (c) => (Math.sin(c.x * 90) * Math.sin(c.z * 90) > 0.7 ? '#ffffff' : null) });
      }
    } else if (kind === 'su') { // sūnu ciņš
      k.add(G.blob(0.55, 1, 0.25, 7), '#4f7a2a', { p: [0, 0.1, 0], s: [1.3, 0.45, 1.1], rough: 1, grad: [0.75, 1.15], jit: 0.1 });
      k.add(G.blob(0.3, 1, 0.25, 9), '#5f8a30', { p: [0.45, 0.08, 0.2], s: [1, 0.5, 1], rough: 1 });
    } else if (kind === 'vi') { // virši (rozā violeti)
      k.add(G.blob(0.45, 0, 0.3, 4), '#5a6a3a', { p: [0, 0.2, 0], s: [1.2, 0.6, 1.1], rough: 0.95 });
      for (let i = 0; i < 7; i++) { const a = i * 0.9; k.add(G.blob(0.16, 0, 0.3, i), i % 2 ? '#b0609a' : '#c87ab0', { p: [Math.sin(a) * 0.35, 0.36 + (i % 3) * 0.04, Math.cos(a) * 0.3], rough: 0.9, sway: 0.4 }); }
    }
    else {
      const cols = ['#ffffff', '#ffd83a', '#b06ae0', '#ff6b8a'];
      for (let i = 0; i < 5; i++) { const a = i * 1.3, r = 0.2 + (i % 2) * 0.15; k.add(G.cyl(0.008, 0.008, 0.32, 3), '#4f8f2e', { p: [Math.sin(a) * r, 0.16, Math.cos(a) * r], sway: 0.6 }); k.add(A.flowerGeo(0.06, 6, 0.01), cols[i % 4], { p: [Math.sin(a) * r, 0.33, Math.cos(a) * r], r: [-Math.PI / 2, 0, 0], sway: 1 }); }
    }
    return k.build({ name: 'under-' + kind });
  });
}

function kitGeo(key, fn) { if (!geoCache[key]) { const k = new A.Kit(700 + key.length); fn(k, A.G); geoCache[key] = k.geometry(); } return geoCache[key]; }
// varde (skatās uz +z)
const frogGeo = () => kitGeo('varde', (k, G) => {
  k.add(G.sph(0.12, 12, 9), '#4f9a34', { p: [0, 0.1, 0], s: [1, 0.68, 1.25], rough: 0.35, fc: (c) => (Math.sin(c.x * 60) * Math.sin(c.z * 50) > 0.75 ? '#3a7a28' : null) });
  k.add(G.sph(0.1, 10, 8), '#e0d878', { p: [0, 0.07, 0.03], s: [0.95, 0.5, 1.15], rough: 0.5 });
  for (const s of [-1, 1]) {
    k.add(G.sph(0.045, 9, 7), '#5aa83a', { p: [s * 0.065, 0.17, 0.08], rough: 0.3 });
    k.add(G.sph(0.028, 8, 6), '#1a1a14', { p: [s * 0.075, 0.185, 0.105], rough: 0.1 });
    k.add(G.sph(0.06, 8, 6), '#4a9030', { p: [s * 0.11, 0.06, -0.08], s: [0.6, 0.55, 1.45], rough: 0.4 });
    k.add(G.sph(0.03, 6, 5), '#4a9030', { p: [s * 0.13, 0.02, 0.03], s: [1.4, 0.5, 1.6], rough: 0.4 });
    k.add(G.cyl(0.018, 0.02, 0.08, 5), '#4a9030', { p: [s * 0.08, 0.03, 0.1], rough: 0.4 });
  }
  k.add(G.box(0.08, 0.008, 0.01), '#2a4a1a', { p: [0, 0.1, 0.15] });
});
// pīle (skatās uz +z, ūdens līmenis y 0)
const duckGeo = () => kitGeo('pile', (k, G) => {
  k.add(G.sph(0.2, 12, 9), '#8a6a4a', { p: [0, 0.08, 0], s: [1, 0.7, 1.45], rough: 0.7, fc: (c) => (c.y > 0.12 && Math.abs(c.x) > 0.1 ? '#6a5038' : null) });
  k.add(G.cone(0.12, 0.2, 8), '#4a3a2a', { p: [0, 0.14, -0.3], r: [-Math.PI / 2 - 0.5, 0, 0], s: [1, 1, 0.5], rough: 0.7 });
  k.add(G.cyl(0.06, 0.08, 0.18, 8), '#ffffff', { p: [0, 0.2, 0.2], r: [0.4, 0, 0], rough: 0.6 });
  k.add(G.sph(0.1, 10, 8), '#2a7a4a', { p: [0, 0.32, 0.25], s: [0.9, 0.95, 1.1], rough: 0.25 });
  k.add(G.rbox(0.09, 0.03, 0.12, 0.012), '#f2b81a', { p: [0, 0.3, 0.37], rough: 0.4 });
  for (const s of [-1, 1]) k.add(G.sph(0.018, 6, 5), '#101010', { p: [s * 0.065, 0.35, 0.3], rough: 0.1 });
});

export { geoCache, tplCache, kitTpl, lowTree, underTpl, frogGeo, duckGeo };
export function fieldCatalogue() {
  const entries = [];
  for (const [build,ids] of [
    [trailItem,'malka rieksti zivs abols delis gliemezis'],
    [lowTree,'egle priede berzs ozols'],
    [underTpl,'kr pa ak ni lp sp se su vi ziedi'],
    [frogGeo,'varde'], [duckGeo,'pile']
  ]) for(const id of ids.split(' ')) entries.push({cat:'Taka',id:'trail_'+id,build:()=>build(id)});
  return entries;
}
