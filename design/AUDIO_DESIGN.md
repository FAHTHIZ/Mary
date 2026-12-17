# MARY: Audio Design Document

Sound is half of this game. It is the channel that reaches the player when they are not looking, and in *Mary* the threat lives exactly where the player is not looking.

Our principles come from the people who did it best. Yamaoka: "during a big scare I cut everything out, and maybe if nothing was happening at all there would be a lot of sound" ([FACT](https://www.factmag.com/2015/10/29/akira-yamaoka-silent-hill-soundtrack-interview/)). The Dead Space team: "jump scares & feints, aural contrast, judicial use of silence" ([OSV](https://www.originalsoundversion.com/dead-space-sound-design-in-space-no-one-can-hear-interns-scream-they-are-dead-interview/)). Alien: Isolation's mix was built around the player's stealth and the alien's threat ([Audio Media International](https://audiomediainternational.com/the-sound-of-alien-isolation/)).

---

## 1. Bus layout (VICTUS audio buses)

| Bus | Contents | Default level | Notes |
|---|---|---|---|
| `master` | Everything | 0 dB | Limiter at -1 dBTP. Never pumps; it catches only stingers. |
| `room` | Room tone, fridge, furnace, oxygen concentrator, radiator | -24 LUFS short-term | Ducked by the Presence value |
| `mary` | Mary's breath, voice, bed creaks | -20 LUFS | Never ducked. She is always audible. |
| `monitor` | Baby-monitor receiver output: band-limited copy of the `mary` bus plus crosstalk | -22 LUFS | 300–3400 Hz bandpass, 8-bit at 11 kHz bitcrush, hiss bed at -38 dBFS |
| `presence` | Sweetheart sounds, delayed footsteps, 19 Hz and 38 Hz | Driven by the Director | Binaural, HRTF |
| `score` | Four stems (below) | Driven by the Director | |
| `stinger` | One-shots | +12 to +18 dB above the preceding 2 s RMS | See §6 |
| `foley` | Player footsteps, hands, cloth, objects | -18 LUFS | |
| `ui` | Almost nothing | -30 LUFS | The game has no UI music. |

**Loudness target:** -23 LUFS integrated, with a **dynamic range of at least 30 LU** between the quietest stretch (early Stage II) and the stinger peaks. Horror is contrast. The startle comes from the volume differential with what came before ([Game_Dev research notes](https://github.com/parthalon025/Game_Dev/blob/main/2026-03-21-gamedev-72-horror-game-design.md)).

## 2. The four score stems

Dead Space drove a four-layer aleatoric score from fear emitters ([OSV](https://www.originalsoundversion.com/dead-space-sound-design-in-space-no-one-can-hear-interns-scream-they-are-dead-interview/)). Ours is tied to one family's sound world.

| Stem | Name | Material | Driven by |
|---|---|---|---|
| S1 | **Hum** | The oxygen concentrator's 60 Hz mains hum and its 120/180 Hz harmonics, pitched down a quarter-tone over the night. This sits under all other music. | Always on until the fuse blows at about 2:47; pitch follows the clock. When it stops, its absence is the loudest thing in the game. |
| S2 | **Choir** | One alto (Mary's parish choir part), singing the *Hajaj, búvaj* melody fragments a cappella, recorded dry, slowed 0.5×, and reversed in places | Tenderness metric (louder when the player cares) |
| S3 | **Strings** | A string quartet on extended techniques: sul ponticello tremolo, col legno battuto, behind-the-bridge, harmonics, quarter-tone clusters | Director tension |
| S4 | **Mill** | Recordings from a working slab yard: chain, horn, crane motor, water spray on hot steel. Sampled, granulated and tuned. | The Sweetheart's proximity |

### 2.1 Harmonic language

- **Home key: E minor (Aeolian),** the key of the lullaby as sung by Mary. The melody's natural range is B3 to E5.
- **The Sweetheart cluster: F#–G–G#**, three semitones, voiced in the viola and cello at F#3–G3–G#3. This is the classic horror semitone-cluster device. G against the home key's E minor makes the cluster sit over the third, so it is the lullaby's own chord rotting.
- **Penderecki voicing** for the climaxes in Stages IV and V: quarter-tone bands spread over a minor third, with entries staggered aleatorically over 4–8 s, in the manner of Penderecki's *Threnody for the Victims of Hiroshima*.
- **Mary's interval: the descending minor third** (G4→E4), the "Who's that?" contour. Any instrument that plays a falling minor third is quoting her. The score uses it as a leitmotif that the player hears without noticing it, and it is the same contour as her recurring utterance.
- **The Paul interval: the tritone** (E→A#). It is used exactly once before the 1943 reveal, at the end of Kayla's "Who's that, Daddy?" in Stage IV. After the reveal it is everywhere.

### 2.2 Tempo and pulse

- The score has no tempo. Stems are aleatoric beds.
- The **heartbeat** is diegetic and belongs to Paul, played on the `presence` bus at -30 dB at rest. Its BPM is the Director's tension mapped to 62–128 BPM. A rising heartbeat with rising pitch is the Alien: Isolation motion-tracker logic moved into the body.
- During Mary's apnoeas (Stage III onward) **the heartbeat stops too.** The player's own heartbeat audio follows her breathing. They will not consciously notice. They will feel it.

## 3. Fear emitters

In Dead Space, spheres of influence push the stems ([Game Informer](https://gameinformer.com/b/features/archive/2009/12/11/feature-noises-in-the-dark-exploring-the-sounds-of-dead-space)). Each emitter in *Mary* has a radius, a stem target and a weight. Examples:

| Emitter | Location | Radius | Pushes |
|---|---|---|---|
| `em_tub` | Bathroom | 4 m | S3 +0.4, S4 +0.2 |
| `em_mirror_hall` | Hall mirror | 2.5 m | S3 +0.3 (only while uncovered) |
| `em_bedside` | Mary's bed | 1.5 m | S2 +0.6, S3 -0.3 (the bedside is the safe room) |
| `em_cellar` | Cellar door | 6 m | S4 +0.7 |
| `em_sweetheart` | Moves with the Sweetheart | 5 m | S4 +1.0, room -12 dB |

The **bedside is the only space that soothes**, so caring for Mary is also relief. The design keeps the safe room and the place of greatest moral weight in the same spot.

## 4. The Presence channel (signature systems)

### 4.1 Delayed self-footsteps (the Blanke echo)

Every player footstep is played a second time from **behind the listener, 1.2 m away, 450–600 ms later** (randomised per step). It starts at -26 dB relative to the real step and rises to -14 dB by Stage IV, and rises a further 4 dB when Nerve is below 40. The surface match is exact: rug steps echo as rug, and wood as wood.

The source is a robot experiment. Touching participants' backs with a 500 ms delay relative to their own movement induced a "presence" behind them in about a third of healthy people ([Current Biology](https://www.cell.com/current-biology/fulltext/S0960-9822(14)01212-3), [New Scientist](https://www.newscientist.com/article/2011935-ever-felt-a-ghostly-presence-now-we-know-why/)).

**Rule:** the echo stops dead the instant the player turns more than 120°. Every time, from the first minute. The player is being taught, below awareness, that turning makes it stop. Once, in Stage IV, it does not stop.

### 4.2 Pressure (infrasound and its stand-ins)

- A 19 Hz sine on the `presence` bus, -18 dBFS, for subwoofer playback only. This is the Tandy frequency ([Guardian](https://www.theguardian.com/science/2003/oct/16/science.farout)).
- A 38 Hz sine (the 2nd harmonic), -24 dBFS, audible on decent headphones.
- **Room-tone amplitude modulation at 0.5–3 Hz, ±3 dB**, rising with proximity. It reads as "pressure in the ears."
- **Honesty rule:** the effect of infrasound is modest and not universal ([Munchrd](https://munchrd.com/why-can-infrasound-make-you-feel-dread)). No scare is allowed to depend on it.

### 4.3 Roughness

All Sweetheart vocals get amplitude modulation at 70 Hz (inside the 30–150 Hz "roughness" zone), a subharmonic at f0/2, and a 120 ms window at each vocal peak where the pitch is replaced by a chaotic glottal-pulse model. This is the nonlinear "alarm call" quality that horror scores share with animal distress calls ([Blumstein et al. 2010](https://royalsocietypublishing.org/doi/full/10.1098/rsbl.2010.0333)).

### 4.4 Binaural voices

Every voice that lives "inside" Paul's night (the Sweetheart, remembered Walter, Kayla-as-Sweetheart, young Mary in 1943) is captured on a **Neumann KU 100 dummy head**, with the performer moving around it. This is the Hellblade method, which treated the microphone "as if it were Senua" ([Game Developer](https://www.gamedeveloper.com/audio/how-ninja-theory-created-hellblade-ii-s-unsettling-soundscape)). Takes are deliberately unclean: performers move, breathe and kneel ([VICE](https://www.vice.com/en/article/playing-hellblade-senuas-sacrifice-with-newly-restored-hearing/)).

For "Who's that, Daddy?" the performer starts 3 m behind the head and ends **with her mouth 4 cm from the left ear.**

### 4.5 Shepard approach

Each time the Sweetheart moves closer, a Shepard-Risset glissando plays on S3: eight octave-spaced sine partials under a raised-cosine spectral envelope centred on 440 Hz, ascending at 1 semitone per 1.5 s, so it rises without end. The Shepard tone is the standard tool for a tension that rises without resolving.

## 5. The baby monitor

This is our version of the P.T. radio, and the device that carries most of the narrative.

- The **receiver** is in Paul's room; the **transmitter** is in Mary's. The model is a fictional "Gerry Sound-n-Care 900," Ch. A 49.830 MHz / Ch. B 49.890 MHz.
- **Signal path:** `mary` bus, then a 300–3400 Hz bandpass, then a soft clip, then an 11 kHz / 8-bit crush, then FM noise at -38 dBFS, then a "squelch" gate that cuts the hiss when the input is below -50 dB. Each cut is accompanied by a 12 ms click. Real squelch behaviour is the most frightening part: the hiss stops when the room goes silent, which means the player hears silence as an event.
- The **LED bar** (5 red LEDs) shows the level. It lights up for Mary's breath, and also for sounds in her room that Mary is not making.
- **Crosstalk:** Earl Pruitt's cordless calls on the same band, mixed through a different, harsher filter (500–3000 Hz with a heterodyne whistle at 1.2 kHz, slow-drifting). The crosstalk duplication is historically accurate ([New York Times, 1998](https://robwolf.net/wp-content/uploads/2020/12/op-ed_rwolf.pdf), [Washington Post](https://www.washingtonpost.com/archive/business/technology/1998/05/29/expand-your-chat-room/e1e87da9-ad4a-4860-b924-32d45fef3237/)).
- The **channel switch (A/B)** is player-operable. Channel B carries no Mary, only static, until Stage III, when it carries **Paul's own breathing**, from his room, which the player is not in.

## 6. Stingers

There are 13 stingers in the game. Each is used once. None is a generic "orchestral hit."

| ID | When | Content | Duration | Level |
|---|---|---|---|---|
| ST01 | Stage I | Radiator bang (real cast-iron radiator, struck with a hammer wrapped in leather) | 180 ms | +12 dB |
| ST02 | Stage II | Silence. All buses cut to -inf for 1.4 s when Mary's door is seen open in the mirror. | 1.4 s | -inf |
| ST03 | Stage II | Child's hand grip in the tub: wet skin squeak + wrist creak + porcelain thump | 400 ms | +14 dB |
| ST04 | Stage II | Wound reveal: none. Diegetic only (Mary's breath, tape peeling, cloth). The score drops out. | n/a | n/a |
| ST05 | Stage II | Answering-machine beep, then the window reflection. Beep at 1 kHz, from the machine, real level. | 300 ms | 0 dB |
| ST06 | Stage III | Mirror face swap: quarter-tone cluster sforzando, col legno, 8 strings | 700 ms | +16 dB |
| ST07 | about 2:40 | After Earl's bottle line: nothing. Earl's voice stops mid-word. | n/a | n/a |
| ST08 | Stage III | Paralysis onset: low-pass sweep from 20 kHz to 300 Hz over 2 s, plus tinnitus at 6.3 kHz (placeholder baked by `tools/synth_sfx.py` into `sfx/paralysis_onset.wav`, 8 s with a 52 bpm heartbeat) | 2 s | n/a |
| ST09 | about 2:47 | The fuse: a pop from the cellar through the floor, every hum in the house stops, then the mill horn, tuned to F#2, 3 s | 3 s | +10 dB |
| ST10 | about 2:52 | Shotgun via the monitor: bandlimited, distant, real 12-gauge at 40 m (unfiltered if the player is outside) | 1.1 s | +8 dB |
| ST11 | Stage IV | "Who's that, Daddy?" binaural, ear-close | 1.8 s | +18 dB |
| ST12 | Stage IV | Young Mary's scream: an untreated 12-year-old performer, recorded in a real fieldstone cellar | 2.5 s | +18 dB |
| ST13 | Stage V | Last breath: the rattle stops. Nothing replaces it. | n/a | n/a |

**Sync rule:** the visual and audio onset must land within 1 frame at 60 fps (16.7 ms). Even 100 ms of desync weakens the startle ([Game_Dev notes](https://github.com/parthalon025/Game_Dev/blob/main/2026-03-21-gamedev-72-horror-game-design.md)).

**Pre-roll rule:** for ST06 and ST11, a 400 ms sub-audible swell (38 Hz, rising 6 dB) begins **before** the visual. Stingers that precede the shock increase stress ([The Conversation](https://theconversation.com/what-makes-a-film-score-frightening-expert-explains-the-techniques-that-build-tension-and-make-us-jump-216121)).

## 7. Mary's voice

- The cast is a 60–70-year-old performer, ideally a native or heritage Slovak speaker, coached by a speech-language pathologist on global aphasia with a recurring utterance.
- **Four intonations of "Who's that?"** are recorded at 40 takes each:
  - **Recognition:** bright, rising, ending on a smile.
  - **Pain:** flat, clipped, repeated two to four times.
  - **Fear:** whispered, breath-forward, eyes off-axis.
  - **Question:** the real question, used only during the Hag sequence and in Stage V.
- **Breathing library:** normal; laboured; irregular breathing that slows, quickens and stops ([healthdirect](https://www.healthdirect.gov.au/healthcare-and-services/end-of-life-care/the-physical-process-of-dying)); terminal secretions ("death rattle," a wet gurgle ([Palliative Care Network of Wisconsin](https://www.mypcnow.org/fast-fact/death-rattle-and-oral-secretions/))); final breath. We record with hospice nurse consultation; the sounds must be accurate enough that bereaved players recognise them. Content advisory required.
- **The word "Palko"**: one take is used in the game. It is recorded last, after the performer has played through the whole story.

## 8. The house as instrument

| Object | Source recording | Behaviour |
|---|---|---|
| Oxygen concentrator | Real Invacare-style concentrator | 60 Hz hum + 3.0 s exhale sigh. Stops dead when the fuse blows (ST09). The backup cylinder has no hum, only a faint hiss at the cannula. |
| Furnace | 1950s gravity furnace in a real cellar | Kicks on about every 12 minutes (a real thermostat cycle), with a low whump and the ductwork ticking as it expands. It dies with the power at 2:47, and the house starts to cool audibly: ticks in the walls. |
| Radiator | Cast iron | Knocks on a Poisson process (λ = 1 per 90 s), and once on purpose (ST01). |
| Floorboards | Fir boards over joists | Each of the 23 hallway boards has its own creak pitch. Board 17 is the one Paul learned to skip as a boy. The Sweetheart always steps on it. |
| Stairs | 14 oak treads | Always 14 tread sounds when Paul climbs. The delayed echo, from Stage II on, has 14 too, so when it lands on the landing a beat after he does, it is exactly where something following him would be. |
| Fridge | 1979 Kelvinator | Compressor at 120 Hz with a 2 Hz beat against the concentrator |
| Ceiling light | Glass dome, one dead bulb | The live bulb's filament sings at 120 Hz. It dims 10% when the Sweetheart is within 3 m. |

## 9. Silence

Silence is designed, never empty.

- **True silence** (all buses at -inf) is used exactly three times: ST02, the 1.4 s after ST12 (the scream), and after ST13.
- **Near silence** means only the concentrator and room tone at -40 LUFS. It is used for whole stretches of early Stage II, the dressing change, and Stage V.
- **Reverse silence**, per Yamaoka: loud music in an empty hallway. After the fuse blows in Stage IV, the hallway plays the Mill stem at full level with nothing in it ([FACT](https://www.factmag.com/2015/10/29/akira-yamaoka-silent-hill-soundtrack-interview/)).

## 10. Mix states (driven by the Director)

Alien: Isolation's mix responds to Stealth and Threat ([Audio Media International](https://audiomediainternational.com/the-sound-of-alien-isolation/)). Ours:

| State | Room | Mary | Presence | S1 | S2 | S3 | S4 | Heartbeat |
|---|---|---|---|---|---|---|---|---|
| CALM | 0 | 0 | -inf | 0 | -12 | -inf | -inf | 62 BPM, -36 dB |
| UNEASE | 0 | 0 | -24 | 0 | -18 | -18 | -inf | 74 BPM |
| DREAD | -6 | 0 | -14 | -3 | -inf | -8 | -12 | 92 BPM |
| PRESENCE | -12 | +2 | -6 | -6 | -inf | -4 | -4 | 110 BPM |
| SHOCK | duck -18 | 0 | stinger | -inf | -inf | -inf | -inf | 128 BPM, then decays |
| RELIEF | +2 | +3 | -inf | 0 | -6 | -inf | -inf | decays to 70 BPM over 20 s |

Values are dB relative to the bus default. Crossfades last 4 s, except SHOCK, which is instant, and RELIEF, which takes 8 s.

## 11. Recording shopping list

1. A Neumann KU 100 session: 2 days, 4 performers.
2. A string quartet session: 1 day, with extended techniques.
3. A fieldstone cellar IR plus ambience (northwest Indiana or similar).
4. Slab yard and mill: horn, chain, crane, spray (contact mics plus a stereo pair).
5. A 1990s analogue baby monitor and a 49 MHz cordless phone, to record real crosstalk and squelch behaviour.
6. A claw-foot tub: water, knocks from beneath (a hydrophone inside the tub, and a contact mic on the porcelain).
7. Mary's voice session: 2 days, with SLP and hospice consultation.
8. A child performer for Kayla's line, with a guardian present and the content described in age-appropriate terms. She records a "game" of whispering, never the context.
