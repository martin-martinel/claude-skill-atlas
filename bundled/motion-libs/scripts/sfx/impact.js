// Sub boom + noise crack. Hit is at t=0; dur ~1.2 for the tail.
const reverb = new Tone.Reverb({ decay: 1.6, wet: 0.25 });
await reverb.generate();
reverb.toDestination();
const kick = new Tone.MembraneSynth({ pitchDecay: 0.08, octaves: 6, envelope: { attack: 0.001, decay: 0.6, sustain: 0, release: 0.4 } }).connect(reverb);
kick.volume.value = -2;
kick.triggerAttackRelease("C1", 0.5, 0);
const crack = new Tone.NoiseSynth({ noise: { type: "white" }, envelope: { attack: 0.001, decay: 0.12, sustain: 0 } }).connect(reverb);
crack.volume.value = -10;
crack.triggerAttackRelease(0.12, 0);
