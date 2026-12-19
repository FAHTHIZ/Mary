# MARY: Game Design Document

Evil Banana. Engine: VICTUS. Target: PC, first-person. **One 72-minute night played in real time, in one sitting, with no cuts, no loading and no loops.**

This document defines the systems. The story lives in `story/STORY_BIBLE.md`, sound in `design/AUDIO_DESIGN.md`, and every individual scare in `design/JUMPSCARE_CATALOGUE.md`.

---

## 1. Pillars

1. **The threat is always behind you.** The Sweetheart only ever stands behind the person who is looking. The camera is the player's eyes, so "behind" is the one place the player cannot see. Every system serves that rule.
2. **Care is the gameplay.** Morphine, turning, mouth swabs, holding a hand. Neglect is allowed, and it is punished in flesh (the wound), not in score.
3. **Uncertainty over shock.** Stress peaks when the player cannot predict an outcome, not when the outcome is bad ([de Berker et al., Nature Communications 2016](https://www.nature.com/articles/ncomms10996)). The Director's job is to hold the player at maximum uncertainty.
4. **The world is real; only what is behind you is not.** Nothing teleports, no corridor repeats, no door opens onto the wrong room. The house is built to 1922 dimensions, and every collision matches what you see (`design/PHYSICAL_REALISM.md`). This is the deliberate opposite of P.T.'s looping hallway ([speedrun.com loop list](https://www.speedrun.com/de-DE/shpt/forums/5uuvc)): our horror is that the world is completely normal, and something stands in the one part of it you cannot see.
5. **No UI.** No health bar, no objective marker, no crosshair except a 2 px dot that appears only near interactables. Notes are physical paper.
6. **The body is the clock.** Mary's dying body sets the Stages (`story/STORY_BIBLE.md §5`), and Paul's body shows his fear (Nerve, §4.1).

## 2. Controls

| Action | KB/M | Pad | Notes |
|---|---|---|---|
| Move | WASD | L-stick | Walk 1.1 m/s. There is no run. Hold Shift for a "hurry" at 1.6 m/s that doubles footstep volume. |
| Look | Mouse | R-stick | Head-bob 1.5 cm. |
| Interact | E / LMB | A | Context: pick up, open, give, turn, swab |
| Hold | RMB (hold) | LT (hold) | Hold Mary's hand, hold the dropper to draw, hold breath, raise the hand mirror |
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

### 3.4 Two brains: frontstage and backstage

Following Alien: Isolation's split between a director that always knows where the player is and a creature that must sense legitimately ([AI and Games](https://www.aiandgames.com/p/revisiting-alien-isolation)):

- **Backstage** is behind Mary. The Sweetheart stands at the head of her bed, against the wall, where only her eyes can see it. While it is backstage, Mary looks up and to the side of Paul, not past him.
- **Frontstage** is behind Paul (§7). Mary, if he is with her, looks past his shoulder and whispers.
- Implemented (`scripts/mary_eyes.luau`, `sweetheart.luau`): the backstage spot is the floor at the head of her bed beside the front window, so with her lamp on it can be seen in that window. Frontstage needs Stage II or later, a BUILD/PEAK Director, the dark (under 5 lux) and an open glass door (§17); after the fuse, ground gained by sound (§26). Her eyes: backstage, at it; frontstage with Paul in her room, at it behind him; otherwise at Paul; alone, the ceiling; closed when agonal.
- **Menace gauge.** While frontstage, `menace` fills at 1/45 per second, faster when Paul is in a lit room with uncovered glass (§17). When it reaches 1, the Director sends it backstage and starts a cooldown (`120 s - 60 s × stage/5`). It may go frontstage at most `2 + stage` times per Stage (`max_menaces`).
- **No cheating.** The Sweetheart can only go frontstage through a door: a reflective surface Paul has looked at in the last 20 s (§17). Players who learn this can keep it backstage by keeping the house dark and the glass covered, at the cost of the care they cannot do in the dark.

### 3.5 Scripted beats override the Director

Story beats (Stage-defining events, marked **S** in the catalogue) always fire inside their time window; if the player is somewhere else, the beat finds them through the nearest reflective surface or the monitor. The Director governs only the **ambient pool** (marked **A**).

## 4. Nerve and the hidden metrics

There are no numbers on screen. The metrics drive endings, the wound, dialogue variants and the Sweetheart's distance.

### 4.1 Nerve (the sanity meter, read through the body)

Sanity meters are a known weak point of the genre. Visage's was criticised for draining at arbitrary times and being hard to read ([TheXboxHub](https://www.thexboxhub.com/visage-review/), [WayTooManyGames](https://waytoomany.games/2020/12/04/review-visage/)). Frictional, who popularised the modern version in Amnesia, has written about the lessons of its horror design and reworked sanity for Amnesia: Rebirth ([Frictional Games](https://frictionalgames.com/2019-10-9-years-9-lessons-on-horror/), [PlayStation Blog](https://blog.playstation.com/2020/10/02/updating-a-horror-classic-in-amnesia-rebirth/)).

So **Nerve has no icon, no bar and no number.** It is vague in amount and obvious in cause. The player reads it in Paul's body, the way you read fear in yourself:

| Nerve | Breath | Heart (audio) | Hands | Voice | Camera |
|---|---|---|---|---|---|
| 70–100 Steady | Slow, through the nose | Inaudible | Still | Steady variant | Normal |
| 40–70 Shaken | Faster, mouth breathing, audible | Audible at 90–110 BPM in the low mix | Fine tremor: the dropper fill line wobbles, the flashlight beam shakes about 0.3° | Shaken variant: restarts and stutters | Slight micro-sway |
| 15–40 Breaking | Ragged, catching, shaky inhales | 120–140 BPM, loud | Coarse tremor: 30% chance per morphine dose to spill a drop (0.05 mL lost); keys fumble the first try | Breaking variant: words lost, whispering | Peripheral vignette from vasoconstriction, never a red screen |
| 0–15 Gone | Hyperventilation, then breath-holding | Pounding | He cannot pick up small objects until he steadies | He mutters his sober-day count | Tunnel vision; he will not walk into darkness until he has light |

At 0–15, Paul is not "insane" and nothing supernatural is unlocked. He is a frightened man. He refuses (with a breath, not a message) to walk into an unlit room, and the player has to steady him first.

**What lowers Nerve** (all physical, all visible to the player). These are the shipped values (`scripts/nerve.luau`, `paul.luau` and the scripts named); Nerve runs 0-100 and a quiet minute should cost a few points, not the whole bar:

| Cause | Rate |
|---|---|
| Standing in darkness (< 1 lux at Paul's eyes) | −0.10/s (−0.03/s in dim light, 1-5 lux) |
| The cellar | −0.08/s, on top of the light |
| Fatigue: 41 hours awake at game start, rising all night | Lowers the ceiling: max Nerve falls from 100 to 70 by 3:10 |
| Witnessing an event (a scare, by size) | −10 (a whisper) to −22 (the tub), once; an unexplained sound −1.5 |
| Mary in audible distress (pain above 0.7) and he is not in her room | −0.06/s |
| The Strange Face sequence after 40 s | −1/s |
| Cold: outside (November, iced, no coat) | −0.04/s |
| The silence in an apnoea longer than 20 s, in her room | −2 per apnoea |
| Holding his breath (after the fuse, §C5) / struggling in the Hag | −0.5/s / −1.5/s |

**What raises Nerve** (all human):

| Remedy | Effect |
|---|---|
| Light: bright (> 30 lux at his eyes) | +0.02/s, up to the fatigue ceiling |
| Standing still / being in her room | +0.02/s / +0.01/s |
| Holding her hand | +0.12/s, but the camera is soft-locked and the hallway is behind you |
| Cold water on his face at the kitchen or bathroom sink (`fixtures.luau`) | +15, once every 10 min |
| A cigarette on the back porch (Marlboro, 3 minutes of real time) | +25, once. It costs 3 minutes away from her. His pack and Bic are on the kitchen counter by the back door; Interact on the stoop rail lights it. Going back inside early stubs it out for the share smoked (`cigarette.luau`, `marlboros.luau`). |
| Tess on the phone: Mary knows her voice (before 2:23) | +12, once |
| Counting sober days out loud (Speak while alone, Nerve < 40) | +5, once per Stage |
| The bottom does not hold: below 25, adrenaline fades | +0.06/s |

The player learns Nerve the way people learn their own fear: by noticing that their hands are shaking.

### 4.2 Hidden metrics

| Metric | Range | Up when | Down when |
|---|---|---|---|
| **Tenderness** | 0–100 | Give morphine when she is in pain (+6). Turn her (+5). Swab her mouth (+3). Hold her hand (+1 per 5 s, max +12 per Stage). Speak to her (+2, max 3 per Stage). Hum or sing with the mic (+1 per 5 s). | Ignore pain intonation for over 60 s (−4). Leave the room while she says "Who's that?" (−2). |
| **Neglect** | 0–100 | Turn overdue by more than 30 min (+15). Morphine refused or overdosed (+10). Mouth dry for more than 30 min (+5). | Never decreases. The body remembers. |
| **Gaze** | 0–100 | Each second spent looking at a mirror or a reflective surface under 3 lux (+0.5). Staying for the full Strange Face sequence (+25). Looking at the Sweetheart in any reflection (+10). | Looking at Mary's face for more than 3 s (−1 per second, minimum 0). |
| **Answer** | enum | Set on the cellar stairs in 1943: `NONE`, `SILENT`, `FLED`, `SPOKE_NAME` | |

## 5. Care verbs

### 5.1 Morphine

- The bottle is oral morphine concentrate, 20 mg/mL. The dropper has marks at 0.25 and 0.5 mL. Hospice notes specify the dose.
- **Interaction:** pick up the dropper, hold Interact to draw (the fill rises in real time, 0.05 mL per 0.4 s), then give under the tongue.
- **Implementation** (`scripts/dropper.luau`, `comfort_kit.luau`, `mary.luau`): the kit is in the fridge door; interact takes it. Holding Interact with nothing in reach (and no towel in hand) draws; letting go keeps the fill and loses the partial step, so a tap draws nothing. The dropper holds 1.0 mL. Paul notices the fill line at 0.25, at 0.5 and when full; there is no meter. Interact on Mary with a filled dropper gives all of it; with an empty dropper the same press turns her or wets her mouth. Below Nerve 40 a drop spills 30% of the time ("A drop runs down her chin"). Relief scales with the dose: 0.25 mL takes 0.4 off her pain. ENOUGH needs at least two full droppers and 16 s of holding.
- **Correct:** 0.25 mL when the pain intonation is heard. Mary's breath slows over 40 s.
- **Overdose (≥ 0.75 mL within 60 minutes):** her breathing slows to Cheyne-Stokes early. Neglect +10. Lorraine's next note: "Paul, did you give her extra?"
- **ENOUGH (2.0 mL or more in total):** nothing stops the player and nothing is offered. Her breathing slows over about four minutes and stops. The night continues to 3:10 in real time. This is the only way Paul can end her life, and it uses the verb the player has practised all night (`research/06_GENRE_STUDY.md §7`). It replaces the pillow of earlier drafts.
- **Refusal:** if pain goes unanswered, the "Who's that?" repeats get faster.

### 5.2 Turning

- Lorraine turned her at 11:50 PM, so the next turn was due at 1:50 AM: **the player is already late when the game starts.** The next turn after that falls due at about 3:00 AM, in real time.
- **Interaction:** a two-step hold. Roll her toward you (hold for 2.5 s, a real weight: Paul grunts, and at low Nerve his hands slip), then place the wedge pillow.
- **Turning record:** `{clock_time, side, minutes_late}`. Pressure sores form where bone presses on skin in people who stay in bed, and changing position often is the first line of care ([MedlinePlus](https://medlineplus.gov/ency/patientinstructions/000740.htm)).

### 5.3 Mouth care

- A foam swab dipped in water, run along the gums and tongue. She can no longer swallow, so it is needed about every 20 minutes of real time.
- If it is neglected, her lips crack and bleed (a texture blend), and her breath on the monitor becomes drier and clicks.

### 5.4 The wound (first seen at the Stage II dressing change)

The wound starts as a real **Stage 3 pressure ulcer** under Lorraine's foam dressing: a crater showing yellow fat ([MedlinePlus](https://medlineplus.gov/ency/patientinstructions/000740.htm), [StatPearls](https://www.ncbi.nlm.nih.gov/books/NBK553107/)). It cannot heal in 72 minutes and it cannot rot in 72 minutes, so what changes is **the dressing,** which is honest:

| State | Cause | Visual | Audio |
|---|---|---|---|
| Clean | Dressing changed and her weight off it | Fresh white foam pad | None |
| Strike-through | Not changed by Stage III | Exudate soaks through the pad as a yellow-pink stain that grows over 15 min | Paul's breath catches |
| Soaked | Not changed and she is still on her back by Stage IV | The pad sags and the sheet under her is stained | Paul gags when he lifts the sheet |

There are no maggots. This is an indoor house in an Indiana November, and the wound is weeks old, not untreated. There is no fail state. The player sees what they did.

### 5.5 Hold and Speak

- **Hold:** hold Mary's hand. The camera eases to her face. Her fingers close slowly over 3 s (animation). This is the only interaction in the game where the player cannot look behind them easily: the camera is soft-locked within ±40°. **Choosing to hold her hand is choosing to turn your back to the hallway.** This is the central mechanic of the game.
- **Speak:** Paul says one of six lines ("It's me, Mom." / "It's Palko." / "I'm here." / "You're okay." / "Tess is coming." / "I'm sorry."). The order is fixed; the sixth unlocks only after Earl's 2:40 call. Every line is delivered in one of three Nerve variants (steady, shaken, breaking), see `story/DIALOGUE.md`.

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
- **Before Stage III** the sequence is capped at the 40–60 s stage unless Gaze exceeds 50. From Stage III on (the medicine-cabinet swabs), it runs to the end for anyone who stays.
- **It costs Nerve:** −1 per second after 40 s.

Implemented (D-90): rules in `scripts/strange_face.luau`, driven on the mirror-only rig by `scripts/reflection_face.luau`. `tools/make_paul.py` bakes three extra morph targets into Paul's head from MakeHuman variants of his own model (`strangeWalter`: aged 72 and heavier; `strangeMother`: female, aged 80; `strangeNoEyes`: the shut lids sunk flat), so every face is his skeleton wearing someone else. The drift and swim use his ARKit eye-look and mouth shapes, the grey is a cold tint on the head mesh, the eyeballs are hidden once the eyes are gone, and the turn is a `look_at` IK constraint on the reflection's Head joint, aimed over its left shoulder (75° at most). After a break, the timer is halved once and then leaks away at 1 s/s. Regard steers the faces (C3): `him` gets Walter whole instead of the mother; `her` gets the mother from 60 s instead of Walter. The Nerve drain stays in `eyes.luau` (`S.mirror_time`).

### 6.3 Peripheral rendering

The Sweetheart in peripheral vision (the Hag sequence in Stage III, and the hallway from Stage IV on) uses VICTUS peripheral visibility (ADR-0284): its coverage is `smoothstep(10°, 25°, angle_from_view_centre)`, a screen-door dither, so it is solid at the edge of the screen and absent at the centre. It stands 32° off Paul's line of sight and moves only while it is not visible: turn to it and it is already on the other side. It is fully visible at the edge of the screen and invisible at the centre. This mirrors how sleep-paralysis intruders are reported: seen, but not looked at ([University of Galway](https://www.universityofgalway.ie/about-us/news-and-events/news-archive/2016/november2016/demons-silent-screaming-and-multiple-attackers--researchers-explore-the-nightmare-that-is-sleep-paralysis.html)).

### 6.4 The Hag (sleep paralysis)

Paul has been awake for 41 hours. In Stage III, if he stays still for 20 s, he falls asleep where he is (once per night; `scripts/paralysis.luau`). His lids sink, he catches himself once, and they close: 5 s of black while he slumps. He wakes with the lids at a slit and the room under water (ST08). He cannot move, speak or turn round: only his eyes answer, at a third of the usual look speed. The Sweetheart stands at the top right of his view, by the §6.3 rule but always on his right: look at it and it is gone; look away and it is there again, at the right. Holding a move control is struggling: it ends the episode up to 1.5 times sooner but costs Nerve. At Mary's bedside, 8 s in, she asks "Who's... that?" (one of only two times she does). After 24 s the lids open and he can move. If he wakes paralysed in Mary's room, it is not at his edge: it stands at the head of her bed, where it always is backstage, drawn now in his view but fading out at the centre of his gaze, and facing him. Her eyes go between it and him. He can only see it by looking at her. The fatigue limit: once the fatigue ceiling is at or below 80 (about two thirds of the way to 3:10), 8 s of stillness is enough, in Stage III or IV, so a player who never stops moving still meets the Hag the first time they sit with her. The trigger, stillness, is the same thing the game otherwise rewards (holding her hand), which is the point: staying is never fully safe. Sleep-paralysis intruders are reported as a presence felt and glimpsed rather than looked at ([University of Galway](https://www.universityofgalway.ie/about-us/news-and-events/news-archive/2016/november2016/demons-silent-screaming-and-multiple-attackers--researchers-explore-the-nightmare-that-is-sleep-paralysis.html)).

## 7. The Sweetheart (presence AI)

It is not a chaser. It has no pathfinding to the player, no kill animation and no death state. It is a **positional rule.**

- **Anchor:** a point 1.2–3.0 m behind the camera, on the floor plane, offset 15° toward the left shoulder (the "over the shoulder" of the divination).
- **Distance** is a function of the clock and the Director: `d = lerp(3.0, 1.2, (t - 1:58)/72 min) - 0.4 × tension - 0.3 × (1 - nerve/100)`. It is clamped to at least 0.9 m, and it is always placed where the floor and walls allow: if the anchor is inside a wall, it is placed at the nearest valid floor point behind the player, or it is not placed at all.
- **It is never described further than this.** A tall shape in a coat, seen only in glass. Its mesh ends above the collar in a smooth cap (research/07 C6).
- **It never moves while it is seen.** If any reflection camera that the player is looking at contains it, it freezes. When unseen, it steps to the anchor with a step sound from the delayed-footstep library, on the floor material under it.
- **Turning:** when the player turns more than 120°, the anchor rotates with them, so it is still behind. This is why turning never shows it. In Stage IV the rotation lags by 300 ms, once. For one frame, the player sees the edge of a coat.
- **Light:** the ceiling bulb dims 10% within 3 m (see `AUDIO_DESIGN.md §8`).

## 8. Delayed self-footsteps

Every player footstep is re-emitted from behind, 450–600 ms later. This rebuilds the robot-induced presence experiment in audio, where a 500 ms delay produced the feeling of someone behind the participant ([Blanke et al., Current Biology 2014](https://www.cell.com/current-biology/fulltext/S0960-9822(14)01212-3)). Full spec in `AUDIO_DESIGN.md §4.1`.

**Gameplay rule:** the echo stops when the player stops. If the player stops and the echo plays one more step anyway, that is a scare (catalogue A-05).

## 9. Baby monitor

- **The receiver** sits on Paul's nightstand and can be picked up and carried (it clips to his belt; the speaker is then at hip level, as the audio is positioned).
- **The LED bar** (5 LEDs) visualises the level from Mary's room. It is the game's only tracker. LEDs that light up when Mary is silent mean something else is making sound in her room.
- **Channels A and B.** A carries Mary. B carries static until Stage III, then Paul's own breathing from his empty bedroom.
- **It keeps working in the blackout** on its 9 V battery. When the fuse blows in Stage IV, it is the only electrical thing upstairs still alive.
- **The crosstalk schedule** is the Pruitt story, delivered in fragments:

| Clock time | Earl line (fragment) | Condition |
|---|---|---|
| about 2:01 | "...no, she doesn't know me, June. She called me Daddy tonight." | First 60 s the player is within 3 m of a receiver |
| 2:12–2:20 | "...she keeps looking over my shoulder..." | While the tub is running |
| 2:15–2:23 | "...forty-one years, June. Forty-one." | While the answering machine plays (overlapping, deliberately) |
| about 2:40 | "I gave her the whole little bottle, June." / "She stopped asking who's there." | Nothing is unlocked. The dropper has always worked. |
| about 2:47 | Dial tone, then breathing | Under the mill horn, after the fuse blows |
| about 2:52 | The shotgun, then dial tone | Always. Heard unfiltered from the street if the player is outside. |

## 10. Notes and documents

All notes are diegetic paper, readable in-world with a close-up. There is no journal UI, only an optional text overlay for accessibility. There are 23 notes in total: Lorraine (9), Mary's 1966 diary pages (5), Tess's letters (3), Westcliff State Hospital records (3), Walter's union card and an accident clipping (2), and the 1943 cellar-ritual card in Mary's mother's hand (1).

Note-writing rules are in `story/STORY_BIBLE.md §9`. In short: every note must be a real object somebody had a reason to write. There are no "if you're reading this" notes.

## 11. Night manager (real-time clock)

```
NightState {
  clock: seconds since 01:58:00          -- real time, 1:1, never skipped
  stage: I..V                            -- set by Mary's body, see table
  events: map<EventId, {window, place, condition, fired_at}>
  phone_alive: clock < 25 min (2:23)
  power: { upstairs, downstairs, cellar } -- fuse state
  carried: { enough, morphine_ml[], turns[], answer, called_tess, fourth_wall_count }
}
```

| Stage | Clock | Mary's body | Gate |
|---|---|---|---|
| I Restless | 1:58–2:12 | Picking at sheets, trying to sit up, pain intonation | Time |
| II Mottled | 2:12–2:28 | Mottled knees and feet, cool hands | Time |
| III Breathing | 2:28–2:46 | Irregular breathing with apnoeas | Time |
| IV Rattle | 2:46–3:02 | Terminal secretions | Time; the fuse blows at about 2:47 |
| V 3:10 | 3:02–3:10 | Long pauses, jaw open, eyes half-open | Ends at 3:10:00 |

These signs and their order follow hospice guidance ([healthdirect](https://www.healthdirect.gov.au/healthcare-and-services/end-of-life-care/the-physical-process-of-dying), [Hospice Foundation of America](https://hospicefoundation.org/when-death-is-near-signs-and-symptoms/)).

- **Time never stops.** No cutscene pauses the clock; even the 1943 scene runs in real time (90 s). The clocks in the house agree (Paul's Timex, the kitchen clock, the monitor's LED), and they stop agreeing only when the power goes and the kitchen clock stops at the minute the fuse blew.
- **Events are windows, not triggers on rails.** Each event has a time window, a place and a condition. If the player is in the wrong place when a story beat's window closes, the beat is delivered another way (through the monitor, a reflection, or a sound through the wall), so no beat is missable and no player is ever waiting for a trigger.
- **No exit conditions.** Nothing has to be "solved" to proceed. The night ends at 3:10 whatever the player has done, and the ending reflects it.
- **Save system:** an autosave every 60 s and on quit, so a crash never costs the player more than a minute. Loading resumes at the saved clock time. There is no manual save: one night, one take.

## 12. Fourth-wall events

There is a **hard cap of 2 per playthrough.** We do not use a fake crash; that belongs to P.T. Ours come from one original idea: **the pause menu is not safe.**

| ID | When | Event | Notes |
|---|---|---|---|
| FW1 | First pause after 2:28 (Stage III) | The game pauses, the image freezes, and the menu appears, **but the baby monitor's audio keeps playing.** You hear her breathing, and one apnoea, while the menu is open. The clock is truly paused; only the monitor continues. | Teaches that she is alive outside your control |
| FW2 | Any pause in Stage IV or V, once | While paused, a slow breath plays in the left ear, close, as if someone is leaning over the player's shoulder to read the menu. When the player resumes, nothing has changed. | Binaural, −30 dBFS |

**Rules:** no real file system access, no reading the player's username, no fake BSOD, no fake crash. The player can still always pause and quit instantly. The menu's Quit works on the first press, every time. Toggle: "Pause-menu bleed" in accessibility.

Implemented in `scripts/hud.luau`: pausing (Escape, Start, or three fingers on a phone) stops the clock, silences every bus but Ui, veils the frozen image with "Paused" and the ways back (click, Interact, Start, a tap), and writes the autosave, so leaving from the pause screen keeps the night. The cursor is locked for mouse look only while he is in the house; in a windowed build a second Escape on the pause screen leaves the game (the engine quits once the cursor is free), in full screen it returns.

## 13. Optional microphone

Off by default. Consent is requested on first boot, in plain words: "The game can listen for your voice. It never records or sends audio. Nothing is stored."

- **Processing:** local voice-activity detection only, plus a tiny keyword model with two keywords, "Paul" and "Palko." No cloud.
- **Uses:**
  1. Speak to Mary (replaces the V-key lines; Tenderness +2).
  2. Humming at the bedside for 20 s in Stage V (VIGIL).
  3. **Loud noise anywhere** (above -20 dBFS for 300 ms) makes Mary's next utterance the fear intonation, and the Sweetheart takes one step closer. This is the Phasmophobia lesson, used at most once per Stage.

Implemented in `scripts/listen.luau` (D-55) on VICTUS's voice activity detection (ADR-0393), with the consent words on the pre-night row "Listen for my voice". The keyword model is not in yet: in the 1943 answer window any utterance counts as the name.

## 14. Endings logic

Evaluated at 3:10 AM on the real-time clock, in this priority order:

```
if morphine_total_ml >= 2.0:                 -> ENOUGH
elif looking_at_mirror and Gaze >= 40:       -> SWEETHEART
elif holding_hand and looking_at_face
     and Tenderness >= 55 and Gaze < 60:
        if mic and Answer == SPOKE_NAME
           and hummed_seconds_stage5 >= 20:  -> VIGIL
        else:                                -> PALKO
elif not in_marys_room:                      -> ALONE
elif Gaze >= 40:                             -> SWEETHEART
else:                                        -> PALKO (she finds him anyway, quieter epilogue)
```

**ALONE:** Paul is elsewhere in the house at 3:10. The rattle stops over the monitor. He walks back. She has died alone. Lorraine's last note: "They do that too, sometimes. They wait till you step out." This is true of real deaths, and it is not a punishment.

## 15. Telemetry (playtests only)

Logged locally to `user://telemetry.jsonl`, never sent. Fields per 1 s tick: clock time, stage, room, position, yaw, tension, uncertainty, metric values (including Nerve), active scare ID. Per event: scare fired, player look-back latency (ms), pause-presses within 5 s (a "quit flinch"), headphones detected.

**Playtest KPIs:**
1. Look-back rate in Stage IV should be at least 3× the rate in the first 5 minutes.
2. Under 15% of testers should quit permanently before 2:28 (Stage III).
3. At least 40% of testers should get PALKO on their first run. The good ending must be reachable by people who simply care.
4. At least 60% should report that they "felt someone behind" them during Stage I, before any visual cue.

## 16. Accessibility and safety

- Content warning on boot: terminal illness, death of a parent, implied suicide (audio only), domestic violence, child endangerment (implied, never shown), gore (pressure wounds, crush injury).
- Toggles: subtitles (with speaker and intonation tags, for example "[Mary, pain] Who's that?"), photosensitivity mode (no flicker during the fuse blowout), pause-menu bleed off, mic off (default), gore reduction (the wound is covered by a dressing at all times).
- A "Hospice and grief resources" link in the credits.

### 16.1 Title screen, options and the toy (December 2026)

The game opens on a title screen over black, with the house silent and the clock stopped: **Begin the night** (Continue, for a saved night), **Options**, **The toy on the shelf**, **Credits**, **Quit**. Begin leads to the pre-night screen above (warning and the night's choices). Quit works on the first press. Keyboard, pad and touch all work: up and down choose, Interact chooses, Pause goes back, and on a phone a row is tapped, then tapped again (`scripts/menu.luau`, drawn by `scripts/boot.luau`).

Options has four pages, saved with the pre-night choices in the `settings` slot and applied at once:
- Picture: quality (Automatic, Low, Medium, High, Ultra; VICTUS `graphics.set_quality`), render scale (50-100%), brightness (-1 to +1 stops on the house's exposure, so the menu text does not change), field of view (55-80, default 62), film grain on or off.
- Sound: master, voice, effects and ambience volume (the engine buses).
- Controls: look sensitivity (0.2-3x, mouse, stick and touch), invert vertical look, head bob on or off.
- Accessibility: subtitles, photosensitivity mode, pause-menu bleed (the same toggles as the pre-night screen).

The toy (`scripts/toy.luau`) is Paul's own four-light memory game from 1978, the kind that plays a pattern and asks for it back, one light longer each round. A strip of tape on the back says PALKO 14 in his father's capitals: the score to beat. On the fourteenth round the last light does not play the toy's tone; it plays Mary's "Who's that?" through the monitor, once per sitting. The best score is kept. The toy is a title-screen object only; nothing in the night is a minigame (care tasks stay care, section 5).

The pause screen opens the same Options over the frozen house (H or Back; on a phone, a double tap on the left) and quits at once (Q or the left bumper; the night is kept). While the title and pre-night screens cover everything, the house is not drawn (VICTUS `graphics.set_draw_world`), so a phone left on the menu does not heat up.

## 17. Light makes doors (redesign, December 2026)

The physical rule: window glass reflects about 4% per surface; at night the reflection of a lit room outshines the dark outside ([Arizona optics](https://wp.optics.arizona.edu/visualopticslab/wp-content/uploads/sites/52/2018/09/201HW2_2018Solutions.pdf)). The Sweetheart comes in through reflections.

- Every glass surface is a `door` with a **reflectance** computed every 0.25 s: mirrors are always 1.0; windows and the dead TV are `clamp((L_in - L_out) / (L_in + 0.1), 0, 1)`, where `L_in` is the illuminance on the room side and `L_out` outside (the sodium floodlights give about 2 lux). The engine renders the window's reflection with this weight (VICTUS Mirror component, `reflectance`).
- A door is **open** when its reflectance is above 0.35, it is not covered, and Paul has looked at it (within 35° of view centre) in the last 20 s.
- Covering: the five embroidered dish towels. Each covers one mirror or window. They are physical objects and can fall (anomaly A-towel), be moved, or be used as a dressing pad.
- Turning a light off closes every window in that room. Turning it on opens them, which is why Mary kept the house dark for thirty years.
- Consequences (implemented in `scripts/glass.luau` and `eyes.luau`): with no door open anywhere in the house the Sweetheart cannot come frontstage (it gains no ground on Paul, so no lost minutes); it can only be seen in glass that is an open door; a covered glass (tag `covered`, set by the towels) gives no Gaze and renders nothing. From the fuse blowout until the upstairs circuit is restored, no glass opens (C5).

## 18. The hand mirror

Zuzana Kostelnik's hand mirror, third hat box in the linen closet. Hold (RMB) raises it to the left of the view, angled back over the shoulder; it shows a true reflection of what is behind Paul. It is the only way to look back without turning. It is glass: while raised it is always an open door, and Gaze rises at 1 per second.

Implementation (`scripts/hand_mirror.luau`, `hat_boxes.luau`): the three hat boxes open one per interact (a pillbox hat; gloves, a rosary and a 1953 bulletin; the mirror in a pillowcase). The mirror is a 10 x 13 cm Mirror child of Paul's eyes. Hold raises it in 0.3 s from below the view to 0.44 m out and 0.21 m left, its glass tilted so the normal bisects the line to his eye and the line back over his left shoulder; it reflects a narrow slice, so he aims it by turning. It needs free hands: not at her bedside (Hold is her hand there), not holding a towel, not asleep. Raised, it is what he is looking into (`S.mirror_seen`), so the Sweetheart freezes in it like in any glass; lost minutes never leave him "in front of" it. Holding breath and raising it work together.

## 19. Baseline and anomalies

Stage I is the baseline. The house has 40 **baseline facts** recorded at 1:58 (door states, towel positions, the order of the five hallway photos, the TV angle, the dropper's position, the bathroom tap). The Sweetheart can change one fact per menace, and only where Paul cannot see (outside the view frustum and not in any open door's reflection). Restoring a fact costs time; ignoring one raises `menace` by 0.1. Anomalies are evidence of where it has stood: players who learn the house can follow it.

**Implementation** (`scripts/anomalies.luau`, `house_memory.luau`). The baseline is recorded once the doors have settled (3 s in): the left-to-right order of the five hallway photos (five frames of different sizes on the hall wall past Paul's door, so a change of order can be seen) and whether each of seven interior doors stands open. From Stage II, while the Director is in BUILD or PEAK, at most once every 90 s (about a 1-in-60 chance each second after that), the house changes one fact that Paul cannot see: outside about 65° either side of his gaze, or behind a wall. Two neighbouring photos trade places, or a door is pushed to the other state (its latch is heard, softly, from wherever he is). Each change emits `anomaly`. When Paul first sees a changed fact within 5 m, the Director takes an `unexplained` bump; if he leaves it as it is for 120 s after that, it takes another. Interact on any photo puts the row back ("He puts them back the way she hung them") and otherwise reads its caption; a door is restored by setting it back. The towels' slips (§20) are the third kind. The remaining baseline facts (the TV angle, the bathroom tap, the dropper's position) are still to come. The bathroom tap can also be left running (only while he is out of the bathroom and cannot see the basin); he turns it off at the sink, and the line says he did not leave it on. The Zenith can be turned 18° on its stand (model and dark screen together, so its glass holds a different part of the room) while he is out of the front room; interact on the screen sets it square again.

## 20. Knowledge, not keys

The Sweetheart's five rules (`story/STORY_BIBLE.md §3`) are learned from objects in the house, never told: the five towels (one rule each, in Slovak with a picture), Walter's 1984 notebook (translates three, mockingly), Tess's third message, Lorraine's notes and the Strange Face sequence. Each source sets `knows[rule]` for telemetry only; the game never shows a checklist. What changes is what an informed player chooses to do at 3:10 (§14). Knowledge carries across replays in the player's head, as in Outer Wilds.

**The towels** (`scripts/towels.luau`, `towel.luau`). At 1:58 two still hang: over the hall mirror (rule 1, a back) and over the bathroom medicine cabinet (rule 5, a cellar stair). The other three are folded on the linen-closet shelves. Taking one (interact) unfolds it: the picture and the Slovak words are shown, untranslated, and the glass it covered is a door again. Paul carries one at a time; interact on nothing sets it down. Hanging one over a mirror or the dead TV means standing within 1.4 m of the glass, looking into it, for 3 s: looking away or stepping back starts it again. While a towel hangs and nobody has looked at it for 12 s from at least 3 m away, it can slip to the floor while the Director builds (about once per 150 s); the hall towel always slips once in Stage II as soon as he is not looking (§6, the towel). A fallen towel is evidence: it was there.

**Walter's notebook** (`scripts/notebook.luau`) is on the side table by his recliner in the front room: a crane operator's pocket book, October 1984. Each interact reads the next of five pages: overtime and a bet, then rules 1-3 translated with a joke each, then his plan to take every towel down on Halloween "and show her nothing happens". The player reads the rules in the voice of the man who broke them, and the hallway photo says how that ended.

## 21. Replayability

1. **Director seed.** Ambient events, anomaly choices and the Sweetheart's frontstage timing differ every night.
2. **Omission.** More than 72 minutes of things are worth doing (Pathologic 2). No two runs see the same set.
3. **Knowledge.** The second run is played by someone who knows the rules.
4. **Six verdicts.** PALKO, VIGIL, ENOUGH, ALONE, SWEETHEART, and the silent variant of PALKO.
5. **No checkpoints inside a run.** The autosave exists only to survive a crash or a quit; it is deleted when the night ends.

## 22. Lost minutes (second redesign, December 2026)

From `research/07_WEAKNESS_AUDIT.md` C1. When the Sweetheart's anchor distance reaches 0.4 m while it is frontstage, it takes time. The image **cuts** (the only hard cut in the game) to Paul standing elsewhere, facing glass, with the clock 90–240 s later. The world shows what happened while he was gone: any apnoea, pain cry or monitor event in that window is resolved as if he were absent.

- At most once per Stage, never inside an S beat, never in Vigil mode.
- `lost_seconds` is a hidden metric. ALONE also triggers if `lost_seconds ≥ 360` and Paul is not holding her hand at 3:10.
- The destination is the reflective surface Paul looked at longest in the last 5 minutes (the door it came through).

## 23. Director state machine

Replaces the smoothed target in §3.3 (C2). States BUILD → PEAK (3–5 s) → FADE (until `tension < 0.55` and a natural break) → RELAX (45 s in Stages I–II, 30 s after) → BUILD. `tension` jumps on witnessed events (+0.1 to +0.4 by size) and on look-backs (+0.05), and decays at 0.02/s only while nothing is engaging Paul (no frontstage, no distress cry). Only BUILD may start ambient events or send the Sweetheart frontstage. S beats ignore the machine. The §3.3 ratio rule (3 fake-outs per real scare) still applies inside BUILD.

## 24. Regard profile

C3. Seconds of gaze (object within 12° of view centre, under 4 m, not occluded) accumulate on tagged objects in four channels: `her`, `him`, `glass`, `away`. The dominant channel (if it leads the next by 30%) changes presentation only: Strange Face targets, anchor distance (−0.3 m for `glass`), monitor crosstalk order (`away`). Nothing is ever gated by it, and it is never shown.

Implemented in `scripts/regard.luau` (sampled by `scripts/eyes.luau`, which already tests occlusion). A pattern needs at least 60 s of regard in total. `glass` moves the Sweetheart's anchor 0.3 m closer; `away` raises Earl's crosstalk on the monitor (×1.35). `her` and `him` steer the Strange Face (D-90, §6.2): `him` turns the reflection into Walter, `her` into Mary's mother.

## 25. Locked spaces

C4. Linen closet (key on Mary's wrist ribbon, taken while holding her hand), cellar (stuck door, claw hammer in the porch toolbox), Paul's childhood bedroom (taped shut, kitchen scissors). Each is optional. None is needed to reach 3:10.

## 26. After the fuse: silence

C5. From the fuse blowout (about 2:47) to 3:10, reflections no longer open doors (there is no light), and the Sweetheart's anchor distance is driven by Paul's noise instead: `d -= 0.15` per footstep at hurry speed, `-0.4` per dropped object, `-0.2` per spoken line; holding breath (Hold with nothing in hand, up to 20 s, Nerve −0.5/s) adds `+0.05/s`. The rule is never announced. The baby monitor's LEDs, which respond to sound, become the radar.

Implemented in `scripts/silence.luau`. Walking makes no difference; only hurrying does. When it reaches him and there is no glass to leave him at (lost minutes, §22, already used or impossible), it stays just behind him until her hand, light or held breath pushes it back. The receiver's five LEDs (green, green, yellow, amber, red) show what the transmitter at Mary's bedside hears; her breathing keeps the first one flickering, and the Sweetheart's steps register at full strength, so a step of its near her bed lights more than anything Paul does there (once backstage placement behind Mary exists, G-02, the LEDs show it from any room).

## 27. Vigil mode

C7. Chosen before the night. Disables lost minutes and fourth-wall events and softens stingers by 6 dB. Story, metrics and endings are unchanged. The menu says exactly that.

Implemented in `scripts/settings.luau` and `scripts/boot.luau`: the screen before the night (black, the house silent, the clock stopped) carries the section 16 content warning and four toggles (subtitles, photosensitivity mode, pause-menu bleed, Vigil mode), each explained in one line when selected, and Begin. Choices persist in the `settings` save slot. Vigil is saved with the night: a resumed night shows it as set and it cannot be changed. The softened sounds are the unexplained sounds behind him, the tub knock, the paralysis onset and the 2:52 shotgun. Photosensitivity mode removes the fuse flicker and turns each lightning strobe into one soft glow. Gore reduction is not offered yet because no wound is ever shown (G-39).


Begin at the real hour (research 08 C16, `settings.luau`, `boot.luau`): an optional boot-screen row, off by default. With it on, Begin waits on one line until the player's local clock reads 1:58 AM (`os.date`); Interact or a tap returns to the menu. A resumed night ignores it. The game never mentions it again.

## 28. Ambiguity, hidden discoveries and the Evil Banana secret

MARY's immediate events must be legible, but its larger meaning must remain open to interpretation. Keep dialogue natural, specific, restrained and human: interruption, avoidance, remembered detail, silence and contradictory recollection are stronger than explanatory monologues. Do not resolve the Sweetheart's supernatural-versus-psychological ambiguity with a final lore dump. The player should be able to understand what they observed while continuing to debate what it means.

The hidden stress system remains **Nerve**. Do not add a visible sanity bar, numeric readout, collectible counter or conventional quest checklist. Nerve is communicated through Paul's breathing, heartbeat, hand stability, movement, camera and speech. The dark-room drain drift between this document and `scripts/nerve.luau` was reconciled in December 2026: section 4.1 now lists the shipped values. Tune them against measured playtests, and update both together.

The approved Evil Banana collectibles and optional VOID studio easter egg are specified in [`SECRET_CONTENT_AND_VOID_ENDING.md`](SECRET_CONTENT_AND_VOID_ENDING.md). This is an optional out-of-world tribute, not a new explanation for the Sweetheart and not a replacement for the six existing story endings. The eight objects are discoverable physical props, not HUD collectibles. The secret ritual must never interfere with a normal run unless the player has deliberately found all eight and completed the hidden sequence. Keep normal pause and quit behavior reliable; never fake a crash or inspect the player's files, account or identity.

Implementation status is **not complete** merely because this design exists. The agent must audit the actual scene, persistence API, ending manager and tests before implementing it, then prove all six current endings remain intact.
