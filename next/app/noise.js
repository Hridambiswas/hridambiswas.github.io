// The rust, grain, cloud and drip patterns are all built from the same two tables of random numbers.
// They used to be worked out again for every pixel of every frame. Now the graphics card fills the tables once, with the same sums, and looks them up.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const NZ = { nzT2: { value: null }, nzT3: { value: null } };
export const HS3 = 'float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}';
export const H2 = 'float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}';
export const NS3 = `uniform highp sampler3D nzT3;${HS3}float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return textureLod(nzT3,(i+f+.5)/64.,0.).r;}float fbm(vec3 p){return .55*ns(p)+.29*ns(p*2.1+3.)+.16*ns(p*4.3+9.);}`;
export const N2 = 'uniform highp sampler2D nzT2;float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return textureLod(nzT2,(i+f+.5)/256.,0.).r;}';
export function makeNoise(R) {
  const o = { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, generateMipmaps: false };
  const S = new THREE.Scene(), C = new THREE.Camera(), U = { z: { value: 0 } }, m = f => new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform float z;${HS3}${H2}float sg(float a,float n){return a<n*.5?a:a-n;}void main(){vec2 q=floor(gl_FragCoord.xy);gl_FragColor=vec4(${f},0.,0.,1.);}`, depthTest: false, depthWrite: false, toneMapped: false }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); q.frustumCulled = false; S.add(q);
  const a = new THREE.WebGLRenderTarget(256, 256, o); q.material = m('h2(vec2(sg(q.x,256.),sg(q.y,256.)))'); R.setRenderTarget(a); R.render(S, C);
  const b = new THREE.WebGL3DRenderTarget(64, 64, 64, o); b.texture.wrapS = b.texture.wrapT = b.texture.wrapR = THREE.RepeatWrapping; q.material = m('hs(vec3(sg(q.x,64.),sg(q.y,64.),sg(z,64.)))'); for (let i = 0; i < 64; i++) { U.z.value = i; R.setRenderTarget(b, i); R.render(S, C); } R.setRenderTarget(null); NZ.nzT2.value = a.texture; NZ.nzT3.value = b.texture;
}

// many small still pieces, one drawing command for each material. Same shapes, same places
export function pack(G, test) { const by = new Map(); for (const m of [...G.children]) if (m.isMesh && !m.isInstancedMesh && test(m)) { m.updateMatrix(); (by.get(m.material) || by.set(m.material, []).get(m.material)).push(m); } for (const [mat, ms] of by) { if (ms.length < 2) continue; const g = mergeGeometries(ms.map(m => m.geometry.clone().applyMatrix4(m.matrix))); if (!g) continue; const o = new THREE.Mesh(g, mat); o.castShadow = ms[0].castShadow; o.receiveShadow = ms[0].receiveShadow; o.frustumCulled = false; for (const m of ms) { G.remove(m); m.geometry.dispose(); } G.add(o); } }
