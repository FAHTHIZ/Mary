# MARY: Scare and Event Catalogue

**December 18, 2026. Closes `ROADMAP.md` G-08 (and the take-home column, G-30).**

This catalogue lists every event in Mary that is meant to frighten, unsettle or wound, audited against the code on this date. It follows the scorecard in `research/09_AGENT_RESEARCH_BRIEF.md`. **Implemented** means the trigger, cue and consequence exist in a script and are reached by `tools/play_night.py` or a unit test. **Partial** means the script exists but an asset or a condition is a placeholder. **Proposed** means it is written down and not built. Nothing proposed is presented as built.

The principles (research/10): fear the player "ends up seeing" rather than is shown (Fatal Frame II); the threat never cheats (Alien: Isolation); stretch tension until the player almost wants the scare (Outlast); the menial task carries the horror (The Mortuary Assistant). Loud stingers are not the measure. Most entries below have no sound louder than the room.

## How to read the scores

Each event is scored 1 to 5 on: **A**nticipation, **S**urprise, **C**larity (could the player explain it afterwards from the rules), **O**riginality, **T**heme, a**G**ency (what the player can still do), a**F**termath (what changes after), **R**epeat tolerance, acc**E**ssibility, and **I**mplementation confidence. Scores are our judgement before playtesting (`research/09A §14`). They are not evidence, and the average is not shown on purpose.

**Take-home** (G-30, research/08 C15): the thing a player tells a friend the next day. If an event has no take-home, it is atmosphere, not a scare, and that is fine.

---

## 1. Implemented events

