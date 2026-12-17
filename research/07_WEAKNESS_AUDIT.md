# 07. Weakness Audit and Second Redesign

**Evil Banana. Internal.** December 2026. This pass reads the whole repository as a hostile reviewer would, researches the areas earlier studies did not cover (player profiling, pacing state machines, house-as-puzzle structure, theme-bearing monsters, perspective tricks, binaural rendering), and turns each finding into a concrete change. Earlier studies: `00`–`02` (fear science, teardowns), `05` (the measured scariest games), `06` (immersive sims, deduction, database narrative, originality audit).

---

## 1. What already works (keep)

- **One real-time night, no loops.** Distinct from P.T.'s corridor and Exit 8's loop, and it makes Mary's body the clock.
- **Light makes doors.** A physical rule players already know from life (night windows become mirrors). It turns the care verbs into risk without any script.
- **Behind is the only place it can be.** Grounded in Blanke's felt-presence research and enforced by the anchor logic in `sweetheart.luau`.
- **The comfort kit is the choice (ENOUGH).** The darkest act grows out of a practised verb, not a prop.
- **Nerve read through the body.** Avoids the opaque meter that sank Visage's sanity system.

## 2. Weaknesses found

| # | Weakness | Why it matters | Evidence |
|---|---|---|---|
| W1 | **No stakes when the Sweetheart reaches Paul.** It has "no kill animation and no death state" (`GAME_DESIGN.md §7`). | A threat that can never cost anything stops being frightening once players notice. Frictional found exactly this when SOMA's monsters were pacified: they had to stay "dangerous if you push your luck" to keep the world hostile ([Game Developer](https://www.gamedeveloper.com/design/how-frictional-pacified-i-soma-i-s-monsters-without-sacrificing-the-scary)). | Design gap |
| W2 | **The Director is a single smoothed number.** `director.luau` lerps `tension` toward a target and spaces sounds by it. | Without explicit phases, peaks blur into a constant drone and relief never lands. Valve's pacing works because it is a four-state machine: Build Up, Sustain Peak (3–5 s), Peak Fade (wait for a natural break), Relax (30–45 s) ([Booth, The AI Systems of Left 4 Dead](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)). | Code |
| W3 | **The hidden metrics only change the ending.** | Players never feel watched during play, so the verdict at 3:10 feels arbitrary. Shattered Memories' profile changes characters, places, monsters, audio and lighting *during* play, and is built from what players look at, not from the questionnaire ([Siliconera interview with Tomm Hulett](https://www.siliconera.com/our-silent-hill-shattered-memories-interview-delves-into-the-games-psyche/); [Nintendo Life interview with Sam Barlow](https://www.nintendolife.com/news/2010/01/interview_climax_silent_hill_shattered_memories)). | Design gap |
| W4 | **The house has no spatial progression.** Every room is open at 1:58. | The player has nothing to learn about the layout and no reason to cross the house at the worst moment. Resident Evil's mansion works by "recursive unlocking": items and puzzles are staged in hot spots, and each key reopens earlier territory with raised stakes ([Pruett's analysis](https://horror.dreamdawn.com/?p=81213); [IGN](https://www.ign.com/articles/the-speedrun-spiral-at-the-heart-of-resident-evils-spencer-mansion)). | Design gap |
| W5 | **One threat with one rule all night.** | Once a rule is learned, dread decays into a chore. SOMA gives each creature a different rule (eye contact, speed, sound) and shows each only a few times "so you are never given enough time to fully figure them out" ([PlayStation Blog, Thomas Grip](https://blog.playstation.com/2015/09/10/5-ways-the-creatures-stay-creepy-in-soma-on-ps4/)). | Design gap |
| W6 | **Darkness is binary.** Lux below 1 is "dark" and the rest is "lit". | Darkwood's lesson is that showing static scenery while hiding only what moves makes the player constantly aware of what they cannot see ([Epic Games Store feature](https://store.epicgames.com/en-US/news/darkwood-is-a-horror-masterpiece-viewed-from-an-atypical-perspective)). We already have the "behind" rule; we should show the *consequences* of movement (a door swinging, a towel on the floor) without the mover. | Design |
| W7 | **No accessible way to experience the story without the fear.** | SOMA's community made a "Wuss Mod", and Frictional shipped Safe Mode: threats still attack if provoked, but never kill ([Frictional, Ian Thomas Q&A](https://frictionalgames.com/2018-02-qa-with-frictional-writer-ian-thomas/)). Our subject (caring for a dying parent) will draw players who want the story, not the scares. | Design gap |
| W8 | **The engine cannot render the game's core rule.** VICTUS has planar reflections only for horizontal water (ADR-0260), no render layers, no per-source audio filters and no binaural voice. | The Sweetheart is "only ever seen in glass". Without arbitrary-plane mirrors the core mechanic is impossible. | `VICTUS/engine/render` |
| W9 | **Over-specified monster.** The bible describes the Sweetheart's coat, height and history in detail. | "The more you show things like your monsters, the less scary they become" and "there is danger in over-specifying" (Ian Thomas, same Q&A). | Story |

## 3. Changes

### C1. Lost minutes (fixes W1)

When the Sweetheart's anchor distance reaches 0.4 m (it has caught up), **it takes time.** The screen does not fade; it **cuts**, the only hard cut in the game. Paul is standing somewhere else in the house, facing a reflective surface, and the clock has jumped 90–240 s. Mary was alone for those minutes, and the world shows it (an apnoea he missed, the monitor's LED bar still lit, a towel he did not move).

- It is the only "damage" in the game, and it costs exactly what the game is about: time with her.
- It is grounded: severe sleep deprivation produces microsleeps and dissociative gaps (Paul is 41 hours awake at 1:58).
- It is honest with the single-take rule: the game never cuts, *except when it is taken from you.*
- Cap: one per Stage, and never inside a scripted beat. The total lost time is a hidden metric (`lost_seconds`) that the ending reads (ALONE becomes more likely).
- Safe Mode (C7) disables it.

### C2. The Director as a pacing state machine (fixes W2)

Replace the smoothed `tension` target with Valve's four states, adapted to a single player and to the menace gauge from Alien: Isolation (`06_GENRE_STUDY.md §5`):

| State | Enter when | Allowed | Leave when |
|---|---|---|---|
| **BUILD** | Start, or RELAX ends | Ambient pool: fake-outs, real sounds, anomalies; the Sweetheart may go frontstage | `tension ≥ 0.75` |
| **PEAK** | From BUILD | Everything continues for 3–5 s | Timer |
| **FADE** | From PEAK | No new events; wait for a natural break (Paul stationary or at the bedside, no frontstage) | `tension < 0.55` and a natural break |
| **RELAX** | From FADE | Only real, explainable sounds; Sweetheart backstage | 30–45 s (longer in Stages I–II) |

`tension` itself becomes an event-driven value (it jumps on witnessed events and decays only when nothing is engaging Paul), which is how Survivor Intensity works. Story beats (S events) ignore the state machine, as before.

### C3. The house watches what you look at (fixes W3)

A **regard profile** accumulates seconds of gaze on tagged objects, in four channels:

| Channel | Objects | What it changes during the night |
|---|---|---|
| **Her** | Mary's face, her hands, her photographs | Mary's gaze settles on Paul more often; the Strange Face becomes young Mary at 90 s |
| **Him** | Walter's chair, his union card, the bottles in the pantry | Paul's reflection takes Walter's features sooner (§6.2 at 45 s, not 60 s) |
| **Glass** | Mirrors, windows, the TV | The Sweetheart's anchor distance shrinks by up to 0.3 m |
| **Away** | The front door, the phone, the street | The monitor carries more of Earl; Tess's messages play first |

Rules: the profile changes *what you see*, never *what you can do*. Single looks do nothing; only patterns count, as in Shattered Memories. The game never reveals the profile.

### C4. The house opens like a spiral (fixes W4)

Three locked spaces, each opened by an object found elsewhere, each reopening an earlier part of the house with higher stakes:

1. **The linen closet** (hat boxes, the hand mirror, the towels' rules). Locked with Mary's own padlock since 1984; the key is on the ribbon around her wrist. Taking it means holding her hand (§5.5) and untying it, back to the hallway.
2. **The cellar** (fuse box, Walter's notebook, the 1943 stairs). The door is stuck; the claw hammer is in the porch toolbox, outside in the cold. The cellar is the only place with no glass at all, so it is safe from the Sweetheart and fatal to care: it is two storeys from her.
3. **Paul's childhood bedroom** (the bathtub story). Taped shut by Tess in 1984; the tape is opened with the kitchen scissors. Inside is the only full-length mirror in the house.

Hot spots: every object needed for a space is within one room of the space it opens, except the one that matters (the wrist key), which is on Mary. This is the recursive unlock folded into care.

### C5. A second rule after the fuse (fixes W5)

After the fuse blows at about 2:47, the house is dark and the windows stop being doors. **The rule changes once, and the game does not announce it**: with no reflections left, the Sweetheart is drawn to **sound**. Footsteps above 0.8 m/s, a dropped object, Paul's voice and the hurry key all pull its anchor closer; holding breath and standing still push it away. The player who has mastered light must now learn silence, in the dark, in the last twenty minutes. The monitor (which hears sound) becomes the radar.

### C6. Show the consequence, never the mover (fixes W6 and W9)

- Doors swing to their stops behind Paul with the real hinge sound. Towels lie on the floor. The hallway photo order changes. None of it is ever animated in view.
- The Sweetheart is **never fully described in the bible again.** It is a tall shape in a coat in a reflection, and that is all any document may say. Its face is never modelled; the mesh ends above the collar in a smooth cap that the reflection resolution cannot resolve.

### C7. Vigil mode (fixes W7)

A menu option, chosen before the night: the Sweetheart cannot take minutes (C1), the fourth-wall events are off, and stingers are softer. Nothing else changes; the story and endings are identical. Players are told plainly what it changes.

### C8. Engine work to make all of it real (fixes W8)

Every engine gap is implemented in VICTUS, generalising existing systems instead of adding parallel ones:

| Engine item | Built on | Used by |
|---|---|---|
| Mirror component: planar reflection on any plane, several per frame | ADR-0260 planar water reflection | Mirrors, windows, hand mirror |
| Render layers: reflection-only and main-only meshes | The renderer's per-draw visibility | The Sweetheart |
| Peripheral visibility per material | Surface shader parameters | The Hag sequence |
| Per-source audio filters (band-pass, low-pass, distortion) | miniaudio node graph behind `audio::` | Baby monitor, phone line |
| Binaural near-field voice (ITD, ILD, head shadow) | The same per-source filter chain | "Who's that, Daddy?" at the ear |
| Optional microphone with voice activity detection | SDL3 audio capture | VIGIL ending, spoken answer |

## 4. Binaural voice: the model we will implement

Full HRTF convolution needs measured data and a convolution engine. For one effect (a voice centimetres from one ear) a **spherical head model** is enough and is what the 3D Tune-In Toolkit uses for near-field correction ([PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0211899)):

- **ITD:** Woodworth's formula, `ITD = (a / c) (θ + sin θ)` for head radius `a ≈ 0.0875 m` and `c = 343 m/s`, at most about 0.66 ms. Implemented as a fractional delay on the far ear.
- **ILD and head shadow:** high frequencies are shadowed on the far side and the near ear is boosted as distance shrinks. Near-field ILD at 12 cm to the side reaches about 24 dB versus about 6 dB in far-field approximations ([NekoSpace Binaural notes](https://dev.to/charmpic/building-a-binaural-vst-and-why-i-couldnt-get-elevation-right-1361)); Meta describes the same near-field effect as larger ILD plus a subtle bass boost ([Meta developer blog](https://developers.meta.com/vr/blog/near-field-3d-audio-explained/)). Implemented as a one-pole high-shelf (low-pass) on the far ear whose cutoff falls with the shadow angle, and a level boost on the near ear that grows as `1/r`.
- **Content rule for VO:** the ILD cue lives above about 1.5 kHz, so the whispered lines must keep breath noise and sibilance (no de-essing) or the effect collapses to a pan.

## 5. Updated mechanic list

| Mechanic | Status |
|---|---|
| Light makes doors | Kept, now physically rendered (C8) |
| Behind is the only place it can be | Kept |
| Her eyes are the radar | Kept |
| The house remembers what moved | Kept, strengthened by C6 |
| Knowledge, not keys | Kept, plus three physical locks (C4) |
| Care is the clock | Kept |
| The comfort kit is the choice | Kept |
| **Lost minutes** | New (C1) |
| **Four-state Director** | New (C2) |
| **Regard profile** | New (C3) |
| **Silence after the fuse** | New (C5) |
| **Vigil mode** | New (C7) |
