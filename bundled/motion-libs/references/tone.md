# Tone.js: synthesized sound effects

The renderer is `scripts/render-sfx.mjs`: it opens headless Chrome via puppeteer-core, runs your recipe inside `Tone.Offline`, and writes a 16-bit WAV (48 kHz stereo by default). Tone.js 14.7.77 is vendored in `scripts/vendor/` so it works offline.

```bash
node render-sfx.mjs <recipe.js> <out.wav> [--duration 2] [--rate 48000] [--channels 2] [--peak 0.89] [--seed 1]
```

It prints JSON with `peak`, `rawPeak`, `silent`. `silent: true` means the recipe never reached the output.

## Writing a recipe

A recipe is the body of `async (Tone, dur) => { ... }`. Schedule everything with explicit times between 0 and `dur`.

- Route to the output with `.toDestination()` or `Tone.getDestination()`. The `Tone.Destination` constant belongs to the live context and throws "different audio context" inside Offline.
- `await reverb.generate()` before using `Tone.Reverb`.
- Automate with `param.setValueAtTime / linearRampToValueAtTime / exponentialRampToValueAtTime` (exponential targets must be > 0).
- Noise and anything random use the seeded `Math.random`, so the same recipe + seed gives the identical file; change `--seed` for a variation.
- Don't fuss over levels: output is normalized to `--peak` (default 0.89 ≈ -1 dBFS). Set relative levels inside the recipe; mix levels in the video.

## Building blocks

- Whoosh: pink noise → bandpass sweeping 300 → 3,200 → 600 Hz, gain up to the peak then exponential fade, pan sweeping L→R.
- Riser: detuned saw `FatOscillator` + white noise through a lowpass sweeping up to 8 kHz, pitch ramp ×8, ends at `dur`. Set `--duration` to the time until the hit, and start the audio that many seconds before it.
- Impact: `MembraneSynth` on C1 (sub boom) + short white-noise crack, small reverb.
- Pop: sine blip with a fast upward pitch glide.
- Ticks: `MembraneSynth` clicks with ease-out spacing, last one higher.
- Chime: `PolySynth(FMSynth)` arpeggiated major chord into a long reverb.

## Placing them

Remotion: copy WAVs to `public/` and use `<Sequence from={frame}><Audio src={staticFile("x.wav")} volume={...}/></Sequence>`. HyperFrames: copy to `assets/` and add `<audio id="sfx-hit-1" class="clip" data-start="1.40" data-duration="1.5" src="assets/impact.wav">`. Keep SFX 6–12 dB under the voice; music ducks under the voice, not under SFX.
