# 12. MARY: Photorealism, Physical Presence and Extreme Optimization

**Assignment date:** 18 December 2026  
**Engine:** VICTUS  
**Status:** Mandatory research, audit and production workstream. Extends the existing horror and gameplay assignments.

## Mission

Make MARY look, sound and behave as though the player is physically occupying a real, specific house on a cold November night in 1998. The target is not an attractive screenshot or a collection of expensive effects. It is a coherent, convincing world in motion.

The user means photorealistic literally. Treat realism as the combined result of geometry and scale, materials, lighting, shadows, indirect illumination, reflections, atmosphere, weather, human anatomy, skin, eyes, hair, clothing, animation, physics, collision, contact, audio, camera behaviour and temporal stability. These systems must reinforce one another. A detailed texture cannot rescue incorrect proportions. Fog cannot rescue poor lighting. A detailed character cannot feel real if feet slide, hands pass through objects, or the body has no weight.

**The ambition is uncompromising visual and physical credibility with a small, controlled performance footprint.** Do not achieve realism by blindly increasing polygon counts, texture sizes, light counts, samples, particle counts or resolution. Find the most convincing result per millisecond, byte and watt.

## 1. Non-negotiable working rules

1. Research before major implementation. Study games and rendering projects praised for realism, identify the techniques and trade-offs, and explain why the result convinces players.
2. Inspect VICTUS before proposing engine work. Trace existing rendering, material, lighting, shadow, reflection, post-processing, particle, animation, physics, audio and profiling capabilities.
3. Audit MARY at runtime. Code presence is not proof. Test gameplay, animation, lighting, sound, collisions, frame pacing and visual quality on real hardware.
4. Preserve the art direction: grounded 1998 domestic psychological horror, not glossy sci-fi or a generic horror asset pack.
5. No isolated feature delivery. A feature is not done until it integrates with the scene and passes visual, physical, gameplay and performance checks.
6. No fake realism. Do not hide geometry or collision defects with darkness, camera tricks or hand-picked screenshots.
7. No unmeasured optimization claims. Record hardware, driver, build, scene, resolution, quality settings, frame-time percentiles, CPU/GPU timings and memory.
8. Protect the low-end objective. Every major feature needs scalable quality tiers and a credible fallback.
9. Avoid gratuitous complexity. Every system must earn its GPU, CPU, memory, storage and authoring cost.
10. Keep the player experience primary. Realism should strengthen caregiving, vulnerability, spatial understanding and dread.

## 2. Research: learn what “looks real” actually means

Conduct deep comparative research into games and real-time rendering projects whose realism is widely praised. Use developer talks, technical presentations, postmortems, interviews, rendering articles, art and animation breakdowns, and credible critical analysis.

Study at least 10 games in deep technical/visual teardowns and at least 20 in a wider comparison. Candidate references include:

- The Last of Us Part I and Part II: character performance, facial animation, materials, environment detail and grounded interaction.
- Red Dead Redemption 2: weather, wetness, mud, snow, vegetation, animation, animal behaviour and systemic world detail.
- Alan Wake 2: lighting, volumetrics, materials, reflections, composition and performance trade-offs.
- Senua's Saga: Hellblade II: facial capture, skin, eyes, hair, lighting and the difference between controlled cinematics and interactive gameplay.
- Metro Exodus Enhanced Edition: ray-traced global illumination, indirect lighting, exposure and scalability.
- Resident Evil 2/4 remakes and Resident Evil 7: believable spaces, material/weather response, character animation, props and domestic realism.
- The Callisto Protocol: character rendering, skin, lighting, animation and the gap between visual fidelity and gameplay performance.
- Death Stranding 2: materials, terrain, weather, character/environment interaction and visual consistency.
- Unrecord and Bodycam: body-camera presentation, exposure, motion, post-processing and image artifacts. Separate demonstrated techniques from marketing claims.
- Silent Hill 2 Remake: fog, lighting, wet surfaces, atmosphere and spatial composition.
- Visage and P.T.: domestic interiors, low-light readability, reflections, subtle environmental change, sound and player attention.
- The Vanishing of Ethan Carter: photogrammetry, scanned assets and scan-based workflow limitations.
- A Plague Tale: Requiem: lighting, material detail, character/environment integration and scene density.
- Horizon Forbidden West: skin, hair, foliage, water, materials, animation and scalability.
- Ghost of Tsushima: wind, foliage response, particles, weather and composition.
- Unreal Engine 5 sample projects and MetaHuman demonstrations: Lumen, Nanite, virtual shadow maps, temporal reconstruction, digital humans and actual hardware costs. Treat sample scenes separately from shipping-game results.

