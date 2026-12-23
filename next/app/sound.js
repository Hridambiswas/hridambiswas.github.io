// Everything is synthesised here. No audio files.
let ac, out, hiss, hg, bp, room, on = false;
function start() { ac = new AudioContext(); out = ac.createGain(); out.gain.value = 0; const cp = ac.createDynamicsCompressor(); out.connect(cp).connect(ac.destination);
  const n = ac.sampleRate * 2, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
  const ir = ac.createBuffer(2, ac.sampleRate * 3.2, ac.sampleRate); for (let c = 0; c < 2; c++) { const a = ir.getChannelData(c); for (let i = 0; i < a.length; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / a.length) ** 3.4; } room = ac.createConvolver(); room.buffer = ir; const rg = ac.createGain(); rg.gain.value = .5; room.connect(rg).connect(out);
  hiss = ac.createBufferSource(); hiss.buffer = b; hiss.loop = true; bp = ac.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 3800; bp.Q.value = 5; hg = ac.createGain(); hg.gain.value = 0; hiss.connect(bp).connect(hg); hg.connect(out); hg.connect(room); hiss.start();
  const w = ac.createBufferSource(); w.buffer = b; w.loop = true; const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 170; const wg = ac.createGain(); wg.gain.value = .16; const lfo = ac.createOscillator(), lg = ac.createGain(); lfo.frequency.value = .11; lg.gain.value = .07; lfo.connect(lg).connect(wg.gain); lfo.start(); w.connect(lp).connect(wg).connect(out); w.start(); }
const ping = (f, g, len, at = 0) => { const o = ac.createOscillator(), a = ac.createGain(), t = ac.currentTime + at; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .002); a.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(a); a.connect(out); a.connect(room); o.start(t); o.stop(t + len); };
export const sound = {
  toggle() { if (!ac) start(); ac.resume(); on = !on; out.gain.setTargetAtTime(on ? .9 : 0, ac.currentTime, .15); return on; },
  slide(v) { if (!on) return; hg.gain.setTargetAtTime(Math.min(v * .5, .10), ac.currentTime, .08); bp.frequency.setTargetAtTime(2600 + v * 16000 + Math.random() * 500, ac.currentTime, .06); },
  click() { if (!on) return; hg.gain.setTargetAtTime(0, ac.currentTime, .01); ping(95, .8, .22); ping(1480, .22, .09); [2130, 3370, 5210, 7480].forEach((f, i) => ping(f, .10 / (i + 1), 2.2 - i * .35, .004)); }
};