| ID | Event | Trigger (exact) | Setup | Attention target | Cue | Reveal | Agency | Consequence | Variation and cooldown | Accessibility | Code | Test |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E01 | **The echo step** | Every footstep: a second, delayed step behind him (Blanke felt-presence) | None; it is there from 1:58 | Ahead, walking | One extra footstep, 0.3 to 0.6 s late, behind | Nothing: turning more than 120 degrees kills it | Turn round and it stops | Teaches "turn and it goes away" | Every step; volume follows surface | Subtitles: none (it is a step) | `paul.luau` body() | play_night |
| E02 | **The echo that does not stop** | Stage IV, once: the first time he turns on an echo, it plays anyway | E01 for 50 minutes | Behind, turning | The step lands after he has turned | The rule he trusted breaks once | Free | `unexplained` pushes the Director | Once a night | none | `paul.luau`, `S.fire("echo_ignores_turn")` | unit, play_night |
| E03 | **House sounds** | Director BUILD; drawn without repeats | The storm and the house's real noises | Wherever he is | A knock, a settle, a step, upstairs or behind a wall | Nothing is there | Free | Each one unexplained adds tension | Pool without the last two; never in PEAK | Subtitles optional | `director.luau` | test_pacing |
| E04 | **The house remembers** | Stage II+, BUILD or PEAK, at most one per 90 s, where he cannot see; four times likelier while he is doing a care task (new, C23) | He saw the house at 1:58 | The bed, the task | None: an open door, a reordered hallway photo | Seen later, or never | Put it back (close the door) | Left alone 120 s, it keeps pushing the Director | Which fact and when vary | Purely visual; nothing depends on hearing | `anomalies.luau`, `house_memory.luau` | test_anomalies |
| E05 | **The towel slips** | Stage II+, glass unseen 12 s, he is 3 m away, BUILD/PEAK, 1/150 per second; one scripted slip in Stage II | He saw the towels covering the hall and bathroom glass | Elsewhere | A cloth drop sound, or nothing | The glass is uncovered: a door is open again | Hang it back (3 s looking into the glass) | That glass can let it in | Random per night, one forced | Sound plus the visible towel on the floor | `towels.luau`, `towel.luau` | test_towels |
| E06 | **The tub runs** | Entering the bathroom in Stage II, at 2:12 + 14 min or later | The bathroom's knocking pipes | The tub | The cold tap running, a knock from inside the pipe | An empty tub filling | Close the tap, or reach in (Hold + Interact) | Reaching: E07 | Once a night | Subtitle on the tap | `tub.luau` | play_night |
| E07 | **The grip** | Reaching into the running tub | E06 | His hand in the water | Water sound, then the text "Something small closes on his wrist. Then it lets go." | The water turns pink; a 1966 child's hospital bracelet is on the mat | Free afterwards | Nerve -22; the bracelet is the first hard evidence of the bathtub | Once; only if he chooses to reach | Text, no flash | `tub.luau` | play_night |
| E08 | **The whisper** | Stage III, after 90 s of total mirror time | He has looked into glass a lot | The mirror | Paul's own voice, whispered, behind him | Nothing in the glass changes | Free | Nerve -10 | Once | Subtitled | `sweetheart.luau` whisper() | test_sweetheart |
| E09 | **The whisper at her hand** | Stage IV, holding her hand while it is shown | The bedside is the safe place | Her face | The whisper from behind | The safe place is not | Let go, or keep holding | Nerve -10 | Once | Subtitled | `sweetheart.luau` | test_sweetheart |
| E10 | **"Daddy?"** | Stage IV, the first time it is held in a mirror after the rattle starts | Kayla's drawing, the 1997 photo | The mirror | Kayla's voice, 0.3 m behind his left ear | It wears her face (rule 2: she will be at his end) | Free | Nerve -16 | Once | Subtitled | `sweetheart.luau` | test_sweetheart |
| E11 | **Lost minutes** | It closes to 0.4 m while frontstage | Steps in the dark bring it closer (E01, silence) | Anywhere dark | Hard cut | He is standing at a mirror elsewhere in the house, minutes later | Free | The clock jumps; Mary was alone | Duration random | No flash | `lost.luau`, `sweetheart.luau` | test_lost |
| E12 | **The Hag** | He sits still too long (sleep paralysis) | 41 hours awake | Wherever he sat | Ringing, the light changes, he cannot move | It is in the room; Mary's eyes go to it | Eyes only; struggle (move) to wake | Nerve -15; time passes | Once; length varies | Visual, with a slowed look | `paralysis.luau`, `night.luau` | test_paralysis |
| E13 | **Two doors down** | About 2:52 | Earl's crosstalk across the night (E14) | Anywhere | A shotgun blast on the monitor, then dial tone; unfiltered if outside | Earl has done what he said | Free | Nerve -14; the road he could take is gone | Fixed time; the source changes with where he is | Subtitle "a shot" | `baby_monitor.luau` | play_night |
| E14 | **Earl** | Five lines across the night on the monitor | The monitor is her | The monitor | Crosstalk | A man two doors down killing his wife out of love | Free | None mechanical; it is the mirror of ENOUGH | Fixed order | Subtitled | `baby_monitor.luau` | play_night |
| E15 | **1943** | Stage IV, the cellar stairs | The rules, the towels, the notebook | Down the stairs | A girl with a candle and a mirror asking "Who's that?" | He is the face she sees; he can answer | Speak (whatever he says is his name) | Nerve -18; answering is part of VIGIL | Once | Subtitled; the answer is optional | `cellar_1943.luau` | test_endings, play_night |
| E16 | **The pause bleeds** | Pausing in Stage III or IV (twice at most) | None | The menu | Her breathing continues under the pause, unmuted | The game does not stop for him | Unpause | none | Twice a night at most | Subtitle | `hud.luau` fw1/fw2 | play_night |
| E17 | **The dead line breathes** | Lifting the phone after the line died at 2:23 | The call to Tess (if made) | The receiver | Breathing on a dead line | Nothing | Hang up | none | Once | Subtitled | `telephone.luau` | test_phone |
| E18 | **Her eyes** | Always: she looks where it is | Taught by her whisper intonation | Her face | Her gaze past his shoulder | It is behind him | Turn, or use the hand mirror | The honest sense in the house | Continuous | Visual only; the whisper intonation of "Who's that?" carries the same information | `mary_eyes.luau` | test_mary_eyes |
| E19 | **The fuse** | About 2:47 | The concentrator's hum, all night | Anywhere | The hum stops; the upstairs goes dark | Silence: it now comes to sound | Hold his breath (Hold) | Silence rules (`silence.luau`); the hard breath is noise (new, C20) | Once | Monitor LEDs show sound | `fuse_box.luau`, `silence.luau` | test_silence |
| E20 | **The car will not start** | Trying to leave in the car | Tess's call, the street | The car | The starter clicks | He is not leaving | Walk back | none | Once | Subtitle | `S.fire("car_dead")` | play_night |