Replace or expand this list where stronger primary evidence exists. Do not force every game into every category.

For each deep teardown document: exact scene and version/platform; reliable source; what makes it feel real; confirmed techniques versus inference; behaviour in motion; response to lighting/weather/camera movement; character/object contact; temporal stability; measured performance and hardware where available; why players/critics praise it; limitations and criticism; what MARY should adopt, adapt or reject.

Build a comparison matrix covering geometry, scanning/photogrammetry, PBR materials, direct/indirect lighting, shadows, reflections, transparency, volumetrics, weather/wetness, particles, human rendering, first-person body, animation, physics, audio, camera/post, CPU/GPU/memory/storage cost, scalability and low-end fallbacks.

Deliver a MARY-specific realism doctrine: prioritized rules supported by evidence and measurable acceptance criteria. Do not write vague conclusions such as “use better lighting.”

## 3. Whole-scene rendering and image formation

Audit the VICTUS rendering path and MARY's actual settings from scene data through geometry, material evaluation, lighting, shadows, reflections, atmosphere, transparency, post-processing, temporal reconstruction and display.

Investigate:
- Linear-light workflow, colour spaces, texture import, mip generation and output transforms.
- PBR response: base colour, metalness, roughness, normal maps, ambient occlusion and material-specific parameters.
- Texture scale, texel density, filtering, anisotropy, mip transitions and compression artifacts.
- Geometric scale, bevels, silhouettes, surface imperfections and believable construction.
- Direct lighting, inverse-square attenuation, source size, colour temperature, bounce light and contact darkening.
- Shadow bias, acne, peter-panning, cascades/local shadow tiles, contact shadows, temporal stability and update cost.
- Planar reflections, screen-space reflections, probes and fallback hierarchy. Reflected geometry, animation, lighting and materials must remain consistent.
- Glass, mirrors, polished wood, metal, ceramic, skin, fabric, plaster and wet surfaces. No generic shiny shader for everything.
- Exposure/adaptation, tone mapping, bloom, grain, vignette, sharpening and anti-aliasing.
- Temporal artifacts: ghosting, shimmer, flicker, disocclusion, reflection popping, shadow crawling and particle instability.
- Native output quality and dynamic-resolution minima.

Do not automatically add ray tracing, path tracing or expensive global illumination. Determine what VICTUS supports, what can be improved within its architecture, and the measurable benefit and cost. Prefer the least expensive technique that achieves the perceptual target.

## 4. Lighting and darkness

Preserve the production bible's motivated-light rule, 1998 practical sources, cold storm exterior and night-glass motif. Audit every room and important gameplay angle:

- Does every visible light have a credible source?
- Is falloff plausible for the source and room?
- Are indirect contributions credible, or are surfaces uniformly lit?
- Are shadows attached to objects and stable as the player moves?
- Do skin, fabric, wood, glass and metal respond differently?
- Does lightning illuminate exterior and interior coherently?
- Does the flashlight have a credible beam profile, hotspot, falloff, reflector imperfections and battery behaviour?
- Does exposure adapt plausibly between lit rooms and dark hallways?
- Do reflections change correctly when lights switch?
- Are objects legible without destroying intentional darkness?

Build a repeatable lighting/material test room. Capture calibrated comparisons for high, medium and low profiles. Record light counts, shadowed lights, shadow work, reflection cost and frame time. Do not add fill lights just to expose every corner. Intentional darkness is not the same as broken black clipping.

## 5. Atmosphere, particles and weather

Build a coherent atmosphere, not a generic fog overlay.

### Dust and airborne particles
Develop a restrained dust/mote system for shafts of light and still interiors. Particles need varied size, opacity, depth, drift and lifetime; should be visible primarily when illuminated; respond subtly to air currents and nearby movement/door opening; respect room boundaries; and never resemble glitter or indoor snow. Use efficient instancing/batching or a cheaper shader/volume method where appropriate. Provide density tiers, distance culling, spawn budgets and deterministic test seeds. Avoid expensive per-particle simulation without perceptual benefit.

