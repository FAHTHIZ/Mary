# MARY: Expanded Gameplay and Player-Experience Research Mission

**Status:** Mandatory research assignment for the MARY agent  
**Repository:** `FAHTHIZ/Mary`  
**Companion brief:** `research/09_AGENT_RESEARCH_BRIEF.md`  
**Purpose:** Deeply investigate and redesign the *quality of play* in MARY. The existing premise and horror systems are not enough by themselves. The player needs a compelling, legible, emotionally meaningful game to play for the entire night.

---

## 0. The assignment

The user has explicitly requested a much deeper investigation of gameplay. Treat this as a major design assignment, not a small addendum.

Research as broadly as necessary. Study games, developer interviews, postmortems, design talks, player criticism, accessibility guidance, and actual gameplay footage. Inspect the whole MARY repository and relevant VICTUS engine capabilities. Then produce an evidence-backed diagnosis of what the player does, why those actions are interesting, where the experience becomes passive or repetitive, and what should be improved.

**Do not assume the existing design is good because it is detailed.** A 40-page design document can still describe a weak game loop. Do not assume the code is good because it has unit tests. A pure-function test does not prove that a player can understand, enjoy, or complete the interaction in the real game.

The ambition is to make MARY a genuinely exceptional horror game: frightening, playable, emotionally coherent, fair, original, and worth replaying. No research report can guarantee that it will become the universally scariest game. The work must establish testable reasons to believe the design is getting closer.

### Research-first constraint

For this assignment, do not immediately add new mechanics, monsters, rooms, puzzles, or code. First inspect, benchmark, playtest where possible, and diagnose. Deliver a prioritized design proposal. Changes to production code require a later implementation task or explicit approval.

Do not destroy the project's identity while trying to improve it:
- One family house.
- One continuous night.
- Paul caring for his dying mother.
- The Sweetheart and its behind-you/reflection identity.
- A story about memory, family, fear, care, and grief.

Challenge individual design decisions when the evidence says they are weak. Preserve the pillars only when they continue to produce a strong player experience.

---

## 1. Current MARY baseline: verify, do not merely repeat

Read the companion horror-research brief and all current design/story documents first. Then inspect the source code and tests. At minimum:

- `design/GAME_DESIGN.md`
- `design/AUDIO_DESIGN.md`
- `design/PHYSICAL_REALISM.md`
- `story/STORY_BIBLE.md`
- `story/DIALOGUE.md`
- `ROADMAP.md`
- `game/README.md`
- `game/assets/scripts/paul.luau`
- `game/assets/scripts/mary.luau`
- `game/assets/scripts/state.luau`
- `game/assets/scripts/nerve.luau`
- `game/assets/scripts/director.luau`
- `game/assets/scripts/pacing.luau`
- `game/assets/scripts/sweetheart.luau`
- `game/assets/scripts/lost.luau`
- `game/assets/scripts/anomalies.luau`
- `game/assets/scripts/glass.luau`
- `game/assets/scripts/hand_mirror.luau`
- `game/assets/scripts/towel.luau` and `towels.luau`
- `game/assets/scripts/paralysis.luau`
- `game/assets/scripts/baby_monitor.luau`
- `game/assets/scripts/opening.luau`
- `game/assets/scripts/cellar_1943.luau`
- `game/assets/scripts/endings.luau`
- `game/assets/scripts/epilogue.luau`
- every other script that controls interaction, progression, objects, sound, or scene events
- every test under `tests/`

Create an implementation map with four separate columns: **design-document claim**, **code implementation**, **test coverage**, and **observed in a playable build**. These are not interchangeable states.

### Initial risks already visible in the repository

These are hypotheses for the audit, not final verdicts:

