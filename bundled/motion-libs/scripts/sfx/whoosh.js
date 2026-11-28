// Filtered-noise whoosh. Peaks at ~40% of dur. Good for slides, wipes, camera moves.
const noise = new Tone.Noise("pink").start(0).stop(dur);
const filter = new Tone.Filter({ type: "bandpass", Q: 1.2, frequency: 300 });
const amp = new Tone.Gain(0);
const pan = new Tone.Panner(-0.6);
noise.chain(filter, amp, pan, Tone.getDestination());
const peak = dur * 0.4;
filter.frequency.setValueAtTime(300, 0);
filter.frequency.exponentialRampToValueAtTime(3200, peak);
filter.frequency.exponentialRampToValueAtTime(600, dur);
amp.gain.setValueAtTime(0, 0);
amp.gain.linearRampToValueAtTime(0.9, peak);
amp.gain.exponentialRampToValueAtTime(0.001, dur);
pan.pan.linearRampToValueAtTime(0.6, dur);