### Breath vapor
Investigate visible breath condensation, also called breath vapor. It is warm, moist exhaled air condensing in cold ambient air, not smoke. Do not show it constantly. Use plausible temperature, humidity and airflow assumptions. It must follow Paul's exhalation and mouth position, dissipate naturally, remain subtle and avoid face clipping or obscuring interactions. Decide whether the house interior is actually cold enough. Do not force the effect indoors merely because it looks cinematic.

### Weather and surfaces
Study rain, ice, wind, condensation, frost and wetness. Check windows, exterior surfaces, gutters, roof, porch, trees, clothing and footwear. Wetness should affect roughness/specular response and accumulation plausibly. Avoid making every surface uniformly wet. Droplets, runoff and puddles must be tied to exposure and weather.

### Volumetrics
Investigate light shafts, atmospheric scattering and room-scale haze only where physically motivated. Keep indoor air mostly clear unless dust, moisture or an established source justifies visible density. Measure overdraw and fill-rate cost.

## 6. Human realism: Mary, Paul and the Sweetheart

Human characters are not ordinary props. Their faces, hands, movement and contact are among the strongest cues of physical reality.

### Mary
The current experience audit identifies Mary as primitive geometry. This is a critical blocker. Build a production character through the VICTUS character pipeline and a suitable licensed or self-created base. Research and implement credible age-appropriate proportions, face topology, eyelids, eyes, lips, jaw, skin roughness/subsurface response, hair, clothing, bedding and oxygen tubing. Add restrained eye direction, blinking, breathing, chest/blanket movement and hand behaviour consistent with the story. Her face must hold up at actual bedside distances and under actual scene lighting, not only in a bright model viewer. Depict her respectfully; do not turn illness or disability into horror decoration.

### Paul: first-person body and reflection continuity
Paul must feel like a person occupying the camera, not a floating viewpoint with occasional hands. Audit the existing body model and reflection-only layer. Define and implement coherent torso, shoulders, arms, hands and visible legs; correct clothing and footwear; body animation aligned with camera and movement; grounded gait, foot placement, weight shift, stops, turns, crouch, stairs and recovery; breathing/fatigue/fear motion; hand reach, grasp, contact and release; and camera/body alignment without clipping. Reflection appearance must match body scale, clothing, pose and timing. No missing limbs, mismatched clothes or pose discontinuities.

Do not settle for floating hands. Do not add a full visible body if it causes constant camera clipping; solve the camera/body relationship.

### The Sweetheart
Preserve its established rules and silhouette. Its realism comes from credible anatomy, clothing, weight, pose and reflection behaviour when visible. Supernatural absence of expected cues should remain deliberate. Do not add generic monster detail that undermines restraint.

## 7. Animation, contact and environmental interaction

Objects have mass, surfaces have friction, bodies occupy space, and actions take effort. Audit:
- Door handles, hinges, swing arcs, stops, latches, contact and sound.
- Doors interacting safely with walls, furniture and the player.
- Hands contacting handles, switches, drawers, cups, flashlight, mirror, bedding and care objects.
- Care tasks: turning, supporting, swabbing, adjusting bedding and holding Mary's hand. Hands must not float, pass through her or teleport.
- Pickup, placement, dropping, rotation, collision, friction and resting positions.
- Furniture contact, footstep grounding, stairs, crouch clearance and body collision.
- Cloth, bedding, tubing and small-object motion where it materially improves credibility.
- Animation transitions, foot sliding, hand snapping, joint popping and clipping.
- Surface-specific footsteps and contact audio.
- Door/object sounds synchronized to actual movement and contact.

Use IK/procedural animation only where it improves contact and can be tested. Avoid simulating every object or cloth surface continuously. Authored animation, constraints, simplified collision and event-driven motion may achieve the same perceived quality more cheaply.

## 8. Collision and physical validation

Treat design/PHYSICAL_REALISM.md as the baseline, but audit whether each rule is implemented and tested. In particular, inspect the current validator and distinguish real checks from planned ones.

