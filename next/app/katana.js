import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import GLB from './katana-model.js';
// The blade lies on a circle. Both the sheath and the motion follow it, so the sword slides home on its true arc.
export const ARC = { x: 3.6384, y: .2052, R: 3.6398 };
const at = (y, off = 0) => { const a = Math.asin((y - ARC.y) / ARC.R); return { p: new THREE.Vector3(ARC.x - (ARC.R + off) * Math.cos(a), ARC.y + (ARC.R + off) * Math.sin(a), 0), n: new THREE.Vector3(-Math.cos(a), Math.sin(a), 0), t: new THREE.Vector3(Math.sin(a), Math.cos(a), 0) }; };
export const point = y => at(y).p;

const HALF_W = .0232, HALF_T = .0142, Y0 = .012, Y1 = .722;
// a point on the sheath's skin. s runs 0..1 along it, u 0..1 around it, lift raises it off the surface
function skin(s, u, lift = 0, sc = 1) {
  const f = at(Y0 + (Y1 - Y0) * s), a = u * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), e = .86;
  const w = Math.sign(c) * Math.abs(c) ** e * HALF_W * sc, h = Math.sign(d) * Math.abs(d) ** e * HALF_T * sc;
  const n = f.n.clone().multiplyScalar(c / HALF_W).add(new THREE.Vector3(0, 0, d / HALF_T)).normalize();
  return { p: f.p.clone().addScaledVector(f.n, w).add(new THREE.Vector3(0, 0, h)).addScaledVector(n, lift), n };
}
function tube(s0, s1, profile, ns, nu, ru) {
  const P = [], N = [], U = [], I = [];
  for (let i = 0; i <= ns; i++) { const s = s0 + (s1 - s0) * i / ns, r = profile(i / ns); for (let j = 0; j <= nu; j++) { const q = skin(s, j / nu, r.lift || 0, r.sc ?? 1); P.push(...q.p); N.push(...q.n); U.push(s * (Y1 - Y0) * ru, j / nu); } }
  for (let i = 0; i < ns; i++) for (let j = 0; j < nu; j++) { const a = i * (nu + 1) + j, b = a + nu + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); if (ru === 1) { g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i <= ns; i++) { const a = i * (nu + 1), b = a + nu, v = new THREE.Vector3().fromBufferAttribute(n, a).add(new THREE.Vector3().fromBufferAttribute(n, b)).normalize(); n.setXYZ(a, ...v); n.setXYZ(b, ...v); } } return g;
}
function ribbon(points, width, up, closed) {      // flat leather strap along a curve
  const c = new THREE.CatmullRomCurve3(points, closed, 'centripetal'), n = 160, P = [], U = [], I = [];
  for (let i = 0; i <= n; i++) { const t = i / n, p = c.getPointAt(t), T = c.getTangentAt(t), side = new THREE.Vector3().crossVectors(T, up(t, p)).normalize(), k = .5 + .5 * Math.sin(t * 9); for (let j = 0; j <= 6; j++) { const v = j / 6 - .5, o = new THREE.Vector3().crossVectors(side, T).multiplyScalar(-.0009 * (1 - (v * 2) ** 2) - .0004 * k * Math.sin(v * 9)); P.push(...p.clone().addScaledVector(side, v * width).add(o)); U.push(t * 12, j / 6); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < 6; j++) { const a = i * 7 + j; I.push(a, a + 7, a + 1, a + 1, a + 7, a + 8); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const GOLD = 0xf0b75c;

export async function buildKatana(manager, aniso) {
  const tl = new THREE.TextureLoader(manager), tex = u => { const t = tl.load(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; return t; };
  const base = import.meta.env.BASE_URL, root = new THREE.Group();
  const saya = new THREE.Group(); root.add(saya);
  const arm = tex(base + 'katana/saya_arm.jpg');           // blue: occlusion, green: roughness
  const relief = new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: 1, normalMap: tex(base + 'katana/saya_n.jpg'), normalScale: new THREE.Vector2(.85, .85), roughnessMap: arm, envMapIntensity: 1.15, clearcoat: .15, clearcoatRoughness: .35 });
  relief.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
    float cav = texture2D(roughnessMap, vRoughnessMapUv).b; diffuseColor.rgb *= mix(vec3(.20,.11,.055), vec3(1.), smoothstep(.18,.86,cav)); roughnessFactor = mix(.72, roughnessFactor, smoothstep(.15,.6,cav));`); };
  const plain = new THREE.MeshPhysicalMaterial({ color: 0xe9ae55, metalness: 1, roughness: .27, envMapIntensity: 1.1, clearcoat: .3, clearcoatRoughness: .25, side: THREE.DoubleSide });
  plain.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;${NOISE}`).replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      float w=fbm(vO*260.); roughnessFactor=clamp(.22+.34*w+.10*fbm(vO*2400.),.12,.8); diffuseColor.rgb*=mix(.62,1.08,w);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n vec3 gN=vec3(fbm(vO*900.),fbm(vO*900.+7.),fbm(vO*900.+13.))-.5; normal=normalize(normal+gN*.16);`); };
  const dark = new THREE.MeshStandardMaterial({ color: 0x050403, roughness: .95, side: THREE.BackSide });
  const add = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; saya.add(o); return o; };
  const B0 = .150, B1 = .262;                              // the strap wrapped section
  add(tube(.022, B0, () => ({}), 60, 128, 1 / .36), relief); add(tube(B1, .975, () => ({}), 260, 128, 1 / .36), relief);
  const collar = (s0, s1, h) => add(tube(s0, s1, t => ({ lift: h * Math.sqrt(Math.max(0, 1 - (t * 2 - 1) ** 4)) }), 20, 96, 1), plain);
  collar(.0, .024, .0022); collar(.024, .031, .0011); collar(B0 - .006, B0 + .004, .0015); collar(B1 - .004, B1 + .006, .0015); collar(.966, .976, .0013);
  add(tube(.975, 1.012, t => ({ sc: Math.sqrt(Math.max(0, 1 - t ** 2.6)) + .001, lift: .0012 * (1 - t) }), 34, 96, 1), plain);
  add(tube(.001, .12, () => ({ sc: .74 }), 20, 64, 1), dark);
  add(tube(-.0005, .0008, t => ({ sc: .74 + .26 * t, lift: .0008 }), 2, 96, 1), plain);
  const turns = 10; for (let i = 0; i < turns; i++) { const a = B0 + (B1 - B0) * i / turns, b = B0 + (B1 - B0) * (i + 1) / turns; add(tube(a, b, t => ({ lift: .0004 + .0034 * Math.sqrt(Math.max(0, 1 - (t * 2 - 1) ** 2)) + .0005 * Math.sin(i * 2.1) }), 14, 128, 1), plain); }
  // knot and two loose loops, resting on the face of the sheath
  const face = (s, v, z = .004) => { const q = skin(s, .25, z); return q.p.addScaledVector(at(Y0 + (Y1 - Y0) * s).n, v); };
  const zUp = () => new THREE.Vector3(0, 0, 1), roll = k => t => new THREE.Vector3(Math.sin(t * 6.28 * k) * .75, 0, 1).normalize();
  add(ribbon([face(.150, .012, .005), face(.118, .030, .013), face(.070, .043, .016), face(.040, .040, .013), face(.052, .026, .009), face(.105, .016, .007), face(.146, .008, .006)], .0095, roll(1)), plain);
  add(ribbon([face(.262, .010, .005), face(.292, .028, .014), face(.338, .042, .017), face(.372, .040, .014), face(.362, .024, .009), face(.312, .014, .007), face(.266, .006, .006)], .0095, roll(1.2)), plain);
  for (let q = 0; q < 3; q++) { const pts = []; for (let i = 0; i <= 96; i++) { const u = i / 96, a = u * Math.PI * 2 * 3.5 + q * 2.0944; pts.push(face(.143 + u * .126, .010 + .0056 * Math.sin(a), .0072 + .0021 * Math.sin(2 * a))); } add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 260, .0027, 14), plain); }   // plaited cord

  // the sword itself: Poly Haven's Antique Katana 01 (CC0), refinished in gold
  const sword = new THREE.Group(); root.add(sword);
  const gltf = await new GLTFLoader(manager).parseAsync(Uint8Array.from(atob(GLB), c => c.charCodeAt(0)).buffer, base + 'katana/');
  gltf.scene.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; const m = o.material; for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) m[k].anisotropy = aniso; m.normalScale.set(1.2, 1.2); m.envMapIntensity = 1.15;
    m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;${NOISE}`).replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        vec3 A=diffuseColor.rgb; float L=dot(A,vec3(.3,.59,.11)); float r=length(vO.xy-vec2(${ARC.x},${ARC.y}))-${ARC.R}; float n=fbm(vO*420.);
        if(vO.y<-.011){                                  // grip: gold wrap over pale ray skin
          float cap=smoothstep(-.272,-.276,vO.y), gap=smoothstep(.030,.060,A.r)*(1.-cap);
          vec3 au=vec3(.90,.60,.24)*mix(.42,1.12,smoothstep(.0,.030,L)+.25*n);
          float pebble=smoothstep(.62,.2,length(fract(vec2(atan(vO.z,vO.x+.0)*9.,vO.y*620.))-.5));
          vec3 ray=vec3(.60,.52,.42)*(.72+.28*pebble); diffuseColor.rgb=mix(au,ray,gap); metalnessFactor=mix(1.,0.,gap); roughnessFactor=mix(.24+.30*n,.42,gap);
        } else if(vO.y<.043){ diffuseColor.rgb=vec3(.88,.58,.23)*clamp(.10+L*5.5,.06,1.15); metalnessFactor=1.; roughnessFactor=clamp(roughnessFactor*.62,.2,.7); }
        else {                                           // blade: polished steel with a misty temper line
          float edge=.0072+.0011*sin(vO.y*190.)+.0008*sin(vO.y*83.+1.)+.0012*(fbm(vO*vec3(300.,300.,300.))-.5);
          float ham=smoothstep(edge-.0009,edge+.0006,r); diffuseColor.rgb=mix(vec3(.30,.27,.25),vec3(.86,.84,.80),ham); diffuseColor.rgb*=.86+.22*n; metalnessFactor=1.; roughnessFactor=mix(.13,.27,ham)+.08*n; }`); }; sword.add(o.clone()); });
  // d metres drawn out of the sheath
  const c = new THREE.Vector3(ARC.x, ARC.y, 0);
  const setDrawn = d => { const a = -d / ARC.R; sword.position.set(0, 0, 0); sword.rotation.set(0, 0, -a); const p = c.clone().applyAxisAngle(new THREE.Vector3(0, 0, 1), -a); sword.position.copy(c).sub(p); };
  setDrawn(0); return { root, sword, saya, setDrawn };
}
const NOISE = `
float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .55*ns(p)+.29*ns(p*2.1+3.)+.16*ns(p*4.3+9.);}`;
