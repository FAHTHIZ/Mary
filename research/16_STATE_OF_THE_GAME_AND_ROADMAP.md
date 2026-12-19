# 16. State of the game, consolidated findings and the ordered roadmap

December 18, 2026. Written after reading the whole repository at `033fa61` (122 commits: ROADMAP, research 00-15, every design and story document, all 70 Luau scripts, the tools, and every still in `design/shots` and `design/images`) and VICTUS at `0da4dbd` (ADRs up to 0405).

This document brings research 07-15 together with new outside research, states where MARY actually is, and fixes the order of work. It replaces nothing: research/13 stays the capability audit, research/15 the realism item list. Where they disagree, the newer evidence here wins and the older file is updated.

**Owner direction (December 18, 2026): mobile performance is out of scope for now.** The desktop High tier is the target. Phone work (G-44, research/14's device plan, research/15 P11's low tier) is parked, not deleted.

## 1. Where MARY is, honestly

Estimated against the finished game described in the production bible. Percentages are judgement from the evidence listed, not measurements.

| Area | Done | Evidence |
|---|---|---|
| Story, design, research | ~90 % | Story bible, five Stages, six endings, scare catalogue, production bible |
| Gameplay systems | ~75 % | ~48 systems implemented (the back-porch cigarette in D-95) and unit tested; `tools/play_night.py` reaches every ending headless. Not built: G-19 locked spaces (needs a decision), G-45 collectibles (X02 built in D-60, X03 in D-61, X04 in D-72) |
| Gameplay verified by people | ~10 % | No human playtest has ever happened (research/11 §4) |
| Characters | ~20 % | Mary is a MakeHuman mesh with SSS, but reads as a mannequin: no expression shapes, shrink-wrapped gown, stiff pose (`mary_skin_sss.jpg`). Paul has no body in his own view. The Sweetheart is a lofted shape |
| Lighting and image | ~30 % | Motivated sources and baked bounce exist, but every frame is one uniform orange: ADR-0403 white balance exists in VICTUS and MARY never set it; global orange fog indoors; bulbs with no fixture; black windows |
| Environment and props | ~35 % | Real dimensions, 657 trim pieces, the 1979 kitchen; but white placeholder boxes remain (the commode in `trim_marys_room_after.jpg`), rooms are underfurnished, nothing exists outside the glass |
| Audio | ~55 % | Real CC0 field recordings for storm and Foley; all voices are Kokoro placeholders |
| **Whole game** | **~40 %** | Design and code are far ahead of the image and the voices |

## 2. What the outside research says (new)

