// Bright resolve chime for a logo or end card. dur ~2.5.
const reverb = new Tone.Reverb({ decay: 3, wet: 0.4 });
await reverb.generate();
reverb.toDestination();
const poly = new Tone.PolySynth(Tone.FMSynth, { harmonicity: 3, modulationIndex: 6, envelope: { attack: 0.005, decay: 1.2, sustain: 0, release: 1 } }).connect(reverb);
poly.volume.value = -10;
["C5", "E5", "G5", "C6"].forEach((n, i) => poly.triggerAttackRelease(n, 0.8, i * 0.06));
