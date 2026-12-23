import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { buildKatana, point } from './katana.js';
import { sound } from './sound.js';
import './style.css';
const Q = new URLSearchParams(location.search), $ = s => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const renderer = new THREE.WebGLRenderer({ canvas: $('#stage'), antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x030304);
const cam = new THREE.PerspectiveCamera(24, 1, .02, 12);

// studio: a black room with a few long soft boxes, which is what makes gold look like gold
const room = new THREE.Scene(), boxes = [];
const box = (x, y, z, w, h, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m); boxes.push(m); };
box(-3.2, 2.6, 3, .7, 5, 0xfff1dc, 9); box(3.6, .6, 2.2, .5, 5, 0xffd3a0, 6); box(.4, 4, -1.2, 5, .6, 0xfff6ea, 7); box(0, -3.6, 1.6, 5, .5, 0x8fb2ff, 1.6); box(-1.2, .3, 4.4, .22, 3.2, 0xffffff, 4.5); box(4, -2, -2.5, .6, 3, 0x9cc0ff, 3); box(1.6, 2.2, 3.6, .3, 2.4, 0xffeed8, 4);
// wide, dim gradient walls so flat steel and shadowed gold always have something to reflect
const wall = (x, y, z, w, h, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(c).multiplyScalar(i) } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform vec3 c;void main(){vec2 d=(v-.5)*2.;gl_FragColor=vec4(c*pow(max(0.,1.-length(d)),1.4),1.);}' })); m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m); };
wall(2.6, .6, 4.6, 7, 6, 0xffe6c8, 2.3); wall(-3.6, -.6, 4, 7, 7, 0xd8e2ff, 1.9); wall(3.4, -2.4, 3, 6, 5, 0xffd9b0, 1.3); wall(0, 0, -5, 8, 6, 0xffd0a0, .5);
room.add(new THREE.Mesh(new THREE.SphereGeometry(9, 32, 16), new THREE.MeshBasicMaterial({ color: 0x120e0b, side: THREE.BackSide })));
const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(room, .012).texture;
const key = new THREE.SpotLight(0xffe2b8, 1.5, 8, .32, .8, 2); key.position.set(-1.5, 1.4, 2.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.camera.near = .8; key.shadow.camera.far = 5; key.shadow.bias = -.00015; key.shadow.normalBias = .0012; scene.add(key, key.target);
const sweep = new THREE.PointLight(0xffd9a0, 0, 2.4, 2); scene.add(sweep);
const spark = new THREE.PointLight(0xfff0d0, 0, 1.4, 2); scene.add(spark);

// dust in the light
const N = 110, dp = new Float32Array(N * 3), ds = new Float32Array(N); for (let i = 0; i < N; i++) { dp[i * 3] = (Math.random() - .5) * 1.6; dp[i * 3 + 1] = (Math.random() - .5) * 1.1; dp[i * 3 + 2] = Math.random() * .8 - .1; ds[i] = Math.random(); }
const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(dp, 3)); dg.setAttribute('seed', new THREE.BufferAttribute(ds, 1));
const dust = new THREE.Points(dg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, px: { value: 1 } }, vertexShader: `attribute float seed;uniform float t,px;varying float a;void main(){vec3 p=position;p.x+=.05*sin(t*.11+seed*40.);p.y+=.06*sin(t*.09+seed*70.);p.z+=.04*sin(t*.13+seed*20.);vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=px*(1.5+9.*seed*seed*seed)/min(-m.z,1.6);a=.05+.20*(1.-.6*seed)*pow(.5+.5*sin(t*(.3+seed)+seed*50.),6.);}`, fragmentShader: `varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(1.,.82,.56)*a*smoothstep(.5,.0,d),1.);}` })); scene.add(dust);

