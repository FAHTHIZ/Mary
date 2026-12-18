# MARY: Production Bible

**Evil Banana. Version 1, December 18, 2026 (the complete overhaul, `ROADMAP.md` stage O).**

This is the one document every piece of the game is checked against: art, assets, characters, lighting, cameras, cinematics, sound, voice and performance. The story is in `story/STORY_BIBLE.md`, the systems in `design/GAME_DESIGN.md`, the mix in `design/AUDIO_DESIGN.md`, the physical rules in `design/PHYSICAL_REALISM.md`, and the reference study in `research/10_HORROR_EXCELLENCE_RESEARCH.md`. Where they disagree on a look or a sound, this document wins; where they disagree on a rule of the night, the story bible wins.

Scripts and tools cite sections of this file by number (§4 in `tools/build_house.py` and `tools/shoot.py`, §4.1 in `opening.luau`, §6 in `storm.luau`). Keep the numbers stable.

---

## 1. Pillars and scope

1. **The world is completely real; something stands where you cannot see.** Nothing teleports, no corridor repeats, no door opens onto the wrong room. All horror comes from the one place the camera is not pointing.
2. **Care is the game.** The verbs are a son's: give the drops, turn her, wet her mouth, hold her hand, talk to her. The horror uses those verbs; it never replaces them (research/10 §1.11).
3. **One night, one house, 72 minutes.** No new locations, no levels, no chapter select. Depth is added to existing verbs and spaces, never width (Visage's lesson, research/10 §1.3).
4. **Earned, fair fear.** The Sweetheart never cheats (research/10 §1.5). Every scare is one the player can later explain from the rules.
5. **Runs on a phone.** Every feature has a mobile tier (§9) or does not ship.

## 2. Visual direction

### 2.1 The motif: night glass

Silent Hill had fog; Mary has **glass at night** (research/10 §1.2, C27). With the lights on inside and the ice storm outside, every pane is a dark mirror reflecting about 4 % per surface (`glass.luau`). The frame is built around it:

- Every room has at least one dark reflective surface in a natural sightline from its door: a window, a mirror, the dead TV, the glass of a picture frame, the oven door.
- Reflections are never fake. If a reflection shows something, it is because the thing is in the reflected space (the planar mirrors and screen-space reflections are real renders of the scene).
- Lightning is the only time glass is a window again (`storm.luau` rule 4). The player sees the real yard for a fifth of a second.

### 2.2 Palette and exposure

| Source | Colour | Notes |
|---|---|---|
| 60 W incandescent (house lamps) | 2700 K | The only warm light. Pools, not fill. |
| The dead upstairs hall bulb | none | The hall upstairs is lit only by spill from doors. |
| Calder Works floodlights | low-pressure sodium, 589 nm orange | Through the back windows only; monochromatic, so colours vanish in it. |
| Ice-storm night | about 0.02 of a moon, blue-grey | Directional, no shadows worth seeing. |
| Flashlight (1998 two-D-cell) | 2900 K, a hot centre and a dirty ring | Cookie texture (§8.3). |
| Baby monitor LEDs | green to amber to red | The brightest saturated colours in the house. |

- Exposure: auto-exposure on, compensation -0.7 EV, so a lit room reads normally and a dark doorway is black, not grey. The eye should not adapt to see into the hall from a lit room; that is where it stands.
- Tonemapper ACES; no colour filter on the image. The grade is the lights. The camera is white-balanced for 3300 K (`Environment.white_balance`, VICTUS ADR-0403), the way a film crew balances for tungsten: 2700 K bulbs read warm white, not orange, and moonlight through the windows reads blue (D-57).
- Post: bloom 0.05 (only bulbs bloom), film grain 0.06 base (rising to 0.16 near it, `ui_fx.luau`, C22), vignette from the lens only. No chromatic aberration, no lens dirt, no motion blur (a body, not a camera).

### 2.3 References (what to look at, and why)

| Reference | Look at | For |
|---|---|---|
| Gregory Crewdson, "Beneath the Roses" | Suburban interiors at night, practical lamps only | How little light a room needs to be legible |
| Todd Hido, "House Hunting" | Lit windows from outside in bad weather | The exterior, and windows as the only warmth |
| Andrew Wyeth, "Christina's World", interiors | Worn, scrubbed surfaces; age without dirt | Materials: this house is clean and old, not filthy |
| *Hereditary* (2018), the house at night | Doorways as black shapes; the camera holding | Composition; Devotion's makers cite it for exactly this (research/10 §1.12) |
| Devotion, the 1980s apartment | Specific, culturally exact objects | Set dressing (§3.3) |
| RE7, the Baker house | Real architecture from a scouting trip | Build from real reference, not from what assets exist (research/10 §1.8) |
| 1998 hospice home photos (Lake County Hospice, public brochures) | The hospital bed in a living space | The bedroom: a domestic room taken over by medical equipment |

## 3. The world

### 3.1 The house

1418 Ondrej St, Calder, Indiana: a 1922 American Foursquare, two storeys and a cellar, timber frame, plaster on lath, oak floors, storm windows. Dimensions and room list are in `tools/build_house.py` (the only way the house is changed; never hand-edit `house.vscene`).

### 3.2 Era rules (November 1998)

Nothing newer than November 1998, and almost nothing newer than 1984 (the house stopped when Walter died). The kitchen was last done in 1979. The bedroom furniture is from 1953. Paul's things are the only 1990s objects: a Timex Indiglo, a Chicago Bulls cap, a pager, the 1997 cordless phone Tess sent.

| Wrong | Right |
|---|---|
| A gothic carved chair | A chrome-and-vinyl 1950s dinette chair, or a pressed-back oak kitchen chair |
| A white box for a counter | Painted wood base cabinets, a laminate (harvest gold or white boomerang) top with a steel edge band |
| No fridge, or a modern one | A 1979 Kelvinator or Frigidaire, harvest gold, top freezer, chrome handle |
| LED-white bulbs | 60 W A19 incandescents, 2700 K |
| Modern sockets | Two-prong outlets, push-button or toggle switches |

### 3.3 Required set dressing (C24)

Slovak-American Catholic, Lake County steel town. These objects are required, not optional; they are what makes this one family's house and nobody else's (research/10 §1.12):

- A crucifix over Mary's bed with a dried Palm Sunday palm tucked behind it.
- The Infant of Prague statue on her dresser, its robe changed by season (green, ordinary time).
- A Sacred Heart picture in the front room; a parish calendar from St. John the Baptist (a Slovak parish) in the kitchen, still on November 1998.
- Embroidered dish towels (the five rule towels, `towels.luau`) and ordinary ones.
- A plastic runner on the hall carpet; plastic covers on the front-room lampshades.
- A Folgers can of fuses in the cellar (`fuse_box.luau`).
- Hospice: the oxygen concentrator, its tubing, the comfort kit in the fridge door (morphine, lorazepam, atropine drops), the swabs, the chux pads, Lorraine's notes on the door.
- Walter: his recliner, his notebook on the side table, his Calder Works lunch pail by the back door, never moved.

## 4. Asset standards

### 4.0 Sources and licences

Only CC0 or self-made. Current sources: Poly Haven (models, materials), ambientCG (materials), MakeHuman CC0 base meshes through the VICTUS character pipeline, BigSoundBank (Joseph Sardin, CC0 sound), and procedural geometry from `tools/build_house.py` and `tools/make_figures.py`. Every library asset keeps its source folder and licence file under `game/assets/library/<source>/`.

### 4.1 The opening

The opening is the first minute every player sees and the strongest promise the game makes. Its shot list is `opening.luau`; it is held to these rules:

1. **One take, from black to control, no cuts.** The camera is Paul's eyes the whole time. He is waking, so the game holds the camera; it gives it back the instant he is standing.
2. **Sound first.** The first 12 seconds are black. In order: the house (rain on the roof, the concentrator through the wall), Paul's own breath as he surfaces (C20), far thunder, then the monitor's squelch and her voice. The player hears where they are and who they are for before they see anything.
3. **The first image is the monitor.** Lying on his side, his eyes open on the receiver 60 cm away, its LEDs moving with her voice. We see her as a light that answers sound. This also teaches the monitor as a sense before the game ever uses it.
4. **Weight.** He is 41 hours awake. Sitting up uses the "heavy" ease and takes 4.5 s; there is a held beat on the edge of the bed, looking down between his shoes, breathing. Nobody gets up quickly at 2 AM.
5. **The glass is introduced, not explained.** As he stands and turns to the door, the dark window passes through frame and holds him as a reflection for a moment. Then lightning: for 0.2 s it is a window. That is the whole tutorial for rule 3.
6. **The title is in the world.** "MARY" fades in over the black of the doorway he is about to walk into and is gone before he moves.
7. **No music.** Not one note until the game has earned it.
8. **The clock is real.** The night runs from the first frame; the opening spends 52 seconds of it.

### 4.2 Scale, density and budgets

| Item | Desktop (high) | Phone (medium) |
|---|---|---|
| Texel density | 512 px/m for walls and floors, 1024 px/m for anything within reach | Same assets; textures cooked at up to 1024 px with ASTC (VICTUS `export --target android`) |
| Hero props (bed, fridge, recliner, Mary) | up to 60 k triangles, 2 LODs | LOD1 (40 %) from 2 m |
| Room props | up to 8 k triangles | LOD1 from 3 m |
| Small clutter | up to 1.5 k triangles | culled beyond 6 m |
| Characters | Mary up to 40 k (face and hands are where the triangles go); the Sweetheart up to 15 k (it is a shape) | Mary LOD1 25 k |
| Materials per object | at most 2 | at most 2 |

### 4.3 Materials: the scan tint rule

Surfaces are photoscanned CC0 materials applied in world-space triplanar, so a 7 m wall and a 0.3 m strip show the same plaster at the same scale (ADR-0197). A per-entity `base_color` is a **tint relative to the scan's own average colour**, never an absolute colour: a tint of white leaves the scan as it was photographed. Never paint a scanned surface flat. Roughness and normal strength come from the scan and are only scaled (`HOUSE_MATS` in `build_house.py`).

### 4.4 Review stills

`tools/shoot.py` renders fixed cameras (Mary's room, the bed, the halls, bathroom, stairs, kitchen, front room, cellar, exterior) with the shipping lights, materials, fog and post and the scripts off. Every art change is committed with before and after stills in `design/shots/`. A still is reviewed at 100 % for: scale against Paul's 1.68 m eye, era (§3.2), light motivation (every lit surface has a visible source), and the scan rule (§4.3).

### 4.5 Naming

Entities: "Room Object Detail" in title case ("Kitchen Wall Clock"). Files: `snake_case`, the source folder kept for library assets. Audio: `<what>_<n>.wav`, never "final" or "v2".

## 5. Cinematic direction

### 5.1 The camera is a body

- Eye height 1.68 m (Paul is 1.80 m), crouched 1.0 m. A slow, irregular sway (`Cine.breath`) that follows his breath; the head bob of a tired man's walk, never a run.
- Field of view 70 degrees horizontal. No zoom, ever.
- No third-person shots in the night. The only time the camera is not his eyes is the epilogues.

### 5.2 Blocking before keyframes (C25)

Every directed beat is first blocked with stand-in stills: put the camera at the beat's key positions with `tools/shoot.py` (scripts off), check composition and light, and only then write the track in the script. RE7's team acted their dinner scene with paper props before building it (research/10 §1.8); this is our equivalent.

### 5.3 What the game may do to the camera (C21)

| Allowed | Never |
|---|---|
| Hold the camera while he is asleep, waking or paralysed (the opening, the Hag) | Turn the player's head toward the Sweetheart |
| Pin the body during an action (holding her hand) and the eyes' band during a care task (`posture.luau`) | Cut away from the player's view during the night |
| Take the body at an ending while leaving the eyes free | Shake, zoom or tilt the camera for a scare |

### 5.4 Composition

- Frame doorways as black shapes. The darkest area of the frame is behind the player, and the second darkest is a doorway he can see.
- Keep Mary's face readable from the door of her room: the bed is lit from the lamp on the far side so her face is toward the light when she looks at the door.
- Reflections are composed: in every room there is one place where standing to do a task puts a dark pane in the edge of frame behind you (the bed, the sink, the stove).

## 6. Sound: the storm and the house

The full mix is in `design/AUDIO_DESIGN.md`. These are the rules that matter most:

### 6.1 The storm (`storm.luau`, `atmosphere.luau`)

- Freezing rain sounds like rain: a hiss on the roof, a tick on glass, ice on branches. It is not snow.
- One thunder cell passes over between 2:10 and 2:55: far, nearer, overhead, receding. Thunder delay is distance / 343 m/s, exactly.
- Nothing repeats back to back: every pool is drawn without its last two picks.
- The rain breathes: slow bands between 0.55 and 1.0, and rare lulls where it thins to 0.2 for 15 to 35 s.
- Thunder never lands in the Director's PEAK or within 25 s of a scare: the storm does not compete with the house.
- Indoors the outside is low-passed at 2.6 kHz (1922 walls and storm windows). Outside the low-pass opens.
- In Stage V and during her apnoeas the storm itself is pulled down. Her silence is the loudest thing.

### 6.2 The body (C20)

- Paul's breath plays from inside his head (no position): about 14 a minute at rest, faster and shallower with fear and effort, with shaky catches below Nerve 45. It is mixed under the rain. If a playtester comments on it, it is too loud.
- His heartbeat is the presence bus heartbeat from `AUDIO_DESIGN §2.2`, mapped from Nerve and the Sweetheart's distance (62 to 118 BPM), inaudible at rest and felt at its loudest. It stops with his breath during her apnoeas.
- After the fuse, a hard breath after hurrying is a sound the Sweetheart can hear (`Silence.NOISE.hard_breath`).

### 6.3 Silence

Silence is a sound with a budget. Each Stage has at least one stretch of 20 s or more with nothing but the room tone and her breath. The fuse (about 2:47) removes the concentrator's hum, and the absence must be heard: nothing new is added for 10 s after it.

## 7. Characters

### 7.1 Mary Orris (67)

- Body: 1.58 m, 41 kg after six weeks of pneumonia, on her back or side under a quilt and a cotton sheet, hair white and thin, set the week before by a parish volunteer and now flattened on one side.
- Face: the face of a woman who has lived in steel-town weather, but not haggard: thin, cheeks hollowed, lips dry and slightly parted (oxygen cannula at the nose, its tubing over the ears). Eyes pale grey-blue, the right lid lower since the stroke. Upper face expressive (her eyes are the one honest sense in the house, `mary_eyes.luau`), lower face weak on the right.
- Animation: eye direction and lids (blink, half-lid), jaw (open with the rattle, slack in Stage V), breath (chest and blanket rise), the hand picking at the sheet in Stage I. No lip sync beyond jaw open-close for "Who's that?"; aphasic speech is slow and slurred.
- **Current state (D-43).** `tools/make_mary.py` builds her from the MakeHuman CC0 base mesh and old-age targets: posed on her back, head flexed onto the pillow, the right lid and mouth corner down, dentures out, hair a thin alpha shell over a scalp painted with hair, the cannula over both ears. Real eyeballs (`Mary Eye`, `Mary Iris`) sit in the sockets and are aimed by `mary.luau`; a separate closed-lid part replaces them when she closes her eyes. The quilt, gown and sheet rise with each breath.
- Wardrobe rule: the nightgown is washed powder-blue flannel with a small white sprig. Not pink or rose: under the 2700 K lamp a rose gown read as bare skin. Cloth bridges the body's hollows; it never shrink-wraps the anatomy. The sheet is turned down over her chest, below the collarbones.
- Still missing: skin subsurface (she reads slightly waxy), the jaw opening with the rattle, the hand picking at the sheet, and a mobile LOD (the skin is 63k triangles after one Catmull-Clark pass; the phone tier wants under 20k).

### 7.2 Paul Orris (38)

Seen only in mirrors and through his hands. 1.80 m, heavy-shouldered, a flannel shirt over a Calder Works union T-shirt, jeans, work boots (he slept in them). His reflection must match his body exactly: the same clothes, the same height, the same delay (none).

### 7.3 The Sweetheart

A tall figure (2.0 m), slightly stooped, in a dark wool overcoat and cap, too close behind. In shadow it is a shape with no detail. When it wears a face, the face is fully rendered and its upper half never moves (`STORY_BIBLE §3`). It casts no shadow when it is frontstage, except for the single shadow leak (C10). It is never lit by the flashlight; the flashlight never reaches behind you.

### 7.4 Voices

| Character | Direction |
|---|---|
| Paul | Low, quiet, Chicago-Calder, a man who has learned not to raise his voice in this house. Never performs. Three takes per line by Nerve (steady, shaken, breaking). |
| Mary | Four intonations of "Who's that?" (recognition, pain, whisper, flat) and, once, "Palko." Thin, dry, slow. |
| Tess | Precise, warm, angry when frightened; a nurse's vocabulary. Microcassette and phone line. |
| Earl | 71, tired, gentle, then calm in the wrong way. Baby-monitor crosstalk only. |
| The Sweetheart | Paul's own voice, whispered and slowed, 70 Hz roughness, close behind the left ear. |
| Kayla (borrowed) | A child's voice that is not quite a child's: Kokoro blend pitched up with light roughness. |
| Young Mary | 12, terrified, Slovak-accented English. |

All voices are rendered with Kokoro TTS and the humaniser (`tools/voice/`). The honest limit: TTS is a placeholder for Mary's four intonations, "Palko", young Mary's scream and Tess's call, which should be recorded by actors (`tools/voice/README.md`).

## 8. Lighting

### 8.1 Rules

1. **Every light has a visible source** in the room or through a window. No fill lights, no rim lights.
2. **Light makes doors.** Switching a lamp on turns that room's windows into mirrors (`glass.luau`). Lighting is gameplay, so a light's position and power are design decisions recorded in `build_house.py`.
3. 60 W bulbs only, in fittings of the era: a drum shade in Mary's room, a ceiling glass dome in the kitchen, a bare bulb on a pull chain in the cellar, the dead hall bulb.
4. **Bounce is baked, never faked.** `tools/bake_house.py` bakes the indirect light of every lamp state in `bounce.luau`; a change to the house or a lamp means a re-bake. A new lamp state that matters to the night gets its own bake rather than a fill light.
5. Shadows: every house bulb casts shadows on high; on medium, only the nearest two lights to Paul cast shadows (VICTUS local shadow tiles).

### 8.2 Values

`build_house.py` `bulb()` takes lumens and kelvin; `LUMEN_TO_INTENSITY` maps to engine units. A 60 W incandescent is 800 lm at 2700 K. A lit room's floor sits at 20 to 60 lux under its lamp and under 5 lux in its corners (`PHYSICAL_REALISM.md`).

### 8.3 The flashlight

A 1998 Eveready two-D-cell flashlight: 2900 K, a hot centre with a dirty ring from the reflector (a spot cookie), 12 m range, a 40-degree cone. It dims as its batteries sag (it is not a resource meter; it is old). Turning it on in the dark is a sound.

## 9. Performance and platforms

### 9.1 Targets

| Tier | Hardware class | Target | Settings |
|---|---|---|---|
| High | A desktop with a 2019 mid-range GPU (GTX 1660 class) | 60 fps at 1080p | `quality: high` |
| Medium (phone) | A 2021 mid-range Android phone (Snapdragon 778G or Dimensity 900 class), Vulkan 1.1 | 30 fps with dynamic resolution | `mobile_quality: medium`, `mobile_target_fps: 30` |
| Low | Integrated graphics, GLES 3.0 phones | 30 fps at reduced resolution | `quality: low` |

These are targets, not measurements. VICTUS's rule applies: a performance claim names the build, device, driver, workload and quality profile (`VICTUS/docs/PERFORMANCE_STRATEGY.md`). Numbers measured in this repository so far are counters (triangles, draws, visible meshes) from `victus run --profile` on Mesa lavapipe, which is a CPU rasteriser; they are useful for regressions and useless as frame times.

### 9.2 Budgets per frame (counters, measured with `--profile`)

| Counter | Budget (any room) |
|---|---|
| Visible meshes | 400 |
| Draw calls | 600 |
| Triangles | 1.5 M (high), 600 k (medium) |
| Shadow triangles | 1.0 M (high), 300 k (medium) |
| Local lights in view | 8 |
| Planar reflections | 1 active at a time (the one Paul looks into); others use SSR or the probe |

### 9.3 Touch

VICTUS has no on-screen sticks; games read touches directly (`VICTUS/docs/ANDROID.md`). Mary's touch layout (`scripts/touch.luau`): the left half of the screen is a floating move stick (pushed to its edge, he hurries), the right half drags to look, a tap on the right half is Interact, a long press on the right half is Hold (her hand, his breath, the hand mirror), a two-finger tap is Speak (held, he hums), a double tap on the left is crouch, and a quick downward flick on the right is look-back. No buttons are drawn: there is nothing on screen that is not the house.

## 10. Review checklist (every change)

1. `victus import game` and `victus check game`: 0 problems.
2. `python3 tools/test_luau.py` and `python3 tools/validate_scene.py`: all pass.
3. `python3 tools/play_night.py`: every ending reaches the credits.
4. Art: before and after stills (§4.4).
5. Sound: listened to in context, on headphones and on a phone speaker.
6. Docs: `ROADMAP.md` updated in the same commit.


---

## 11. Photorealism and physical-presence production mandate

MARY's visual target is literal photorealism, achieved through a coherent combination of rendering, lighting, materials, atmosphere, character presentation, animation, physical interaction, audio and temporal stability. It must not be reduced to texture resolution or a handful of expensive effects.

The mandatory research and production assignment is [research/12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md](../research/12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md). It defines the required game studies, VICTUS/MARY capability audit, dust and breath-vapor requirements, character/body work, interaction and collision validation, performance baselines, scalable quality tiers and implementation gates.

**Optimization is a first-class requirement.** The performance targets in this bible are targets until measured on named hardware. Any claim of performance must include the build, device, driver, workload, resolution, quality profile and frame-time evidence. Software-rasterizer timings are not representative GPU benchmarks.

No visual feature is complete until it is integrated, validated in motion and its performance cost is measured. High, medium and low tiers must preserve the essential visual language and gameplay information. The agent must follow the research-first, phased execution gates in the linked assignment.
