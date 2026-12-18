# Agent Research Brief: Make MARY an Exceptional Horror Game

**Prepared:** 18 December 2026  
**Repository:** `FAHTHIZ/Mary`  
**Purpose:** Give the research agent a focused, evidence-led assignment covering jump scares, sustained dread, story, gameplay, creature/visual design, audio, and playtesting. This is a research and design brief, not permission to make unreviewed production changes.

---

## Mission

Research what makes horror games genuinely frightening, memorable, playable, and emotionally effective. Use the strongest horror games as case studies, including their failures. Then determine exactly what MARY should learn, what it should reject, what it is missing, and what should be redesigned.

The ambition is to compete for recognition as one of the scariest horror games players have experienced. Treat that as a serious design target, not a marketing claim or a result that can be guaranteed. Do not confuse loudness, gore, graphics fidelity, or the number of jump scares with fear.

**The goal is not to make MARY resemble the games below. The goal is to discover a distinctive experience that can stand beside them.**

## Context you must preserve

MARY is a first-person psychological horror game built in the VICTUS engine. It takes place in one ordinary family house during one continuous 72-minute night. The player is Paul Orris, caring for his dying mother, Mary. The core horror premise is that a tall, faceless presence called the Sweetheart has stood behind people for decades. The central gameplay tension is that caring for Mary requires the player to expose themselves to the house and to the space behind them.

The current design includes:

- Care tasks: turning Mary, mouth care, speaking to her, holding her hand, and responding to distress.
- A hidden-state system including Nerve, Tenderness, Neglect, Gaze, and an answer recorded during the 1943 cellar sequence.
- A Director/pacing system that controls tension, relief, ambient events, and access to some Sweetheart appearances.
- True reflection cameras, reflective-surface rules, a small hand mirror, peripheral appearances, and the Strange Face mirror sequence.
- The Hag/sleep-paralysis sequence, delayed footsteps, audio fake-outs, house anomalies, monitor crosstalk, a dynamic storm, and a scripted opening.
- A 1943 cellar sequence, a 1966 family incident, and the reveal that the Sweetheart's face is Paul's.
- Six ending labels in the current ending implementation: PALKO, VIGIL, STRANGER, ALONE, ENOUGH, and SWEETHEART.

The current design aims for more fake-outs than major scares and includes deliberate relief periods. These are hypotheses to test, not sacred numbers.

### Read the existing work before researching

Do not duplicate the project's previous research blindly. Start by reading:

- `research/01_FEAR_SCIENCE.md`
- `research/02_GAMES_TEARDOWN.md`
- `research/05_TOP_SCARIEST_GAMES.md`
- `research/06_GENRE_STUDY.md`
- `research/07_WEAKNESS_AUDIT.md`
- `research/08_DISTURBING_STUDY.md`
- `story/STORY_BIBLE.md`
- `story/DIALOGUE.md`
- `design/GAME_DESIGN.md`
- `design/AUDIO_DESIGN.md`
- `design/PHYSICAL_REALISM.md`
- `ROADMAP.md`

Then inspect the actual scripts and assets, not just the documents. At minimum inspect the Director, pacing, Sweetheart, Mary eye movement, paralysis, mirror, glass, anomalies, storm, opening, endings, epilogue, and all scare/event emitters.

**Important repository finding:** `design/GAME_DESIGN.md` refers to `design/JUMPSCARE_CATALOGUE.md`, but that file was not present in the repository tree at the time this brief was prepared. Verify that before creating it. Do not assume all documented events are implemented.

---

## Workstream 1: What makes a great jump scare?

Build a rigorous taxonomy and teardown. Do not simply list scenes that made reviewers scream.

For every case study, document the sequence:

1. **Baseline:** What has the player learned about the room, sound, threat, or task?
2. **Attention:** Where is the player's attention likely to be, and why?
3. **Expectation:** What does the player believe will happen next?
4. **Cue:** What sound, movement, lighting change, absence, or visual clue starts the event?
5. **Violation:** What expectation is broken? Is the reveal surprising but understandable?
6. **Impact:** What actually creates the startle: motion, proximity, composition, audio contrast, timing, or a combination?
7. **Aftermath:** Does the event change the player's decisions, understanding, route, confidence, or fear?
8. **Memory:** What will the player remember five minutes later and after finishing the game?
9. **Repeatability:** Does the scare still work on a second run? Does it vary without becoming arbitrary?
10. **Fairness:** Could an observant player understand the rules, even if they could not predict the exact event?

Investigate at least these scare families:

- **Anticipation scare:** the game establishes a likely event, delays it, then changes the timing.
- **Classic startle/reveal:** a sudden but spatially coherent appearance or event.
- **Reverse/passive jump scare:** something is already present; it reacts or becomes legible only when the player notices it.
- **Negative-space scare:** an object, person, shadow, or sound is absent where it should be, or vanishes as the player tries to focus on it.
- **Off-screen presence:** the threat is inferred from footsteps, breath, reflections, shadows, or the player's own behaviour.
- **Sound-origin deception:** the sound seems to come from one place, but the source or implication is different.
- **Delayed consequence:** a cue introduced earlier returns later with a new meaning.
- **Environmental betrayal:** a familiar room or object changes outside the player's view.
- **Task interruption:** an event occurs while the player is occupied with a necessary interaction, without stealing control unfairly.
- **Transformation/reveal:** a familiar face, silhouette, reflection, or animation changes in a way that is readable and thematically meaningful.
- **False alarm/relief:** the expected threat does not appear, and the relief itself becomes part of the pacing.
- **Consequence scare:** the event changes what the player must do, not merely what they see.

For each type, answer: what is its best use, when does it become cheap, what does it require from audio/animation/camera, and could it belong in MARY?

### Starting principles to test, not blindly accept

A strong scare often has a legible setup, a violation of expectation, a coherent spatial relationship, a concise payoff, and an aftermath. A loud transient by itself is not a complete scare.

Avoid:
- Constant high-volume stingers or startling sounds used as substitutes for design.
- Repeated identical triggers that players can predict after one encounter.
- Taking camera control away simply to force the player to look at a monster.
- Random events with no meaningful cause, rule, or consequence.
- Back-to-back peak-intensity events with no recovery.
- Fake crashes, fake operating-system errors, or deceptive use of the player's real device.
- Events that punish players for using accessibility options or for not using a microphone.

Study the developer perspectives in the sources below, and seek further primary sources.

---

## Workstream 2: Game case studies

Study the following games in detail. Where possible, inspect gameplay footage and developer talks, not just reviews. For every game, identify one or more specific sequences and explain the mechanics behind them.

### Core references