1. **Care loop may be repetitive.** The player turns, swabs, comforts, speaks, and responds to changing care needs. Determine whether those actions evolve into meaningful decisions or remain recurring chores on timers.
2. **Hidden metrics may replace meaningful feedback.** Nerve, Tenderness, Neglect, Gaze, and ending thresholds are largely hidden. Determine whether the player can infer cause and effect through clear, consistent feedback.
3. **The Sweetheart may become predictable.** Its positional and reflection rules are distinctive, but players may learn a reliable counter-strategy too early. Determine whether its behaviour continues to create decisions after the rules are understood.
4. **The game may be more observational than interactive.** Many events are authored beats, sounds, appearances, and anomalies. Determine how much the player actually decides, manipulates, deduces, risks, or changes.
5. **A small number of core verbs carry a very long session.** Inspect the frequency, duration, variation, and meaningful consequence of each verb across all 72 minutes.
6. **Interaction affordances may be too obscure.** A minimal interaction indicator and narrow reach may preserve immersion but can also create needless confusion. Test actual player discovery, not designer intention.
7. **The real-time structure may create fatigue.** A mandatory continuous 72-minute night, no manual save, and time-sensitive care tasks need accessibility, pacing, and interruption testing.
8. **The director may confuse player behaviour with player fear.** Looking back, stopping, moving slowly, or standing in darkness are not reliable measurements of emotion. Test whether the director feels responsive or manipulative.
9. **There may be many systems but few integrated decisions.** Towels, mirrors, light, glass, sound, the monitor, the cellar, and the Sweetheart must form a coherent decision network rather than several isolated mechanics.
10. **The story may advance independently of player agency.** If every major beat happens regardless of player location and the night ends regardless of what the player does, determine what the player meaningfully controls and what their choices actually change.

Validate, reject, or refine each hypothesis using code, gameplay evidence, external comparisons, and playtests.

---

## 2. Define the actual gameplay loop

Do not use vague phrases like "explore, survive, and be scared." Map the complete player loop.

For every stage of the 72-minute night, answer:

- What is the player trying to accomplish right now?
- What information do they have?
- What information are they missing?
- What actions can they take?
- What makes those actions difficult or costly?
- What can interrupt or complicate them?
- What choices are mutually exclusive?
- What immediate feedback does the game give?
- What consequence persists?
- What new knowledge or capability does the player gain?
- Why does the next minute remain interesting?

Build a minute-by-minute activity and tension map. Mark every care task, traversal, interaction, note, puzzle, anomaly, scare, story beat, quiet interval, and period of waiting.

Then create a **verb map**. Every meaningful player verb must have a purpose, a decision, a feedback channel, a risk, a consequence, and a relationship to the story. Examples to inspect include:

- observe, listen, inspect, compare, remember
- walk, hurry, crouch, turn, hold position, leave, return
- touch, turn, cover, uncover, move, carry, place
- comfort, speak, hold a hand, attend to a need
- use the monitor, inspect a reflection, raise the hand mirror
- interpret a clue, test a rule, form a hypothesis, verify a hypothesis
- decide what to attend to when two needs overlap

Do not add verbs just to increase the list. Improve the depth and combinations of the verbs that matter.

### Required activity analysis

For every recurring activity, classify it as one of:

- **Decision:** player chooses between meaningfully different outcomes.
- **Skill challenge:** player learns and executes a rule or interaction.
- **Deduction:** player combines information to infer something.
- **Risk/reward:** player trades safety, time, information, comfort, or progress.
- **Emotional action:** the act itself expresses care, avoidance, guilt, or commitment.
- **Traversal:** navigation creates spatial or threat decisions.
- **Presentation:** reveals story or atmosphere but does not ask for meaningful action.
- **Chore:** repeated input with little new understanding, choice, or consequence.

A presentation beat is not automatically bad. A chore is not automatically bad either, but an experience dominated by chores is in trouble. Identify the ratio and explain where repetition is intentional versus accidental.

---

## 3. Caregiving must be a game, not a checklist

Care is MARY's strongest differentiator. It must be designed with exceptional care because it carries both gameplay and emotional meaning.

Investigate how real caregiving routines create attention, competing needs, uncertainty, exhaustion, and attachment. Consult qualified hospice/palliative-care professionals and people with lived caregiving experience before changing the simulated tasks.

