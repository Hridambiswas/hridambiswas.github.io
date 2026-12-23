import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { buildKatana, point, ARC } from './katana.js';
import { sound } from './sound.js';
import POSE from './pose.json';
import LINES from './lines.json';
import './utsuro.css';
const Q = new URLSearchParams(location.search), $ = s => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, B = import.meta.env.BASE_URL + 'utsuro/';
const R = new THREE.WebGLRenderer({ canvas: $('#stage'), antialias: false, powerPreference: 'high-performance' }); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x020305); scene.fog = new THREE.FogExp2(0x070b12, .032);
const cam = new THREE.PerspectiveCamera(26, 1, .05, 30), T = { t: { value: 0 }, ember: { value: 1 }, guess: { value: 0 }, open: { value: -.02 }, show: { value: 0 } };
const NOISE = `float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}float fbm(vec3 p){return .55*ns(p)+.29*ns(p*2.1+3.)+.16*ns(p*4.3+9.);}`;

// reflections: a wet city at night, mostly dark, a few cold and warm strips
const room = new THREE.Scene(), strip = (x, y, z, w, h, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m); };
strip(-4, 1.6, 1.6, .5, 5, 0x9cc4ff, 7); strip(4.2, 1.2, -1.2, .8, 5, 0x6fa4ff, 9); strip(-2.6, 3.8, 2.4, 3.6, .5, 0xcfe2ff, 3); strip(2.4, -.4, 4.4, .22, 2.2, 0xffa45c, 5); strip(-3.2, -1.6, 3, .4, 3, 0x86b0ff, 2.2); strip(3.4, 2.4, 3, .16, 1.8, 0xff5a3c, 5); strip(-1, -4, 1, 6, 3, 0x223a5c, .8); strip(.5, 1, 5.4, 4, 3, 0x4c607c, .42);
room.add(new THREE.Mesh(new THREE.SphereGeometry(8, 32, 16), new THREE.MeshBasicMaterial({ color: 0x0b1017, side: THREE.BackSide }))); scene.environment = new THREE.PMREMGenerator(R).fromScene(room, .02).texture;
const spot = (c, i, x, y, z, a, sh) => { const l = new THREE.SpotLight(c, i, 20, a, .7, 2); l.position.set(x, y, z); l.target.position.set(0, -1.35, 0); scene.add(l, l.target); if (sh) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 2; l.shadow.camera.far = 13; l.shadow.bias = -.0003; l.shadow.normalBias = .007; } return l; };
const lamps = [spot(0xc4d8ff, 118, -4.4, 2.6, 5.0, .52, true), spot(0x5f97ff, 9, 4.0, 1.4, -4.2, .7), spot(0x8fb4ff, 68, -3.9, .5, -4.5, .7), spot(0xff8b52, 23, 3.9, -2.2, 4.4, .7), spot(0xa9c4ff, 36, -1.0, -2.6, 5.8, .6)], power = lamps.map(l => l.intensity);
const ember = new THREE.PointLight(0xff7a2a, 1, 1.6, 2), under = new THREE.PointLight(0xff6a20, 1, 1.2, 2);

