// Counter ticks: one click per step, accelerating. Set TICKS for how many.
// Useful under a number count-up. The last tick lands at dur - 0.05.
const TICKS = 18;
const s = new Tone.MembraneSynth({ pitchDecay: 0.005, octaves: 2, envelope: { attack: 0.001, decay: 0.03, sustain: 0 } }).toDestination();
s.volume.value = -8;
for (let i = 0; i < TICKS; i++) {
  const p = i / (TICKS - 1);
  const t = (1 - Math.pow(1 - p, 2)) * (dur - 0.05); // ease-out spacing: fast then slow
  s.triggerAttackRelease(i === TICKS - 1 ? "G5" : "C5", 0.02, t);
}