1. **P.T.** — repeated spatial familiarity, controlled environmental changes, sound, off-screen presence, escalating expectation, and the relationship between player attention and reveal. Separate what is documented from community interpretation. Do not copy its puzzle gate or loop structure.
2. **Alien: Isolation** — threat AI, sensory simulation, player-generated noise, adaptive behaviour, director/creature separation, uncertainty, and how the threat remains psychologically present when unseen. Identify where unpredictability becomes unfair or exhausting.
3. **Amnesia: The Bunker** — systemic threat, noise and light trade-offs, resource pressure, player-authored situations, procedural variation, and how the environment supports a threat that is not on a fixed patrol.
4. **Dead Space (especially the remake)** — the Intensity Director, event layering, tension peaks and valleys, sound/lighting/space/enemy combinations, and how repeated cues are varied to preserve uncertainty.
5. **The Mortuary Assistant** — routine task gameplay, haunt-event criteria, event tiers, persistent narrative fragments, and passive/reverse jump scares that wait for the player to notice them. Identify the trade-off between procedural variety and authored story clarity.
6. **Fatal Frame II: Crimson Butterfly Remake (2026)** — the directors' stated approach to making players discover frightening things through their own looking and movement; camera/viewpoint, environment staging, and the link between story direction and gameplay direction.
7. **Silent Hill 2 (original and remake)** — atmosphere, fog, radio, enemy symbolism, emotional/narrative relevance, spatial uncertainty, and the restraint of what is shown.
8. **Resident Evil 7** — domestic realism, reference gathering from real places, found-footage influence, staging and rehearsal, compact environmental storytelling, and pacing of threats.
9. **Visage** — domestic haunting, lighting, perception, scare delivery, puzzle readability, and the problems associated with unclear or arbitrary sanity systems.
10. **MADiSON** — camera/photograph mechanic, reveal design, the relationship between a tool and vulnerability, scare timing, and criticism of puzzle clarity.
11. **Anatomy** — ordinary domestic architecture, repeated exploration, audio narrative, and how a house can become the central threat without a conventional monster.
12. **SOMA** — existential and ethical horror, player complicity, narrative choices, monster-theme alignment, and how gameplay makes a theme harder to ignore.
13. **Outlast / Outlast 2** — vulnerability, camera-as-tool, pursuit, chase readability, and the limits of repeated chase sequences.
14. **Fears to Fathom** — believable routines, messages, ordinary social settings, and why plausible situations can feel personally threatening.
15. **Mouthwashing** — small cast, perspective, nonlinear revelation, visual motifs, unreliable narration, and the relationship between disturbing content and coherent storytelling.

Add other games when they teach a distinct design lesson. Do not produce a superficial top-20 list.

### Required comparison table

For each title, include:

- Core fear mechanism.
- Best sequence(s) to study, with approximate point in the game or a reliable timestamp/link where possible.
- Player's actual task during the scare.
- How the game directs or withholds attention.
- What the sound and lighting contribute.
- What agency the player retains.
- Whether the event is authored, systemic, procedural, or hybrid.
- Why it works.
- Where it fails or becomes repetitive.
- What MARY should borrow at the level of principle.
- What MARY must not copy.

---

## Workstream 3: Story and narrative excellence

Audit MARY's story as an interactive drama, not just a sequence of frightening scenes.

Examine:
- Paul's want, fear, guilt, contradiction, and change across the night.
- Mary's presence as a person rather than merely a source of scares or a medical condition.
- The relationship between caregiving and the player's vulnerability.
- Tess, Walter, Kayla, Lorraine, and Earl: what each contributes and whether any subplot competes with the central relationship.
- The causal and thematic logic of 1943, 1966, the Sweetheart's rules, and the final reveal.
- Mystery construction: what question the player asks, what evidence is available, what they can infer, what remains ambiguous, and whether the reveal feels earned.
- Foreshadowing, callbacks, visual motifs, sound motifs, dialogue economy, and environmental storytelling.
- Whether every ending resolves a different emotional question rather than simply checking hidden counters.
- Whether the player can understand the consequences of their actions without an intrusive UI.
- Originality: identify similarities to other games and propose ways to sharpen MARY's own identity.

Specifically test these existing risks:
- The rule that the Sweetheart wears the face of someone the victim would grieve, against the 1943 appearance of Paul's face before he is born.
- Whether the Sweetheart's behavioural rules are consistent across reflections, peripheral vision, backstage/frontstage states, and the cellar.
- Whether the story has too many separate horror devices competing for attention.
- Whether Paul's emotional relationship with Mary is concrete enough to carry the ending.
- Whether the Earl subplot reinforces the main story or distracts from it.
- Whether medical, disability, mental-health, and end-of-life details are represented accurately and respectfully.

Do not make schizophrenia, aphasia, disability, or dying itself the monster. Keep supernatural uncertainty separate from any simplistic suggestion that a diagnosis explains the horror. Medical care mechanics and narrative claims require review by qualified hospice/palliative-care and speech-language professionals before release. Do not design the game around a real medication quantity puzzle.

---

## Workstream 4: Gameplay and player experience