Research:
- Routine versus changing needs.
- How players recognize what is needed without a conventional HUD.
- How the game communicates urgency without turning care into a countdown minigame.
- How attending to Mary competes with investigating the house.
- How leaving the bedside creates emotional and practical consequences.
- How small acts of attention become meaningful through animation, voice, timing, and response.
- How a person can remain a character with agency and identity, even when their available communication is limited.
- How to avoid making disability or dying itself the source of supernatural horror.

### Specific questions

1. Does each care action feel physically and emotionally distinct?
2. Does the player know why they are performing the task?
3. Does the task provide meaningful feedback?
4. Does the player ever need to prioritize two competing needs?
5. Can care be done in more than one valid way, without making medical practice into a game of guessing?
6. Does the player notice the effect of care through Mary's comfort, expression, breathing, voice, or interaction?
7. Does the task evolve during the night, or is it the same interaction repeated with worse visuals?
8. Is time away from Mary an interesting trade-off or a blunt penalty?
9. Can the player make a compassionate choice without being rewarded by a hidden score?
10. Does the player build a relationship with Mary through play, not merely through documents and exposition?

### Required design output

Propose a care-loop model that defines:
- each task's narrative purpose
- player input and duration
- required interaction feedback
- how the task changes across stages
- what happens if the player delays or declines it
- how it interacts with other tasks
- what is medically factual versus dramatic invention
- how to avoid a numerical medication-dosing puzzle

Do not invent treatment protocols, medication amounts, or clinical advice. Any medical representation must be reviewed by a qualified clinician. Do not make a player solve a real-world medication calculation to achieve an ending.

---

## 4. Meaningful decisions, consequences, and agency

MARY currently advances through a fixed real-time structure. Investigate how it can preserve the authored night while making the player's conduct matter.

Create a decision inventory. Include explicit choices, implicit choices, omissions, timing decisions, and attention decisions.

For each decision, document:
- What does the player believe they are choosing?
- What are the available options?
- Are the options understandable from what the game has taught?
- What information is hidden?
- Is the consequence immediate, delayed, or only revealed in an ending?
- Can the player recover from a mistake?
- Is the consequence emotional, systemic, spatial, narrative, or cosmetic?
- Does the choice express the player's values, or is it merely optimizing a hidden meter?
- Would the player still make the same decision if no ending score existed?

Distinguish:
- **Agency:** the player can affect an outcome.
- **Authorship:** the player feels the outcome came from their own conduct.
- **Choice illusion:** the player selects between options that do not materially differ.
- **Hidden-state judgement:** the game silently evaluates behaviour.
- **Consequence:** a change the player can perceive and understand.

Look for opportunities where actions can affect later scenes, object states, dialogue, available information, the Sweetheart's behaviour, and the emotional shape of the ending. Avoid branching the story into unmanageable quantities of content. A small number of persistent, legible consequences can be stronger than a sprawling branching tree.

Assess all six current endings for meaningful distinction, fairness, discoverability, emotional resolution, and independence from microphone access. Identify if any ending is effectively a punishment for a player who did not understand hidden rules.

---

## 5. Make the house itself a playable system

A single house can sustain an entire game, but it must be a space the player learns, remembers, and makes decisions inside.

Research compact level design, spatial storytelling, metroidvania-style knowledge gates, immersive sim spaces, escape-room puzzle design, and environmental narrative.

Audit:
- House layout, room graph, vertical circulation, sightlines, reflective surfaces, sound paths, doors, furniture, light sources, and routes.
- Whether players form a useful mental map.
- Whether rooms have distinct gameplay identities as well as visual identities.
- Whether the player has reasons to revisit locations.
- Whether returning to a familiar place reveals new information.
- Whether shortcuts and routes create interesting risk trade-offs.
- Whether locked spaces create anticipation or merely artificial backtracking.
- Whether object placement supports observation and deduction.
- Whether the player can distinguish authored anomaly from ordinary environmental variation.
- Whether every object is a clue, interaction, environmental texture, or intentional background dressing.

