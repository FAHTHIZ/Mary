# Voice pipeline (Kokoro TTS + humaniser)

This turns every line in `game/data/dialogue.json` into a WAV file in `game/assets/audio/vo/`, using **Kokoro-82M**, a free, open-source TTS model under the Apache 2.0 licence ([Kokoro voice list](https://huggingface.co/0x3/Kokoro-82M/raw/main/VOICES.md)). Kokoro ranks well among local open models for quality ([Local AI Zone](https://local-ai-zone.github.io/blog/local-voice-models-2026.html)), and it runs at about real time on a normal CPU, with no GPU needed.

Clean TTS sounds like a narrator, not a frightened man at 2 AM. So the output goes through a **humaniser** that adds the things real voices have.

## What it does to the voice

| Effect | What it is in a real voice | How it is made |
|---|---|---|
| Jitter | Tiny cycle-to-cycle pitch wobble. More with age and fear. | Pitch micro-modulation from low-passed noise |
| Shimmer | Tiny cycle-to-cycle loudness wobble | Amplitude micro-modulation |
| Tremor | A slow 4–7 Hz shake: age (Mary, Earl) or fear (Paul when shaken) | Slow pitch and loudness modulation with a drifting rate |
| Breathiness | Air leaking through the voice | Noise shaped by the voice's own spectrum (LPC) |
| Whisper | Voice with no vocal-fold tone | LPC resynthesis driven by noise |
| Breaths | Inhales, shaky inhales (broken into 3–5 catches), exhales | Filtered noise with throat-like resonances |
| Stutters and restarts | "It's-- it's me" | The broken word is synthesised, then cut off with a glottal stop |
| Pauses | Hesitation | Silence with ±12% random timing, so no two takes match |
| Roughness | Fast 30–150 Hz loudness flutter, the range human screams use for alarm | 70 Hz amplitude modulation (the Sweetheart and Kayla's borrowed voice) |
| Channel | Where you hear it from | Phone line, baby-monitor crosstalk with hiss and dropouts, microcassette with wow and flutter, small room, or close to the ear |

## Characters

Each character is a **blend of Kokoro style vectors** (so nobody sounds like a stock Kokoro voice), plus pitch, rate and humaniser settings. See `profiles.py`.

| Character | Base blend | Treatment |
|---|---|---|
| Paul | am_michael 60% + am_fenrir 40% | Three variants per line, chosen live by Nerve: steady, shaken (more jitter, 6.8 Hz fear tremor, audible breath), breaking (more again, shaky inhales) |
| Mary | af_heart + bf_emma | Slowed to 0.78, pitched down, 5.2 Hz age tremor, heavy breathiness. Four intonations of "Who's that?" |
| Tess | af_nicole + af_bella | Phone line for the live call, microcassette for the answering machine |
| Earl | am_adam + bm_george | Slowed, pitched down, tremor, through the baby-monitor crosstalk channel |
| The Sweetheart | **Paul's own blend** | Whispered, slowed, 70 Hz roughness, an octave-down shadow, close to the ear |
| Kayla (borrowed) | af_sky + af_heart | Pitched up, light roughness, close to the ear |
| Young Mary | af_heart + af_sky | Pitched up, fear tremor |

## Run it

```
pip install kokoro-onnx soundfile scipy numpy
# download kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx releases page
python tools/voice/generate.py --model kokoro-v1.0.onnx --voices voices-v1.0.bin
python tools/voice/generate.py ... --only mary_pain,paul_its_me   # just some lines
```

Edit a line in `game/data/dialogue.json`, rerun, and the WAV is replaced. `manifest.json` lists every file. Use `--seed` to get a different take of the same line.

## Honest limits

- **Kokoro has no elderly voices and no child voices.** Mary, Earl, Kayla and young Mary are approximations made with pitch, rate and tremor. Kokoro also has no emotion control or voice cloning ([Pinggy](https://pinggy.io/blog/best_open_source_self_hosted_text_to_speech_models/)), which is why the humaniser exists.
- **It has no non-verbal sounds** (crying, laughing, gasping). Breaths are synthesised here. Models such as Dia can generate non-verbals ([Modal](https://modal.com/blog/open-source-tts)), which is worth testing for the breaking variants.
- **It cannot sing Slovak.** The lullaby "Hajaj, búvaj" needs a real singer.
- **For the final game, record humans for the key lines:** Mary's four "Who's that?" intonations, "Palko," young Mary's scream, and Tess's call. These carry the whole game. The TTS files are placeholders that let us build, time and test every scene now, and they can be swapped file-for-file later because the names match.
- If you want cloned voices from consenting actors, open models with permissive licences exist for that; compare them before committing ([Cartesia overview](https://www.cartesia.ai/learn/open-source-tts)).

## December 2026: Praat shaping and recorded breaths (G-37)

- Pitch is no longer changed by resampling (which dragged the formants along and made the old
  and young voices sound like sped-up or slowed-down tape). Kokoro renders at the profile's
  speed, then `humanize.praat_shape` uses Praat (parselmouth) PSOLA: "Change gender" sets
  F0, vocal-tract length (`formant`) and melody range (`range`); a pitch-tier formula adds
  tremor (`tremor_st` at `tremor_hz`), question contours and pitch scatter (`jitter_st`).
- Breaths are cut from real CC0 recordings (BigSoundBank 2195, 1103, 1404, 1405, 1345) by
  `humanize.real_breath`, per `body` (male/female); children use `breath_rate` 1.25.
- New profile `kayla_teen` (Kayla at 15, the ENOUGH epilogue), selected per line with
  `"voice"` in dialogue.json.
- `generate.py --only` now merges into manifest.json instead of overwriting it.
- Measured median F0 after the pass: Paul 120 Hz (steady) to 140 Hz (breaking), Mary 166–187 Hz,
  Tess 190 Hz, Earl 124 Hz, young Mary 272 Hz, the Sweetheart 96 Hz flat (0.3 st spread).