Assess what the player actually does minute by minute. A horror game cannot rely on a strong premise if the player experience becomes repetitive, confusing, or passive.

Evaluate:
- The caregiving loop: meaningful choices, readable feedback, task variety, time cost, emotional stakes, and how it changes as the night progresses.
- Exploration and navigation: whether the house is learnable, routes are legible, and anomalies reward observation rather than pixel hunting.
- Resource and light decisions: whether choices are understandable and consequential.
- Reflection mechanics: whether the player understands the rules and can use knowledge to make plans.
- The Sweetheart: whether its presence is spatially believable, behaviourally consistent, varied, and fair.
- The Director: whether it responds to observable player behaviour without feeling like it reads minds or cheats.
- The 72-minute real-time structure: fatigue, session commitment, pacing, replayability, player breaks, and whether a shorter/accessible mode should exist.
- Endings: discoverability, emotional differentiation, accessibility, and whether hidden variables are understandable through feedback.
- Controls, interaction timing, animation latency, camera comfort, subtitles, sound controls, and accessibility.

Map each mechanic to:
1. The emotion it should produce.
2. The player decision it creates.
3. The feedback that teaches its rule.
4. The narrative meaning.
5. The failure state or confusion risk.
6. The test that proves it works.

Identify dead mechanics, duplicate mechanics, decorative metrics, systems that only exist in documents, and systems that exist in code but are not explained to the player.

---

## Workstream 5: Creature, transformation, animation, and visual language

Do not respond to every weakness by adding more monsters. Evaluate the visual identity as a coherent system.

Study:
- Silhouette readability at a glance and at the edge of vision.
- Human proportions that are subtly wrong.
- Posture, gait, stillness, head/eye behaviour, hand behaviour, and delayed movement.
- Face replacement and facial animation: what moves, what does not, and why.
- Reflection-only, peripheral-only, shadow-only, and direct-view reveals.
- Transformation timing and whether the transition is seen, inferred, or discovered afterward.
- How the same entity can have several manifestations without becoming a collection of unrelated monsters.
- Lighting, material response, skin/hair/cloth, reflection fidelity, animation blending, and scene composition.
- Performance costs in VICTUS, especially reflection cameras and multiple render layers.

Deliver a creature/manifestation matrix: identity, silhouette, motion signature, audio signature, visibility rules, trigger, player response, narrative role, reuse limits, and required assets. Keep the Sweetheart's core silhouette recognisable. Any additional manifestation must have a thematic and gameplay reason.

---

## Workstream 6: Audio, lighting, and cinematic staging

MARY already has a substantial audio design document and a recent audio pipeline. Audit what exists before proposing more content.

Study:
- Silence as an active state.
- Sound-source plausibility and spatial positioning.
- Foreground/background hierarchy.
- Directional and binaural audio, with mono-speaker fallback.
- Recurring motifs whose meaning changes.
- Audio cues that precede, misdirect, or deliberately fail to precede an event.
- Dynamic music and intensity mixing.
- Acoustic differences between rooms, doors, glass, walls, the baby monitor, and the cellar.
- Lighting contrast, practical lights, storm flashes, sodium spill, reflection readability, and shadow composition.
- Camera blocking, player sightlines, occlusion, reveal timing, animation anticipation, and post-scare recovery.

Never use extreme peak levels as a substitute for a good scare. Establish safe mix targets, true-peak limits, user volume control, and accessibility settings. A scare must remain effective at reduced volume and with subtitles.

---

## Workstream 7: Playtesting and evidence

Do not claim MARY is the scariest game based on a single ranking, heart-rate chart, developer opinion, or a few streamers.

Build a repeatable test plan that measures more than startle:
- Anticipation, sustained tension, peak startle, relief, confusion, fairness, emotional impact, and recall.
- Whether players noticed the Sweetheart before seeing it clearly.
- How often players looked back, stopped, changed routes, delayed care, or abandoned a task.
- Whether players understood each mechanic's rule.
- Whether scares remain effective after repeat exposure.
- Which events are memorable for the right reason and which are merely loud.
- Whether the story and the scares reinforce each other.
- Comfort and accessibility, including audio reduction, subtitles, camera sensitivity, and a non-microphone path to every ending.