Create a room-by-room interaction map and a route graph. Mark what the player can see, hear, reach, carry, cover, activate, infer, or change in each room.

### The house should not become a puzzle box full of arbitrary locks

Use the house's existing physical logic. A door, lamp, mirror, towel, monitor, telephone, photograph, window, and fuse box should have understandable purposes. When their behaviour changes, the player should be able to form a theory and test it.

For every puzzle or rule:
1. Show a baseline.
2. Provide a clue.
3. Allow the player to form a hypothesis.
4. Let them test it safely or at a fair cost.
5. Confirm or correct their understanding.
6. Use the learned rule in a later, more demanding situation.

Audit the towel/cover system, light-to-glass rule, hand mirror, notebook, cellar, house anomalies, monitor clues, and locked spaces against this teaching sequence.

---

## 6. Systemic gameplay and the Sweetheart

MARY's central threat is currently described primarily as a positional rule, not a conventional chase enemy. That could be its greatest strength. It could also leave the player without enough active gameplay challenge.

Do not automatically turn the Sweetheart into a monster that chases or attacks Paul. Investigate what forms of pressure can emerge from its existing identity.

Study:
- Threat AI versus director AI.
- Perception, sensing, anticipation, and fair telegraphing.
- State machines and behaviour trees.
- Systemic encounters versus authored sequences.
- Player counterplay and the cost of counterplay.
- How the player learns a threat's rules.
- How enemies remain frightening after the player understands those rules.
- How to vary an encounter without making the enemy appear to cheat.
- How to ensure the entity's behaviour remains thematically meaningful.

Ask:
- Is the Sweetheart doing something the player can meaningfully respond to?
- Does the player have a range of responses beyond looking away or covering glass?
- Are those responses costly in different ways?
- Can it create situations rather than merely appear?
- Does it adapt to the player's demonstrated knowledge in a fair way?
- Is the Director adjusting pacing, or secretly deciding the player's emotional state?
- Can a player understand why an event occurred?
- Does the threat behave consistently when the player is holding Mary, using the mirror, carrying an object, in darkness, in the cellar, or paused?

Produce a behaviour matrix: state, trigger, perception, action, response window, player counterplay, cost, exit condition, narrative meaning, and failure/fairness risks.

### Fairness rule

The director may know the player's position to manage pacing. The threat itself should only act on information it could plausibly sense within the fiction, unless the game clearly establishes a supernatural rule. Do not make the AI omniscient merely to force a scare.

---

## 7. Challenge, pacing, repetition, and difficulty

Research how games create tension without relying on combat, constant pursuit, arbitrary timers, or repeated jump scares.

Build an intensity/engagement graph for the full 72 minutes. Plot:
- player activity
- cognitive demand
- emotional demand
- threat visibility
- uncertainty
- number of meaningful decisions
- travel and waiting time
- story information revealed
- recovery and relief

Check whether the night is a genuine dramatic arc or five clock-defined sections that merely change the visual state of Mary.

### Test different player profiles

Use at least these profiles:
- first-time horror player
- experienced survival-horror player
- highly observant, slow player
- fast, impatient player
- player who avoids mirrors
- player who investigates every object
- player who prioritizes Mary
- player who prioritizes the mystery
- player who plays with low audio or mono speakers
- player who needs reduced camera motion or slower interaction timing

For each profile, identify:
- what they learn
- where they become confused
- where they become bored
- where the game pressures them unfairly
- which systems they never use
- whether the Sweetheart remains frightening
- whether they can reach a satisfying ending

### Specific risk: real-time duration

Test the 72-minute one-sitting requirement. Research fatigue, session length, pause behaviour, manual-save expectations, player interruptions, and accessible pacing options.

Do not simply assume that a 72-minute real-time experience is artistically necessary. Compare:
- fixed real-time duration
- optional condensed/assisted duration
- pause and resume behaviour
- optional chapter/session boundaries
- save-and-resume with preserved state
- an optional recap after a long interruption

