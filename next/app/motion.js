// Utsuro's body. A skeleton solved by hand: arms and legs reach for targets, cloth trails behind, and every leap is planned from where he stands to where he lands.
import * as THREE from 'three';
import RIG from './rig.json';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), M4 = () => new THREE.Matrix4(), Q4 = () => new THREE.Quaternion(), E3 = (x, y, z, o = 'YXZ') => new THREE.Euler(x, y, z, o);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = x => { x = clamp(x); return x * x * (3 - 2 * x); }, seg = (t, a, b) => clamp((t - a) / (b - a)), L = THREE.MathUtils.lerp;
const J = {}; for (const k in RIG.joints) J[k] = V(...RIG.joints[k]); const TIP = {}; for (const k in RIG.tips) TIP[k] = V(...RIG.tips[k]); const GA = V(...RIG.gripAxis).normalize();
export const FLOOR = -3.3696, GRIP = V(...RIG.grip);
// ---- a pose is a flat bag of numbers, so any two of them can be mixed
const rel = (a, b) => J[a].clone().sub(J[b]), pole = (s, m, e) => { const d = rel(e, s).normalize(), k = rel(m, s); return k.addScaledVector(d, -k.dot(d)).normalize(); };
const REST = { hx: 0, hy: 0, hz: 0, hrx: 0, hry: 0, hrz: 0, crx: 0, cry: 0, crz: 0, nrx: 0, nry: 0, nrz: 0, sh: 1, rope: 0, ropeX: 0, ropeY: 0, ropeZ: 0, open: 0, curl: 0, gR: 0, gRx: 0, gRy: 0, gRz: 0, wR: 0, wL: 0 };
for (const [n, a, b, c] of [['kL', 'thighL', 'shinL', 'footL'], ['kR', 'thighR', 'shinR', 'footR'], ['eL', 'uarmL', 'farmL', 'handL'], ['eR', 'uarmR', 'farmR', 'handR']]) { const p = pole(a, b, c); REST[n + 'x'] = p.x; REST[n + 'y'] = p.y; REST[n + 'z'] = p.z; }
for (const s of 'LR') { for (const k of 'xyz') { REST['f' + s + k] = J['foot' + s][k]; REST['a' + s + k] = J['hand' + s][k] - J['uarm' + s][k]; } REST['f' + s + 'p'] = 0; REST['f' + s + 'w'] = 0; REST['f' + s + 'r'] = 0; }
const KEYS = Object.keys(REST), P = o => ({ ...REST, ...o }), mix = (a, b, k, o = {}) => { for (const q of KEYS) o[q] = a[q] + (b[q] - a[q]) * k; return o; };
const G = -3.0934;                                               // ankle height when a sandal is flat on the floor
const free = { sh: 0, open: .15, aLx: .42, aLy: -.62, aLz: .34, eLx: .6, eLy: -.2, eLz: -.8 };
export const POSE = {
  stand: P({}),
  // weight low, sword arm still on the sheath, ready to go
  coil: P({ hy: -.82, hz: -.18, hrx: .62, crx: .42, nrx: .10, fLx: .46, fLy: G, fLz: -.52, fLp: .42, fLw: -.35, fRx: -.44, fRy: G, fRz: .42, fRw: -.05, kLx: .5, kLy: 0, kLz: 1, kRx: -.45, kRy: 0, kRz: 1, aRx: -.42, aRy: -.42, aRz: -.62, eRx: -.6, eRy: .3, eRz: -.6, curl: .4 }),
  push: P({ hy: .30, hz: .10, hrx: .30, crx: -.10, nrx: -.25, fLx: .22, fLy: G + .02, fLz: -.60, fLp: .95, fRx: -.24, fRy: G + .62, fRz: .10, fRp: .35, kRz: 1, kRx: -.2, kRy: 0, kLx: .1, kLy: 0, kLz: 1, aRx: -.46, aRy: -.30, aRz: .55, eRx: -.7, eRy: -.4, eRz: -.2, ...free, aLx: .50, aLy: .10, aLz: -.55, curl: -.2 }),
  tuck: P({ hrx: .55, crx: .62, nrx: .55, fLx: .34, fLy: -1.96, fLz: .50, fLp: .55, fRx: -.32, fRy: -1.84, fRz: .62, fRp: .45, kLx: .35, kLy: .6, kLz: 1, kRx: -.35, kRy: .6, kRz: 1, aRx: .05, aRy: -.50, aRz: .62, eRx: -.9, eRy: -.2, eRz: .1, sh: 0, open: 0, aLx: -.05, aLy: -.50, aLz: .62, eLx: .9, eLy: -.2, eLz: .1, curl: .5 }),
  sail: P({ hrx: .35, crx: -.25, nrx: -.30, fLx: .46, fLy: -2.42, fLz: -.72, fLp: .8, fRx: -.30, fRy: -2.30, fRz: .30, fRp: .5, kLx: .4, kLy: 0, kLz: 1, kRx: -.2, kRy: .3, kRz: 1, aRx: -.70, aRy: -.42, aRz: -.12, eRx: -.2, eRy: -1, eRz: -.4, ...free, aLx: .84, aLy: .16, aLz: -.06, eLx: .2, eLy: -1, eLz: -.4, curl: -.35, open: .5 }),
  dive: P({ hrx: 1.15, crx: .12, nrx: -.62, fLx: .26, fLy: -2.55, fLz: -.72, fLp: 1.0, fRx: -.26, fRy: -2.30, fRz: -1.0, fRp: 1.1, kLx: .2, kLy: -.2, kLz: 1, kRx: -.2, kRy: -.2, kRz: 1, aRx: -.62, aRy: -.45, aRz: -.45, eRx: -.6, eRy: .3, eRz: -.7, sh: 1, curl: .2 }),
  reach: P({ hrx: .10, crx: .30, nrx: .30, fLx: .36, fLy: -2.70, fLz: .34, fLp: -.25, fRx: -.36, fRy: -2.62, fRz: .52, fRp: -.25, kLx: .3, kLy: .2, kLz: 1, kRx: -.3, kRy: .2, kRz: 1, aRx: -.62, aRy: -.36, aRz: .40, eRx: -.6, eRy: -.6, eRz: -.3, ...free, aLx: .66, aLy: .20, aLz: .30, eLx: .6, eLy: -.6, eLz: -.3 }),
  land: P({ hy: -1.02, hz: -.12, hrx: .66, crx: .46, nrx: .05, fLx: .56, fLy: G, fLz: -.36, fLp: .35, fLw: -.2, fRx: -.50, fRy: G, fRz: .46, kLx: .7, kLy: 0, kLz: 1, kRx: -.55, kRy: 0, kRz: 1, gR: 1, gRx: -.34, gRy: FLOOR + .16, gRz: .92, eRx: -.8, eRy: .3, eRz: -.4, ...free, aLx: .62, aLy: .26, aLz: -.42, curl: .2 }),
  // low on the beam of the gate, one hand down between his feet, watching
  perch: P({ hy: -1.06, hz: -.16, hrx: .60, crx: .34, nrx: .02, nry: -.08, fLx: .62, fLy: G, fLz: .05, fLw: .12, fRx: -.60, fRy: G, fRz: .12, fRw: -.30, kLx: .85, kLy: .15, kLz: 1, kRx: -.80, kRy: .15, kRz: 1, gR: 1, gRx: -.06, gRy: FLOOR + .17, gRz: .32, eRx: -.7, eRy: 0, eRz: .6, wR: .5, curl: -.25 }),
  // one hand on the rope, everything else loose
  hang: P({ hx: -.16, hy: .0, hz: .04, hrx: -.10, hrz: -.13, crx: -.06, crz: -.16, cry: .18, nrx: .10, nry: -.16, nrz: .06, sh: 0, rope: 1, ropeX: .44, ropeY: .80, ropeZ: .16, eLx: 1, eLy: 0, eLz: -.25, fLx: .16, fLy: -3.18, fLz: -.24, fLp: .62, fRx: -.24, fRy: -2.62, fRz: .10, fRp: .55, kLx: .15, kLy: 0, kLz: 1, kRx: -.45, kRy: .2, kRz: 1, aRx: -.56, aRy: -.66, aRz: .10, eRx: -.5, eRy: 0, eRz: -.9, curl: -.35 }),
  // sitting on the edge of a sign as if he owns the city. The floor of this pose is the seat
  sit: P({ hy: -1.70, hz: -.30, hrx: -.16, crx: .30, cry: .10, nrx: .06, nry: -.10, nrz: .05, fLx: .34, fLy: -4.18, fLz: .56, fLp: .35, fRx: -.48, fRy: G, fRz: .42, fRw: -.12, kLx: .1, kLy: 0, kLz: 1, kRx: -.42, kRy: .3, kRz: 1, sh: 1, aRx: -.02, aRy: -.36, aRz: .72, eRx: -.9, eRy: -.35, eRz: -.1, wR: .7, curl: -.15 }),
  // wide and upright into the wind of the train
  wind: P({ hy: -.10, hrz: .03, hry: .16, crz: -.05, cry: -.14, crx: -.04, nrx: .04, nry: -.06, fLx: .58, fLy: G, fLz: -.24, fRx: -.46, fRy: G, fRz: .26, fRw: -.10, aRx: -.40, aRy: -.74, aRz: .14, eRx: -.7, eRy: .1, eRz: -.7, curl: -.3 }),
  still: P({ hy: -.03, hry: -.10, cry: .10, nrx: .05, nry: .05, fLx: .42, fRx: -.32, aRx: -.20, aRy: -.80, aRz: .30 })
};
const frame = (d, n, m = M4()) => { const y = d.clone().normalize(), x = n.clone().addScaledVector(y, -n.dot(y)).normalize(), z = V().crossVectors(x, y); return m.makeBasis(x, y, z); };
const about = (p, q) => M4().compose(p.clone().sub(p.clone().applyQuaternion(q)), q, V(1, 1, 1)), aa = (a, r) => Q4().setFromAxisAngle(a, r);
export class Body {
  constructor() {
    this.names = RIG.bones; this.bones = {}; this.list = this.names.map(n => { const b = new THREE.Bone(); b.name = n; b.matrixAutoUpdate = false; b.matrixWorldAutoUpdate = false; this.bones[n] = b; return b; });
    this.skel = new THREE.Skeleton(this.list, this.list.map(() => M4())); this.D = {}; this.root = M4(); this.pose = P({}); this.vel = {}; for (const k of KEYS) this.vel[k] = 0;
    this.chains = []; const [NC, NS] = RIG.chain; for (let c = 0; c < NC; c++) { const r = []; for (let j = 0; j < NS; j++) r.push(J[`sk${c}_${j}`]); r.push(TIP[`sk${c}_${NS}`]); this.chain(r, 'hips', j => `sk${c}_${j}`, 95, 8.5); }
    this.chain([J.cape0, J.cape1, J.cape2, J.cape2.clone().add(V(0, -.42, 0))], 'chest', j => `cape${j}`, 120, 10);
    this.lens = {}; for (const [k, a, b, c] of [['legL', 'thighL', 'shinL', 'footL'], ['legR', 'thighR', 'shinR', 'footR'], ['armL', 'uarmL', 'farmL', 'handL'], ['armR', 'uarmR', 'farmR', 'handR']]) { const l1 = rel(b, a).length(), l2 = rel(c, b).length(), n = V().crossVectors(rel(c, a), rel(b, a)).normalize(); this.lens[k] = { a, b, c, l1, l2, F1: frame(rel(b, a), n).invert(), F2: frame(rel(c, b), n).invert() }; }
    const pal = GA.clone(), side = V(0, 1, 0).cross(pal).normalize(); this.gripF = frame(pal, side).invert(); this.first = true;
  }
  chain(rest, on, name, k, c) { this.chains.push({ rest, on, name, k, c, x: rest.map(p => p.clone()), v: rest.map(() => V()), len: rest.slice(1).map((p, i) => p.distanceTo(rest[i])), keep: null }); }
  limb(key, S, W, pl) {                                          // two bones, one bend. S and W in root space
    const l = this.lens[key], d = W.clone().sub(S); let D = d.length(); const mx = (l.l1 + l.l2) * .9992; if (D > mx) { W = S.clone().addScaledVector(d, mx / D); D = mx; } d.normalize(); const x = (l.l1 * l.l1 - l.l2 * l.l2 + D * D) / (2 * D), h = pl.clone().addScaledVector(d, -pl.dot(d)).normalize(), E = S.clone().addScaledVector(d, x).addScaledVector(h, Math.sqrt(Math.max(0, l.l1 * l.l1 - x * x))), n = V().crossVectors(d, h).normalize();
    const R1 = frame(E.clone().sub(S), n).multiply(l.F1), R2 = frame(W.clone().sub(E), n).multiply(l.F2), at = (R, r, p) => { const o = r.clone().applyMatrix4(R); return R.setPosition(p.x - o.x, p.y - o.y, p.z - o.z); };
    return { up: at(R1, J[l.a], S), lo: at(R2, J[l.b], E), E, W };
  }
  solve(p, root) {                                               // pose + root -> every bone
    const D = this.D, hq = Q4().setFromEuler(E3(p.hrx, p.hry, p.hrz)), H = about(J.hips, hq); H.premultiply(M4().makeTranslation(p.hx, p.hy, p.hz)); D.hips = H;
    const cq = Q4().setFromEuler(E3(p.crx * .5, p.cry * .5, p.crz * .5)); D.spine = H.clone().multiply(about(J.spine, cq)); D.chest = D.spine.clone().multiply(about(J.chest, cq));
    const nk = J.neck.clone().applyMatrix4(D.chest), chQ = Q4().setFromRotationMatrix(D.chest), hdQ = Q4().setFromEuler(E3(p.nrx, p.nry, p.nrz)), nq = chQ.clone().slerp(hdQ, .5), put = (r, q, at) => M4().compose(at.clone().sub(r.clone().applyQuaternion(q)), q, V(1, 1, 1));
    D.neck = put(J.neck, nq, nk); D.head = put(J.head, hdQ, J.head.clone().applyMatrix4(D.neck));
    for (const s of 'LR') {
      const S = J['thigh' + s].clone().applyMatrix4(H), W = V(p[`f${s}x`], p[`f${s}y`], p[`f${s}z`]), l = this.limb('leg' + s, S, W, V(p[`k${s}x`], p[`k${s}y`], p[`k${s}z`])); D['thigh' + s] = l.up; D['shin' + s] = l.lo; D['foot' + s] = put(J['foot' + s], Q4().setFromEuler(E3(p[`f${s}p`], p[`f${s}w`], p[`f${s}r`])), l.W);
      const U = J['uarm' + s].clone().applyMatrix4(D.chest), T = J['uarm' + s].clone().add(V(p[`a${s}x`], p[`a${s}y`], p[`a${s}z`])).applyMatrix4(D.chest), pl = V(p[`e${s}x`], p[`e${s}y`], p[`e${s}z`]).applyQuaternion(chQ); let hq = null, hw = 0;
      if (s === 'R') T.lerp(V(p.gRx, p.gRy, p.gRz), clamp(p.gR));
      else { const k = clamp(p.sh), r = clamp(p.rope); if (k > 0) { T.lerp(J.handL.clone().applyMatrix4(H), k); pl.lerp(V(REST.eLx, REST.eLy, REST.eLz).applyQuaternion(Q4().setFromRotationMatrix(H)), k); hq = Q4().setFromRotationMatrix(H); hw = k; }
        if (r > 0) { const F = frame(V(0, 1, 0), V(1, 0, .25)).multiply(this.gripF), q = Q4().setFromRotationMatrix(F), off = J.handL.clone().sub(GRIP).applyQuaternion(q); T.lerp(V(p.ropeX, p.ropeY, p.ropeZ).add(off), r); hq = q; hw = r; } }
      const a = this.limb('arm' + s, U, T, pl); D['uarm' + s] = a.up; D['farm' + s] = a.lo; const fq = Q4().setFromRotationMatrix(a.lo), ax = V(1, 0, 0).applyQuaternion(fq); fq.premultiply(aa(ax, p['w' + s])); if (hq) fq.slerp(hq, clamp(hw)); D['hand' + s] = put(J['hand' + s], fq, a.W);
      for (let i = 0; i < 5; i++) { let M = D['hand' + s]; const g = s === 'L' ? -clamp(p.open) * (i === 4 ? .5 : .75) : p.curl * (i === 4 ? .35 : .55); for (let j = 0; j < 3; j++) { const n = `f${s}${i}${j}`; M = M.clone().multiply(about(J[n], aa(V(...RIG.axes[n]), g * (1 + .25 * j)))); D[n] = M; } }
    }
    const rq = Q4().setFromRotationMatrix(D.chest).invert().multiply(Q4().setFromRotationMatrix(D.uarmL)); D.sode = D.chest.clone().multiply(about(J.sode, Q4().slerp(rq, .40)));
    for (const n of this.names) if (D[n] && !n.startsWith('sk') && !n.startsWith('cape')) this.bones[n].matrixWorld.multiplyMatrices(root, D[n]);
    this.root.copy(root);
  }
  cloth(dt, gust = V()) {
    const rq = Q4().setFromRotationMatrix(this.root), up = V(0, 1, 0), yq = Q4().setFromEuler(E3(0, E3().setFromQuaternion(rq, 'YXZ').y, 0)), caps = []; for (const s of 'LR') caps.push([J['thigh' + s], J['shin' + s], 'thigh' + s, .20], [J['shin' + s], J['foot' + s], 'shin' + s, .18]);
    const cw = caps.map(([a, b, n, r]) => [a.clone().applyMatrix4(this.bones[n].matrixWorld), b.clone().applyMatrix4(this.bones[n].matrixWorld), r]), near = (p, a, b) => { const d = b.clone().sub(a), t = clamp(p.clone().sub(a).dot(d) / d.lengthSq()); return a.clone().addScaledVector(d, t); };
    for (const c of this.chains) { const B = this.bones[c.on].matrixWorld, bq = Q4().setFromRotationMatrix(B); if (!c.keep) c.keep = c.rest.map(p => caps.map(([a, b, , r]) => c.on === 'hips' ? Math.min(r, p.distanceTo(near(p, a, b)) * .98) : 0));
      const p0 = c.rest[0].clone().applyMatrix4(B), drift = dt > 0 ? p0.clone().sub(c.x[0]).multiplyScalar(.62 / dt).clampLength(0, 40) : V(), tg = c.rest.map(p => p.clone().applyMatrix4(B).lerp(p0.clone().add(p.clone().sub(c.rest[0]).applyQuaternion(yq)), .62)), jump = c.x[0].distanceTo(p0) > 14, n = dt > 0 && !this.first && !jump ? Math.max(1, Math.ceil(dt / .009)) : 0, h = n ? dt / n : 0, from = c.x[0].clone();
      if (!n && (this.first || jump || !dt)) { c.x.forEach((x, i) => { x.copy(tg[i]); c.v[i].set(0, 0, 0); }); this.fix(c, cw); }
      for (let q = 1; q <= n; q++) { c.x[0].lerpVectors(from, p0, q / n); for (let i = 1; i < c.x.length; i++) { const x = c.x[i], v = c.v[i], t = tg[i].clone().sub(p0).add(c.x[0]), old = x.clone(); v.addScaledVector(t.sub(x), c.k * h / (1 + .22 * i)).addScaledVector(gust, h * i * .5).lerp(drift, 1 - Math.exp(-c.c * h)); x.addScaledVector(v, h); this.fix(c, cw, i); v.copy(x).sub(old).divideScalar(h).clampLength(0, 60); } }
      for (let j = 0; j < c.x.length - 1; j++) { const a = c.rest[j + 1].clone().sub(c.rest[j]).normalize().applyQuaternion(bq), b = c.x[j + 1].clone().sub(c.x[j]).normalize(), q = Q4().setFromUnitVectors(a, b).multiply(bq); this.bones[c.name(j)].matrixWorld.compose(c.x[j].clone().sub(c.rest[j].clone().applyQuaternion(q)), q, V(1, 1, 1)); } }
    this.first = false;
  }
  fix(c, cw, only) { for (let i = only || 1; i < (only ? only + 1 : c.x.length); i++) { const x = c.x[i]; for (let k = 0; k < cw.length; k++) { const r = c.keep[i][k]; if (r <= 0) continue; const [a, b] = cw[k], d = b.clone().sub(a), t = clamp(x.clone().sub(a).dot(d) / d.lengthSq()), o = x.clone().sub(a.clone().addScaledVector(d, t)), l = o.length(); if (l < r && l > 1e-5) x.addScaledVector(o, (r - l) / l); } const p = c.x[i - 1], d = x.clone().sub(p), l = d.length() || 1; x.copy(p).addScaledVector(d, c.len[i - 1] / l); } }
  // follow a target pose the way a body does: quick, with a little overshoot
  toward(t, dt, w = 21, z = .82) { const n = Math.max(1, Math.ceil(dt / .008)), h = dt / n; for (let i = 0; i < n; i++) for (const k of KEYS) { const p = this.pose, v = this.vel; v[k] += (w * w * (t[k] - p[k]) - 2 * z * w * v[k]) * h; p[k] += v[k] * h; } }
  snap(t) { Object.assign(this.pose, t); for (const k of KEYS) this.vel[k] = 0; this.first = true; }
}
// ---- where he can be. pos is the root: his feet are FLOOR below it
export class Mover {
  constructor(body, places) { this.b = body; this.places = places; this.at = 0; this.want = 0; this.m = null; this.pos = places[0].pos.clone(); this.yaw = places[0].yaw; this.spin = 0; this.sw = 0; this.swv = 0; this.life = 0; this.ev = () => {}; this.air = 0; this.stretch = 1; }
  get busy() { return !!this.m; }
  go(i) { this.want = i; }
  jump(i) { const p = this.places[i]; this.at = this.want = i; this.m = null; this.pos.copy(p.pos); this.yaw = p.yaw; this.spin = 0; this.sw = 0; this.b.snap(POSE[p.pose]); }
  plan(i, j) { const A = this.places[i], B = this.places[j], d = B.pos.clone().sub(A.pos), dist = d.length(), flat = Math.hypot(d.x, d.z), drop = Math.max(0, -d.y), far = Math.abs(j - i) > 1, Ta = clamp(.78 + dist * .0155, .85, far ? 2.3 : 2.35), head = flat > 1 ? Math.atan2(d.x, d.z) : A.yaw, near = a => a + Math.PI * 2 * Math.round((this.yaw - a) / Math.PI / 2);
    this.ev('crouch', i, j); return { i, j, A, B, t: 0, dist, head: near(head), Ta, tc: A.pose === 'hang' ? .62 : .46, h: Math.max(drop / 4 + 1.2, 0) + 1.7 + flat * .05 + Math.max(0, d.y) * .12, flips: B.pose === 'hang' ? 1 : drop > 50 ? 1 : flat > 30 ? 2 : 1, dive: drop > 50 || flat > 60, from: { ...this.b.pose }, y0: this.yaw }; }
  update(t, dt, talk = 0) {
    const b = this.b; let tgt, w = 21, z = .82; if (!this.m && this.want !== this.at) { const step = Math.abs(this.want - this.at) > 1 ? this.want : this.at + Math.sign(this.want - this.at); this.m = this.plan(this.at, step); }
    if (this.m) { const m = this.m; m.t += dt * (this.want !== m.j ? 1.35 : 1); const { tc, Ta } = m, u = (m.t - tc) / Ta;
      if (u < 0) { const k = m.t / tc; tgt = POSE[m.A.pose === 'hang' ? 'hang' : 'coil']; if (m.A.pose === 'hang') { this.sw = Math.sin(k * Math.PI * 1.5) * .42 * (k < .67 ? -.6 : 1); this.air = 0; } else { this.yaw = L(m.y0, m.head, sm((k - .25) / .75)); this.air = 0; } if (k > .86 && m.A.pose !== 'hang') tgt = POSE.push; this.pos.copy(m.A.pos); }
      else if (u < 1) { if (!m.off) { m.off = 1; this.ev('leap', m.i, m.j, m); } const hang = m.B.pose === 'hang'; this.sw *= Math.exp(-dt * 7); this.air = 1; this.pos.lerpVectors(m.A.pos, m.B.pos, u); this.pos.y += 4 * m.h * u * (1 - u); this.yaw = L(m.head, m.yb ??= m.B.yaw + Math.PI * 2 * Math.round((m.head - m.B.yaw) / Math.PI / 2), sm(seg(u, m.dive ? .62 : .5, .93)));
        const fa = m.dive ? .05 : .10, fb = m.dive ? .40 : .74; this.spin = Math.PI * 2 * m.flips * sm(seg(u, fa, fb)); tgt = u < .10 ? POSE.push : u < fb - .10 ? POSE.tuck : m.dive && u < .80 ? POSE.dive : u < .80 && !m.dive ? POSE.sail : hang ? POSE.hang : POSE.reach; w = 15; z = .9; if (hang && u > .74) { w = 20; } }
      else { if (!m.hit) { m.hit = 1; this.spin = 0; this.air = 0; this.at = m.j; this.ev('land', m.i, m.j, m); if (m.B.pose === 'hang') { this.sw = 0; this.swv = 2.1; } } this.pos.copy(m.B.pos); this.yaw = m.yb ?? m.B.yaw; const k = m.t - tc - Ta, hold = m.dist > 80 ? 1.05 : .26; tgt = m.B.pose === 'hang' ? POSE.hang : m.B.pose === 'sit' ? POSE.sit : k < hold ? POSE.land : POSE[m.B.pose]; w = k < hold ? 24 : L(24, 9, sm(seg(k, hold, hold + .3))); z = k < hold ? .8 : 1; if (k > hold + (m.dist > 80 ? .7 : .35)) { this.m = null; this.yaw = m.B.yaw; } } }
    else { const p = this.places[this.at]; tgt = POSE[p.pose]; w = 9; z = 1; this.pos.copy(p.pos); this.yaw = p.yaw; this.spin = 0; this.air = 0; }
    // hanging: he swings under his own hand
    if (!this.m && this.places[this.at].pose === 'hang' || this.m?.hit && this.m.B.pose === 'hang') { this.swv += (-9.2 * this.sw - .62 * this.swv) * dt; this.sw += this.swv * dt; } else if (!this.m) this.sw = 0;
    // breath, weight, and a hand that talks when he does
    const l = this.life, q = this._q ??= {}; Object.assign(q, tgt); if (l > 0) { const c = this.m ? .3 : 1, hangs = this.places[this.at].pose === 'hang'; q.hy += l * c * (-.014 + .014 * Math.sin(t * 1.35)); q.crx += l * c * .022 * Math.sin(t * 1.35 + .6); q.crz += l * c * .018 * Math.sin(t * .47); q.hx += hangs ? 0 : l * c * .030 * Math.sin(t * .41); if (hangs && !this.m) { q.fLz += .10 * Math.sin(t * 1.1); q.fRz += .16 * Math.sin(t * .9 + 1); q.fRx += .05 * Math.sin(t * .7); }
      if (talk > .01 && !this.m && this.at !== 1) { const g = talk * l; q.aRz += g * (.26 + .10 * Math.sin(t * 2.3)); q.aRy += g * (.24 + .08 * Math.sin(t * 1.7 + 1)); q.aRx += g * .06 * Math.sin(t * 1.9); q.curl += g * (-.25 + .3 * Math.sin(t * 2.6)); q.wR += g * .3 * Math.sin(t * 2.1); } if (this.places[this.at].pose === 'sit' && !this.m) { q.fLz += .12 * Math.sin(t * .8); q.fLx += .03 * Math.sin(t * .6); } }
    if (dt > 0) b.toward(q, dt, w, z);
    return this.place(dt, t);
  }
  place(dt, t = 0) { const b = this.b, p = b.pose, hang = p.rope > .5, piv = hang ? V(p.ropeX, p.ropeY, p.ropeZ) : V(J.hips.x + p.hx, J.hips.y + p.hy, J.hips.z + p.hz), R = M4().makeRotationY(this.yaw).setPosition(this.pos); if (this.spin) R.multiply(about(piv, aa(V(1, 0, 0), this.spin))); if (this.sw) R.multiply(about(hang ? piv : V(p.ropeX, p.ropeY, p.ropeZ), Q4().setFromEuler(E3(this.sw, 0, this.sw * .35)))); b.solve(p, R); const gust = this.places[this.at].gust?.(t) || V(); b.cloth(dt, gust); this.hips = J.hips.clone().applyMatrix4(b.bones.hips.matrixWorld); this.chest = V(0, -.62, 0).applyMatrix4(b.bones.chest.matrixWorld); return R; }
}