Use consented playtests and anonymous data. Collect only what is necessary, store it locally by default, and make telemetry opt-in. Never record microphone audio by default. If a microphone is used for a feature, provide an equivalent non-microphone input.

Use a mix of observation, post-session interviews, and structured ratings. Where useful, compare two variants of one event while keeping other factors consistent. Publish sample size, method, limitations, and results. Do not overclaim statistical significance from a tiny sample.

---

## A practical scorecard for every scare

Create one row per existing and proposed event. Include:

| Field | Required description |
|---|---|
| ID / status | Stable ID; implemented, partially implemented, documented only, or proposed |
| Trigger | Exact preconditions and state dependencies |
| Setup | What the player has learned before it fires |
| Attention target | Where the player is likely looking and why |
| Cue | Visual, audio, environmental, interaction, or absence |
| Reveal | What changes, where, and for how long |
| Player agency | What controls remain available |
| Consequence | What changes after the event |
| Theme/story link | Why this event belongs in MARY |
| Variation | How it changes across playthroughs without breaking fairness |
| Cooldown | How the pacing system prevents repetition |
| Accessibility | Reduced audio, subtitles, visual comfort, alternate controls |
| Implementation | Required scripts, assets, animation, audio, engine support |
| Test | How to verify that the event works |

Score each event from 1–5 on: anticipation, surprise, clarity, originality, thematic relevance, player agency, aftermath, repeat tolerance, accessibility, and implementation confidence. Explain scores; do not hide weak evidence behind an average.

---

## Deliverables

Produce these documents as separate, reviewable outputs:

1. **`research/10_HORROR_EXCELLENCE_RESEARCH.md`**  
   Deep comparative study, source-backed findings, game-by-game teardown, best-practice principles, limitations, and what MARY should adopt or reject.

2. **`design/JUMPSCARE_CATALOGUE.md`**  
   Create this missing document after auditing every existing scare/event in code and story. Separate implemented events from proposals. Include the scorecard above. Do not present proposed scares as implemented.

3. **`research/11_MARY_EXPERIENCE_AUDIT.md`**  
   Honest assessment of story, gameplay, pacing, visual design, creature identity, audio, accessibility, and technical readiness. Rank issues by impact, evidence, effort, and dependency.

4. **A sequenced improvement plan**  
   Group work into: critical narrative/design fixes, vertical-slice experiments, production-ready content, engine requirements, and playtest gates. Identify dependencies and avoid changing the entire game at once.

5. **A testable vertical-slice proposal**  
   Specify a 10–15 minute section that proves the core loop: caring for Mary, leaving the bedside, observing an anomaly, experiencing an authored scare and a systemic scare, learning a rule, and returning with a meaningful consequence. Include acceptance criteria and instrumentation.

---

## Research and source standards

Prioritize:
1. Developer interviews, postmortems, GDC talks, technical breakdowns, official design articles, and primary documentation.
2. Detailed reviews and criticism that identify specific sequences and why they work or fail.
3. Carefully selected player reports and community discussion, treated as qualitative evidence rather than fact.
4. Academic research only where the method actually supports the design claim.

For every factual claim, give a citation and publication date. Distinguish what the source directly says from your interpretation. Record when a source discusses a different version or release. Do not copy long passages. Avoid citing search snippets when the original source is available.