Required outcomes: collider/render mismatch checks on player-contact surfaces; door hinge and anti-trap tests; no invisible blockers or misleading gaps; no snagging on furniture/stairs/doorframes; reach and line-of-sight validation for interactables; dropped-object retrievability; no common character/object interpenetration; repeatable regression scenes; and runtime playthroughs covering every room, door, care task, stairs, crouch and ending.

Expand tools/validate_scene.py only after inspecting its actual capabilities. Report existing mismatches and fixes.

## 9. Audio and physical presence

Audio must confirm the same world the player sees. Audit room acoustics; occlusion through walls/floors/windows/doors; distance, direction and elevation; material-specific footsteps and object contact; clothing/handling/door sounds; Paul's breathing, heartbeat and exertion; Mary's breathing, equipment, bedding and voice; storm layers; dynamic mixing; and synchronization between animation, contact and sound. Listen in context on headphones and phone speakers, not only to isolated files.

## 10. Extreme optimization mandate

Optimization is a design requirement from the start, not a final cleanup. MARY must look substantially better without becoming heavier than necessary.

### Establish a real baseline
Create repeatable benchmarks for Mary's bedroom, reflective hallway, dense kitchen, exterior storm/lightning, a representative full-house route and a worst-case view combining lights, shadows, reflections, particles and characters.

Capture CPU and GPU frame time separately; average, median, 95th and 99th percentile frame times; frame pacing/stutter; draw calls, triangles, visible objects, shadow and reflection work; CPU/GPU memory, texture memory, streaming/loading; and mobile thermal behaviour during sustained play. Record build/commit, device, OS, driver, resolution, render scale, quality profile and workload.

Do not use lavapipe/software rasterizer timings as representative GPU performance. They may be useful for functional checks, not real frame-time claims.

### Profile before optimizing
Use VICTUS profiling, GPU captures and platform tools. Classify bottlenecks: CPU submission, GPU geometry, fragment/fill, bandwidth, shadows, reflections, post, animation, physics, audio, memory or streaming.

### Areas to investigate
Frustum/occlusion/distance culling; LODs and impostors; instancing/batching; draw-call/material reduction; texture atlases/compression/mip streaming; shader instruction count and overdraw; transparency/particle fill-rate; shadow distance/resolution/update/caching; reflection scheduling/resolution/fallback; dynamic resolution and temporal reconstruction; CPU scene traversal/allocations/script updates; physics broadphase/collision complexity/sleeping; animation LOD and off-screen throttling; audio voice/streaming/spatialization cost; asset loading, memory residency, package size and startup; Android thermal limits and GPU bandwidth.

Do not apply techniques automatically. For every optimization record baseline, change, measured result, visual/functional regression check and keep/revert decision.

### Quality tiers
Define high, medium and low profiles. Scale reflection quality/update rate, shadow quality and shadowed light count, volumetric/particle density, render resolution/reconstruction, texture resolution/streaming, LOD distance, animation update rate and post-processing. Lower tiers must preserve essential gameplay information, reflection rules, character cues and audio clues. Provide cheaper equivalent representations.

Every optimization report must include hardware/software, baseline and candidate commit, scene/workload/profile, CPU/GPU captures, memory/thermal observations, matched before/after captures, regressions and a recommendation. Targets in the production bible remain targets until measured. Never invent results.

## 11. MARY realism test suite

Create repeatable tests with expected behaviour, actual result, hardware/profile, evidence and pass/fail:

1. Material test room under warm practical light, cold exterior light, flashlight and grazing light.
2. Dark adaptation from Mary's bedroom to the hall and back.
3. Mirror continuity for Paul, Mary, doors, lights and moving objects.
4. Mary close-up: face, eyes, skin, hair and bedding at gameplay distance.
5. First-person body: look down, crouch, walk, hurry, climb stairs, interact and inspect hands.
6. Care interactions: turn Mary, swab, adjust bedding, hold her hand and handle the dropper.
7. Door tests: slow/fast opening, obstruction, wall/furniture clearance and synchronized sound.
8. Dust and light beams at varied angles and quality levels.
9. Breath vapor outside and at plausible indoor temperatures; verify absence when conditions do not support it.
10. Storm: rain, wind, lightning, windows, wet surfaces and thunder.
11. Audio occlusion through open/closed doors, floors and walls.
12. Worst-case stress test: reflections, lights, shadows, particles, animation and physics.
13. Sustained mobile run until thermal behaviour stabilizes.