Recommend the approach that best preserves the fiction while respecting the player's time and needs. The game's clock may be a narrative device without requiring the player to sacrifice accessibility or control.

---

## 8. Interaction design, control feel, and feedback

Audit the full input experience in a playable build.

Inspect:
- movement acceleration and stopping
- turning speed and camera motion
- crouching and standing clearance
- interaction target selection
- reach distance
- object pickup and placement
- carrying and hand occupancy
- holding versus tapping
- simultaneous input conflicts
- controller parity
- keyboard/mouse remapping
- UI and note readability
- subtitle timing, placement, speaker identification, and delivery tags
- save/load and pause behaviour

The minimal interface is an artistic decision, not permission to make interactions cryptic.

For every interactable, test:
- Can a first-time player identify it?
- Can they tell when they are in range?
- Do they know what input will do?
- Does the action have clear start, progress, and completion feedback?
- Can they cancel or recover?
- Does the interaction work from natural camera angles?
- Does the object obscure the task or cover important information?
- Does the interaction communicate weight, texture, resistance, and consequence?
- Does it remain understandable at different resolutions and field-of-view settings?

Investigate whether a small contextual prompt, subtle focus cue, adjustable interaction sensitivity, or optional interaction highlight would preserve immersion while removing frustration. Test variants rather than treating either extreme as sacred.

---

## 9. Progression, objectives, information, and puzzle quality

MARY has no conventional objective markers and relies on notes, objects, audio, and environmental rules. This can produce discovery, but it can also create aimlessness.

Research diegetic objectives, player journaling, environmental storytelling, deduction design, escape-room clue structures, and mystery pacing.

Create an information flow map:
- What does the player know at each stage?
- What should they suspect?
- What do they need to remember?
- Which clue confirms a rule?
- Which clue is red herring or misdirection?
- What information is optional?
- What information is required for the story to make sense?
- What happens if the player misses a note, call, object, or event?
- Does the game repeat critical information through another channel?

Classify every puzzle as:
- deduction
- spatial reasoning
- object-use
- timing
- observation
- sequence
- narrative interpretation
- navigation

For each, assess clarity, fairness, hint structure, reset/recovery, and whether the puzzle has a reason to exist in this house.

A puzzle should not be difficult because the interaction is hidden, the target is tiny, the clue is missable, or the player cannot distinguish an intended object from background decoration.

---

## 10. Replayability and variability

The game is short enough that players may replay it, but multiple endings alone do not guarantee replay value.

Research:
- systemic variation
- alternate information paths
- optional rooms and discoveries
- event reordering
- player knowledge across runs
- different player interpretations
- ending discoverability
- New Game / replay flow
- whether a second run reveals new meaning or simply repeats the same scares

For MARY, assess whether replayability should come from:
- different care priorities
- different routes and optional spaces
- different interpretations of clues
- different Sweetheart encounter conditions
- alternate dialogue and character responses
- different ending conditions
- optional challenge or observation modes

Avoid randomization that damages story causality, character behaviour, or fair clue placement. Use authored variations where narrative coherence matters and systemic variations where player agency benefits.

---

## 11. Research games: required breadth

Study games for the specific gameplay lesson they can teach. Do not produce shallow summaries. For each deep case study, identify a concrete playable sequence, the player's task, the governing rules, the choices, the feedback, the consequence, what works, what fails, and what MARY should learn.

### A. Systemic threat and survival loops
- Amnesia: The Bunker
- Alien: Isolation
- Darkwood
- The Forest / Sons of the Forest (evaluate survival systems and spatial risk, not combat instructions)
- Outlast and Outlast 2
- Resident Evil 7
- Resident Evil 2 Remake
- Signalis

### B. Psychological horror and narrative/gameplay integration
- SOMA
- Silent Hill 2 (original and remake)
- P.T.
- Mouthwashing
- Anatomy
- Visage
- MADiSON
- Fears to Fathom
- Hellblade: Senua's Sacrifice