Starting sources:
- PC Gamer, *What horror game creators think about jump scares*: https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/
- Game Developer, *The Perfect Organism: The AI of Alien: Isolation*: https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation
- EA, *Inside Dead Space: The Intensity Director*: https://www.ea.com/seed/news/inside-dead-space-4-the-intensity-director
- Xbox Wire, *How the Fatal Frame II Remake Scared Its Way Through Development* (12 March 2026): https://news.xbox.com/en-us/2026/03/12/fatal-frame-ii-interview/
- Bloody Disgusting, *The Mortuary Assistant Developer Previews His Spooky Autopsy Simulator* (updated 13 February 2026): https://bloody-disgusting.com/video-games/3725655/dead-bodies-in-a-funhouse-the-mortuary-assistant-developer-previews-his-spooky-autopsy-simulator-interview/
- BFI, *P.T. – 10 years of Hideo Kojima and Guillermo del Toro's horror micro-masterpiece* (12 August 2024): https://www.bfi.org.uk/features/pt-10-years-hideo-kojima-guillermo-del-toro-horror-micro-masterpiece
- Game Developer, *Camera hack reveals P.T.'s ghost is legitimately always just offscreen* (9 September 2019): https://www.gamedeveloper.com/game-platforms/camera-hack-reveals-i-pt-i-s-ghost-is-legitimately-always-just-offscreen
- Game Developer, *How Resident Evil 7's devs cultivated horror from reality* (29 March 2017): https://www.gamedeveloper.com/design/how-i-resident-evil-7-i-s-devs-cultivated-horror-from-reality
- Point'n Think, interview with Silent Hill 2 remake creative director Mateusz Lenart: https://www.pointnthink.fr/en/mateusz-lenart-bloober-team/
- GamingBolt, *Amnesia: The Bunker* developer interview: https://gamingbolt.com/amnesia-the-bunker-interview-semi-open-world-structure-stalker-and-more
- Frictional Games, *10 Ways to Evolve Horror Games*: https://frictionalgames.com/2012-04-10-ways-to-evolve-horror-games/
- Game Developer, *How SOMA creates existential dread*: https://www.gamedeveloper.com/design/how-i-soma-i-creates-existential-dread
- Kitty Horrorshow, *ANATOMY*: https://kittyhorrorshow.itch.io/anatomy

These are starting points, not a closed bibliography. Verify all URLs and add better primary sources where available.

---

## Execution rules

1. **Research first.** Do not start adding creatures, jump scares, or rewriting the story before the audit.
2. **Inspect code and assets.** Produce a map of implemented systems and event IDs. Distinguish code, docs, test coverage, and shipped assets.
3. **Do not break the core identity.** One house, one night, caregiving as gameplay, the Sweetheart's behind-you rule, and the Paul/Mary relationship are the current design pillars. Challenge them with evidence, but do not discard them casually.
4. **No feature bloat.** Every new mechanic must replace, deepen, or earn its place beside an existing one.
5. **No scare inflation.** Do not solve pacing by increasing event count or volume. Build stronger setup/payoff and variation.
6. **No lore inflation.** Make the current mythology coherent before adding new entities or history.
7. **Separate recommendations from implementation.** This first pass should produce research and a change plan. Do not rewrite production scripts or replace the story bible in this pass. Record proposed changes and their dependencies.
8. **Be candid.** State when something in MARY is weak, confusing, derivative, technically unsupported, or simply not proven.
9. **Do not promise the title.** Build a game that earns the ambition through evidence, player response, originality, and craft.

**Definition of done:** the team can point to exactly which design decisions are supported by which game studies, which current MARY systems work, which do not, what should change first, and how the next playable build will prove the improvement.


---

## Mandatory expanded gameplay assignment

**Do not treat the horror/scare research above as the whole assignment.** The user has specifically requested a deeper investigation of MARY's actual gameplay. Read and execute the companion document:

[`research/09A_GAMEPLAY_AND_PLAYER_EXPERIENCE_ADDENDUM.md`](09A_GAMEPLAY_AND_PLAYER_EXPERIENCE_ADDENDUM.md)

This is a required part of the same research pass, not an optional follow-up. It expands the scope to cover the complete core loop, caregiving as gameplay, meaningful decisions, player agency, the house as a playable system, the Sweetheart's systemic threat and counterplay, pacing, repetition, interaction design, progression, puzzles, replayability, accessibility, session length, VICTUS feasibility, and structured playtesting.