1. **Calibrated light first, then the camera.** Frostbite's move to PBR put every light in photometric units and drove exposure from a physical camera, validated against known real values (Sunny 16), so a scene could be lit once and stay consistent ([Lagarde and de Rousiers, Moving Frostbite to PBR, SIGGRAPH 2014](https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/course-notes-moving-frostbite-to-pbr-v2.pdf)). MARY already authors lumens and kelvin; what is missing is the camera side: white balance.
2. **Night interiors are shot tungsten-balanced, not daylight-balanced.** Cinematographers set the camera near 3200 K (or a custom 3600-4300 K) so practical lamps read warm but believable while moonlight goes blue; balancing for daylight makes tungsten "very orange (usually not desirable for realistic looking images)" ([Neil Oseman, The Art and Science of White Balance](https://neiloseman.com/the-art-and-science-of-white-balance/); [r/cinematography night-interior critique](https://www.reddit.com/r/cinematography/comments/1azj3hf/critique_my_shots_night_interior/); [TV Technology, A Spectrum of Color Temperatures](https://www.tvtechnology.com/opinions/a-spectrum-of-color-temperatures)). That is exactly MARY's defect: the renderer shows 2700 K bulbs as if adapted to D65.
3. **Domestic horror realism is mostly light and set dressing, not polygons.** Visage's house has interactive lights with no baked lighting at all: one shadowed point light where needed plus a low, shadowless, colour-matched point light standing in for bounce ([Visage lighting breakdown with the game's artist](https://www.reddit.com/r/VisageGame/comments/ngupcs/how_visage_handles_lighting_behind_the_scenes_pt_1/)). Critics single out its "half-washed dishes, crumpled tablecloths and newspapers scattered on a sofa" ([GamesRadar](https://www.gamesradar.com/visage-is-the-lovechild-of-pt-and-allison-road-and-is-way-eerier-than-both/)). MARY already bakes bounce per lamp state (D-44), which is better than Visage's approach; its gap is clutter and fixtures.
4. **RE7 built from real places and real scans.** Over half its assets were photogrammetry, and the team scouted Louisiana houses for reference ([Eurogamer](https://www.eurogamer.net/heres-some-of-the-delightful-folks-youll-meet-in-resident-evil-7); [Game Developer](https://www.gamedeveloper.com/design/how-i-resident-evil-7-i-s-devs-cultivated-horror-from-reality)). It later added screen-space subsurface scattering specifically for skin ([Xbox Wire](https://news.xbox.com/en-us/2018/03/28/xbox-one-x-enhanced-resident-evil-7-biohazard/)). For MARY: scanned CC0 props (Poly Haven) in place of every primitive box, and skin quality concentrated on Mary's face.
5. **Spend on light and texture before geometry.** Arm's guide: "Favor improved lighting effects and textures to increase final image quality, rather than using brute-force increases in geometry count" ([Arm Mali GPU Best Practices](https://armkeil.blob.core.windows.net/developer/Arm%20Developer%20Community/PDF/Arm%20Mali%20GPU%20Best%20Practices.pdf)). This holds on desktop as well and supports the order below.

## 3. The ordered roadmap

Ordered by how much of every frame it fixes, then by cost. Each item is one commit to `main` with before/after stills, `victus check` 0 problems, the Luau tests, `validate_scene.py` and ROADMAP updated.

| # | Item | Why now | Acceptance |
|---|---|---|---|
| R16-1 | **Done (D-57).** **White balance and grade** (research/15 P1): set `Environment.white_balance` so 2700 K lamps read warm, not orange; retune saturation | Every interior frame | A neutral grey surface under a house lamp reads R/B 1.1-1.5 (was > 2); moonlight reads blue |
| R16-2 | **Done (D-58).** **Clear indoor air** (P9): remove the orange exp² fog from the whole house | Every frame; free | Stills; no orange veil at 3-5 m |
| R16-3 | **Done (D-58).** **A fixture for every visible bulb** (P3): ceiling canopies and glass shades, the cellar pull-chain socket, a bulb that glows when lit | research/12 §4 "every light has a source" | No light in any still without a fixture; emissive follows the lamp |
| R16-4 | **In progress (D-59: concentrator; D-62: dresser, side table, tub, sink; D-63: radiator, furnace, oxygen cart; D-64: bathroom window, medicine cabinet, hat boxes, statue; D-65: kitchen chairs; D-67: reflection probes, shade glow; D-68: curtains; D-69: every room furnished; D-74: chux sleeve, soft bedding, monitor receiver, laundry basket; D-84: kitchen sink, Kelvinator cabinet, fuse box, bedside commode).** **No primitive boxes in sight**: replace placeholder boxes (the commode and others found in the stills) with built or scanned objects | Breaks realism instantly | Room stills show no untextured box |
| R16-5 | **Done (D-60).** **The posture beat** (X02): a guaranteed house change in a care task's seconds in Stage III+ | The bedside must stop being safe (research/11 issue 4) | Unit test; play_night logs it with its act |
| R16-6 | **In progress (D-66: neckline, skin tone; D-85: 15 blend shapes, pain, breath, blinks, lip sync, the jaw after death).** **Mary at the bedside** (P7): gown drape, face shapes, jaw with the rattle, the hand on the sheet | E18, the game's best idea, is only as good as her face | `mary_*` stills read as a person at 0.6-1.2 m |
| R16-7 | **Done (D-96: crouched and looking down the body slides back off the near plane; CI stills paul_stairs, paul_feet and paul_crouch (runs 50497373568, 50498426384) show boots on the floor and tread and no clipping; D-81: skinned body in the mirror and in his own view; D-82: the flashlight held in the right hand by IK; D-93: feet planted by foot placement, stairs checked by tools/check_feet.py; D-94: crouch checked, the eyes clear of the torso; measured headless, not yet seen in stills).** **Paul's first-person body** (P8) | research/12 Phase B gate | Look down, crouch, stairs without clipping |
| R16-8 | **Done (D-80).** **Windows that look out** (P4) and **ice on glass** (P10) | The night-glass motif | Lightning shows a real yard |
| R16-9 | **Done (D-79).** **Dust in lamp light** (P5) | Air that is lit | Visible only in beams |
| R16-10 | **In progress (D-83: 216 grime decals: dust, scuffs, hand grime on switches and doors, mould, water and soot damage).** **Set dressing density** (P6, G-41) | Lived-in house | No underfurnished room |

Parked by owner direction: G-44 device test, research/14 phone captures, P11 low tier.

## 4. What this document cannot claim

Nothing here has been played by a person, and every render in this repository is from a software rasteriser (lavapipe). Visual judgements are from stills at 960x540.