### C. Routine, observation, and anomaly gameplay
- The Mortuary Assistant
- Exit 8
- I'm on Observation Duty (series)
- The Painscreek Killings
- Return of the Obra Dinn (deduction and evidence design, not horror)
- Observation (information, interfaces, and restricted perspective)

### D. Spatial, puzzle, and survival-horror design
- Fatal Frame II / Crimson Butterfly Remake
- Resident Evil (classic and modern entries)
- Amnesia: The Dark Descent and Rebirth
- Song of Horror
- Condemned: Criminal Origins
- The Evil Within
- The Medium
- Devotion
- Detention

### E. Time pressure, routine, and emotional consequence
- Pathologic 2
- Papers, Please (routine, prioritization, and moral pressure; not horror)
- The Last of Us Part I/II (stealth encounter readability, pacing, and character behaviour; not a horror template)
- This War of Mine (care, scarcity, and emotional consequence; not a horror template)

This list is a starting set. Add more titles when they provide a distinct, relevant lesson. Do not force every title into the study if there is no useful evidence. Prioritize at least **12 deep teardowns** and a broader survey of at least **20 titles**. The deep teardowns should include actual gameplay evidence, not just reviews or marketing.

For games not directly available to play, disclose that limitation and use verified footage, developer commentary, technical material, and detailed criticism. Never imply you personally played a title when you did not.

---

## 12. Primary research sources and frameworks

Start with primary developer sources and expand the bibliography:

- Frictional Games, **10 Ways to Evolve Horror Games**: https://frictionalgames.com/2012-04-10-ways-to-evolve-horror-games/
- Game Developer, **The Perfect Organism: The AI of Alien: Isolation**: https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation
- Game Developer, **Revisiting the AI of Alien: Isolation**: https://www.gamedeveloper.com/design/revisiting-the-ai-of-alien-isolation
- PC Gamer, **Amnesia: The Bunker and systemic horror / player agency**: https://www.pcgamer.com/amnesia-the-bunker-promises-a-semi-open-world-with-sandbox-style-survival-horror/
- TechPowerUp, **Frictional explains The Bunker's design process**: https://www.techpowerup.com/309648/amnesia-the-bunker-launches-tomorrow-frictional-games-explains-design-process
- Game Developer, **How Resident Evil 7's devs cultivated horror from reality**: https://www.gamedeveloper.com/design/how-i-resident-evil-7-i-s-devs-cultivated-horror-from-reality
- Game Developer, **Reinventing a classic series through Resident Evil 7**: https://www.gamedeveloper.com/design/reinventing-a-classic-series-through-i-resident-evil-vii-biohazard-i-
- PlayStation Blog, **Darkwood and its approach to atmosphere over cheap jump scares**: https://blog.playstation.com/archive/2019/05/01/darkwood-is-a-ps4-survival-horror-that-favours-creepy-atmosphere-over-cheap-jump-scares/feed/
- rose-engine, **SIGNALIS press kit / design overview**: https://rose-engine.org/press/Presskit_SIGNALIS.html
- Vice, **How SIGNALIS tried to forge its own identity**: https://www.vice.com/en/article/signalis-game-rose-engine-interview/
- Game Accessibility Guidelines, **Basic and full guidelines**: https://gameaccessibilityguidelines.com/basic/ and https://gameaccessibilityguidelines.com/full-list/
- Xbox Accessibility Guidelines: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/overview
- Game Developer, **How SOMA creates existential dread**: https://www.gamedeveloper.com/design/how-i-soma-i-creates-existential-dread
- Developer postmortems, GDC talks, and official design articles for every additional case study.

Research frameworks to consider:
- MDA (Mechanics, Dynamics, Aesthetics): connect implemented rules to actual player behaviour and emotional outcomes.
- Core-loop analysis: identify the recurring action/decision/reward cycle.
- Affordance and feedback analysis: determine whether the player can perceive and understand possible actions.
- Flow and cognitive-load theory: examine challenge, skill, uncertainty, and information burden.
- Systems design and systemic narrative: examine how multiple rules interact to create outcomes not explicitly scripted.
- Level-design analysis: topology, sightlines, landmarks, gating, route choice, and spatial memory.
- Narrative design: information order, dramatic questions, character agency, and consequence.
- Accessibility-by-design: make essential mechanics usable through multiple input and sensory channels.

