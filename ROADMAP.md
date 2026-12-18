# MARY: Roadmap and Work Record

Evil Banana. This file is the single record of what is done and what is next, across both repositories:

- **Mary** (this repository): research, story, design, the VICTUS game project in `game/`, tools.
- **VICTUS** ([FAHTHIZ/VICTUS](https://github.com/FAHTHIZ/VICTUS)): engine capabilities the game needs. Engine work is committed there, never copied here.

Every item is done only when it is implemented, tested, validated (`victus check game` reports 0 problems and `victus simulate game` reports 0 script errors), and pushed to `main`.

## How to verify the main branch

```
victus import game
victus check game
victus simulate game --frames 600 --hold W --print Paul --saves /tmp/sv
python3 tools/test_luau.py      # Luau unit tests (VICTUS=path/to/victus if not on PATH)
```

## Done

| # | Item | Repo | Notes |
|---|---|---|---|
| D-01 | Research dossier, fear science, games teardown | Mary | `research/00`–`02` |
| D-02 | Top scariest games, sanity meters, realism | Mary | `research/05` |
| D-03 | One real-time night, story bible, dialogue | Mary | `story/` |
| D-04 | Game design, audio design, physical realism | Mary | `design/` |
| D-05 | Kokoro voice pipeline with humaniser, 36 lines | Mary | `tools/voice/` |
| D-06 | Generated house (251 entities; 271 after D-11), Luau gameplay systems, placeholder audio | Mary | `game/` |
| D-07 | Genre study (immersive sims, deduction, database narrative, survival horror AI) and originality audit | Mary | `research/06_GENRE_STUDY.md` |
| D-08 | Redesign: pillow removed (Silent Hill 2 overlap), ENOUGH ending through the comfort kit, light-makes-doors rule, frontstage/backstage Director, hand mirror, baseline anomalies, knowledge rules, replayability. Script canon fixed (Paul Orris 38, Mary Orris 67, stroke and pneumonia). | Mary | `story/STORY_BIBLE.md §6, §10`; `design/GAME_DESIGN.md §3.4, §17–21` |

| D-09 | Weakness audit and second redesign: lost minutes, four-state Director, regard profile, locked spaces, silence after the fuse, Vigil mode, binaural model | Mary | `research/07_WEAKNESS_AUDIT.md`; `design/GAME_DESIGN.md §22–27` |
| D-10 | R-01 + R-02 Mirrors and render layers: `Mirror` component on any plane, nearest mirror or water owns the planar view, `MeshRenderer.layer` (`reflection_only`, `main_only`), `entity:set_render_layer`, local lights in reflections; 64 mirrors submitted, nearest 16 drawn | VICTUS | ADR-0282; GPU tests `gpu mirror: *` (4 cases) |
| D-11 | G-01 Mirrors in the house: 15 night window panes, hall mirror, medicine cabinet mirror, the Zenith's dead screen; the Sweetheart has a body on the `reflection_only` layer (shown in the ending). Also fixed: Paul's eyes were at 0.78 m (the controller origin is at the feet), now 1.68 m; crouch stand-up check, footstep surface ray and the Sweetheart's wall ray corrected for the same reason. | Mary | `tools/build_house.py`, `sweetheart.luau`, `paul.luau`; render `design/images/g01_medicine_cabinet_mirror.jpg` |
| D-12 | R-03 Peripheral visibility: `Material`/`MeshRenderer` `peripheral_inner`/`peripheral_outer` (hidden near the view centre, dithered in towards the edge), Studio "Peripheral Only", `entity:set_peripheral`; and world-space axes `entity.world_forward/right/up` for child cameras | VICTUS | ADR-0284 (GPU test `gpu peripheral visibility`: 0 at 0 deg, 61 % at 20 deg, 100 % at 35 deg), ADR-0285 |
| D-14 | G-14 Director as a four-state pacing machine (`scripts/pacing.luau`, pure): BUILD → PEAK (3–5 s) → FADE (tension < 0.55 and 6 s without an event) → RELAX (45 s / 30 s) → BUILD; witnessed events +0.1..+0.4, look-backs (view swings > 120° in 0.5 s) +0.05, decay 0.02/s only while nothing engages Paul; only BUILD starts ambient sounds, a 90 s quiet ends in one fake-out, the hall Sweetheart comes frontstage only in BUILD/PEAK; state saved. G-20 Luau test runner `tools/test_luau.py` (tests in `tests/luau/`, 14 tests) | Mary | `pacing.luau`, `director.luau`, `sweetheart.luau` |
| D-27 | G-10 and G-11: `design/PHYSICAL_REALISM.md` now states the builder's real numbers (2.54 m clear ceilings, 0.218 m floor structure, 2.758 m floor to floor, cellar floor -2.16 m with 1.94 m headroom; a 9 ft ceiling cannot fit 14 risers). New `game/README.md`: run, headless checks, full controls table (including the three meanings of Hold), layout. | Mary | `design/PHYSICAL_REALISM.md`, `game/README.md` |
| D-28 | G-07 morphine dropper: the comfort kit is taken from the fridge, Interact held with nothing in reach draws 0.05 mL per 0.4 s (1.0 mL capacity, marks at 0.25 and 0.5 noticed in text), and the dose is given at the bed as whatever was drawn, with a 30% spill below Nerve 40. Fixes the old one-press dose that could be given from the kitchen. 7 tests; headless run confirmed draw, give and relief. | Mary | `scripts/dropper.luau`, `scripts/comfort_kit.luau`, `tests/luau/test_dropper.luau` |
| D-29 | G-05 baseline and anomalies: five framed hallway photos (frame and sepia print; image `design/images/g05_hall_photos.jpg`) (`house_memory.luau`, `anomalies.luau`) and seven interior doors are recorded at the start; from Stage II in BUILD/PEAK the house changes one unseen fact at most every 90 s, and noticed-but-ignored changes push the Director. Found and fixed a real bug on the way: every door's hinge was connected to a body-less post, so the engine never created the joint and no door had ever swung. Doors now hinge to the world with 3 cm jamb clearance, ease in, and are held by a zero-speed motor (hinge friction) instead of coasting 60 degrees past their goal; `joint_state().angle` is already degrees (door.luau had converted it twice). 4 tests; headless runs confirm the authored angles (78/80, 68/70, 23/25) and forced photo and door changes. Engine follow-up: VICTUS ADR-0295 makes `victus check` report such joints. | Mary | `scripts/house_memory.luau`, `scripts/anomalies.luau`, `scripts/door.luau`, `tests/luau/test_anomalies.luau` |
| D-26 | G-09 `tools/validate_scene.py`: world transforms through parents, axis-aligned solids, and errors for buried interactables, unreachable interactables (a floor spot within 1.2 m where Paul's capsule fits and his eyes, standing or crouched, reach it with a clear line), uneven stairs and undersized door leaves, plus furniture overlap warnings. It found three real bugs, fixed here: the yard slab at -0.6 m ran through the cellar (1.54 m headroom: Paul could not move at all down there; now the yard is four strips around the foundation and he walks the cellar), the kitchen sink sat inside the counter, and the comfort kit marker was inside the fridge (now on the door shelf). 0 errors, 0 warnings. | Mary | `validate_scene.py`, `build_house.py` |
| D-25 | G-04 The hand mirror: `hat_boxes.luau` (three boxes, the third gives `S.has_hand_mirror`), `hand_mirror.luau` (pure `wanted`, `local_position`; 0.3 s raise; tag `covered` while lowered; Gaze +1/s raised; `S.hand_mirror_raised`), a 10 x 13 cm Mirror child of Paul's eyes with a tortoiseshell back, tilted to reflect behind his left shoulder; eyes.luau treats it as the glass he is looking into and always open when raised, and keeps it out of lost-minutes memory; paul.luau sets `S.hand_mirror_wanted` from Hold. 57 Luau tests. | Mary | `hand_mirror.luau`, `hat_boxes.luau`, `eyes.luau`, `paul.luau`, `state.luau`, `build_house.py`, tests; render `design/images/g04_hand_mirror.jpg` |
| D-24 | G-06 (notebook) Walter's October 1984 notebook on a new side table by his recliner (`scripts/notebook.luau`): five pages read one per interact, three translating rules 1-3 with a joke each, the last announcing the Halloween uncovering; sets `S.knows` with source notebook; save/load. Headless check: three interacts set rules 1 and 2 in order. 54 Luau tests. | Mary | `notebook.luau`, `build_house.py`, tests |
| D-23 | G-06 (towels) Mary's five embroidered towels: `scripts/towels.luau` (pure: the five rules in Slovak with their pictures, `reading`, `can_cover` 1.4 m / 25 deg, `cover_step` 3 s that resets when he looks away, `slip_chance` unwatched 12 s, 3 m, BUILD/PEAK, 1/150 s, forced Stage II beat, `fall_point`) and `scripts/towel.luau` (hung / loose / carried / covering; tags the glass `covered`; reading sets `S.knows[rule]` and logs it; carried towel follows the hand; drop on interact with no target; falls with a soft sound and an `anomaly` event; save/load). Hall mirror (rule 1, slips in Stage II) and medicine cabinet (rule 5) start covered; rules 2-4 folded in the linen closet. Mirrors and the TV are `coverable`. `Voice.show` for read text; `cloth_take.wav`, `cloth_drop.wav` synthesised. Headless check: take, carry, re-hang after 3 s. 52 Luau tests. Walter's notebook remains. | Mary | `towels.luau`, `towel.luau`, `paul.luau`, `voice.luau`, `state.luau`, `build_house.py`, `synth_sfx.py`, tests; render `design/images/g06_towels.jpg` |
| D-22 | G-23 The Hag at Mary's bedside: during paralysis in her room the Sweetheart stands at the backstage marker behind her bed, drawn in the main view with the peripheral fade (gone at the centre of gaze), turned to face Paul; her eyes already alternate it/Paul (D-19). The figure now always faces Paul when placed (`Sweet.facing_yaw`, mesh +Z). Fatigue limit: at fatigue ceiling 80 or below, 8 s of stillness starts the Hag in Stage III or IV. 47 Luau tests. | Mary | `sweetheart.luau`, `paralysis.luau`, `night.luau`, tests; render `design/images/g23_hag_bedside.jpg` |
| D-21 | Mary's bedside lamp gets a drum shade (`bulb(shade=True)`): the 450 lm splits into a 270 lm point light at the shade's open top (standing in for ceiling bounce, which VICTUS does not compute) and a 180 lm downward spot (75 deg) for the pool on the nightstand; a fabric shade (no shadow, faint emissive that follows the filament) and a wooden base. Her face is now lit from above instead of glared at from 0.7 m; both halves are lamps on the upstairs circuit, so Nerve lux and window reflectance are unchanged in total. Closes the D-19 known issue. | Mary | `build_house.py`, `lamp.luau`; render `design/images/lamp_shade_mary_face.jpg` |
| D-20 | G-02 The Sweetheart's body: `tools/make_sweetheart.py` writes `models/sweetheart.glb` (868 vertices): 2.06 m, lofted elliptical rings with a forward stoop, a long coat with shallow folds below the waist, shoulders a little too wide, arms to the knee, and no face (a smooth, slightly too long cap above a turned-up collar). Replaces the cylinder and sphere. `build_house.py` reads the mesh uuid from its `.meta`. Debug render (main-camera layer forced on) shows it backstage at Mary's bed and in her lit window. | Mary | `make_sweetheart.py`, `build_house.py`, `sweetheart.luau`; render `design/images/g02_sweetheart_backstage_debug.jpg` |
| D-19 | G-24 Her eyes are where it is (`scripts/mary_eyes.luau`, pure) and the Sweetheart's backstage (§3.4). Mary now exists in the bed (placeholder primitives: pillow, blanket, shoulders, hair, head, hand) with two eye whites and two irises that she aims: at it when it is backstage, past Paul's shoulder at it when it is frontstage and he is with her, at Paul otherwise, the ceiling when alone, closed when agonal or dead, and alternating it/Paul in the Hag; clamped to an 80 deg cone from face-up, eased like a saccade. The Sweetheart now has two places: frontstage behind Paul (Director BUILD/PEAK, Stage II+, dark, an open glass door) or backstage at the head of her bed beside the front window (seen in that window when her lamp is on); after the fuse it comes front only while it has gained ground by sound. `S.sweetheart_where`; Paul's face check uses her head. Stage I now has nothing behind Paul. Known: the figure is primitives (fixed in D-20); her lamp overexposed her face (fixed in D-21). 44 Luau tests. | Mary | `mary_eyes.luau`, `mary.luau`, `sweetheart.luau`, `eyes.luau`, `build_house.py`; render `design/images/g24_mary_eyes.jpg` |
| D-18 | G-17 After the fuse: silence (`scripts/silence.luau`, pure). From the blowout until upstairs power returns, Paul's sounds bring the Sweetheart in: hurried step 0.15 m, spoken line 0.2 m, gasp 0.2 m, dropped object 0.4 m (reserved for G-06 objects); walking is quiet. Hold with nothing in hand holds his breath (up to 20 s, Nerve −0.5/s, 0.05 m/s back, at most 1 m past where it was), then a gasp and a 4 s rest. New `sound` event (Paul's steps and speech, the Sweetheart's steps). The baby-monitor receiver now exists in the house (body + five LEDs, green to red) and lights from sound heard at Mary's bedside; its steps register at full strength (the radar). Changed: when lost minutes cannot happen (no glass to leave him at, or already used this stage), the Sweetheart now keeps what it gained and waits just behind him instead of forgetting it; only light, her hand or held breath push it back. Verified headless at 2:48: ten hurried steps reach the trigger, 6 s of held breath gives back 0.3 m. 39 Luau tests. | Mary | `silence.luau`, `paul.luau`, `sweetheart.luau`, `baby_monitor.luau`, `build_house.py`; render `design/images/g17_monitor_leds.jpg` |
| D-17 | G-03 Light makes doors (`scripts/glass.luau`, pure): every glass surface is a door. Mirrors reflect 1; windows and the dead TV `clamp((L_in - 2) / (L_in + 0.1), 0, 1)` with `L_in` measured 0.3 m in front of the pane from every lit lamp (shared `Eyes.lux_at`). A door is open with reflectance above 0.35, no towel (`covered` tag), a glance within 35 deg in the last 20 s, and the upstairs circuit live (C5). eyes.luau keeps `S.doors` / `S.doors_open` and drives each Mirror's rendered reflectance (dark-room panes fade to a 0.08 sheen; covered glass is hidden). The Sweetheart is only frontstage with a door open, and is only seen in glass that is an open door; covered glass gives no gaze. Verified in the house at 2:00: Mary's lamp makes her front pane 0.96, the kitchen bulb the back panes 0.65, dark rooms 0. 33 Luau tests. | Mary | `glass.luau`, `eyes.luau`, `sweetheart.luau`, `state.luau` |
| D-16 | G-22 The Hag (`scripts/paralysis.luau`, pure): in Stage III, 20 s still and Paul falls asleep where he is, once per night (`S.fired.hag`, survives a crash). DROWSY 4 s (lids sink, he catches himself once) → ASLEEP 5 s (black, he slumps) → WAKING 2 s (lids part to a slit, `paralysis_onset.wav`) → PARALYSED 24 s (eyes only at a third of the look speed; no interact, speech or look-back; struggling ends it up to 1.5× sooner at −1.5 Nerve/s; Mary asks "Who's... that?" at 8 s at her bedside) → RELEASE 1.5 s. While WAKING/PARALYSED `S.paralysis` puts the Sweetheart at the edge of his view, always on his right. New `Eyelids` HUD panel; `tools/synth_sfx.py` (ST08 placeholder: room tone low-passed 20 kHz→300 Hz over 2 s, 6.3 kHz tinnitus, 52 bpm heartbeat). Also fixed: `tools/build_house.py` gave every entity a new random uuid on each build (churned the scene, broke saves); uuids are now uuid5 of name and occurrence. 28 Luau tests. | Mary | `paralysis.luau`, `night.luau`, `paul.luau`, `sweetheart.luau`, `state.luau`, `build_house.py`, `synth_sfx.py`; render `design/images/g22_the_hag.jpg` |
| D-15 | G-15 Lost minutes (`scripts/lost.luau`, pure): each step the Sweetheart takes while frontstage (BUILD/PEAK, Stage II+, dark) gains 0.2 m; light or her hand resets it; at 0.4 m the image cuts to Paul 0.9 m in front of the glass he looked into longest (300 s memory), 90–240 s later, once per Stage, never in sleep paralysis or Vigil. Mary's pain, dry mouth and Neglect advance as if he was absent; `lost_seconds ≥ 360` without her hand at 3:10 makes ALONE. Also fixed: subtitles showed the voice pipeline's tags (`[pause 300]`, `[breath]`). 22 Luau tests. | Mary | `lost.luau`, `sweetheart.luau`, `eyes.luau`, `paul.luau`, `mary.luau`, `night.luau`, `voice.luau`; render `design/images/g15_lost_minutes_hall_mirror.jpg` |
| D-17 | Research 08: the disturbing study (SOMA, P.T. from its code, Mouthwashing originality audit, Silent Hill f, Hellblade, Local 58, recreational-fear ceiling, enduring fright, last offices) and changes C9–C18 | Mary | `research/08_DISTURBING_STUDY.md` |
| D-13 | G-21 Edge of vision: from Stage IV in the upstairs hall and during sleep paralysis (`S.paralysis`), the Sweetheart stands 32 deg off Paul's line of sight in the main view, invisible within 10 deg, solid beyond 25 deg, and moves only while unseen (when he turns to it, it is on the other side). Also fixed: `eyes.luau` (mirror gaze) and `paul.luau` (interaction target) read the camera's parent-relative `forward`, so both ignored Paul's turning; they now use `world_forward`. | Mary | `sweetheart.luau`, `eyes.luau`, `paul.luau`; render `design/images/g21_edge_of_vision.jpg` |
| D-30 | Research 10: horror excellence study of 12 games from written developer sources (no video watched; stated in the document), changes C19-C32, forced-look audit | Mary | `research/10_HORROR_EXCELLENCE_RESEARCH.md` |
| D-31 | Production bible: pillars, night-glass visual motif, era and set dressing, asset standards and budgets, cinematic rules, storm/body/silence audio, characters, lighting, performance tiers, review checklist | Mary | `design/PRODUCTION_BIBLE.md` |
| D-32 | C19 Rule 2 rewritten: it wears the face of whoever will be standing behind you at the end. The 1943 truth, the 1966 bathtub and Kayla now follow from one rule (towel, notebook page, story bible) | Mary | `story/STORY_BIBLE.md`, `towels.luau`, `notebook.luau` |
| D-33 | C20 Paul's body: breath rate and kind from exertion and nerve, no-repeat picks, he holds his breath with Mary's apnoea, the hard breath is noise after the fuse; heartbeat 62-118 bpm. 15 new CC0-derived breath and heart files | Mary | `breath.luau`, `tools/make_paul_breaths.py`, `audio/sfx/paul/` |
| D-34 | C21 Scare and event catalogue (closes G-08 and G-30) and C21 experience audit with a sequenced plan and a 12-minute vertical slice | Mary | `design/JUMPSCARE_CATALOGUE.md`, `research/11_MARY_EXPERIENCE_AUDIT.md` |
| D-35 | C22 Grain that knows: `Environment.film_grain` 0.06 at rest, up to 0.16 when it is frontstage within 1.5 m, eased by `atmosphere.luau` | Mary | `ui_fx.luau`, `atmosphere.luau` |
| D-36 | C23 Care tasks hold his eyes on her (turn 4 s, swab 3 s, dressing 4.5 s, morphine 2.5 s; yaw +-25 deg, pitch -60..-12) and the house is four times likelier to change in those seconds | Mary | `posture.luau`, `anomalies.luau` |
| D-37 | C32 Bedside: 28 stage-pooled lines without repeats (saved); 12 new memory lines for Paul in three states each (36 Kokoro takes) | Mary | `bedside.luau`, `data/dialogue.json` |
| D-38 | Touch controls and a mobile tier: a floating move stick on the left, drag to look on the right, tap interacts, long press holds (hand, breath, mirror), two-finger press speaks, flick down looks back, double tap crouches, two-finger tap toggles the flashlight; nothing drawn on screen; `rendering.mobile_quality = medium`, 30 fps | Mary | `controls.luau`, `game/victus.project` |
| D-39 | Android back button pauses (SDL `AC_BACK` maps to Escape; back is trapped) | VICTUS | `engine/platform/src/platform.cpp` |
| D-40 | Opening v2 (52 s): breath before image, a held beat at her bedside, a sound from the hall, he stands, his own reflection in the night window as the lightning comes, then the door | Mary | `opening.luau`, `test_cinematic.luau` |
| D-41 | G-40 The 1979 kitchen: painted base cabinets with drawers, doors, chrome pulls, a harvest-gold laminate top with a steel edge band and backsplash; a harvest-gold top-freezer Kelvinator with chrome handles, gasket, kick grille and badge; two chrome-and-vinyl dinette chairs replace the Poly Haven "stool" (a carved gothic chair); an original embossed 1979 sheet vinyl (`tools/make_lino.py`, CC0) replaces a terracotta scan that could not be tinted to lino | Mary | `tools/build_house.py` kitchen_1979(); `design/shots/g40_kitchen_1979.jpg` |
| D-42 | Paul's room was pitch black at 1:58 (his bulb off, the hall bulb dead, no real-time bounce), so the opening's bedside beat rendered as 0/255. A 160 lm warm, shadowless spill inside his door stands in for Mary's lamp bounced down the hall (upstairs circuit, goes out with the fuse), and the monitor has a green power LED. Review stills `design/shots/opening_pauls_*.jpg`; `tools/shoot.py` gains `pauls_room` and `pauls_window` | Mary | `tools/build_house.py` |

## Engine (VICTUS), in order

| # | Capability | Why MARY needs it | Status |
|---|---|---|---|
| R-01 | **Mirror component**: planar reflection on any plane (walls, windows, hand mirror), oblique near-plane clipping, several mirrors per frame, `reflectance` weight | The Sweetheart is only ever seen in glass (§6, §17) | Done (D-10) |
| R-02 | **Render layers**: MeshRenderer `reflection_only` and `main_only` flags, honoured by every view | The Sweetheart is visible only in reflections | Done (D-10) |
| R-03 | **Peripheral visibility**: per-material opacity from angle to view centre | Sleep-paralysis intruder (§6.3) | Done (D-12) |
| R-04 | **Binaural voice**: near-field HRTF approximation (ITD and ILD with head shadow) per source | "Who's that, Daddy?" at the ear (AUDIO §4.4) | Planned |
| R-05 | **Per-source filters**: band-pass and distortion chain on a source | Baby monitor and phone without pre-baked files | Planned |
| R-06 | **Microphone input** with voice activity detection, opt-in | VIGIL, Speak by voice (§13) | Planned |
| R-08 | **Shadow-only render layer**: mesh casts into shadow maps but is never drawn in main or reflection colour passes | The Sweetheart's shadow leak (research 08 C10) | Planned |
| R-09 | Film grain in post | Grain that knows (C22) | Already in VICTUS (`Environment.film_grain`); no work needed |
| R-07 | Script API for all of the above, with docs | Game scripts | With each item |

## Game (Mary), in order

| # | Item | Depends on | Status |
|---|---|---|---|
| G-01 | Mirrors and windows in the house builder, using R-01 | R-01 | Done (D-11) |
| G-02 | Sweetheart mesh (tall coat figure) on the reflection-only layer; anchor logic switches between frontstage and backstage | R-02 | Done (D-19 switching, D-20 mesh) |
| G-03 | `doors.luau`: reflectance from lighting (§17), towels as covers, open-door tracking | G-01 | Done (D-17); towels as physical covers are G-06 |
| G-04 | Hand mirror (§18) | R-01 | Done (D-25) |
| G-05 | Baseline facts and anomalies (§19) | G-03 | Done (D-29): photos and doors; TV angle, tap and dropper position remain |
| G-06 | Embroidered towels, Walter's notebook, rule knowledge (§20) | G-03 | Done (D-23 towels, D-24 notebook) |
| G-07 | Dropper draw interaction (0.05 mL per 0.4 s) replacing the one-press dose | none | Done (D-28) |
| G-08 | `design/JUMPSCARE_CATALOGUE.md` with every S and A event | none | Done (D-34) |
| G-09 | `tools/validate_scene.py`: gaps, door clearances, stair rise, unreachable interactables | none | Done (D-26) |
| G-10 | Fix `design/PHYSICAL_REALISM.md` to the builder's real numbers (2.54 m ceilings, 0.218 m floor structure, 2.758 m storey, cellar −2.16 m with 1.94 m headroom) | none | Done (D-27) |
| G-11 | `game/README.md`: how to run, controls | none | Done (D-27) |
| G-12 | Binaural Sweetheart voice and live monitor filter | R-04, R-05 | Planned |
| G-13 | Optional microphone (VIGIL, spoken answer in 1943) | R-06 | Planned |
| G-14 | Director as a four-state pacing machine (§23) | none | Done (D-14) |
| G-15 | Lost minutes (§22) | G-14 | Done (D-15) |
| G-16 | Regard profile (§24) | none | Planned |
| G-17 | Silence after the fuse (§26) | G-14 | Done (D-18) |
| G-18 | Vigil mode (§27) | G-15 | Planned |
| G-19 | Locked spaces: linen closet, cellar door, taped bedroom (§25) | none | Planned |
| G-21 | Edge-of-vision Sweetheart (§6.3) with R-03 | R-03 | Done (D-13) |
| G-22 | Sleep-paralysis sequence that sets `S.paralysis` (Stage III) | G-21 | Done (D-16) |
| G-23 | The Hag at Mary's bedside: figure behind her bed, her eyes moving between it and Paul; fatigue-limit trigger | G-22, G-02 | Done (D-22) |
| G-24 | Mary's figure and eyes; Sweetheart backstage at the head of her bed (§3.4) | G-02 | Done (D-19) |
| G-24 | Mouthwashing separation rules: morphine never lowers her utterance rate below Stage baseline, no cut-away on any dose, script pass on `DIALOGUE.md`, add to `06 §1` table (08 C9) | none | Planned |
| G-25 | Shadow leak (08 C10) | R-08, G-02 | Planned |
| G-26 | Real backstage acts with a test that every consequence has a backstage animation event (08 C11) | G-02 | Planned |
| G-27 | The Look: one lucid 20 s gaze, sheet pulled away or hand reached, by Gaze/Tenderness (08 C12) | G-16 | Planned |
| G-28 | Lorraine's contradictory notes, cap 3 (08 C13) | G-03 | Planned |
| G-29 | Last offices after 3:10: eyes, jaw towel, washing, eyes reopening, rice bag (08 C14); advisor review required | none | Planned |
| G-30 | Take-home column in the jumpscare catalogue (08 C15) | G-08 | Done (D-34) |
| G-31 | Begin at the real hour, optional (08 C16) | none | Planned |
| G-32 | RELAX recovery metric in playtest telemetry, content note, aftercare card (08 C17) | G-14 | Planned |
| G-33 | Quitting is stepping out: dose saved before animation ends, Mary's eyes on the door on Continue (08 C18) | none | Planned |
| G-34 | The storm, the house and its Foley from real recordings | none | Done (9847a48) |
| G-35 | The storm night, the 1943 cellar and six endings | none | Done (f902abe) |
| G-36 | `tools/play_night.py` plays the night once per ending to the credits | G-35 | Done (46389e5) |
| G-37 | Praat PSOLA age and timbre, recorded breaths, teen Kayla | D-05 | Done (ed3830a) |
| G-38 | Photoscanned materials and furniture, built hospital bed, night exposure | none | Done (39de335) |
| G-39 | **Mary's character**: an elderly woman from the VICTUS MakeHuman pipeline (CC0 old-age targets), face blend shapes for the eyes, lids, jaw and breath, hair cards, nightgown, quilt as cloth. The most important art item (research/11 §1) | VICTUS characters | Planned |
| G-40 | Kitchen era fixes: replace the gothic chair, build a real 1970s counter run with drawers, add a 1979 refrigerator (PRODUCTION_BIBLE §3.2) | none | Done (D-41) |
| G-41 | Set dressing of a house nursed in for months (PRODUCTION_BIBLE §3.3): pill organiser, incontinence pads, the rented commode, cards on the mantel, a chair moved to the bedside | none | Planned |
| G-42 | C29 The oxygen falls: after the fuse, the backup cylinder's hiss falls slowly in pitch | Per-source pitch automation | Planned |
| G-43 | Cast voices: Mary, Paul, Kayla, Tess, Earl, the 1943 girl; Kokoro lines stay as the reference read | none | Planned |
| G-44 | Device test: an Android build on a mid-range phone at 30 fps for the vertical slice (research/11 §3) | D-38, D-39 | Planned |
| G-20 | Luau unit tests for the pure systems (`tools/test_luau.py` through `victus simulate`) | none | Done (D-14); add tests with each new pure system |

| G-45 | Eight hidden Evil Banana physical collectibles, persistent meta collection, fair clue chain, salt-ring ritual and optional VOID developer-room epilogue ([design brief](design/SECRET_CONTENT_AND_VOID_ENDING.md)) | Audit scene, profile save API and ending manager first | Planned |

## Known gaps (honest list)

- Mary is still primitives (G-39) and Paul has no body model; the Sweetheart is a lofted mesh. The house uses photoscanned materials and furniture (G-38), but the kitchen is out of era (G-40).
- Touch controls and the mobile tier have not been run on a phone (G-44). No profile has been taken on a real GPU; every render here was on a software rasteriser.
- All audio except VO is synthesised placeholder. Key lines (Mary's four intonations, "Palko", young Mary, Tess's call) need human actors.
- Light levels use an uncalibrated `LUMEN_TO_INTENSITY` of 0.015 in `tools/build_house.py`.
- Mirrors, markers and small props lack colliders; interaction uses view-cone proximity.
- The ENOUGH theme (double effect in hospice care) and the last offices scene (G-29) need review by a palliative-care clinician and by at least two people who cared for a dying parent at home (research 08 §6).
- Mouthwashing (2024) overlaps strongly with our premise (a mute patient dosed by the protagonist); G-24 must land before any public footage.
