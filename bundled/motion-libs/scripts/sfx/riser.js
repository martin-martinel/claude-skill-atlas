// Tension riser that ends exactly at dur (put dur = time until the hit).
const osc = new Tone.FatOscillator({ type: "sawtooth", count: 3, spread: 30, frequency: 110 }).start(0).stop(dur);
const noise = new Tone.Noise("white").start(0).stop(dur);
const filter = new Tone.Filter({ type: "lowpass", frequency: 200, Q: 4 });
const nGain = new Tone.Gain(0.25);
const amp = new Tone.Gain(0);
osc.connect(filter); noise.connect(nGain); nGain.connect(filter);
filter.chain(amp, Tone.getDestination());
osc.frequency.exponentialRampToValueAtTime(880, dur);
filter.frequency.exponentialRampToValueAtTime(8000, dur);
amp.gain.setValueAtTime(0, 0);
amp.gain.linearRampToValueAtTime(0.5, dur * 0.98);
amp.gain.linearRampToValueAtTime(0, dur);