Use academic sources carefully. State what a study actually measured and do not translate a laboratory result into a broad claim about all players without qualification.

---

## 13. VICTUS technical feasibility audit

Do not propose a feature without checking whether VICTUS supports it or what work it would require.

For every proposal, classify:
- already supported
- supported with existing MARY scripts
- requires new MARY code
- requires VICTUS engine work
- requires new art/animation/audio
- requires external professional consultation
- too costly or risky for the current scope

Investigate:
- entity state and event system
- deterministic simulation and save/load
- pause and resume
- input remapping and controller support
- interaction raycasts and affordances
- navigation and collision
- animation rigging and blending
- audio spatialization and fallback mixes
- reflections, shadows, render layers, and peripheral visibility
- lighting and performance
- test runner and headless simulation
- scene validation
- telemetry and data privacy

Build a dependency graph for recommended changes. Identify the smallest playable experiment that can validate each expensive or uncertain idea before full implementation.

---

## 14. Playtesting: prove that the gameplay works

Design a real playtest plan before asserting that a feature is successful.

### Required test formats

1. **Unmoderated first-play test:** first-time player, no coaching, observe confusion, choices, task discovery, and pacing.
2. **Think-aloud usability test:** use selectively, noting that verbalization can alter horror and attention.
3. **Silent observation test:** no interviewer interventions during play.
4. **Post-session interview:** emotional memory, confusion, character attachment, fairness, story understanding.
5. **Repeat-play test:** determine whether rules remain interesting once understood.
6. **Accessibility test:** different input methods, hearing conditions, visual comfort, subtitles, camera motion, and session interruption.
7. **System stress test:** unusual player behaviour, missed tasks, repeated pause, standing still, never looking at mirrors, and exploring rooms in unexpected orders.

### Measure more than heart rate

Collect consented, minimal, local-first data about:
- task discovery time
- task completion and cancellation
- interaction misses
- route choice and backtracking
- idle/waiting time
- player-selected priorities
- missed clues
- misunderstood rules
- use and avoidance of systems
- ending reached and whether the player understood why
- perceived agency and fairness
- story comprehension
- emotional attachment
- recall of distinctive events
- repeated exposure effects
- player fatigue and willingness to continue

Use interviews and observations alongside quantitative signals. Looking back or pausing is not proof of fear. A high heart rate is not proof of quality. A low quit rate is not proof of enjoyment. Do not use telemetry to infer private health conditions or emotional diagnoses.

Use opt-in telemetry. Do not record microphone audio by default. Do not collect personally identifying information when it is not needed. Provide an equivalent non-microphone route to all essential gameplay and endings.

### Required test scenarios

Run at least:
- player never discovers the hand mirror
- player covers every reflective surface possible
- player keeps the house bright
- player avoids the cellar
- player spends most of the night near Mary
- player explores the entire house first
- player ignores optional notes
- player misses the monitor's early clue
- player pauses repeatedly
- player quits and resumes after an interruption
- player uses mono speakers or low volume
- player cannot use microphone input
- player needs reduced camera motion
- player repeatedly makes the same interaction mistake

For every scenario, record whether the game remains playable, coherent, fair, and emotionally effective.

---

## 15. Required deliverables

Create the following outputs. Avoid overwriting existing research; use clear filenames and cross-links.

### A. Gameplay research report
**Suggested filename:** `research/11_GAMEPLAY_AND_PLAYER_EXPERIENCE_RESEARCH.md`

A deep research report containing:
- 12 deep game teardowns and a 20-title broader survey
- core-loop comparisons
- meaningful decision and agency analysis
- systemic threat and director lessons
- caregiving-as-gameplay analysis
- compact-house level design analysis
- interaction and puzzle analysis
- pacing, repetition, difficulty, replayability
- accessibility and session-length research
- VICTUS feasibility and implementation cost
- citations and source limitations