const mgr = new THREE.LoadingManager(), tl = new THREE.TextureLoader(mgr), tex = u => { const t = tl.load(B + u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
const wear = tex('wear.jpg'), metalN = tex('rusty_metal_03_n.jpg'), linenN = tex('rough_linen_n.jpg'), flower = tex('flower.jpg');
const SEW = `// rows of overlapping waves, sewn by hand in running stitch
float waves(vec2 q){float row=floor(q.y*2.)-1.;for(int k=0;k<3;k++){float r=row+float(k);float o=.5*mod(r,2.);vec2 c=vec2(floor(q.x-o)+.5+o,r*.5);float d=distance(q,c);if(d<.5){float a=atan(q.y-c.y,q.x-c.x),l=0.;for(int i=1;i<4;i++){float R=float(i)*.155;l=max(l,smoothstep(.026,.012,abs(d-R))*smoothstep(-.1,.35,sin(a*(12.+16.*float(i)))));}return l;}}return 0.;}`;
// every material reads the baked occlusion (vColor.r), a wear map, and has rain running down it
function skin(o, body) { const { split, big, wind, ...rest } = o, m = new THREE.MeshPhysicalMaterial({ vertexColors: true, metalness: 1, roughness: .4, ...rest });
  const B_ = POSE.body.toFixed(3), blow = wind ? `transformed.x+=w*${wind}*(sin(t*1.7+position.x*3.+position.y*2.1)+.5*sin(t*3.1+position.z*5.));transformed.z+=w*${wind}*.8*sin(t*1.3+position.x*4.+position.y*1.7);` : '';
  m.userData.big = () => skin({ ...o, big: true }, body);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, T, { wearMap: { value: wear }, flowerMap: { value: flower } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;varying vec2 vW;uniform float open,t;').replace('#include <begin_vertex>', `#include <begin_vertex>
      ${split ? 'transformed.x+=sign(position.x)*open*smoothstep(.46,.06,position.y)*smoothstep(-.02,.17,position.z);' : ''}
      vO=(modelMatrix*vec4(position,1.)).xyz;${big ? `vO=vec3(vO.x/${B_},(vO.y+.268)/${B_}-.268,vO.z/${B_});{float w=smoothstep(-.35,-3.,position.y);${blow}}` : ''}vW=uv*14.-6.;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;varying vec2 vW;uniform float t;uniform sampler2D wearMap,flowerMap;${NOISE}\n${SEW}\nfloat AO,wetF;`).replace('#include <color_fragment>', '').replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
      AO=clamp(vColor.r*1.12,0.,1.);vec3 W=texture2D(wearMap,vW*1.3).rgb,W2=texture2D(wearMap,vW*3.7+.37).rgb;vec3 fN=normalize(vNormal);
      float curve=clamp((dot(dFdx(fN),dFdx(-vViewPosition))+dot(dFdy(fN),dFdy(-vViewPosition)))/max(dot(dFdx(vViewPosition),dFdx(vViewPosition))+dot(dFdy(vViewPosition),dFdy(vViewPosition)),1e-9)*${big ? '.017' : '.010'},-1.,1.);
      float drip=smoothstep(.60,.78,ns(vec3(vO.x*70.,vO.y*3.5+t*.10,vO.z*70.)));wetF=drip;${body}
      diffuseColor.rgb*=mix(.35,1.,AO);`).replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=AO;reflectedLight.indirectSpecular*=mix(.12,1.,AO*AO);reflectedLight.directSpecular*=mix(.4,1.,AO);')
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\n#ifdef USE_CLEARCOAT\n{vec3 b=vec3(fbm(vO*230.+vec3(0.,t*.35,0.)),fbm(vO*230.+31.+vec3(0.,t*.35,0.)),fbm(vO*230.+57.))-.5;clearcoatNormal=normalize(clearcoatNormal+b*.30);}\n#endif'); }; m.customProgramCacheKey = () => body + !!split + !!big + wind; return m; }
for (const x of [metalN, linenN]) { x.repeat.set(14, 14); x.offset.set(-6, -6); }
const n2 = v => new THREE.Vector2(v, v);
const M = {
  bell: skin({ split: true, normalMap: metalN, normalScale: n2(1.3), clearcoat: .22, clearcoatRoughness: .2, envMapIntensity: .8 }, `
    float cav=1.-smoothstep(.45,.92,AO), age=fbm(vO*7.+2.), run=ns(vec3(vO.x*34.,vO.y*2.4,vO.z*34.));
    float pat=smoothstep(.40,.64,.52*age+.34*run+.42*cav+.24*(1.-W.r)-.35*max(curve,0.)), rub=smoothstep(.10,.55,curve)*smoothstep(.45,.8,AO)*(.45+.55*W2.r);
    vec3 br=mix(vec3(.085,.045,.022),vec3(.30,.165,.072),smoothstep(.2,.75,W.r)), ver=mix(vec3(.030,.120,.090),vec3(.17,.42,.32),smoothstep(.25,.8,W2.r*.6+.5*fbm(vO*60.)));
    diffuseColor.rgb=mix(br,ver,pat);metalnessFactor=mix(1.,.12,pat);roughnessFactor=mix(.30+.22*W.g,.78,pat);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.58,.27),rub*.85);metalnessFactor=mix(metalnessFactor,1.,rub);roughnessFactor=mix(roughnessFactor,.24,rub);
    diffuseColor.rgb*=mix(1.,.55,drip);roughnessFactor=mix(roughnessFactor,.16,drip*.8);`),
  bellin: skin({ split: true, normalMap: metalN, normalScale: n2(1.6) }, `float r=smoothstep(.1,.5,curve);diffuseColor.rgb=mix(vec3(.10,.050,.022),vec3(.75,.42,.16),r);roughnessFactor=mix(.6,.32,r);`),
  steel: skin({ normalMap: metalN, normalScale: n2(.8), clearcoat: .3, clearcoatRoughness: .2 }, `diffuseColor.rgb=mix(vec3(.30,.31,.33),vec3(.16,.085,.045),smoothstep(.62,.25,W.r)*.75);roughnessFactor=.24+.36*(1.-W2.r);metalnessFactor=.95;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.8),smoothstep(.15,.6,curve)*.5);`),
  dark: skin({ normalMap: metalN, normalScale: n2(.7), clearcoat: .5, clearcoatRoughness: .15 }, `float e=smoothstep(.12,.55,curve)*(.3+.7*W2.r);diffuseColor.rgb=mix(vec3(.030,.032,.036),vec3(.42,.40,.38),e);roughnessFactor=mix(.36+.25*W.g,.28,e);metalnessFactor=.85;`),
  lacquer: skin({ clearcoat: .7, clearcoatRoughness: .34, normalMap: metalN, normalScale: n2(.3), side: THREE.DoubleSide }, `
    vec2 fu=vW/2.6/vec2(.36,.118)*.56+vec2(.13,.08);float fl=texture2D(flowerMap,fu).r,ed=clamp(length(vec2(texture2D(flowerMap,fu+vec2(.0011,0.)).r-fl,texture2D(flowerMap,fu+vec2(0.,.0034)).r-fl))*7.,0.,1.);
    float worn=smoothstep(.36,.60,fbm(vO*21.+4.)),chip=smoothstep(.70,.76,fbm(vO*48.)*.6+.42*smoothstep(0.,.5,curve)+.16*(1.-W.r)),scr=smoothstep(.75,.95,ns(vec3(vO.x*420.+vO.y*900.,vO.y*40.,vO.z*420.)))*smoothstep(.4,.7,W2.r);
    float au=clamp(smoothstep(.60,.70,fl)*(.35+.65*smoothstep(.66,.90,fl))+smoothstep(.25,.7,ed)*.8+smoothstep(.36,.46,fl)*.10,0.,1.)*mix(.45,1.,worn)*(1.-chip);
    diffuseColor.rgb=mix(mix(vec3(.012,.007,.008),vec3(.050,.012,.010),fbm(vO*5.)),vec3(.95,.60,.22),au);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.075,.035),chip);diffuseColor.rgb+=scr*.05;metalnessFactor=max(au,chip*.6);roughnessFactor=mix(mix(.24,.30,au)+scr*.2,.62,chip);`),
  wood: skin({ metalness: 0, clearcoat: .4, clearcoatRoughness: .25 }, `float gr=fbm(vec3(vO.x*60.,vO.y*60.,vO.z*5.));diffuseColor.rgb=mix(vec3(.045,.024,.014),vec3(.13,.072,.040),gr);roughnessFactor=.5;`),
  rope: skin({ metalness: 0 }, `float st=fbm(vO*vec3(300.,120.,300.));diffuseColor.rgb=mix(vec3(.13,.085,.045),vec3(.46,.33,.18),st)*(.6+.5*W.r);roughnessFactor=.82;`),
  paper: skin({ wind: '.030', metalness: 0, side: THREE.DoubleSide }, `diffuseColor.rgb=mix(vec3(.72,.67,.58),vec3(.34,.27,.20),smoothstep(.42,.7,fbm(vO*18.)));roughnessFactor=.75;`),
  thread: skin({ wind: '.045', metalness: 0, side: THREE.DoubleSide }, `diffuseColor.rgb=mix(vec3(.05,.055,.065),vec3(.26,.22,.18),ns(vO*140.));roughnessFactor=.9;`),
  trim: skin({ normalMap: metalN, normalScale: n2(.8) }, `diffuseColor.rgb=mix(vec3(.30,.16,.055),vec3(.86,.55,.21),smoothstep(.3,.8,W.r));roughnessFactor=.25+.3*(1.-W2.r);`),
  cord: skin({ metalness: 0, roughness: .85, sheen: 1, sheenRoughness: .5, sheenColor: new THREE.Color(.25, .04, .03) }, `diffuseColor.rgb=vec3(.27,.026,.020)*(.55+.7*W2.b);roughnessFactor=.72;`),
  cloth: skin({ wind: '.045', metalness: 0, side: THREE.DoubleSide, normalMap: linenN, normalScale: n2(2.2), sheen: .8, sheenRoughness: .55, sheenColor: new THREE.Color(.05, .08, .13) }, `
    float big=ns(vec3(floor(vW*1.7+.15*sin(vW.yx*5.)),3.)),dm=fbm(vO*6.),fine=fwidth(vW.x)*9.;vec3 base=mix(vec3(.050,.080,.145),vec3(.200,.140,.098),smoothstep(.40,.62,big));
    float wv=texture2D(wearMap,vW*4.).b;float sew=waves(vW*9.)*smoothstep(.30,.08,fine)*step(big,.60)*smoothstep(.22,.42,fbm(vO*12.+8.));
    vec2 pe=abs(fract(vW*1.7+.15*sin(vW.yx*5.))-.5);float seam=smoothstep(.485,.492,max(pe.x,pe.y)),tack=smoothstep(.455,.462,max(pe.x,pe.y))*smoothstep(.478,.470,max(pe.x,pe.y))*step(.45,fract((pe.x>pe.y?vW.y:vW.x)*52.));
    float damp=smoothstep(.62,.36,dm+.10*(vO.y+1.2));base*=.55+.9*wv;base=mix(base,vec3(.72,.68,.60),clamp(sew*.9+tack*.8,0.,1.));base*=1.-.7*seam;base=mix(base,base*vec3(.58,.60,.64),damp);base=mix(base,vec3(.055,.040,.028),smoothstep(-1.45,-1.85,vO.y)*.75*fbm(vO*14.));
    diffuseColor.rgb=base;roughnessFactor=mix(.88,.40,damp);`),
  rubber: skin({ metalness: 0, clearcoat: .55, clearcoatRoughness: .2 }, `diffuseColor.rgb=vec3(.014,.015,.017)*(.6+.9*W.r);roughnessFactor=.42;`),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x100804, metalness: 0, roughness: .03, transparent: true, opacity: .16, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 2.6, depthWrite: false }),
  ember: new THREE.ShaderMaterial({ uniforms: T, vertexShader: 'varying vec3 o;varying vec3 n;void main(){o=position;n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 o;varying vec3 n;uniform float t,ember,guess;${NOISE}void main(){float f=fbm(o*170.+vec3(0,0,t*.6));float g=1.-guess*.55*step(.45,ns(vec3(t*11.,floor(o.x*30.),floor(o.y*30.))));gl_FragColor=vec4(mix(vec3(1.,.16,.02),vec3(1.,.62,.22),f)*(1.2+4.2*f*f*2.)*ember*g*1.5,1.);}` })
};
const head = new THREE.Group(), PIV = new THREE.Vector3(0, .02, -.03); head.position.copy(PIV); scene.add(head); ember.position.set(.0, .20, .13).sub(PIV); under.position.set(0, .0, .02).sub(PIV); head.add(ember, under);

// wet stone under his feet, with rings where the rain lands
const floor = new THREE.Mesh(new THREE.CircleGeometry(15, 72), new THREE.MeshPhysicalMaterial({ color: 0x0b0d11, roughness: .5, metalness: 0, clearcoat: 1, clearcoatRoughness: .06, envMapIntensity: .7, transparent: true })); floor.rotation.x = -Math.PI / 2; floor.position.y = POSE.floor; floor.receiveShadow = true;
floor.material.onBeforeCompile = s => { Object.assign(s.uniforms, T); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=(modelMatrix*vec4(position,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;uniform float t;${NOISE}`)
  .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nfloat pud=smoothstep(.42,.60,fbm(vO*1.7));vec2 jt=abs(fract(vO.xz*vec2(1.1,1.6)+vec2(.5*mod(floor(vO.z*1.6),2.),0.))-.5);float gap=smoothstep(.485,.497,max(jt.x,jt.y))*(1.-pud);diffuseColor.rgb*=(.6+.9*fbm(vO*22.))*(1.-.75*gap);roughnessFactor=mix(.62,.05,pud);diffuseColor.a*=smoothstep(12.,4.2,length(vO.xz));')
  .replace('#include <clearcoat_normal_fragment_maps>', `#include <clearcoat_normal_fragment_maps>\n{vec2 n=vec2(0.);for(int k=0;k<2;k++){vec2 q=vO.xz*(3.4+float(k)*1.9)+float(k)*3.7,c=floor(q);float h=hs(vec3(c,float(k))),ph=fract(t*(.8+.5*h)+h*9.);vec2 d=fract(q)-.5-.25*(vec2(h,fract(h*7.))-.5);float r=length(d);n+=normalize(d+1e-4)*sin((r-ph*.5)*70.)*smoothstep(.07,0.,abs(r-ph*.5))*(1.-ph)*.35;}vec3 w=vec3(n.x+.05*(fbm(vO*9.+t*.2)-.5),0.,n.y);clearcoatNormal=normalize(clearcoatNormal+(viewMatrix*vec4(w*mix(.35,1.,pud),0.)).xyz);}`); }; scene.add(floor);

// night city, out of focus
const bg = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ depthWrite: false, fog: false, uniforms: { ...T, asp: { value: 1 }, par: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform float t,asp,show;uniform vec2 par;${NOISE}
  float h1(float n){return fract(sin(n*91.7)*4375.5);}
  void main(){vec2 p=(v-.5)*vec2(asp,1.);float fg=fbm(vec3(p*2.2+vec2(t*.03,-t*.01),t*.03));vec3 c=mix(vec3(.004,.006,.011),vec3(.020,.034,.058),smoothstep(.55,-.35,p.y))*(.6+fg);
  for(int L=0;L<3;L++){float l=float(L),z=.6+l*.55;vec2 q=p*(3.2-l*.7)+par*(.5+l*.4)+vec2(l*7.3,l*.4);float cx=floor((floor(q.x*9.)+.5)/9.*1.3);float top=.25+1.0*h1(cx+l*31.);float bw=1.;
   vec2 g=q*vec2(9.,11.);vec2 id=floor(g),f=fract(g)-.5;float on=step(.80,hs(vec3(id,l)));float r=length(f);float b=smoothstep(.46,.36,r)*(.75+.35*smoothstep(.2,.42,r));float in_=step((floor(q.y*11.)+.5)/11.,top)*bw;
   vec3 col=mix(vec3(1.,.52,.20),vec3(.36,.62,1.),step(.62,h1(id.x*3.+id.y*7.+l)));c+=col*b*on*in_*.040*z*(.8+.2*sin(t*2.+id.x*9.));
   for(int k=0;k<2;k++){float s=float(k)+l*3.;vec2 o=vec2((h1(s+1.)-.5)*5.2,(h1(s+5.)-.35)*1.4);vec2 d=abs(q-o)-vec2(.10,.42+.3*h1(s+9.));float dd=length(max(d,0.))+min(max(d.x,d.y),0.);vec3 nc=h1(s+3.)<.4?vec3(1.,.16,.10):h1(s+3.)<.7?vec3(1.,.48,.14):vec3(.12,.62,.80);c+=nc*(smoothstep(.16,-.16,dd)*.045+.020/(1.+40.*dd*dd))*(h1(floor(t*7.)+s)<.03?.4:1.);}}
  gl_FragColor=vec4(c*(.75+.6*fg)*show,1.);}` })); bg.position.z = -5; bg.renderOrder = -2; scene.add(bg);
// rain
const RN = 1500, ra = new Float32Array(RN * 2 * 3), rb = new Float32Array(RN * 2 * 2); for (let i = 0; i < RN; i++) { const x = (Math.random() - .5) * 5, z = -3 + Math.random() * 4.6, y = Math.random(), s = Math.random(); for (let k = 0; k < 2; k++) { ra.set([x, y, z], (i * 2 + k) * 3); rb.set([k, s], (i * 2 + k) * 2); } }
const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(ra, 3)); rg.setAttribute('k', new THREE.BufferAttribute(rb, 2));
const rain = new THREE.LineSegments(rg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: T, vertexShader: 'attribute vec2 k;uniform float t,show;varying float a;void main(){float sp=4.6+2.4*k.y;float y=2.-mod(position.y*4.+t*sp,4.);vec3 p=vec3(position.x-.10*(2.-y)+k.x*.0075,y+k.x*(.075+.06*k.y),position.z);vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;a=show*(1.-k.x)*(.05+.10*k.y);}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(vec3(.62,.76,1.)*a,1.);}' })); rain.frustumCulled = false; scene.add(rain);

const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(scene, cam)); const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), .24, .7, 1.25); comp.addPass(bloom); comp.addPass(new OutputPass());
const film = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, fade: { value: 0 }, flash: { value: 0 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D tDiffuse;uniform float t,fade,flash;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}void main(){vec2 d=v-.5;float r=dot(d,d);vec3 c=vec3(texture2D(tDiffuse,v+d*r*.007).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-d*r*.007).b);c*=1.-smoothstep(.14,.68,r)*.65;c+=(h(gl_FragCoord.xy)-.5)*.026;c+=flash*vec3(1.,.86,.6)*exp(-abs(d.y-.09)*26.)*.5;gl_FragColor=vec4(c*fade,1.);}` }); comp.addPass(film);
let por = false; function size() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio, 1.75); R.setPixelRatio(d); R.setSize(w, h, false); comp.setPixelRatio(d); comp.setSize(w, h); cam.aspect = w / h; por = w < h; cam.updateProjectionMatrix(); } addEventListener('resize', size); size();

// ---------------- the sword. It opens the page, then goes to its owner
const SW = POSE.scale, V = (x, y, z) => new THREE.Vector3(x, y, z), L = THREE.MathUtils.lerp, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = x => x * x * (3 - 2 * x), seg = (t, a, b) => clamp((t - a) / (b - a));
const Yk = V(...POSE.axis).normalize(), Zk = V(...POSE.face); Zk.addScaledVector(Yk, -Zk.dot(Yk)).normalize(); const Xk = V().crossVectors(Yk, Zk), mouth = V(...POSE.mouth);
const home = new THREE.Matrix4().makeBasis(Xk, Yk, Zk), homeQ = new THREE.Quaternion().setFromRotationMatrix(home); { const p = point(.012).multiplyScalar(SW).applyQuaternion(homeQ); home.compose(mouth.clone().sub(p), homeQ, V(SW, SW, SW)); }
const startQ = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), Math.PI / 2 - .035), startP = V(0, -1.05, 7.4), start = new THREE.Matrix4().compose(startP, startQ, V(SW, SW, SW));
// slide along the sword's own curve: d metres back out of his fist
const slid = d => { const a = d / ARC.R, c = V(ARC.x, ARC.y, 0), q = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), a); return home.clone().multiply(new THREE.Matrix4().compose(c.clone().sub(c.clone().applyQuaternion(q)), q, V(1, 1, 1))); };
const IN = .84, gate = slid(IN), gateP = V(), gateQ = new THREE.Quaternion(); gate.decompose(gateP, gateQ, V());
let kat = null, sword = new THREE.Group(); sword.matrixAutoUpdate = false; scene.add(sword);
const mid = y => point(y).multiplyScalar(SW);                                   // balance point, so it turns about its middle and not its end
const FLY = [.35, 3.1, 4.25], path = new THREE.CatmullRomCurve3([mid(.2).applyQuaternion(startQ).add(startP), V(-.75, -.55, 6.7), V(-1.75, -.25, 4.3), V(-1.25, .10, 2.3), V(.25, .10, 2.0), mid(.2).applyQuaternion(gateQ).add(gateP)], false, 'centripetal');
function flight(t) {                                                             // seconds since the click
  if (t <= FLY[0]) { sword.matrix.copy(start); return; }
  if (t < FLY[1]) { const u = seg(t, FLY[0], FLY[1]), e = u < .5 ? 2 * u * u * (1.15 - .3 * u) : 1 - (1 - u) ** 2 * 2 * (1.15 - .3 * (1 - u)); const q = startQ.clone().slerp(gateQ, sm(clamp(e * 1.02)));
    q.premultiply(new THREE.Quaternion().setFromAxisAngle(V(.25, 1, .1).normalize(), Math.PI * 2 * sm(clamp(e * 1.04)))); q.multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), Math.sin(e * Math.PI) * .9)); const p = path.getPoint(clamp(e)); sword.matrix.compose(p.sub(mid(.2).applyQuaternion(q)), q, V(SW, SW, SW)); return; }
  const u = seg(t, FLY[1], FLY[2]); let d = IN * (1 - sm(u) * .35 - u * .65) ** 1.25; if (t > FLY[2]) d = .012 * Math.sin((t - FLY[2]) * 34) * Math.exp(-(t - FLY[2]) * 9); sword.matrix.copy(slid(Math.max(-.004, d)));
}
// opening room: soft boxes only the gold can see, smoke, dust
const studio = new THREE.Scene(); { const bx = (x, y, z, w, h, c, i) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); q.position.set(x, y, z); q.lookAt(0, 0, 0); studio.add(q); };
  bx(-3.2, 2.6, 3, .7, 5, 0xfff1dc, 9); bx(3.6, .6, 2.2, .5, 5, 0xffd3a0, 6); bx(.4, 4, -1.2, 5, .6, 0xfff6ea, 7); bx(0, -3.6, 1.6, 5, .5, 0x8fb2ff, 1.6); bx(-1.2, .3, 4.4, .22, 3.2, 0xffffff, 4.5); bx(4, -2, -2.5, .6, 3, 0x9cc0ff, 3); bx(1.6, 2.2, 3.6, .3, 2.4, 0xffeed8, 4);
  const wl = (x, y, z, w, h, c, i) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(c).multiplyScalar(i) } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform vec3 c;void main(){vec2 d=(v-.5)*2.;gl_FragColor=vec4(c*pow(max(0.,1.-length(d)),1.4),1.);}' })); q.position.set(x, y, z); q.lookAt(0, 0, 0); studio.add(q); };
  wl(2.6, .6, 4.6, 7, 6, 0xffe6c8, 2.3); wl(-3.6, -.6, 4, 7, 7, 0xd8e2ff, 1.9); wl(3.4, -2.4, 3, 6, 5, 0xffd9b0, 1.3); wl(0, 0, -5, 8, 6, 0xffd0a0, .5); studio.add(new THREE.Mesh(new THREE.SphereGeometry(9, 32, 16), new THREE.MeshBasicMaterial({ color: 0x120e0b, side: THREE.BackSide }))); }
