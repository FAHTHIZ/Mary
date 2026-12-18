# 11. MARY: Experience Audit, Sequenced Plan and Vertical Slice

**December 18, 2026. Deliverables 3 to 5 of `research/09_AGENT_RESEARCH_BRIEF.md`.**

This is an honest assessment of the game as it is in the repository today, after the work recorded in `research/10_HORROR_EXCELLENCE_RESEARCH.md` (changes C19 to C32). Evidence is the code, the unit tests, `tools/play_night.py` (all six endings reach the credits headless), the review stills in `design/shots`, and the renders taken on a software rasteriser (lavapipe). **There has been no human playtest.** Every claim about how the game feels is a hypothesis until `research/09A §14` is run.

## 1. Assessment

Each issue is ranked by **Impact** on fear and on the story (1 to 5), the **Evidence** we have (strong, code, or opinion), **Effort** (S, M, L, XL) and **Dependency**.

| # | Area | Issue | Impact | Evidence | Effort | Dependency |
|---|---|---|---|---|---|---|
| 1 | Character | **Mary is built from primitives.** Her eyes are the game's best mechanic (E18) and her face is the thing the player looks at most. Nothing else in the game matters as much as this. | 5 | Strong (stills) | XL | VICTUS MakeHuman pipeline (G-39) |
| 2 | Audio | **Voices are Kokoro TTS.** Clean and clear, but not acted: no breath in the line, no cracks, no age. Mary's 1-to-4-word utterances need a performer. Paul's 12 new memory lines (C32) have three states each, which helps. | 5 | Strong (listening) | L | Casting; the line list is `story/DIALOGUE.md` |
| 3 | Story | **Rule 2 contradicted the 1943 reveal** (it wore "the face of whoever is looking"). Fixed (C19): it wears the face of whoever will be standing behind you at the end. The bathtub, Kayla and 1943 now all follow from one rule. | 5 | Code and bible | Done | — |
| 4 | Gameplay | **The bedside was not frightening by itself**: lines repeated, care tasks let the camera wander. Fixed in part: 28 stage-pooled bedside lines (C32), care tasks hold his eyes on her (C23), and the house is four times likelier to change while they are (E04). A guaranteed beat in those seconds is built too (X02, D-60). | 4 | Code | S | — |
| 5 | Body | **Paul had no body.** Breathing and heartbeat now follow exertion and nerve (C20), he holds his breath with her apnoea, and his hard breath is noise in the dark. Missing: footsteps that change with exertion, and hand animation. | 4 | Code | M | — |
| 6 | Opening | **The opening read as a camera move, not a scene.** Rewritten (52 s): breath first, a held beat at the bedside, a sound from the hall, standing up, his own reflection in the night window as the lightning comes. Its strength depends on Mary's face (issue 1) at 24 to 30 s. | 4 | Stills | Done, then review | Issue 1 |
| 7 | Art | **The kitchen is out of era** (a gothic chair, a box counter, no 1979 fridge; bible §3.2) and the house lacks the set dressing of a home nursed in for months (bible §3.3). | 3 | Stills | M | `tools/build_house.py` |
| 8 | Mobile | **The game had no touch controls** and no mobile tier. Now: a look half and a move half, tap to interact, two-finger hold, long-press to hold breath, and `rendering.mobile_quality = medium` at 30 fps; the Android back button pauses (VICTUS). Not tested on a device. | 4 | Code | Device test | An Android build |
| 9 | Image | **Grain was a constant.** Now it rises from 0.06 to 0.16 as it closes while frontstage (C22), through the engine's own `Environment.film_grain`. | 2 | Code | Done | — |
| 10 | Creature | **The Sweetheart is legible only as "something behind you".** That is correct for most of the night; the shadow leak (X01) and the reflection lag (X04) would let it be glimpsed without being shown. | 3 | Opinion | M | R-08 |
| 11 | Accessibility | Subtitles everywhere; every audio scare has a visual or text equivalent (catalogue §1). Missing: a reduced-intensity option, a content note at start (G-32), and remappable touch zones. | 3 | Code | S | — |
| 12 | Performance | Budgets are written (bible §9) and the scene renders on lavapipe, but no GPU profile has been taken on realistic hardware. The only numbers we have are software ones and they are not representative. | 4 | Weak | M | A GPU and an Android device |

## 2. Sequenced plan

Change one layer at a time. Each group ends at a gate.

1. **Critical narrative and design fixes (done today).** Rule 2 (C19); bedside lines (C32); posture (C23); the house acting during tasks; breath and heartbeat (C20); the opening (v2). Gate: `tools/test_luau.py` passes, `play_night.py` reaches all six endings, `victus check` has 0 problems.
2. **Vertical-slice experiments (next).** Build the slice in §3 and playtest it with five people who have not seen the game. Do not touch Stages III to V until it passes.
3. **Production content.** In order: Mary's character (G-39), cast voices, the kitchen and set dressing (bible §3.2 and §3.3), the 1943 girl, footsteps by exertion.
4. **Engine requirements.** R-08 shadow-only layer (for X01), R-04 binaural voice (for E10), R-05 per-source filters, per-source pitch automation (X05). Every one is a VICTUS change with its own test.
5. **Playtest gates.** 09A §14 with telemetry: time at the bedside, RELAX recovery, where people looked when E04 fired, and how many noticed it.

## 3. Vertical slice (12 minutes)

From 1:58 to 2:10 in Stage I and the start of Stage II, in the real house.

**What it must prove:** the core loop. Care for Mary, leave the bedside, observe an anomaly, live through one authored scare and one systemic scare, learn a rule, and return to a consequence.

| Minute | Beat | Systems |
|---|---|---|
| 0 to 1 | The opening (52 s) | `opening.luau` |
| 1 to 3 | Turn her and swab her mouth; her first "Who's that?" | `mary.luau`, `posture.luau` |
| 3 to 5 | The kitchen for water; the echo step (E01) | `paul.luau` |
| 5 to 7 | The notebook page for rule 1 in the study; the hall mirror | `notebook.luau`, `towels.luau` |
| 7 to 9 | Back at the bed: her eyes go past him (E18) | `mary_eyes.luau` |
| 9 to 11 | A dressing change (4.5 s eyes down); the hall door has opened (E04, systemic) | `house_memory.luau` |
| 11 to 12 | The tub runs (E06, authored), with the choice to reach in | `tub.luau` |

**Acceptance criteria:**
1. 4 out of 5 testers can explain rule 1 afterwards without prompting.
2. At least 3 of 5 notice the opened door (E04) by themselves.
3. At least 2 of 5 reach into the tub; all who do describe the grip as their scariest moment.
4. No tester describes the bedside as "safe" after minute 9.
5. 30 fps held on the target phone (bible §9) for the full 12 minutes, 60 fps on the PC target.

**Instrumentation:** log every `scare` and `unexplained` event with time, Paul's yaw, and whether the target was in frame (the `events_log` already records ids and times); the time spent within 1.5 m of the bed; and frame time per second.

## 4. What this audit cannot claim

- That Mary is scary. Nobody has played it.
- That the voices are good. They are synthetic placeholders.
- That it runs on a phone. It has not been run on one.
- That any of the 12 reference games were watched; research/10 is built from written developer sources (it says so).