### Scores for implemented events

| ID | A | S | C | O | T | G | F | R | E | I | Why, in one line | Take-home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E01 | 2 | 2 | 4 | 3 | 4 | 5 | 2 | 4 | 3 | 5 | Felt-presence research made into a rule; too steady to frighten after ten minutes, which is the point | "Turn round and it stops" |
| E02 | 4 | 5 | 4 | 4 | 4 | 4 | 3 | 1 | 3 | 4 | Breaks a rule the player trusts, once; works only if E01 was learned | "The step came after I turned" |
| E03 | 3 | 3 | 2 | 1 | 2 | 5 | 2 | 3 | 3 | 5 | Necessary texture; generic by nature | none |
| E04 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 3 | The reverse scare: already there, legible only when noticed. Needs playtesting to see if anyone notices | "The photos had changed order" |
| E05 | 3 | 3 | 5 | 4 | 5 | 4 | 5 | 3 | 4 | 4 | The rules made physical: an uncovered glass is an open door | "I had to look into the mirror to cover it" |
| E06 | 4 | 3 | 3 | 3 | 5 | 4 | 3 | 1 | 4 | 4 | The bathtub is the family's wound | — |
| E07 | 5 | 4 | 3 | 4 | 5 | 3 | 4 | 1 | 4 | 3 | Text-only touch is weaker than an animation would be | "Something grabbed my wrist in the bath" |
| E08 | 3 | 3 | 3 | 3 | 4 | 4 | 2 | 1 | 4 | 4 | Paul's own voice is uncanny; the line is short | — |
| E09 | 4 | 4 | 3 | 3 | 5 | 3 | 3 | 1 | 4 | 4 | Breaks the safe place, once | — |
| E10 | 4 | 5 | 4 | 4 | 5 | 3 | 4 | 1 | 4 | 3 | The strongest scare in the game on paper; Kokoro's child voice is a placeholder | "It said Daddy" |
| E11 | 4 | 5 | 4 | 4 | 4 | 2 | 5 | 3 | 4 | 4 | Consequence is real (the clock); agency lost by design | "I lost four minutes" |
| E12 | 4 | 3 | 3 | 3 | 4 | 2 | 3 | 1 | 3 | 4 | Real phenomenon, well grounded; Mary-specific enough | "I couldn't move" |
| E13 | 5 | 4 | 5 | 4 | 5 | 5 | 4 | 1 | 4 | 5 | Pays off a story the player has followed for an hour | "The neighbour shot himself" |
| E14 | 3 | 1 | 5 | 4 | 5 | 5 | 2 | 2 | 5 | 5 | Dread, not a scare | — |
| E15 | 5 | 4 | 4 | 5 | 5 | 4 | 5 | 1 | 4 | 3 | The reveal of the game; the girl's model is a placeholder | "The girl was asking me who I was" |
| E16 | 2 | 5 | 4 | 4 | 4 | 3 | 2 | 1 | 3 | 5 | A fourth-wall cut used twice at most | "It kept breathing when I paused" |
| E17 | 3 | 4 | 3 | 2 | 3 | 5 | 1 | 1 | 4 | 5 | A standard idea done quietly | — |
| E18 | 3 | 3 | 5 | 5 | 5 | 5 | 4 | 5 | 2 | 3 | The game's best idea; only as good as Mary's face, which is primitives (G-39) | "Her eyes told me where it was" |
| E19 | 4 | 3 | 4 | 4 | 4 | 4 | 5 | 1 | 4 | 4 | The absence of the hum is the scare | "When the power went it hunted by sound" |
| E20 | 2 | 2 | 5 | 1 | 3 | 4 | 2 | 1 | 4 | 5 | Plain; it closes a door, it is not a scare | — |