// drifting smoke behind the sword
const smoke = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ depthWrite: false, uniforms: { t: { value: 0 }, c: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform float t;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float f(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.;a*=.5;}return s;}
void main(){vec2 p=(v-.5)*vec2(5.,3.2);float q=f(p+vec2(t*.03,t*.012)+f(p*1.4-t*.02)*1.3);float g=exp(-dot(p-vec2(-.35,.28),p-vec2(-.35,.28))*.75);gl_FragColor=vec4((vec3(.050,.030,.014)*g+vec3(.006,.009,.014))*smoothstep(.25,.85,q)*1.5+vec3(.0012,.0013,.0018),1.);}` })); smoke.renderOrder = -1; scene.add(smoke);
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(scene, cam));
const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), .16, .55, 1.0); comp.addPass(bloom); comp.addPass(new OutputPass());
const film = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, flash: { value: 0 }, fade: { value: 1 }, asp: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D tDiffuse;uniform float t,flash,fade,asp;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
void main(){vec2 d=v-.5;float r=dot(d,d);vec3 c=vec3(texture2D(tDiffuse,v+d*r*.006).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-d*r*.006).b);c*=1.-smoothstep(.16,.70,r)*.6;c+=(h(gl_FragCoord.xy)-.5)*.022;
c+=flash*vec3(1.,.86,.6)*exp(-abs(d.y)*26.)*.5;gl_FragColor=vec4(c*fade,1.);}` }); comp.addPass(film);

let K, view = { w: .62, portrait: false };
function size() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio, 2); renderer.setPixelRatio(d); renderer.setSize(w, h, false); comp.setPixelRatio(d); comp.setSize(w, h); cam.aspect = w / h; view.portrait = w < h; cam.updateProjectionMatrix(); dust.material.uniforms.px.value = d * 1.6; film.uniforms.asp.value = w / h; }
addEventListener('resize', size); size();

// ---- loading. The bar shows the real download; the blade never runs ahead of it.
let real = 0, shown = 0, state = 'load', t0 = 0, closedAt = 0; const man = new THREE.LoadingManager(); man.onProgress = (_, a, b) => { real = Math.max(real, a / b * .96); };
const DRAW = .60, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = x => x * x * (3 - 2 * x);
const mouse = { x: 0, y: 0, sx: 0, sy: 0 }; addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth - .5; mouse.y = e.clientY / innerHeight - .5; });
const fill = $('#fill'), pct = $('#pct'), bar = $('#bar');
function pose(p, t, dt) {
  // the blade: long glide, a breath before the end, then home
  const q = clamp(p), d = q < .94 ? THREE.MathUtils.lerp(DRAW, .034, sm(q / .94) * .55 + (q / .94) * .45) : .034 * (1 - sm(clamp((q - .955) / .045)) ** 2);
  K.setDrawn(d); if (dt) sound.slide(Math.abs(d - (pose.d ?? d)) / dt); pose.d = d;
  mouse.sx += (mouse.x - mouse.sx) * .04; mouse.sy += (mouse.y - mouse.sy) * .04;
  // horizontal at every screen shape: choose how much of the sword to show across, then work out the distance
  const L = THREE.MathUtils.lerp, e = sm(q), por = view.portrait, look = point(por ? L(-.05, .0, e) : L(-.03, .03, e)); K.root.rotation.z = 0;
  const tilt = -Math.PI / 2 + .035 - .0035 * Math.sin(t * .3) * (calm ? 0 : 1), across = por ? L(.46, .66, e) : L(.70, .98, e), dist = across / (2 * Math.tan(cam.fov * Math.PI / 360) * cam.aspect);
  const yaw = THREE.MathUtils.lerp(-.42, .22, e) + mouse.sx * .22 + (calm ? 0 : Math.sin(t * .22) * .02), pitch = THREE.MathUtils.lerp(-.20, .16, e) + mouse.sy * .16;
  const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  const up = new THREE.Vector3(Math.sin(-tilt), Math.cos(tilt), 0); const right = new THREE.Vector3(up.y, -up.x, 0);
  dir.copy(right.clone().multiplyScalar(Math.sin(yaw) * Math.cos(pitch)).addScaledVector(up, Math.sin(pitch)).add(new THREE.Vector3(0, 0, Math.cos(yaw) * Math.cos(pitch))));
  const target = look.clone().addScaledVector(up, por ? -.03 : -.055 * dist); cam.up.copy(up); cam.position.copy(target).addScaledVector(dir, dist); cam.lookAt(target); key.target.position.copy(look);
  smoke.position.copy(target).addScaledVector(dir, -.9); smoke.quaternion.copy(cam.quaternion); { const D = dist + .9, H = 2 * D * Math.tan(cam.fov * Math.PI / 360) * 1.1; smoke.scale.set(H * cam.aspect, H, 1); smoke.material.uniforms.t.value = t; }
  key.position.copy(target).addScaledVector(right, -1.35).addScaledVector(up, 1.15).add(new THREE.Vector3(0, 0, 1.7));
  const g = ((t * .13) % 1); sweep.position.copy(point(-.28 + g * 1.0)).add(new THREE.Vector3(-.05, 0, .16)); sweep.intensity = .012 * Math.sin(g * Math.PI);
  scene.environmentRotation.set(0, THREE.MathUtils.lerp(-.5, .55, e) + t * .012, THREE.MathUtils.lerp(.25, -.2, e));
}
const embers = $('#embers').getContext('2d'), em = [];
function drawEmbers(p) { const c = embers.canvas, w = c.clientWidth, h = c.clientHeight; if (c.width !== w * 2) { c.width = w * 2; c.height = h * 2; } embers.setTransform(2, 0, 0, 2, 0, 0); embers.clearRect(0, 0, w, h); const x = w * (.0893 + .8214 * p), y = h * .5;
  if (p > 0 && p < 1 && Math.random() < .5) em.push({ x, y: y + (Math.random() - .5) * h * .05, vx: -.2 - Math.random() * .6, vy: -.15 - Math.random() * .5, l: 1 });
  for (let i = em.length; i--;) { const e = em[i]; e.x += e.vx; e.y += e.vy; e.vy -= .004; e.l -= .018; if (e.l <= 0) { em.splice(i, 1); continue; } embers.fillStyle = `rgba(255,${90 + 130 * e.l | 0},${50 * e.l | 0},${e.l})`; embers.fillRect(e.x, e.y, 1.6, 1.6); } }
