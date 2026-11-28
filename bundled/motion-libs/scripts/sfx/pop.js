// Short bubbly UI pop. dur ~0.3.
const s = new Tone.Synth({ oscillator: { type: "sine" }, envelope: { attack: 0.002, decay: 0.12, sustain: 0, release: 0.05 } }).toDestination();
s.volume.value = -4;
s.triggerAttackRelease("A5", 0.08, 0);
s.frequency.setValueAtTime(Tone.Frequency("A5").toFrequency(), 0);
s.frequency.exponentialRampToValueAtTime(Tone.Frequency("E6").toFrequency(), 0.06);