### B. Current gameplay audit
**Suggested filename:** `research/12_MARY_GAMEPLAY_AUDIT.md`

A blunt, evidence-backed audit of the current build:
- implemented mechanics versus documented intentions
- minute-by-minute engagement map
- verb map and chore/decision classification
- care-loop analysis
- room and route graph
- player decision inventory
- feedback and affordance issues
- Sweetheart challenge/fairness assessment
- hidden metric/ending fairness analysis
- playability and accessibility risks
- ranked weaknesses with evidence and confidence

### C. Redesigned gameplay proposal
**Suggested filename:** `design/GAMEPLAY_REDESIGN_PROPOSAL.md`

Offer a coherent proposal, not a list of unrelated features. It must describe:
- improved core loop
- progression across all five stages
- evolving care loop
- player decisions and consequences
- house exploration and puzzle structure
- Sweetheart systemic pressure and counterplay
- pacing and recovery
- player feedback and information design
- endings/replayability
- accessibility and session controls
- technical dependencies

For every proposed mechanic, provide a reason it belongs, an example of a player decision it creates, and what existing mechanic it improves or replaces.

### D. Prioritized implementation roadmap
Rank changes by:
- player-experience impact
- narrative impact
- confidence in evidence
- implementation cost
- VICTUS dependency
- asset/animation/audio burden
- risk of damaging existing systems

Separate must-fix issues from experiments and optional features. No feature bloat.

### E. Vertical-slice plan
Design a 10–15 minute playable segment that validates the new gameplay loop. It should test:
- a meaningful care task
- a reason to leave and return to the bedside
- exploration with a clear purpose
- a rule or clue the player can understand and use
- an authored story beat
- a systemic threat interaction
- a meaningful choice and visible consequence
- relief after tension
- accessibility and interaction clarity

Specify test setup, acceptance criteria, telemetry, interview questions, failure criteria, and what to change if the slice fails.

### F. Questions the team must answer
End with the 10 most consequential unresolved design questions. Do not bury uncertainty. State what evidence would answer each question.

---

## 16. Acceptance criteria

This assignment is complete only when:

- The current gameplay is mapped from source code and tested in a playable build where available.
- At least 12 games receive deep, sequence-specific teardowns, and at least 20 titles are considered in the broader survey.
- The agent has distinguished meaningful player decisions from simple repeated interactions.
- The agent has identified whether MARY's central loop is engaging for the full session.
- Every core mechanic has a player purpose, understandable feedback, narrative meaning, and test.
- The care loop has been reviewed for both gameplay quality and representation accuracy.
- The Sweetheart's behaviour is assessed for fairness, learnability, variety, and continued tension after the rules are learned.
- The 72-minute real-time format has been tested against interruption, fatigue, and accessibility needs.
- Existing systems are not casually duplicated by proposed additions.
- Every recommendation has evidence, costs, dependencies, and a testable success condition.
- The next playable experiment is small enough to build without destabilizing the whole project.

**The final test is simple:** describe what a player is doing for a typical five-minute stretch, what decision makes that stretch interesting, what they learn or risk, and why they want to continue. If the answer is mostly "they walk around, read notes, and wait for a scare," the gameplay is not ready.

---

## 17. Final instruction to the agent

Research for as long as the evidence requires, not until a convenient number of pages has been written. Explore adjacent genres when they offer useful solutions. Verify claims with primary sources. Study gameplay footage closely. Inspect the actual code. Be willing to say that a favourite existing system should be removed or radically redesigned.

Do not try to make MARY bigger. Make its existing experience deeper.

Do not confuse a more complicated game with a better game.

Do not make the player perform chores merely to keep the clock moving.

Make every interaction either reveal character, create a decision, teach a rule, change the situation, or build meaningful anticipation. The best mechanics should do several of these at once.
