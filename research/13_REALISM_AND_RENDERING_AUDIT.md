# 13. Realism and rendering audit: what VICTUS and MARY actually do

December 2026. Deliverable 2 of [research/12](12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md) §12. Written after reading the whole Mary repository at `c86cae1` (110 commits) and VICTUS at `6bdc9e8` (README, ROADMAP, KNOWN_LIMITATIONS, TECHNOLOGY_DECISIONS up to ADR-0368, the tonemap and post plumbing, the scene renderer and the runtime copy of `Environment`), and after looking at every still in `design/shots`.

Every row has one status, using research/12's labels:

- **Verified**: checked at runtime in this repository (a `victus simulate` test, `tools/play_night.py`, `tools/validate_scene.py`, or a rendered still in `design/shots` that shows it working). On VICTUS's side, "verified" means a test in the engine's suite; every render was on Mesa lavapipe.
- **Unverified**: implemented, but no runtime evidence in this repository.
- **Partial**: some of it exists; the part named is missing.
- **Documented only**: written down as a rule or plan; no code.
- **Missing**: neither code nor plan.
- **N/A**: does not apply to MARY.

There is no physical-GPU evidence for anything in this document (see [14](14_PERFORMANCE_BASELINE.md)). "Verified" never means "fast".

## 1. Image formation

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Linear-light HDR pipeline | RGBA16F scene colour, sRGB-decoded textures, sRGB output | Default | Verified | Engine GPU tests |
| Tone mapping | none / ACES / neutral / Reinhard / AgX | `aces` | Verified | ACES pushes saturated warm light towards yellow-orange; AgX desaturates highlights more gracefully (§6 below) |
| Exposure | Manual + auto exposure (histogram, EV limits) | 1.6, comp −0.7, auto −3..+2 EV | Verified | D-38 night exposure; stills show plausible levels |
| **White balance** | **None until ADR-0369** | Image shown as if adapted to D65 under 2700 K lamps | **Missing → implemented in VICTUS (ADR-0369), not yet used by MARY** | The single largest colour defect: every interior still is a uniform orange (`g38_*`, `gi_*`). See [15](15_REALISM_IMPLEMENTATION_ROADMAP.md) P1 |
| Saturation / contrast | Global | 0.85 / 1.05 | Verified | Saturation 0.85 was masking the orange cast; revisit after white balance |
| Bloom | Threshold + intensity | 0.05 / 1.0 | Verified | Restrained, correct for practicals |
| Vignette, CA, grain | ADR-0146 lens imperfections | 0.35 / 0.002 / 0.06 | Verified | Within photographic norms |
| Anti-aliasing | TAA / TAAU, MSAA option | Engine default per tier | Unverified | No temporal-artifact review in motion (research/12 §3); needs video |
| Interior fog | Exp / exp² / height / volumetric | Exp² density 0.03, colour (0.04, 0.03, 0.02) in every room | Partial | research/12 §5 says indoor air stays clear unless motivated. 0.03/m exp² is mild (≈1 % at 3 m) but it is tinted orange and applies to the whole house. Decide per area, see 15 P9 |

## 2. Lighting and shadows

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Motivated practicals | Point/spot/area lights, Kelvin colour in builder | 17 lights: 2700 K bulbs, 2900 K flashlight, sodium floodlight, moonlight directional 0.02, lightning | Verified | `bulb()` in `tools/build_house.py` |
| Photometric units | Intensity is unitless; MARY converts lumens with `LUMEN_TO_INTENSITY = 0.015` | All bulbs | Partial | The constant is uncalibrated: not derived from candela or a known exposure. Relative levels are right; absolute exposure is set by eye |
| Visible sources | n/a | Several bulbs have no fixture mesh (kitchen, bathroom, cellar, hall) | Partial | research/12 §4 "does every visible light have a credible source?" fails for floating bulbs. 15 P3 |
| Baked bounce light | CPU lightmaps (irradiance + direction), SH9 probes | D-44: six lamp-state bakes swapped by `bounce.luau` | Verified | Bake uses constant base colour; scanned `.vmat` albedo corrected to texture mean |
| Real-time shadows | Cascades, local shadow tiles, contact shadows (sun only) | 14 shadowed lights | Verified | Contact shadows do nothing for point lights (engine limit) |
| Ambient occlusion | SSAO | 1.2 / 0.5 m | Verified | |
| Flashlight | Spot light | 2900 K spot, 12 m, battery script | Partial | No measured beam profile; no reflector-imperfection pattern |
| Lightning | Directional flash + interior response | `storm.luau` | Verified | Exterior and interior coherence checked in opening stills (`opening_*`) |
| Moonlight / exterior | Directional 0.02 | Through windows | Partial | Windows read as black: no visible exterior (sky, trees, ice) beyond the glass. 15 P4 |

## 3. Reflections and glass

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Planar mirrors | One full planar reflection per frame (nearest), others use fallback colour; opaque only | 20 `Mirror` components (mirrors, windows, hand mirror) | Verified | D-10/D-11/D-25; reflections omit particles and fog (engine limit) |
| Reflection-only layer | `reflection_only`, `main_only` | Sweetheart, Paul's body | Verified | Sweetheart only in glass is a core rule |
| Shadow-only layer | Missing (R-08) | Shadow leak G-25 | Missing | Engine change, 15 P12 |
| Glossy SSR | Opaque SSR (not on GLES) | Default | Unverified | |
| Window glass | Mirror + reflectance from lighting (`doors.luau`) | Night-glass motif | Partial | No frames, sashes, muntins or storm windows; the glass is a rectangle in the wall. 15 P2 |