The agent must not stop after listing scare ideas or writing creature concepts. It must prove that MARY is interesting to play for the entire 72-minute experience. Research at least 12 games in deep, sequence-specific teardowns and consider at least 20 in the wider survey. Inspect actual code and tests, distinguish documented systems from implemented systems, and produce the gameplay report, current gameplay audit, redesign proposal, prioritized roadmap, and vertical-slice plan defined in the addendum.

**The combined assignment is research and proposal first.** Do not make broad production-code changes, rewrite the story bible, or add mechanics before the evidence-backed audit and proposed vertical slice are complete.


---

## Mandatory photorealism, physical-presence and optimization assignment

The user has explicitly set literal photorealism and aggressive optimization as core production requirements. Read and execute:

[`research/12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md`](12_PHOTOREALISM_AND_PERFORMANCE_RESEARCH.md)

This is a required workstream after basic functionality is complete. It is not a request to add a few visual effects. The agent must study at least 10 games deeply and 20 in a wider comparison, investigate why their realism is praised, inspect primary developer/technical sources, and translate the findings into a MARY-specific realism doctrine.

The scope includes the complete rendering pipeline, materials, lighting, shadows, reflections, atmospheric effects, dust, plausible visible breath vapor, weather/wetness, production-quality human characters, Paul's first-person body and hands, animation, physical interaction, collision, spatial audio, temporal stability, and extreme optimization. Every feature must be evaluated as part of the whole scene and tested in motion.

The assignment requires a current VICTUS/MARY capability audit, real hardware performance baselines, a realism test suite, a sequenced implementation roadmap and a decision log for engine changes. It explicitly separates implemented, runtime-verified, partial, documented-only and missing capabilities. It forbids invented benchmarks and broad unreviewed rewrites.

**Execution order:** research and baseline first; physical/collision and character foundations; rendering calibration; atmosphere; character/interaction polish; aggressive profiling and optimization; full-game verification. The agent must continue beyond basic functionality and work iteratively until visual, physical and performance acceptance criteria are demonstrated.


---

## Mandatory Evil Banana collectibles, ambiguity and VOID easter-egg assignment

The user has approved a hidden tribute to Evil Banana Studios and an optional secret result called **VOID**. Read and execute the design/implementation brief:

[`design/SECRET_CONTENT_AND_VOID_ENDING.md`](../design/SECRET_CONTENT_AND_VOID_ENDING.md)

The repository contains a proportion-preserving 384 × 256 WebP reference derived from the exact Evil Banana Studios logo supplied for this task at:

[`game/assets/branding/evil_banana_studios_logo.webp`](../game/assets/branding/evil_banana_studios_logo.webp)

This is a new workstream, not an already implemented feature. Inspect the scene, scripts, save API and all current ending paths before writing production code. Preserve the existing hidden Nerve design rather than adding a visible sanity meter. Preserve all six current endings, first correcting the Story Bible's missing STRANGER entry. Keep the main narrative's ambiguity intact: the player should be able to understand immediate events while forming competing theories about their larger meaning.

The assignment covers eight physical, non-HUD Evil Banana collectibles; a fair but secret clue chain; persistent collection data that survives the per-night save deletion; an optional second-floor salt-ring ritual; a controlled five-minute wait and ten-second darkening transition; and a short photorealistic fourth-wall developer-room gag. The developer should express frustration through acting, typing, facepalming and posture, not injury or graphic head impacts. Do not use fake crashes, file-system tricks, usernames or external player data.

Required evidence: final placement map; asset and interaction implementation; persistence tests across restarts and runs; ritual interruption/pause tests; ending precedence tests; regressions proving PALKO, VIGIL, STRANGER, ALONE, ENOUGH and SWEETHEART still resolve and play correctly; scene validation; performance check; and a blind discoverability playtest. Do not claim the feature is done until those checks pass.