const studioEnv = new THREE.PMREMGenerator(R).fromScene(studio, .012).texture, gold = new Set();
const key = new THREE.SpotLight(0xffe2b8, 0, 9, .4, .8, 2); scene.add(key, key.target); const spark = new THREE.PointLight(0xfff0d0, 0, 3, 2); scene.add(spark);
const smoke = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ depthWrite: false, transparent: true, fog: false, uniforms: { t: T.t, a: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform float t,a;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float f(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.;a*=.5;}return s;}
void main(){vec2 p=(v-.5)*vec2(5.,3.2);float q=f(p+vec2(t*.03,t*.012)+f(p*1.4-t*.02)*1.3);float g=exp(-dot(p-vec2(-.35,.28),p-vec2(-.35,.28))*.75);gl_FragColor=vec4((vec3(.050,.030,.014)*g+vec3(.006,.009,.014))*smoothstep(.25,.85,q)*1.5+vec3(.0012,.0013,.0018),a);}` })); smoke.renderOrder = -1; scene.add(smoke);

const m = { x: 0, y: 0, sx: 0, sy: 0 }; addEventListener('pointermove', e => { m.x = e.clientX / innerWidth - .5; m.y = e.clientY / innerHeight - .5; });
// where the camera stands as you scroll: all of him, his hip, his shoulder, his eye.  [x, y, distance, turn]
const STOPS = [[0, -1.38, 9.4, .20], [.26, -1.30, 4.1, .50], [.46, -.55, 3.3, .52], [0, .06, 2.75, .10]], PSTOPS = [[0, -2.12, 12.8, .18], [.24, -1.48, 5.9, .46], [.42, -.72, 4.6, .50], [0, -.06, 3.5, .10]];
let pos = Q.has('s') ? +Q.get('s') : 0, goal = pos; const stop = k => { const S = por ? PSTOPS : STOPS, i = Math.min(Math.floor(k), S.length - 2), f = Math.min(1, Math.max(0, k - i)), e = f * f * (3 - 2 * f); return S[i].map((v, j) => v + (S[i + 1][j] - v) * e); };
const onScroll = () => { const h = document.documentElement.scrollHeight - innerHeight; if (!Q.has('s')) goal = h > 0 ? scrollY / h * (STOPS.length - 1) : 0; document.body.classList.toggle('moved', scrollY > 40); }; addEventListener('scroll', onScroll, { passive: true }); onScroll();
let guess = Q.has('guess'), g = guess ? 1 : 0, t0 = 0, last = 0, loud = 0, talk = Q.has('talk') ? 1 : 0;
// ---------------- opening: loading, the click, the flight
let kloaded = 0, body_ = 0, all = 0, shown = 0, phase = 'load', clickAt = 0, dPrev; const hero = new THREE.Group(); hero.visible = false; scene.add(hero);
const fill = $('#fill'), pct = $('#pct'), bar = $('#bar'), emb = $('#embers').getContext('2d'), em = [];
function embers(p) { const c = emb.canvas, w = c.clientWidth, h = c.clientHeight; if (!w) return; if (c.width !== w * 2) { c.width = w * 2; c.height = h * 2; } emb.setTransform(2, 0, 0, 2, 0, 0); emb.clearRect(0, 0, w, h); const x = w * (.0893 + .8214 * p), y = h * .5; if (p > 0 && p < 1 && Math.random() < .5) em.push({ x, y: y + (Math.random() - .5) * h * .05, vx: -.2 - Math.random() * .6, vy: -.15 - Math.random() * .5, l: 1 });
  for (let i = em.length; i--;) { const e = em[i]; e.x += e.vx; e.y += e.vy; e.vy -= .004; e.l -= .018; if (e.l <= 0) { em.splice(i, 1); continue; } emb.fillStyle = `rgba(255,${90 + 130 * e.l | 0},${50 * e.l | 0},${e.l})`; emb.fillRect(e.x, e.y, 1.6, 1.6); } }
// the camera of the opening, worked out in the sword's own space so it is the same shot as before
function openCam(p, t) { const q = clamp(p), e = sm(q), look = point(por ? L(-.05, 0, e) : L(-.03, .03, e)), tilt = -Math.PI / 2 + .035, across = por ? L(.46, .66, e) : L(.70, .98, e), D = across / (2 * Math.tan(cam.fov * Math.PI / 360) * cam.aspect), yaw = L(-.42, .22, e) + m.sx * .22 + (calm ? 0 : Math.sin(t * .22) * .02), pitch = L(-.20, .16, e) + m.sy * .16;
  const up = V(Math.sin(-tilt), Math.cos(tilt), 0), rt = V(up.y, -up.x, 0), dir = rt.clone().multiplyScalar(Math.sin(yaw) * Math.cos(pitch)).addScaledVector(up, Math.sin(pitch)).add(V(0, 0, Math.cos(yaw) * Math.cos(pitch))), tg = look.addScaledVector(up, por ? -.03 : -.055 * D), kp = tg.clone().addScaledVector(rt, -1.35).addScaledVector(up, 1.15).add(V(0, 0, 1.7)); key.position.copy(kp.applyMatrix4(start)); key.target.position.copy(tg.clone().applyMatrix4(start));
  return { pos: tg.clone().addScaledVector(dir, D).applyMatrix4(start), tg: tg.applyMatrix4(start), e }; }
const drawn = p => { const q = clamp(p); return q < .94 ? L(.60, .034, sm(q / .94) * .55 + (q / .94) * .45) : .034 * (1 - sm(clamp((q - .955) / .045)) ** 2); };
function render(t, dt) {
  T.t.value = t; film.uniforms.t.value = t % 7; film.uniforms.fade.value = Q.has('p') || Q.has('f') ? 1 : Math.min(1, (t - t0) / 1.6); g += ((guess ? 1 : 0) - g) * Math.min(1, dt * 3); T.guess.value = g; pos += (goal - pos) * Math.min(1, dt * 3.2);
  const lv = level(); loud += (lv - loud) * Math.min(1, dt * (lv > loud ? 26 : 9)); const say = Q.has('talk') ? 1 : loud; T.open.value += (-.024 + .012 * talk + .034 * say - T.open.value) * (dt ? Math.min(1, dt * 16) : 1);
  const n = Math.sin(t * 13.1) * Math.sin(t * 7.7 + 1.3) * Math.sin(t * 23.3), flick = 1 - g * (.35 + .55 * Math.max(0, n) + (Math.sin(t * 5.1) > .82 ? .35 : 0)); T.ember.value = Math.max(.06, (.75 + .05 * Math.sin(t * 1.7) + .7 * say) * flick); ember.intensity = .30 * T.ember.value; under.intensity = .16 * T.ember.value;
  // ft: seconds since the sheath clicked shut. Everything in the opening hangs off it
  const ft = phase === 'load' ? -1 : phase === 'done' ? 99 : t - clickAt, wake = sm(seg(ft, .8, 2.9)), lit = sm(seg(ft, 4.15, 5.3)); hero.visible = head.visible = floor.visible = ft > .7 || !!T.warm; T.show.value = wake; lamps.forEach((l, i) => l.intensity = power[i] * wake);
  T.ember.value *= lit; ember.intensity *= lit; under.intensity *= lit; if (ft > 4.2 && ft < 5.2) T.ember.value *= .6 + .8 * Math.abs(Math.sin(ft * 21)) * (5.2 - ft);
  if (kat) { const d = drawn(phase === 'load' ? shown : 1); kat.setDrawn(d); if (dt && phase === 'load') sound.slide(Math.abs(d - (dPrev ?? d)) / dt); dPrev = d; flight(ft); sword.matrixWorldNeedsUpdate = true; for (const x of gold) { x.envMapIntensity = x.userData.env * L(1, .62, sm(seg(ft, 2.4, 4.4))); x.envMapRotation.set(0, L(-.5, .55, sm(shown)) + t * .012, L(.25, -.2, sm(shown))); } }
  key.intensity = 6.6 * (1 - sm(seg(ft, 1.6, 3.4))); if (ft > .35) { const c = mid(.2).multiplyScalar(1 / SW).applyMatrix4(sword.matrix); key.target.position.copy(c); key.position.copy(c).add(V(-2.2, 2.4, 3.4)); } spark.intensity = ft >= 0 && ft < 2 ? .22 * Math.exp(-ft * 6) : ft > 4.2 && ft < 6 ? 1.1 * Math.exp(-(ft - 4.25) * 7) : 0; spark.position.copy(ft < 3 ? point(.012).applyMatrix4(start).add(V(0, 0, .1)) : mouth.clone().add(V(.1, .1, .15)));
  film.uniforms.flash.value = ft >= 0 && ft < 2 ? Math.exp(-ft * 5) * .9 : 0; bloom.strength = L(.16, .24, wake); smoke.material.uniforms.a.value = 1 - wake; smoke.visible = wake < 1;
  m.sx += (m.x - m.sx) * .035; m.sy += (m.y - m.sy) * .035; const c = calm ? 0 : 1; head.rotation.set(m.sy * .16 - .05 + c * .012 * Math.sin(t * .7) + g * .09 - talk * .03 + say * .035, m.sx * .34 + c * .015 * Math.sin(t * .43) + talk * .05 * Math.sin(t * .8), c * .012 * Math.sin(t * .31) - g * .09); head.position.y = PIV.y + c * .0025 * Math.sin(t * .9);
  const [x, y, D, turn] = stop(pos), side = por ? 0 : -.155 * D, a = turn + m.sx * .22, b = -.02 + m.sy * .06 + .05 * Math.max(0, 1 - pos), rt = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)), tg = new THREE.Vector3(x, y, 0).addScaledVector(rt, side); cam.position.set(tg.x + Math.sin(a) * D, Math.max(POSE.floor + .2, tg.y + Math.sin(b) * D), tg.z + Math.cos(a) * D);
  if (ft < 5) { const o = openCam(shown, t), k = sm(sm(seg(ft, .75, 4.4))), fol = sm(seg(ft, .35, .95)) * (1 - sm(seg(ft, 1.7, 3.7))) * .92; cam.position.lerpVectors(o.pos, cam.position.clone(), k); tg.lerpVectors(o.tg, tg.clone(), k); if (ft > 0 && fol > 0) tg.lerp(mid(.2).applyMatrix4(new THREE.Matrix4().makeScale(1 / SW, 1 / SW, 1 / SW)).applyMatrix4(sword.matrix), fol); }
  cam.lookAt(tg); cam.updateMatrixWorld(); const far = cam.position.distanceTo(tg); rain.position.copy(tg); rain.scale.setScalar(clamp(far / 2.9, 1, 4)); if (smoke.visible) { const D2 = far + 1.9, H2 = 2 * D2 * Math.tan(cam.fov * Math.PI / 360) * 1.1; smoke.quaternion.copy(cam.quaternion); smoke.position.copy(cam.position).addScaledVector(cam.getWorldDirection(V()), D2); smoke.scale.set(H2 * cam.aspect, H2, 1); }
  const F = new THREE.Vector3(); cam.getWorldDirection(F); const BD = Math.max(13, far + 7); bg.position.copy(cam.position).addScaledVector(F, BD); bg.quaternion.copy(cam.quaternion); const H = 2 * BD * Math.tan(cam.fov * Math.PI / 360) * 1.02; bg.scale.set(H * cam.aspect, H, 1); bg.material.uniforms.asp.value = cam.aspect; bg.material.uniforms.par.value.set(a * .9, m.sy * .2); comp.render();
}
// his voice. Sound can only start from a tap, so the button starts it
let ac, an, buf = new Float32Array(1024), src, turnNo = 0, idle; const cache = [];
function level() { if (!src) return 0; an.getFloatTimeDomainData(buf); let s = 0; for (const v of buf) s += v * v; return Math.min(1, Math.sqrt(s / buf.length) * 4.2); }
const clip = i => cache[i] ??= fetch(`${B}v${i}.mp3`).then(r => { if (!r.ok) throw Error(r.status); return r.arrayBuffer(); }).then(b => ac.decodeAudioData(b));
const btn = $('#speak'), line = $('#line'), done = () => { src = null; talk = 0; guess = false; btn.textContent = turnNo % LINES.length ? 'Let him go on' : 'Hear him again'; };
btn.onclick = async () => { if (!ac) { ac = new AudioContext(); an = ac.createAnalyser(); an.fftSize = 1024; an.connect(ac.destination); } ac.resume(); if (src) { src.onended = null; src.stop(); done(); return; }
  const i = turnNo++ % LINES.length, me = turnNo; btn.disabled = true; line.textContent = LINES[i].text; line.classList.add('said'); guess = LINES[i].mode === 'guess'; talk = 1;
  try { const b = await clip(i); btn.disabled = false; if (me !== turnNo) return; src = ac.createBufferSource(); src.buffer = b; src.connect(an); src.onended = done; src.start(); btn.textContent = 'Silence him'; clip((i + 1) % LINES.length).catch(() => {}); } catch { btn.disabled = false; done(); line.textContent = 'His voice did not load. Try again.'; turnNo--; } };
const loader = new GLTFLoader(mgr); loader.setMeshoptDecoder(MeshoptDecoder);
const kmgr = new THREE.LoadingManager(); kmgr.onProgress = (_, a, b) => kloaded = Math.max(kloaded, a / b); const kready = new Promise(r => kmgr.onLoad = r), ready = new Promise(r => mgr.onLoad = r), real = () => all ? 1 : .22 * kloaded + .72 * body_;
const fail = e => { console.error(e); line.textContent = 'He could not load. Refresh the page to try again.'; document.body.classList.add('ready', 'arrived'); };
const swordIn = buildKatana(kmgr, 8).then(async k => { await kready; kat = k; sword.add(k.root); k.root.traverse(o => { if (o.isMesh) for (const x of [o.material].flat()) if (x.isMeshStandardMaterial && !gold.has(x)) { x.envMap = studioEnv; x.userData.env = x.envMapIntensity; gold.add(x); } }); flight(-1); await R.compileAsync(scene, cam); document.body.classList.add('ready'); begin(); });
const manIn = loader.loadAsync(B + 'utsuro.glb', e => body_ = Math.max(body_, clamp(e.loaded / (e.lengthComputable && e.total > e.loaded ? e.total : 13.6e6)) * .97)).then(async g_ => { const big = {}; for (const o of [...g_.scene.children]) { const h = o.name.startsWith('head'); (h ? head : hero).add(o); if (h) o.position.sub(PIV); o.traverse(x => { if (!x.isMesh) return; const nm = x.material.name, src = M[nm] || M.dark; x.material = h || !src.userData.big ? src : big[nm] ??= src.userData.big(); x.castShadow = !['glass', 'ember', 'thread'].includes(nm); x.receiveShadow = true; if (nm === 'glass') x.renderOrder = 3; }); } await ready; });
// draw everything once, unseen, so nothing stutters when he appears
Promise.all([swordIn, manIn]).then(async () => { hero.visible = head.visible = floor.visible = true; await R.compileAsync(scene, cam); T.warm = 1; const f = film.uniforms.fade.value; R.setRenderTarget(warmRT); R.render(scene, cam); R.setRenderTarget(null); T.warm = 0; body_ = 1; all = 1;
  if (Q.has('p')) { phase = 'done'; shown = 1; arrive(); } if (Q.has('f')) { const f = +Q.get('f'); shown = f < 0 ? 1 + f : 1; phase = f < 0 ? 'load' : 'fly'; clickAt = 4 - Math.max(0, f); document.body.classList.toggle('closed', f >= 0); if (f > 5) arrive(); ui(); } if (Q.has('p') || Q.has('f')) { const t = +(Q.get('t') || 4); m.x = m.sx = +(Q.get('x') || 0); render(t, 0); render(t, 0); window.done = 1; } }).catch(fail);
const warmRT = new THREE.WebGLRenderTarget(64, 64, { type: THREE.HalfFloatType });
function ui() { fill.style.setProperty('--p', shown); pct.textContent = Math.floor(shown * 100); bar.setAttribute('aria-valuenow', Math.floor(shown * 100)); }
function arrive() { document.body.classList.add('closed', 'arrived'); }
function step(t, dt) {
  if (phase === 'load') { shown = Math.min(shown + dt / 9 * (shown > .94 ? .55 : 1), real()); ui(); embers(shown); if (shown >= 1) { phase = 'fly'; clickAt = t; sound.click(); document.body.classList.add('closed'); scrollTo(0, 0); if (calm) clickAt = t - 4.2; } }
  else if (phase === 'fly') { const f = t - clickAt; if (f > FLY[0] + .1 && !step.a) { step.a = 1; sound.whoosh(); } if (f > FLY[1] && !step.b) { step.b = 1; sound.slide(.35); } if (f > FLY[2] && !step.c) { step.c = 1; sound.seat(); } if (f > 5.4) { phase = 'done'; arrive(); onScroll(); } }
}
function begin() { if (Q.has('p') || Q.has('f')) return; const loop = ms => { requestAnimationFrame(loop); const t = ms / 1000, dt = Math.min(t - last, .05); if (!t0) t0 = t; last = t; step(t, dt); render(t, dt); }; requestAnimationFrame(loop); }
$('#skip').onclick = () => { if (phase === 'fly') { phase = 'done'; arrive(); onScroll(); } };
$('#snd').onclick = e => { const on = sound.toggle(); e.currentTarget.textContent = on ? 'Sound on' : 'Sound off'; e.currentTarget.setAttribute('aria-pressed', on); };