**Weakest by our own scoring:** E03 (generic), E07 (text where an animation should be), E10 and E15 (voice and model placeholders), E18 (Mary's face). The fix for the last three is the same: a real Mary and real voices, which is why `ROADMAP.md` G-39 (Mary's character) is the top art item.

## 2. Partial events

| ID | Event | What exists | What is missing |
|---|---|---|---|
| P01 | **The kitchen window** (Stage II) | The window is a real reflective pane; the Sweetheart stands behind Paul at the sink | A composed position that guarantees the pane is in the edge of frame while he works at the sink (PRODUCTION_BIBLE §5.4) |
| P02 | **Edge of vision** | `design/images/g21_edge_of_vision.jpg` shows it working in a still | Verifying in play that it appears only at 60 to 80 degrees off-axis, never centred |
| P03 | **The lamp shade** | A still of Mary's face on the lamp shade (`design/images/lamp_shade_mary_face.jpg`) | It is lighting, not an event; no trigger |

## 3. Proposed events (not built)

| ID | Event | Trigger | Why | Dependency |
|---|---|---|---|---|
| X01 | **The shadow leak** (C10) | Frontstage in a lit room, one frame in thirty: its shadow on the wall ahead | P.T.'s Lisa: real in the simulation, glimpsed by accident | VICTUS shadow-only render layer (R-08) |
| X02 | **The posture beat** | During a care task in Stage III+, a door is scheduled for the task's seconds | Mortuary Assistant: the task is when it acts. **Built (D-60):** the first care task he begins in each of Stages III-V, outside a breather and 30 s after the last change, sends the Sweetheart to the door nearest where he kneels (`Anomalies.posture_beat`, `beat_choice`); heard behind him while the posture holds his eyes | `test_anomalies` |
| X03 | **Her hand closes** | Holding her hand in Stage IV, she squeezes once, hard, while her eyes go past him | The safe place answers; her body is the cue. **Built (D-61):** once a night, after 6 s of holding on in Stage IV (never over the Look or the paralysis), her eyes leave his face for a point 2.5 m behind him for 2.5 s, the caption and the sheet sound carry the squeeze, and it pushes the Director as an unexplained event (`grip.luau`). The fingers themselves wait for Mary's hand rig (G-39) | `test_grip` |
| X04 | **The reflection lags** | Once, in the hall mirror, his reflection turns a fraction late | The Sweetheart wears his body the way it wears faces. **Built (D-72):** once a night from Stage III, in BUILD or PEAK with the upstairs circuit live, after 1.5 s looking into the uncovered hall mirror, the first turn of his head faster than 45 deg/s draws his reflection-only body 0.32 s behind his real yaw until it catches up (at most 1.8 s, then it lets go over 0.32 s). No sound, no caption. Done in game script (a yaw delay line on `Paul Body`), so no engine delay buffer is needed | `test_reflection_lag` |
| X05 | **The oxygen falls** (C29) | After the fuse: the backup cylinder's hiss very slowly falls in pitch | Amnesia: The Bunker's Shepard-tone clock | A per-source pitch automation |

## 4. Rules for adding an event

1. It must be explainable from the five rules (`STORY_BIBLE §3`) after the fact.
2. It must not fire in the Director's RELAX, and not within 25 s of another scare (`pacing.luau`).
3. It must have a row here, with scores, before it is merged.
4. Nothing louder than +12 dB over the preceding 2 s RMS (`AUDIO_DESIGN §6`), and every audio cue has a visual or subtitle equivalent.