## 4. Materials and geometry

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| PBR materials | metal/rough, ORM, normal, clear coat, sheen, anisotropy, SSS | Scanned CC0 Poly Haven/ambientCG materials (G-38) | Verified | |
| Furniture | glTF import | Poly Haven scans fitted into greybox colliders (G-38), built hospital bed, 1979 kitchen (D-41) | Verified | Sparse: rooms read as underfurnished |
| **Architectural trim** | n/a (game geometry) | **None**: no baseboards, door casings, window casings, sills, picture rail, ceiling fixtures | **Missing** | A 1920s American Foursquare would have all of these; their absence is why rooms read as CG boxes. 15 P2 |
| Window treatments | Cloth sheets (ADR-0205) or static meshes | None | Missing | 15 P4 |
| Bevels / imperfections | Authoring | Box walls with hard 90° edges | Partial | Trim hides most wall/floor/ceiling seams |
| Wetness / ice | Environment wetness, puddles | Not used | Missing | Ice storm is audio-only outside; 15 P10 |

## 5. Characters

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Mary model | MakeHuman pipeline, skinning, morphs | `tools/make_mary.py`: CC0 MakeHuman old-age mesh, gown, quilt, pillow (D-47) | Verified (stills `g39_*`, `mary_*`) | ROADMAP's "Known gaps" still says "Mary is still primitives (G-39)": stale, corrected with this audit |
| Mary skin | SSS per material (no screen-space diffusion) | D-48: SSS colour 0.80/0.24/0.16, thickness 0.55 | Verified | |
| Mary eyes | Eyes component (ADR-0362); no eye shading model | `mary_eyes.luau` drives gaze/lids | Partial | No cornea/wet line; VICTUS Eyes and Expression need ARKit-named shapes Mary's mesh doesn't have |
| Mary hair | Cards; Groom has no strand rendering | Hair cards | Partial | |
| Mary face at bedside | n/a | Mannequin-like in `g39_mary_close.jpg`; gown shrink-wrapped to the body | Partial | 15 P7 |
| Mary on low tier | Mesh LOD (meshoptimizer) | 63 k-triangle skin, no authored LOD | Partial | 15 P11 |
| Paul's first-person body | Skinned mesh, IK | `paul.glb` (D-81): skinned, animated, a headless copy in the main view and the whole man in reflections; no flashlight-hand IK yet | Partial | research/12 §6 calls floating viewpoints a blocker. 15 P8 |
| Sweetheart | Reflection-only figure | `sweetheart.glb` | Verified | Preserve |

## 6. Atmosphere and weather

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Dust motes | CPU/GPU particles, lit particles (engine `gpu_lit_particle_tests`) | None (0 emitters in `house.vscene`) | Missing | 15 P5 |
| Breath vapour | Particles | None | Missing | Interior is heated (gravity furnace needs no power), so not indoors; outdoors only, if Paul goes outside. 15 P5 |
| Rain / ice on glass | Precipitation, wetness | Audio only (six rain beds) | Missing | 15 P10 |
| Volumetrics | Volumetric fog | Not used | N/A for now | Only where motivated (floodlight through ice, flashlight in cellar dust) |

## 7. Audio

| Item | VICTUS capability | MARY's use | Status | Notes |
|---|---|---|---|---|
| Ambience and Foley | Buses, 3D, streaming, reverb send, ducking | 77 CC0 field recordings processed by `tools/build_audio.py` (G-34) | Verified | Not placeholder synthesis; only call-progress tones, the monitor squeal and tinnitus are generated |
| Voices | n/a | Kokoro TTS reference reads processed with Praat (G-37) | Partial | Cast recordings are G-43 |
| HRTF / per-source filters | Missing | R-04 / R-05 | Missing | Engine work |

## 8. Physical validation

| Item | Status | Notes |
|---|---|---|
| `tools/validate_scene.py` gaps, door clearances, stair rise, reachability | Verified | G-09; 0 errors at `c86cae1` |
| Collider/render mismatch for scanned furniture | Partial | Colliders are the greybox boxes; scans are fitted inside, so a scan smaller than its box leaves an invisible margin |
| Hands contacting objects | Missing | No first-person hands |

## 9. Performance

| Item | Status | Notes |
|---|---|---|
| Physical-GPU frame times | Missing | No phone or desktop GPU in this environment; see [14](14_PERFORMANCE_BASELINE.md) |
| Quality tiers for MARY | Partial | VICTUS device classes and tiers exist; MARY has no per-tier budgets |
| GPU timestamps | Missing in engine | CPU profiler only |

## 10. What this audit changes in the plan

1. Colour is wrong everywhere and is a cheap fix: white balance (engine ADR-0369, done) plus a grade retune.
2. The rooms read as boxes because the trim a real house has is missing; this is game-side geometry and costs few triangles.
3. The windows, the most important surfaces in the game (the night-glass motif), are the least finished.
4. Mary is far past "primitives", but her face and gown still read as a mannequin at the bedside.
5. Paul has no body in his own view.
6. Nothing about performance can be claimed until a physical device is profiled.

[15](15_REALISM_IMPLEMENTATION_ROADMAP.md) orders the work.
