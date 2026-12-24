// Utsuro is made of triangles smaller than a pixel. Drawn the usual way, every pixel of him is lit several times over.
// So he is drawn in two moves. First his shape goes into three pictures: where, which way it faces, what it is made of.
// Then every pixel is lit once, with the same materials, the same lamps and the same shadow. Not one triangle is taken away.
import * as THREE from 'three';
const RANGE = { wearMap: 1, flowerMap: 1 }, open = s => { for (let i = 0; i < 9 && /^[ \t]*#include +<([\w\d./]+)>/m.test(s); i++) s = s.replace(/^[ \t]*#include +<([\w\d./]+)>/gm, (_, n) => THREE.ShaderChunk[n] ?? ''); return s; };
const HEAD = `uniform highp sampler2D gT0,gT1,gT2;uniform mat4 gP,gVI;uniform vec2 gS;uniform float gId;
#if NUM_SPOT_LIGHT_COORDS > 0
uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
#endif
vec3 gView(ivec2 p,float z){vec2 q=(vec2(p)+.5)/gS*2.-1.;return vec3((q+vec2(gP[2][0],gP[2][1]))*z/vec2(gP[0][0],gP[1][1]),-z);}
// how things change from one pixel to the next, taken from the neighbour on the same surface
void gSide(ivec2 p,ivec2 d,vec4 a,vec3 n,vec4 c,vec3 v,out vec3 dv,out vec3 dn,out vec2 du){ivec2 hi=ivec2(gS)-1;ivec2 q=clamp(p+d,ivec2(0),hi),r=clamp(p-d,ivec2(0),hi);vec4 a1=texelFetch(gT0,q,0),a2=texelFetch(gT0,r,0),c1=texelFetch(gT2,q,0),c2=texelFetch(gT2,r,0);float e1=c1.z==c.z?abs(a1.w-a.w):1e9,e2=c2.z==c.z?abs(a2.w-a.w):1e9,e=min(e1,e2);
 vec3 f=gView(p+d,a.w)-v,w=normalize(v),flat_=f-w*dot(f,n)/min(dot(w,n),-.08);
 if(e>length(f)*9.){dv=flat_;dn=vec3(0.);du=vec2(0.);return;}
 if(e1<=e2){dv=gView(q,a1.w)-v;dn=normalize(texelFetch(gT1,q,0).xyz)-n;du=c1.xy-c.xy;}else{dv=v-gView(r,a2.w);dn=n-normalize(texelFetch(gT1,r,0).xyz);du=c.xy-c2.xy;}
 if(length(du)>.35)du=vec2(0.);}
`;
const FILL = `ivec2 gp=ivec2(gl_FragCoord.xy);vec4 g2=texelFetch(gT2,gp,0);vec4 g0=texelFetch(gT0,gp,0),g1=texelFetch(gT1,gp,0);gFace=g2.z>0.;vec3 gv=gView(gp,g0.w);
 vViewPosition=-gv;vNormal=normalize(g1.xyz);vColor=vec4(vec3(g1.w),1.);vO=g0.xyz;vW=g2.xy;
 gSide(gp,ivec2(1,0),g0,vNormal,g2,gv,gPx,gNx,gUx);gSide(gp,ivec2(0,1),g0,vNormal,g2,gv,gPy,gNy,gUy);
 #ifdef USE_NORMALMAP
 vNormalMapUv=vW;
 #endif
 #ifdef USE_FOG
 vFogDepth=g0.w;
 #endif
 {vec4 wp=gVI*vec4(gv,1.);vec3 wn=normalize((gVI*vec4(vNormal,0.)).xyz);vec4 sp;
 #if NUM_SPOT_LIGHT_COORDS > 0
 #pragma unroll_loop_start
 for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
  sp=wp;
  #if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
  sp.xyz+=wn*spotLightShadows[ i ].shadowNormalBias;
  #endif
  vSpotLightCoord[ i ]=spotLightMatrix[ i ]*sp;
 }
 #pragma unroll_loop_end
 #endif
 }
`;
// the same material, reading the pictures instead of the triangles
function light(src, id, U) {
  const m = src.clone(), old = src.onBeforeCompile, key = src.customProgramCacheKey(); m.vertexColors = true; m.depthTest = m.depthWrite = false; m.stencilWrite = true; m.stencilWriteMask = 0; m.stencilFunc = THREE.EqualStencilFunc; m.stencilRef = id;
  m.onBeforeCompile = (s, r) => { old.call(src, s, r); Object.assign(s.uniforms, U, { gId: { value: id } });
    let f = open(s.fragmentShader).replace(/\bvarying\s+/g, '').replace(/gl_FrontFacing/g, 'gFace');
    f = f.replace(/dFdx\(\s*eye_pos\.xyz\s*\)/g, 'gPx').replace(/dFdy\(\s*eye_pos\.xyz\s*\)/g, 'gPy').replace(/dFdx\(\s*uv\.st\s*\)/g, 'gUx').replace(/dFdy\(\s*uv\.st\s*\)/g, 'gUy')
      .replace(/dFdx\(\s*nonPerturbedNormal\s*\)/g, 'gNx').replace(/dFdy\(\s*nonPerturbedNormal\s*\)/g, 'gNy').replace(/dFdx\(fN\)/g, 'gNx').replace(/dFdy\(fN\)/g, 'gNy').replace(/dFdx\(-?vViewPosition\)/g, 'gPx').replace(/dFdy\(-?vViewPosition\)/g, 'gPy').replace(/fwidth\(vW\.x\)/g, '(abs(gUx.x)+abs(gUy.x))')
      .replace(/texture2D\(\s*normalMap\s*,\s*vNormalMapUv\s*\)/g, 'textureGrad(normalMap,vNormalMapUv,gUx,gUy)').replace(/texture2D\(wearMap,vW\*([\d.]+)(\+[\d.]+)?\)/g, (_, k, o = '') => `textureGrad(wearMap,vW*${k}${o},gUx*${k},gUy*${k})`)
      .replace(/texture2D\(flowerMap,(fu(?:\+vec2\([^)]*\))?)\)/g, 'textureGrad(flowerMap,$1,gUx*vec2(.59829,1.82529),gUy*vec2(.59829,1.82529))');
    const left = f.replace(/\/\/.*$/gm, '').match(/texture2D\(\s*(wearMap|flowerMap|normalMap)[^;]{0,60}/g); if (left) console.error('shade: texture left behind', left[0]);
    const at = f.search(/void main\s*\(\s*\)\s*\{/); f = f.slice(0, at) + HEAD + f.slice(at).replace(/void main\s*\(\s*\)\s*\{/, x => x + '\n' + FILL); s.fragmentShader = 'vec3 gPx,gPy,gNx,gNy;vec2 gUx,gUy;bool gFace;\n' + f;
    s.vertexShader = 'void main(){gl_Position=vec4(position.xy,0.,1.);}'; };
  m.customProgramCacheKey = () => 'lit' + key; return m;
}
export function buildShade(R, scene, T, REST, eyeRT, mirRT, neck) {
  const pics = () => { const t = new THREE.WebGLRenderTarget(4, 4, { count: 3, type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); t.textures[1].type = THREE.HalfFloatType; return t; }, share = (t, o) => { const d = new THREE.DepthTexture(4, 4, THREE.UnsignedInt248Type); d.format = THREE.DepthStencilFormat; for (const x of [t, o]) { x.stencilBuffer = true; x.depthTexture = d; } };
  const A = { eye: pics(), mirror: pics(), tiny: pics() }, tinyRT = new THREE.WebGLRenderTarget(64, 64, { type: THREE.HalfFloatType }), U = { gT0: { value: null }, gT1: { value: null }, gT2: { value: null }, gP: { value: new THREE.Matrix4() }, gVI: { value: new THREE.Matrix4() }, gS: { value: new THREE.Vector2(4, 4) } };
  share(A.eye, eyeRT); share(A.mirror, mirRT); A.tiny.setSize(64, 64); share(A.tiny, tinyRT); const GS = new THREE.Scene(), lit = new THREE.Group(), real = [], twin = [], ids = new Map(), tri = new THREE.BufferGeometry(); GS.matrixWorldAutoUpdate = false; tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); tri.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0], 2)); tri.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, 1, 1, 1, 1, 1, 1], 3)); scene.add(lit);
  const shape = (src, id) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: src.side, vertexColors: true, stencilWrite: true, stencilRef: id, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp, uniforms: { ...T, restM: REST, id: { value: id } },
    vertexShader: `#include <common>\n#include <skinning_pars_vertex>\nout vec3 vO;out vec2 vW;out vec4 vN;out float vZ;uniform float open,t;uniform mat4 restM;void main(){\n#include <skinbase_vertex>\n#include <beginnormal_vertex>\n#include <skinnormal_vertex>\n#include <defaultnormal_vertex>\n${src.userData.bend}\n#include <skinning_vertex>\n#include <project_vertex>\nvN=vec4(normalize(transformedNormal),color.r);vZ=-mvPosition.z;}`,
    fragmentShader: 'layout(location=0) out highp vec4 a;layout(location=1) out highp vec4 b;layout(location=2) out highp vec4 c;in vec3 vO;in vec2 vW;in vec4 vN;in float vZ;uniform float id;void main(){a=vec4(vO,vZ);b=vN;c=vec4(vW,gl_FrontFacing?id:-id,1.);}' });
  const hook = R.shadowMap.render; let only = null; R.shadowMap.render = function (...a) { for (const o of real) o.visible = only === null || o === only; hook.apply(this, a); for (const o of real) o.visible = false; };
  const white = new THREE.Color(0), keep = new THREE.Color();
  return {
    lit, pics: A, GS, twin, real, set only(o) { only = o; },
    // one part of him at a time, for the loading screen
    first(i, cam) { twin.forEach((w, k) => w.visible = k === i); const o = R.getRenderTarget(); R.setRenderTarget(A.eye); R.render(GS, cam); R.setRenderTarget(o); twin.forEach(w => w.visible = true); },
    take(o) { let e = ids.get(o.material); if (!e) { const id = ids.size + 1, q = new THREE.Mesh(tri, light(o.material, id, U)); q.frustumCulled = false; q.receiveShadow = true; q.renderOrder = -2; q.layers.mask = o.layers.mask; lit.add(q); ids.set(o.material, e = { g: shape(o.material, id) }); }
      let w; if (o.isSkinnedMesh) { w = new THREE.SkinnedMesh(o.geometry, e.g); w.bind(o.skeleton, new THREE.Matrix4()); w.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 9); } else w = new THREE.Mesh(o.geometry, e.g); w.layers.mask = o.layers.mask; w.frustumCulled = false; w.matrixAutoUpdate = w.matrixWorldAutoUpdate = false; GS.add(w); real.push(o); twin.push(w); o.visible = false; },
    size(w, h, mw, mh) { A.eye.setSize(w, h); A.mirror.setSize(mw, mh); },
    // the whole scene through one camera. His depth is already in the picture, so everything else is drawn around him
    draw(cam, which, on) { const to = which === 'eye' ? eyeRT : which === 'tiny' ? tinyRT : mirRT, him = this.look(cam, which, on), a = R.autoClearDepth, b = R.autoClearStencil; R.setRenderTarget(to); if (him) R.autoClearDepth = R.autoClearStencil = false; R.render(scene, cam); R.autoClearDepth = a; R.autoClearStencil = b; },
    look(cam, which, on) { const t = A[which]; lit.visible = on && real.length > 0; if (!lit.visible) return false; cam.updateMatrixWorld(); neck.updateMatrixWorld(true); for (let i = 0; i < real.length; i++) { const o = real[i]; if (!o.isSkinnedMesh) { twin[i].matrixWorld.copy(o.matrixWorld); } }
      const old = R.getRenderTarget(), al = R.getClearAlpha(); R.getClearColor(keep); R.setClearColor(white, 0); R.setRenderTarget(t); R.clear(); R.render(GS, cam); R.setRenderTarget(old); R.setClearColor(keep, al); for (let i = 0; i < 3; i++) U['gT' + i].value = t.textures[i]; U.gP.value.copy(cam.projectionMatrix); U.gVI.value.copy(cam.matrixWorld); U.gS.value.set(t.width, t.height); return true; }
  };
}