Temporal behaviours require video, not stills alone.

## 12. Required deliverables

1. research/12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md: source-backed game/rendering research, comparison matrix and MARY realism doctrine.
2. research/13_REALISM_AND_RENDERING_AUDIT.md: VICTUS/MARY capability map. Mark each item runtime-verified, implemented but unverified, partial, documented only, missing or not applicable.
3. research/14_PERFORMANCE_BASELINE.md: benchmark methodology and actual hardware measurements. If hardware is unavailable, state the blocker and exact capture plan. Never fabricate results.
4. research/15_REALISM_IMPLEMENTATION_ROADMAP.md: sequenced work with dependencies, risks, perceptual gain, performance cost and acceptance criteria.
5. Test-scene and regression-test proposal for §11.
6. Decision log for proposed VICTUS engine changes, including why game-side work is insufficient.

Research and roadmap come before broad implementation. After review, implement small vertical slices with working assets/code, runtime evidence, automated tests where possible, performance measurements and updated documentation.

## 13. Execution order after basic functionality is complete

### Phase A: Research and establish truth
Read this assignment, the production bible, physical realism standard, experience audit and VICTUS documentation. Inspect the latest repository, scene, scripts, assets, shaders and engine APIs. Complete game teardowns, capability matrix, benchmark plan and baseline captures.

**Gate:** no broad overhaul until the team knows what exists, what is broken and what the bottlenecks are.

### Phase B: Foundational physical credibility
Resolve collision/render mismatches and door safety. Complete Mary's production character. Complete Paul's first-person body, reflection continuity, hands and grounded movement. Fix animation/contact defects in care tasks and common interactions. Validate scale, props, doors, stairs and reachability.

**Gate:** no obvious clipping, floating hands, foot sliding, invisible blockers, door traps or primitive placeholder characters in the shipping path.

### Phase C: Rendering foundation
Calibrate materials, texture scale, lighting, shadows, reflections, exposure and tone mapping. Fix temporal artifacts and reflection inconsistencies. Complete the material/lighting test scene. Validate all rooms in motion, not just selected stills.

**Gate:** approved matched-camera captures and runtime walkthroughs on high, medium and low profiles.

### Phase D: Environmental atmosphere
Add and validate dust, breath vapor only where plausible, weather response, wetness/condensation and justified volumetrics. Integrate particles with lighting and airflow. Ensure audio and surface response agree. Measure cost.

**Gate:** no decorative effect ships without physical rationale, integration and measured cost.

### Phase E: Character and interaction polish
Refine Mary and Paul animation, eyes, hands, clothing, breathing and contact. Improve object handling, doors, caregiving, footsteps and sound synchronization. Validate actions from the actual first-person view.

**Gate:** recorded full interaction pass with no obvious visual/physical breaks.

### Phase F: Aggressive optimization and scalability
Profile representative and worst-case scenes. Optimize actual bottlenecks. Implement scalable tiers and low-cost equivalents. Run sustained mobile and high-end tests. Recheck visual parity and gameplay information.

**Gate:** measured target performance with documented frame pacing, memory and thermal behaviour. If targets fail, identify the precise bottleneck and evidence-backed trade-offs.

### Phase G: Full experience verification
Run the complete game: opening, care loop, storm, anomalies, rooms and all endings. Conduct external playtests on realism, presence, comfort, readability and performance. Fix immersion-breaking issues first and update roadmap/bible from measured reality.

**Gate:** the entire experience feels like one coherent physical world, not a collection of impressive scenes.

## 14. Definition of done

The assignment is complete only when Mary and Paul are production-quality characters under actual scene lighting; first-person body, hands, reflections and movement remain coherent; doors, collision and interactions behave credibly; materials, lighting, shadows, reflections and atmosphere reinforce one another; dust, breath vapor and weather are physically justified; audio agrees with surfaces, rooms, distance and movement; no major defect is hidden by a selected screenshot; the game remains convincing during movement and long play; all quality tiers preserve the experience; and performance is measured on named hardware with repeatable evidence.

**Final instruction:** Work until the evidence says the result is convincing, not until the task list is empty. Study deeply, challenge assumptions, test repeatedly, optimize relentlessly and be honest about what remains imperfect. Build, measure, compare, validate and iterate. Do not make broad risky changes in one pass.
