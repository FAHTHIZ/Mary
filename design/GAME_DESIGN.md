# MARY: Game Design Document

Evil Banana. Engine: VICTUS. Target: PC, first-person, 90–150 minutes, single sitting.

This document defines the systems. The story lives in `story/STORY_BIBLE.md`, sound in `design/AUDIO_DESIGN.md`, and every individual scare in `design/JUMPSCARE_CATALOGUE.md`.

---

## 1. Pillars

1. **The threat is always behind you.** The Sweetheart only ever stands behind the person who is looking. The camera is the player's eyes, so "behind" is the one place the player cannot see. Every system serves that rule.
2. **Care is the gameplay.** Morphine, turning, mouth swabs, holding a hand. Neglect is allowed, and it is punished in flesh (the wound), not in score.
3. **Uncertainty over shock.** Stress peaks when the player cannot predict an outcome, not when the outcome is bad ([de Berker et al., Nature Communications 2016](https://www.nature.com/articles/ncomms10996)). The Director's job is to hold the player at maximum uncertainty.
4. **Every loop changes one or two things.** This is P.T.'s grammar ([speedrun.com loop list](https://www.speedrun.com/de-DE/shpt/forums/5uuvc)), with one addition: every loop carries a care task.
5. **No UI.** No health bar, no objective marker, no crosshair except a 2 px dot that appears only near interactables. Notes are physical paper.

## 2. Controls

| Action | KB/M | Pad | Notes |
|---|---|---|---|
| Move | WASD | L-stick | Walk 1.1 m/s. There is no run. Hold Shift for a "hurry" at 1.6 m/s that doubles footstep volume. |
| Look | Mouse | R-stick | Head-bob 1.5 cm. |
| Interact | E / LMB | A | Context: pick up, open, give, turn, swab |
| Hold | RMB (hold) | LT (hold) | Hold Mary's hand, hold the pillow, hold breath |
| Speak | V (hold) | RB (hold) | Paul says "It's me, Mom" (or, with the mic enabled, the player's voice) |
| Flashlight | F | Y | 1998 Eveready, 3 lux at 1 m, flickers on low battery. **It cannot be used in mirrors** (see §6). |
| Look back | Q (tap) | L-stick click | A fast 180° turn over 0.35 s |

## 3. The Director (menace gauge)

An adaptive tension controller, in the line of Left 4 Dead's AI Director and Alien: Isolation's two-layer menace system ([Game Developer](https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation)).

### 3.1 State

- `tension` ∈ [0, 1]: the estimated fear of the player now.
- `uncertainty` ∈ [0, 1]: how unpredictable the next 30 s are from the player's point of view. **The target is 0.5 ± 0.15.**
- `last_scare_t`, `last_fake_t`, `scare_debt`: timers and counters.

### 3.2 Inputs (per frame)

| Signal | Weight | Meaning |
|---|---|---|
| Look-back rate (turns over 120° per minute) | +0.25 | The player is checking behind them, so they are scared. |
| Speed variance | +0.10 | Stop-start movement |
| Time in darkness (< 1 lux) | +0.10 | |
| Time stationary facing a wall or a corner | +0.15 | Hiding behaviour |
| Time at the bedside | -0.20 | The bedside is the safe room. |
| Time since last scare | -0.02/s | Decay |

### 3.3 Policy

1. If `tension` is above 0.8 for more than 20 s, the Director **must** release. It schedules a RELIEF window of 30–60 s in which no scare can fire.
2. If `tension` is below 0.3 for more than 90 s, it fires the next eligible **fake-out**, never a real scare. A long quiet is ended by something that turns out to be nothing.
3. A real scare may fire only if `tension` is between 0.45 and 0.75 and at least 120 s have passed since the last real scare.
4. **Ratio rule:** the game aims for 3 fake-outs per real scare across the run. "Fake out more than you scare" ([A+ Games](https://dev.to/aplusgamesstudio/how-to-make-a-horror-game-design-techniques-that-work-25jd)); dummy scares let the real one land ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)).
5. **Uncertainty steering:** if the player has seen the same type of event (for example, a mirror event) twice in a row, `uncertainty` drops and the Director biases toward a different channel next time.

### 3.4 Scripted beats override the Director

Story beats (loop-defining events, marked **S** in the catalogue) always fire. The Director governs only the **ambient pool** (marked **A**).

## 4. Hidden metrics

There are no numbers on screen. All four metrics are saved per loop and drive endings, wound staging and dialogue variation.

| Metric | Range | Up when | Down when |
|---|---|---|---|
| **Tenderness** | 0–100 | Give morphine when she is in pain (+6). Turn her on schedule (+5). Swab her mouth (+3). Hold her hand (+1 per 5 s, max +12 per loop). Speak to her (+2, max 3 per loop). Hum or sing with the mic (+1 per 5 s). | Ignore pain intonation for over 60 s (-4). Leave the room while she says "Who's that?" (-2). |
| **Neglect** | 0–100 | Missed turn window (+15). Morphine refused or overdosed (+10). Leaving her mouth dry for 2 loops (+5). | Never decreases. The body remembers. |
| **Gaze** | 0–100 | Each second spent looking at a mirror or a reflective surface under 3 lux (+0.5). Staying for the full Strange Face sequence (+25). Looking at the Sweetheart in any reflection (+10). | Looking at Mary's face for more than 3 s (-1 per second, minimum 0). |
| **Answer** | enum | Set in Loop 11: `NONE`, `SILENT`, `FLED`, `SPOKE_NAME` | |

## 5. Care verbs

### 5.1 Morphine

- The bottle is oral morphine concentrate, 20 mg/mL. The dropper has marks at 0.25 and 0.5 mL. Hospice notes specify the dose.
- **Interaction:** pick up the dropper, hold Interact to draw (the fill rises in real time, 0.05 mL per 0.4 s), then give under the tongue.
- **Correct:** 0.25 mL when the pain intonation is heard. Mary's breath slows over 40 s.
- **Overdose (≥ 0.75 mL in one loop):** her breathing slows to Cheyne-Stokes early. Neglect +10. **This is not the pillow, but the game treats it with the same quiet weight.** Lorraine's next note: "Paul, did you give her extra?"
- **Refusal:** if pain goes unanswered, the "Who's that?" repeats get faster.

### 5.2 Turning

- Schedule: every 2 hours of story time, in the order left, back, right, with a pillow wedged behind her. One story hour equals about 18 real minutes (72 story minutes over about 90 real minutes, compressed further in loops), so turns fall due **once every two loops.**
- **Interaction:** a two-step hold. Roll her toward you (hold for 2.5 s), then place the wedge pillow.
- **Turning record** is a list of `{loop, side, on_time}` used for wound staging (§5.4). Bedbound patients must be repositioned at least every 2 hours ([MedlinePlus](https://medlineplus.gov/ency/patientinstructions/000740.htm)).

### 5.3 Mouth care

- A foam swab dipped in water, run along the gums and tongue. Required in Loops 0, 4, 6, 9 and 12.
- If it is neglected, her lips crack and bleed (a texture blend) and her breath on the monitor becomes drier.

### 5.4 Wound staging (Loop 4 reveal, re-seen in Loops 9 and 12)

`wound_score = (missed_turns × 2) + (Neglect / 20)`

| wound_score | Stage | Visual | Smell cue (audio) |
|---|---|---|---|
| 0 | 1 | Non-blanching red patch, 6 cm ([MSD Manuals](https://www.msdmanuals.com/home/quick-facts-skin-disorders/pressure-sores/pressure-sores)) | None |
| 1–2 | 2 | Open, shallow, pink-red bed ([StatPearls](https://www.ncbi.nlm.nih.gov/books/NBK553107/)) | None |
| 3–4 | 3 | Crater showing yellow fat, slough ([Verywell Health](https://www.verywellhealth.com/pressure-ulcer-7549469)) | Paul's breath catches (foley). |
| 5+ | 4 | Bone visible, black necrotic edge, tunnelling | Paul gags. Flies on the window. |
| 7+ and Loop ≥ 9 | 4+ | As above, with maggots | Wet clicking, close-mic |

There is no fail state. The player sees what they did.

### 5.5 Hold and Speak

- **Hold:** hold Mary's hand. The camera eases to her face. Her fingers close slowly over 3 s (animation). This is the only interaction in the game where the player cannot look behind them easily: the camera is soft-locked within ±40°. **Choosing to hold her hand is choosing to turn your back to the hallway.** This is the central mechanic of the game.
- **Speak:** Paul says one of six lines ("It's me, Mom." / "It's Palko." / "I'm here." / "You're okay." / "Tess is coming." / "I'm sorry."). The order is fixed; the sixth unlocks only after Loop 7.

## 6. The mirror system

### 6.1 Reflection rule

All mirrors render a true reflection camera. The Sweetheart is a render layer that is **visible only in reflection cameras, in peripheral vision, and in the sleep-paralysis state.** The main camera never renders it directly, until the SWEETHEART ending.

### 6.2 Gaze escalation (Strange Face)

The Strange-Face-in-the-Mirror illusion: in dim light (about 0.4 lux), most observers see their own face deform within about a minute, often into strangers, animals or monsters ([Caputo 2010, Perception](https://pubmed.ncbi.nlm.nih.gov/20866001/); [Caputo, ORA](https://ora.uniurb.it/handle/11576/2502312)). We simulate it.

| Time looking (< 1 lux) | Effect on Paul's reflection |
|---|---|
| 0–20 s | Normal |
| 20–40 s | Subtle: eye position drifts 2 px, skin blends 5% toward grey |
| 40–60 s | Feature swim: mouth corners lift and drop asynchronously |
| 60–75 s | **Walter's** features blend in at 30% |
| 75–90 s | An old woman: Mary's mother, from the 1943 photograph |
| 90 s+ | No eyes. Smooth skin where the eyes were. Then the reflection's head **turns to look behind itself**, while Paul's does not. |

- **Breaking the gaze:** looking away resets the timer to 50% of its value. Turning on the flashlight resets it to 0, but the flashlight beam blooms in the glass and the player loses the image.
- **In Loop 6 only,** the sequence runs at full speed. In other loops it is capped at the 40–60 s stage unless Gaze exceeds 50.

### 6.3 Peripheral rendering

The Sweetheart in peripheral vision (Loop 8 and the hallway from Loop 9 on) uses a screen-space mask: its opacity is `smoothstep(10°, 25°, angle_from_view_centre)`. It is fully visible at the edge of the screen and invisible at the centre. This mirrors how sleep-paralysis intruders are reported: seen, but not looked at ([University of Galway](https://www.universityofgalway.ie/about-us/news-and-events/news-archive/2016/november2016/demons-silent-screaming-and-multiple-attackers--researchers-explore-the-nightmare-that-is-sleep-paralysis.html)).

## 7. The Sweetheart (presence AI)

It is not a chaser. It has no pathfinding to the player, no kill animation and no death state. It is a **positional rule.**

- **Anchor:** a point 1.2–3.0 m behind the camera, on the floor plane, offset 15° toward the left shoulder (the "over the shoulder" of the divination).
- **Distance** is a function of the loop and the Director: `d = lerp(3.0, 1.2, loop/12) - 0.4 × tension`.
- **It never moves while it is seen.** If any reflection camera that the player is looking at contains it, it freezes. When unseen, it steps to the anchor with a step sound (board 17's creak, the delayed-footstep library).
- **Turning:** when the player turns more than 120°, the anchor rotates with them, so it is still behind. This is why turning never shows it. In Loop 10 the rotation lags by 300 ms. For one frame, the player sees the edge of a coat.
- **Light:** the ceiling bulb dims 10% within 3 m (see `AUDIO_DESIGN.md §8`).

## 8. Delayed self-footsteps

Every player footstep is re-emitted from behind, 450–600 ms later. This rebuilds the robot-induced presence experiment in audio, where a 500 ms delay produced the feeling of someone behind the participant ([Blanke et al., Current Biology 2014](https://www.cell.com/current-biology/fulltext/S0960-9822(14)01212-3)). Full spec in `AUDIO_DESIGN.md §4.1`.

**Gameplay rule:** the echo stops when the player stops. If the player stops and the echo plays one more step anyway, that is a scare (catalogue A-05).

## 9. Baby monitor

- **The receiver** sits on Paul's nightstand and can be picked up and carried (it clips to his belt; the speaker is then at hip level, as the audio is positioned).
- **The LED bar** (5 LEDs) visualises the level from Mary's room. It is the game's only tracker. LEDs that light up when Mary is silent mean something else is making sound in her room.
- **Channels A and B.** A carries Mary. B carries static until Loop 6, then Paul's own breathing from his empty bedroom.
- **The crosstalk schedule** is the Pruitt story, delivered in fragments:

| Loop | Earl line (fragment) | Window |
|---|---|---|
| 1 | "...no, she doesn't know me, June. She called me Daddy tonight." | First 60 s near the receiver |
| 3 | "...she keeps looking over my shoulder..." | During tub-fill |
| 5 | "...forty-one years, June. Forty-one." | While the answering machine plays (overlapping, deliberately) |
| 7 | "I did it, June." / "She stopped asking who's there." | After the pillow appears |
| 9 | Dial tone, then breathing | Under the mill horn |
| 10 | The shotgun, then dial tone | Hallway start |

## 10. Notes and documents

All notes are diegetic paper, readable in-world with a close-up. There is no journal UI, only an optional text overlay for accessibility. There are 23 notes in total: Lorraine (9), Mary's 1966 diary pages (5), Tess's letters (3), Westcliff State Hospital records (3), Walter's union card and an accident clipping (2), and the 1943 cellar-ritual card in Mary's mother's hand (1).

Note-writing rules are in `story/STORY_BIBLE.md §9`. In short: every note must be a real object somebody had a reason to write. There are no "if you're reading this" notes.

## 11. Loop manager

```
LoopState {
  index: 0..12
  entered_at: real time
  story_clock: 01:58 → 03:10 (non-linear)
  changes: list<ChangeId>       -- the 1–2 world changes for this loop
  care_task: TaskId | none
  exit_condition: ConditionId   -- what lets the stairs advance the loop
  carried: { pillow_used, morphine_ml, turns[], answer, fourth_wall_count }
}
```

- **Exit conditions:** each loop advances when its **story beat has fired** and the player walks the stairs. In P.T. tradition, some loops require a hidden condition. Ours are always tied to looking or not looking: Loop 2 requires re-covering the mirror (3 s of gaze); Loop 6 requires the swabs (open the cabinet, so you face the mirror); Loop 8 requires surviving paralysis (only time); Loop 9 requires looking where Mary looks (stand at the bedside, follow her eyeline for 4 s, which means looking **at the space behind you in the window reflection**).
- **The stair seam:** the stairs use a portal-style seamless teleport at tread 7, invisible when moving, with matching lighting on both sides.
- **The clock:** the story time per loop is fixed by the script, not by real time. Clocks in the house disagree by up to 4 minutes from Loop 5 on.

## 12. Fourth-wall events

There is a **hard cap of 3 per playthrough.** Overuse reads as a gimmick. P.T.'s single fake crash is the reference ([Reddit breakdown](https://www.reddit.com/r/silenthill/comments/2dqsnf/pt_ripping_this_teaser_apart_spoilers/)).

| ID | Loop | Event | Notes |
|---|---|---|---|
| FW1 | 5 | The pause menu's "Resume" reads "Return to her" for one frame when the player pauses during the answering machine. | Subliminal |
| FW2 | 10 | Fake crash: `MARY.exe has stopped responding. Who's that?` [OK] | Rendered in-engine, not a real OS dialog. It respects fullscreen. |
| FW3 | Post-credits (SWEETHEART only) | The main menu's background, the hallway, now has the Sweetheart standing in the mirror. It stays there on future boots until the player completes PALKO. | Persisted in the save file |

**Rules:** no real file system access, no reading the player's username, no fake BSOD. Platform guidelines aside, it breaks trust in the wrong way.

## 13. Optional microphone

Off by default. Consent is requested on first boot, in plain words: "The game can listen for your voice. It never records or sends audio. Nothing is stored."

- **Processing:** local voice-activity detection only, plus a tiny keyword model with two keywords, "Paul" and "Palko." No cloud.
- **Uses:**
  1. Speak to Mary (replaces the V-key lines; Tenderness +2).
  2. Humming at the bedside for 20 s in Loop 12 (VIGIL).
  3. **Loud noise anywhere** (above -20 dBFS for 300 ms) makes Mary's next utterance the fear intonation, and the Sweetheart takes one step closer. This is the Phasmophobia lesson, used once per loop at most.

## 14. Endings logic

Evaluated at 3:10 story time in Loop 12, in this priority order:

```
if pillow_used:                              -> PILLOW
elif looking_at_mirror and Gaze >= 40:       -> SWEETHEART
elif holding_hand and looking_at_face
     and Tenderness >= 55 and Gaze < 60:
        if mic and Answer == SPOKE_NAME
           and hummed_seconds_L12 >= 20:     -> VIGIL
        else:                                -> PALKO
elif Gaze >= 40:                             -> SWEETHEART
else:                                        -> ALONE (fallback)
```

**ALONE** (fallback, not marketed): Paul is elsewhere in the house at 3:10. The rattle stops over the monitor. He walks back. She has died alone. Lorraine's last note: "They do that too, sometimes. They wait till you step out." This is true of real deaths, and it is not a punishment.

## 15. Telemetry (playtests only)

Logged locally to `user://telemetry.jsonl`, never sent. Fields per 1 s tick: loop, position, yaw, tension, uncertainty, metric values, active scare ID. Per event: scare fired, player look-back latency (ms), pause-presses within 5 s (a "quit flinch"), headphones detected.

**Playtest KPIs:**
1. Look-back rate in Loops 9–11 should be at least 3× the rate in Loop 0.
2. Under 15% of testers should quit permanently before Loop 6.
3. At least 40% of testers should get PALKO on their first run. The good ending must be reachable by people who simply care.
4. At least 60% should report that they "felt someone behind" them during Loops 1–3, before any visual cue.

## 16. Accessibility and safety

- Content warning on boot: terminal illness, death of a parent, implied suicide (audio only), domestic violence, child endangerment (implied, never shown), gore (pressure wounds, crush injury).
- Toggles: subtitles (with speaker and intonation tags, for example "[Mary, pain] Who's that?"), photosensitivity mode (no flicker in Loop 10's screen tear), fake-crash off, mic off (default), gore reduction (the wound renders at Stage 2 at most), maggot toggle.
- A "Hospice and grief resources" link in the credits.