let last = 0;
function frame(ms) {
  requestAnimationFrame(frame); const t = ms / 1000, dt = Math.min(t - last, .05); last = t; if (!K) return; if (!t0) t0 = t;
  if (state === 'load') { const speed = 1 / 9; shown = Math.min(shown + dt * speed * (shown > .94 ? .55 : 1), real); if (shown >= 1) { state = 'closed'; closedAt = t; sound.click(); document.body.classList.add('closed'); } }
  render(shown, t, dt);
}
function render(p, t, dt) {
  pose(p, t, dt); const c = state === 'closed' ? t - closedAt : -1; film.uniforms.flash.value = c >= 0 ? Math.exp(-c * 5) * .9 : 0; spark.position.copy(point(.012)).add(new THREE.Vector3(0, 0, .05)); spark.intensity = c >= 0 ? .05 * Math.exp(-c * 6) : 0;
  film.uniforms.t.value = t % 7; film.uniforms.fade.value = Q.has('p') ? 1 : sm(clamp((t - t0) / 1.6)); dust.material.uniforms.t.value = t;
  fill.style.setProperty('--p', p); pct.textContent = Math.floor(p * 100); bar.setAttribute('aria-valuenow', Math.floor(p * 100)); drawEmbers(p); comp.render();
}
buildKatana(man, renderer.capabilities.getMaxAnisotropy()).then(async k => { K = k; scene.add(k.root); await document.fonts.ready; await new Promise(r => { if (real >= .95) return r(); man.onLoad = r; setTimeout(r, 15000); }); await renderer.compileAsync(scene, cam); real = 1; document.body.classList.add('ready');
  if (Q.has('p')) { const p = +Q.get('p'); if (p >= 1) { state = 'closed'; closedAt = +(Q.get('t') || 5) - 1; document.body.classList.add('closed'); } render(p, +(Q.get('t') || 3), 0); render(p, +(Q.get('t') || 3), 0); window.done = 1; } else requestAnimationFrame(frame); });
$('#again').onclick = () => { shown = 0; state = 'load'; pose.d = undefined; document.body.classList.remove('closed'); };
$('#snd').onclick = e => { const on = sound.toggle(); e.currentTarget.textContent = on ? 'Sound on' : 'Sound off'; e.currentTarget.setAttribute('aria-pressed', on); };
