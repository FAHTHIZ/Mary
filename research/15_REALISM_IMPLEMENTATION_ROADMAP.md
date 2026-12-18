# 15. Realism implementation roadmap

December 2026. Deliverable 4 (and 5, 6) of [research/12](12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md) §12, built on the audit in [13](13_REALISM_AND_RENDERING_AUDIT.md) and the baseline plan in [14](14_PERFORMANCE_BASELINE.md).

## How items are ordered

Perceptual gain per unit of cost and risk, adjusted by dependency. Colour and architecture come first because they are visible in every frame of the game, cost almost nothing at runtime, and nothing else depends on them being wrong. Character work comes next because it is the largest remaining gap in research/12's Phase B gate, but it is also the most expensive. Atmosphere comes after the spaces are credible, because dust in a bare box still reads as a bare box. Performance tiers come with the first physical device.

Each item ships as its own commit to `main` with before/after stills in `design/shots`, the checks in ROADMAP "How to verify", and ROADMAP.md updated (PRODUCTION_BIBLE §10).

## Items

| # | Item | Depends on | Gain | Runtime cost | Risk | Acceptance |
|---|---|---|---|---|---|---|
| P1 | **White balance and grade.** VICTUS ADR-0369 (temperature/tint before tonemapping); MARY sets a tungsten-leaning balance so lamps stay warm but not orange and moonlight/lightning read cold | none | Very high: every interior frame | One 3x3 per pixel | Low | Grey card under a 2700 K lamp reads warm-neutral (R/B between 1.1 and 1.5, not >2); moonlit window reads blue; engine unit tests pass; before/after stills |
| P2 | **Architectural trim.** Baseboards with cap and shoe, door casings with head and plinth blocks, window casings, stools and aprons, double-hung sashes with meeting rail, storm-window frames, picture rail (1920s Foursquare) | none | Very high: rooms stop reading as CG boxes | ~200 boxes, a few thousand triangles, static (lightmapped) | Low (render-only, colliders unchanged) | `validate_scene.py` 0 errors; colliders identical; re-bake; stills of every room |
| P3 | **Fixtures for every visible light.** Kitchen glass dome, bathroom vanity fixture, cellar pull-chain socket, hall ceiling fixture; switch plates and outlets | P2 | High: research/12 §4 "every light has a source" | Static meshes; emissive bulbs | Low | No light in any still without a fixture |
| P4 | **Windows that look out.** Exterior beyond the glass (sky gradient, ice-laden trees, the neighbour's porch light), roller shades and curtains tied back so the glass stays usable | P2 | High: the night-glass motif | A few static meshes outside; cards | Medium (must not break mirror/reflectance rules) | Mirror tests and Sweetheart glass rules unchanged; stills |
| P5 | **Dust motes** in lamp light only, tiered density, deterministic seed; **breath vapour** outdoors only (the house is heated: the gravity furnace needs no power, so interiors stay above the dew point) | P2 | Medium | GPU particles, ≤ 300 per lit room on High, 0 on Low | Medium (glitter look) | Visible only inside a beam; absent in mirrors by engine limit (documented); cost in 14 counters |
| P6 | **Set dressing density** (G-41 continuation): books, clothes on a chair, curtains, rugs, wall hangings, clutter of a nursed house | P2 | High | Instanced statics | Low | Rooms no longer read underfurnished |
| P7 | **Mary at the bedside**: gown drape (not shrink-wrapped), pillow scale, jaw and hand animation, face shapes compatible with VICTUS Eyes/Expression (ARKit names) | none | Very high, but costly | Skinned; LOD needed | High (respectful depiction, uncanny valley) | `g39_*` stills read as a person at 0.6-1.2 m in scene light |
| P8 | **Paul's first-person body**: arms and hands holding the flashlight, legs visible looking down, body matching the reflection | none | Very high (research/12 Phase B gate) | One skinned mesh in main view | High (camera clipping) | Look down/crouch/stairs without clipping; reflection matches |
| P9 | **Interior air**: remove the global orange exp² fog indoors, keep it outside and in the cellar where dust and damp justify it | P1 | Medium | Saves fog cost | Low | Stills; cellar still hazy |
| P10 | **Ice storm on glass and outside**: wetness/ice roughness on exterior surfaces, droplets on windows | P4 | Medium | Shader parameters | Medium | Lightning flash shows wet ice outside |
| P11 | **Quality tiers and budgets**: Mary LOD (63 k → < 20 k triangles on Low), shadowed-light counts per tier, reflection fallback per tier | 14 device | High on phones | Saves cost | Medium | 14 captures on a real phone |
| P12 | Engine items already in ROADMAP: R-08 shadow-only layer (G-25), R-04/R-05 audio (G-12), per-source pitch (G-42) | engine | Medium | small | Medium | Per ROADMAP |

## Engine decision log (research/12 §12.6)

| Change | Why game-side work is not enough | Status |
|---|---|---|
| ADR-0369 white balance | A grade must be applied in linear light before the tonemapper's curve; MARY can only tint lights, which changes the relationship between warm and cold sources instead of the viewer's adaptation. Lowering saturation (MARY's 0.85) only hides the cast | Done in VICTUS |
| R-08 shadow-only layer | A mesh cannot cast into shadow maps without being drawn; needs a render-layer flag in the renderer | Planned |
| R-04 HRTF, R-05 per-source filters | miniaudio graph is built by the engine; no script access to per-source nodes | Planned |
| Eye shading model | Cornea refraction and the wet line need a shading model; MARY can only approximate with a clear-coat sphere | Not started; after P7 |

## Test scenes (research/12 §11)

The §11 suite maps onto existing tools as follows. Items marked "new" are added with the item that needs them.

| §11 test | Tool / scene | Status |
|---|---|---|
| 1 Material test room | new: `tools/shoot.py --room material_test` (a hidden room in `build_house.py` with the house's materials under 2700 K, moon, flashlight, grazing light) | With P1/P2 |
| 2 Dark adaptation | `tools/shoot.py` sequence Mary's room → hall | With P1 |
| 3 Mirror continuity | existing mirror tests in `test_luau.py`; stills | Exists |
| 4 Mary close-up | `g39_*` stills | Exists, P7 |
| 5 First-person body | new with P8 | |
| 6 Care interactions | `play_night.py` | Exists (no hands yet) |
| 7 Door tests | `validate_scene.py` + `door.luau` tests | Exists |
| 8 Dust and beams | new with P5 | |
| 9 Breath vapour | new with P5 | |
| 10 Storm | opening stills | Exists, P10 |
| 11 Audio occlusion | listening pass | Not automatable here |
| 12 Worst case | 14 B6 | Plan |
| 13 Sustained mobile | 14 | Blocked on hardware |

## Progress

- P1 engine part: VICTUS ADR-0369 (white balance).
- P2 done (ROADMAP D-49): 657 trim pieces (styled per room face of each wall run) generated from `WALLS`. Deviation from the plan: the trim is not lightmapped and casts no shadows (thin pieces would need lightmap texels the 0.17 m baseboard cannot fill, and the lightmap is baked without them, so it stays valid); it takes the room's lights and probes. Remaining: exterior casings, stair skirt board.
