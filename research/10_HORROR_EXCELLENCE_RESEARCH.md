# 10. Horror Excellence: Twelve Reference Games and What Mary Takes From Them

**Evil Banana. December 18, 2026. Prepared for the complete overhaul (`ROADMAP.md` stage O).**

This pass answers `research/09_AGENT_RESEARCH_BRIEF.md` Workstream 2 for the twelve games the director named: P.T., Silent Hill 2 (remake), Visage, SOMA, Alien: Isolation, Amnesia: The Bunker, Outlast, Resident Evil 7, Fatal Frame II (2026 remake), MADiSON, The Mortuary Assistant and Devotion. Earlier passes (`02`, `05`, `08`) covered several of them at a lower resolution; this one goes sequence by sequence and ends in concrete, numbered changes (C19 to C32) that the overhaul implements or schedules.

**Method and honesty.** The team could not watch footage in this pass. Every observation below comes from developer interviews, postmortems, conference-talk write-ups, transcripts, and written criticism, each cited with its date. Where a line says "the developers say", it is their claim; where it says "we read this as", it is our interpretation. Observations about specific moments that we know from the games' well-documented public record (for example, P.T.'s radio broadcast or RE7's dinner scene) are marked as such and not dressed up as new findings.

---

## 1. The twelve, one by one

### 1.1 P.T. (Kojima Productions, 2014)

- **What the record shows.** Lance McDonald's 2019 camera hack showed that Lisa is attached to the player's back from the moment the flashlight is picked up, and that her shadow is sometimes caught on a wall; the player is never allowed to see her body there ([Game Developer, 9 Sep 2019](https://www.gamedeveloper.com/game-platforms/camera-hack-reveals-i-pt-i-s-ghost-is-legitimately-always-just-offscreen)). The BFI's ten-year retrospective calls it a "micro-masterpiece" built from almost nothing ([BFI, 12 Aug 2024](https://www.bfi.org.uk/features/pt-10-years-hideo-kojima-guillermo-del-toro-horror-micro-masterpiece)).
- **The sequence to study.** The L-shaped corridor, walked again and again. The fear comes from the player's growing certainty that they know the space, and the small violations of that knowledge (a door ajar, a radio's content, a light colour).
- **Why it works (our reading).** The threat is real in the simulation, not faked by the camera. Players sense it because the game is honest about it in ways they cannot consciously parse (the shadow leak).
- **Mary already takes:** the Sweetheart is literally behind Paul in the simulation (`sweetheart.luau`), and its position is driven by rules, not by a camera trick.
- **Mary must not copy:** the loop, the puzzle gate, the radio broadcast. Mary's house never repeats.
- **Change:** keep C10 (the shadow leak, `ROADMAP.md` G-25) as a priority engine item. New C19 below fixes the rule that decides whose face it wears.

### 1.2 Silent Hill 2 (Bloober Team remake, 2024)

- **What the developers say.** Creative director Mateusz Lenart: the core story is preserved, but conveyed differently, "through a more realistic approach to voice acting"; the team used modern technology "to convey certain elements in a more cinematic way" ([Point'n Think, 7 Dec 2024](https://www.pointnthink.fr/en/mateusz-lenart-bloober-team/)). Producer Motoi Okamoto defined the brand's identity as "true psychological horror", and concept artist Masahiro Ito says the team made "strong demands about the motif of fog" and Bloober depicted it as asked ([IGN, Jan 2023](https://www.ign.com/articles/silent-hill-2-remake-world-exclusive-deep-dive-interview)).
- **The sequence to study.** The opening at the observation-deck toilet and the long walk down into the town: minutes of nothing but fog, gravel, wind and James's breath before the first creature.
- **Why it works.** The monster designs are about the protagonist. The atmosphere does the work before anything appears, and the fog is a single, consistent visual motif rather than a filter.
- **Mary takes:** one motif carried by the whole frame. For Mary that is **glass at night**: every window is a dark mirror, and the player learns to read it the way James learns fog. The voice direction lesson is the realistic, underplayed delivery: Paul never performs (`story/DIALOGUE.md`).
- **Must not copy:** fog, the radio, a monster that personifies sexual guilt, the "letter from a dead wife" premise. Mary dropped the pillow in December 2026 for exactly this reason (`06 §1`).

### 1.3 Visage (SadSquare Studio, 2020)

- **What the developers say.** Co-founder Jonathan Gagné: in Early Access "people were simply getting lost and didn't know what to do", so the team "changed the way the game was introduced by forcing the player in a controlled environment" with clearer early objectives; he also warns "don't get overzealous with adding content": the game grew from one character, one house and five hours to four chapters and 10 to 15 hours, which "caused us more bad than good" ([Wccftech interview](https://wccftech.com/visage-interview-pt-influence-next-gen-ports-future-plans)).
- **The sequence to study.** Lights that fail when the player is in them; the sanity system tied to darkness; the house's own set pieces that vary by progress ([Ginger Nuts of Horror, 11 Mar 2021](https://archive.gnofhorror.com/features/visage-an-apotheosis-of-horror-by-george-daniel-lea.html)).
- **Why it works.** A domestic house made "indefinably off". **Why it fails for some players:** unclear objectives and a sanity meter whose rules are hard to read.
- **Mary takes:** Lorraine's note is the first objective and it is explicit (0.25 mL, turn her, swab her). The first five minutes must be learnable without a single prompt. **Mary refuses:** content growth. One house, one night, 72 minutes is the scope, and the overhaul adds depth to existing verbs rather than new areas.

### 1.4 SOMA (Frictional Games, 2015)

- **What the developers say.** Thomas Grip: SOMA "wasn't initially meant to be a horror game. It simply came to be horrifying due to the subject matter it was exploring"; the difference from Amnesia was that "a lot more focus was on making the themes and subject matter a vital part of the experience" ([Game Developer](https://www.gamedeveloper.com/design/how-i-soma-i-creates-existential-dread)). Grip, elsewhere, on gameplay during horror: "You kind of want gameplay that is dull, repetitive or simplistic", or the player is "playing Tetris while you're in the spooky mansion" ([GamesRadar/Edge #417](https://www.gamesradar.com/games/horror/the-horror-is-almost-secondary-to-the-menial-task-from-crow-country-to-resident-evil-9-heres-how-horror-games-keep-us-scared/)).
- **The sequence to study.** The player is asked to do something irreversible with a held input (the well-known Catherine/Simon choices, and the moment of unplugging a person). The weight is in the input, not in a cutscene.
- **Mary takes:** the ENOUGH ending is already a held input (the dropper draw, `scripts/dropper.luau`). Care tasks stay simple on purpose: the horror needs the player's attention to be on her mouth, not on a minigame.
- **Must not copy:** the "coin toss" reveal, or any line that explains the theme. Nobody in Mary explains the Sweetheart (`STORY_BIBLE §9`).

### 1.5 Alien: Isolation (Creative Assembly, 2014)

- **What the developers say.** Two AIs: a director (the "menace gauge") that always knows where the player is, and the alien, which "is never allowed to cheat": the director only hints where to look ([Game Developer, Tommy Thompson, 31 Oct 2017](https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation)). Writer Dion Lay calls jump scares "a bit of spice", and says a dummy scare can tell the player they may breathe ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)). Sound designer Byron Bullock: the goal was for "the player to constantly be aware" of the alien through sound ([Behind the Cinematic](https://www.behindthecinematic.com/people/byron-bullock/)).
- **The sequence to study.** Hiding in a locker while the motion tracker's own beeping becomes a danger; the alien's drool from a vent as a fair, readable tell ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)).
- **Mary already takes:** the frontstage/backstage Director (`director.luau`, `pacing.luau`) and the rule that after the fuse the Sweetheart only learns where Paul is by sound (`silence.luau`). The baby monitor's LEDs are our motion tracker.
- **Change (C20):** the player's own breath becomes the locker beep. See §3.

### 1.6 Amnesia: The Bunker (Frictional Games, 2023)

- **What the developers say.** Creative lead Fredrik Olsson: "it is crucial to link [the stalker's] behavior closely with player actions. The stalker's behavior should not feel too random, but rather have a clear logic that the player can understand", with "some level of uncertainty, variation, or escalation" so it does not become predictable ([GamingBolt, 28 Mar 2023](https://gamingbolt.com/amnesia-the-bunker-interview-semi-open-world-structure-stalker-and-more)). Olsson also confirmed a descending Shepard tone under the mix that tracks the generator's fuel running down ([GameSpew, Jul 2023](https://www.gamespew.com/2023/07/amnesia-the-bunker-uses-an-audio-trick-to-keep-you-on-edge/)). The beast hunts mostly by sound: winding the dynamo torch, running, breaking doors ([PC Gamer review](https://www.pcgamer.com/amnesia-the-bunker-review/)).
- **The sequence to study.** The generator run: a resource that keeps the lights on, measured by a sound the player does not consciously hear.
- **Mary takes:** Mary already has a body clock (her breathing). **Change (C29):** after the fuse the backup oxygen cylinder's flow is audible as a hiss that very slowly falls in pitch as the regulator pressure drops; it is accurate (a 2 L/min E-cylinder lasts about five hours, so the drop is small) and the player hears it only as unease.

### 1.7 Outlast (Red Barrels, 2013)

- **What the developers say.** Philippe Morin: night vision came first, then the question "who's using the camcorder?"; the team chose no combat to keep the experience focused ([Game Developer, 29 Jan 2015](https://www.gamedeveloper.com/design/horror-in-the-making-how-red-barrels-outlasted-i-outlast-i-)). On jump scares: "You need to stretch the tension for the right amount of time, to the point that the player almost wants the jump scare to happen because they can't take the stress anymore" ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)).
- **The sequence to study.** Hiding under a bed while a pursuer searches; the body awareness (Miles's hands on door frames, his body visible when looking down) that players repeatedly cite as making them feel present ([NeoGAF thread, 2014](https://www.neogaf.com/threads/you-should-always-see-your-body-from-the-chest-down-in-first-person-games.899033/), player discussion, qualitative only).
- **Mary takes:** body presence. Paul's breath, his hands at the bed, his heartbeat in silence. **Mary refuses:** chases. Nothing in Mary chases the player; the house is not a maze.

### 1.8 Resident Evil 7 (Capcom, 2017)

- **What the developers say.** Director Koshi Nakanishi: "in order to make a scary game, the team needed to have some scary experiences"; the team scouted rural Louisiana for architecture, filmed themselves in haunted places with a GoPro (the root of the found-footage tapes), and the dinner scene was first acted out by the team with paper props and a camera standing in for the player ([Game Developer, 29 Mar 2017](https://www.gamedeveloper.com/design/how-i-resident-evil-7-i-s-devs-cultivated-horror-from-reality)). The audio team built a "virtual instrument" of unique, musique-concrète sounds with binaural recording ([La Hacienda Creative](https://www.lahaciendacreative.com/works/resident-evil-vii-biohazard)), and Capcom presented its realistic-sound methods at GDC 2017 ([Game Developer](https://www.gamedeveloper.com/audio/video-crafting-the-unsettling-sounds-of-i-resident-evil-7-biohazard-i-)).
- **Mary takes:** rehearsal before implementation. Every cinematic beat in Mary is now blocked with a stand-in camera in `tools/shoot.py` before it is keyframed (production bible §5). Real places: the house's furniture list is drawn from 1998 Slovak-American homes in Lake County, not from what a marketplace offers (bible §3).
- **Must not copy:** the Baker family, a family dinner, a found-footage frame.

### 1.9 Fatal Frame II: Crimson Butterfly Remake (Team Ninja, 2026)

- **What the developers say.** Director of story Makoto Shibata: with the new camera, "fear shifts from something the player is 'shown' to something they 'end up seeing'. Fear now comes from realizing that you have looked at something terrifying as a result of your own actions." Director of gameplay Hidehiko Nakajima: forcing the player's view "works in horror films, but in an interactive horror game, it breaks immersion", so they guide attention with layout and movement routes instead. And: "If the visuals look too clear, the atmosphere is lost", so the remake layers "subtle visual noise on the screen, which intensifies when wraiths are nearby" ([Xbox Wire, 12 Mar 2026](https://news.xbox.com/en-us/2026/03/12/fatal-frame-ii-interview/)).
- **Mary takes, directly:**
  - **C21, no forced looks.** Mary never turns the player's head to show the Sweetheart. The only camera control the game takes is in the opening and the endings, where Paul's body is waking or still. Audit result in §4.
  - **C22, grain that knows.** The image carries a constant, very faint film grain; it thickens by a small amount when the Sweetheart is frontstage and within 1.5 m of Paul. It is never strong enough to be a "monster nearby" meter; it is the room feeling wrong. Implemented through the engine's own `Environment.film_grain`: `ui_fx.luau` computes the amount (0.06 at rest, up to 0.16 within 1.5 m) and `atmosphere.luau` eases the scene's Environment towards it.
- **Must not copy:** the camera obscura, twins, a village.

### 1.10 MADiSON (Bloodious Games, 2022)

- **What the developers say.** Alexis Di Stefano: "MADiSON is not a horror game with an instant camera, MADiSON is an instant camera horror game"; the house is learned "as if it was yours", with doors unlocking progressively; "atmosphere is more important than the direct depiction" ([GamingBolt, 20 Apr 2022](https://gamingbolt.com/madison-interview-horror-story-exploration-and-more)).
- **Mary takes:** the tool that both protects and exposes. Mary's hand mirror (`hand_mirror.luau`) is that tool: the only safe way to look behind is still glass. **Mary refuses:** photos that summon things, a serial-killer backstory, puzzle-locked doors with keys.

### 1.11 The Mortuary Assistant (DarkStone Digital, 2022)

- **What the developer says.** Brian Clarke: "The key is that the player has something to do that distracts them from the elephant in the room... The horror is almost secondary to the menial task" ([GamesRadar/Edge](https://www.gamesradar.com/games/horror/the-horror-is-almost-secondary-to-the-menial-task-from-crow-country-to-resident-evil-9-heres-how-horror-games-keep-us-scared/)). The haunt system "monitors the player's activities" and chooses events so every run differs ([press release](https://gamasutra.com/view/pressreleases/390245/New_Teaser_Demo_for_The_Mortuary_Assistant_has_launched_on_steam_and_itch.php)); Clarke says players asking "Is there another thing I haven't seen?" drove its popularity ([IGN, 2026](https://sea.ign.com/backrooms/241960/indie-horror-games-are-invading-hollywood-and-they-have-the-fans-to-thank-for-it)). His first prototype was "a very baby version of the haunt system": walk through a trigger and a thing might happen ([interview transcript, 2025](https://www.youtube.com/watch?v=1j7XVERym24)).
- **Mary takes:** the care tasks are the menial task. **Change (C23):** the turn and the swab now hold the player's eyes on the bed (the camera's pitch is clamped to look down at her for the 3 to 4 s of the action, the player can still turn the head 25 degrees), because that is when the house acts. This is not a forced look at a monster; it is the posture of the task.
- **Must not copy:** demon sigils, a procedural "which demon" mystery, embalming.

### 1.12 Devotion (Red Candle Games, 2019)

- **What the developers say.** The setting came from "the memories of our childhood"; they were "greatly inspired by the visual composition and sound design" of *Hereditary*, and studied P.T., Layers of Fear, What Remains of Edith Finch and Outlast; the building hall references Taipei's Nanjichang Apartment ([Eurogamer interview](https://www.eurogamer.net/the-making-of-devotion-chinas-least-favourite-horror-game)). Reviewers and players repeatedly name the specificity of the apartment (the marble floor, the paper calendar) as what made it frightening ([Rock Paper Shotgun](https://www.rockpapershotgun.com/devotion-review), [VG247, 2025](https://www.vg247.com/red-candle-games-looks-back-on-devotion-and-the-controversy-that-shook-a-region)). The Verge notes the same apartment revisited across years, with clutter and layout changing ([The Verge, 22 Feb 2019](https://www.theverge.com/2019/2/22/18236099/devotion-horror-game-steam-twitch-red-candle)).
- **Why it works.** A family's love curdling under pressure, told through objects in one home. A parent's devotion is the horror.
- **Mary takes:** cultural specificity as horror. The Slovak-American Catholic home of 1998 Calder: the Palm Sunday palm behind the crucifix, the Infant of Prague on the dresser, the embroidered towels, the plastic runner on the hall carpet, the Sacred Heart calendar from the parish, the Folgers can of fuses. These are listed in production bible §3 and are now required set dressing, not optional.
- **Must not copy:** the loop between years, a cult, a sick child.

---

## 2. Comparison table

| Game | Core fear mechanism | Player's task during the scare | Authored or systemic | Mary borrows (principle) | Mary must not copy |
|---|---|---|---|---|---|
| P.T. | Something really behind you; violations of a known space | Walking, looking | Hybrid | Simulation honesty; the shadow leak | The loop, puzzle gate, radio |
| Silent Hill 2 remake | Atmosphere as a motif; a monster about you | Exploring | Authored | One frame-wide motif (night glass); underplayed voice | Fog, radio, the pillow ending |
| Visage | Domestic wrongness; light failing | Finding objectives | Hybrid | Clear first objective; scope discipline | Opaque sanity meter |
| SOMA | Complicity through a held input | Doing something irreversible | Authored | The dropper as the only killing verb | Theme explained in dialogue |
| Alien: Isolation | A threat that does not cheat; sound | Hiding, listening | Systemic | Director/creature split; the monitor as tracker | Death and reload loops |
| Amnesia: The Bunker | Noise economy; a sound clock | Managing light and noise | Systemic | Breath as noise; a falling-pitch clock | Weapons, a semi-open map |
| Outlast | Vulnerability; body presence | Hiding, running | Hybrid | Breath, hands, body | Chases |
| RE7 | Domestic realism from real places; binaural sound | Exploring, surviving | Authored | Rehearse blocking; real reference | The family, found footage |
| Fatal Frame II remake | Fear the player "ends up seeing" | Looking, moving | Hybrid | No forced looks; grain that thickens | The camera obscura |
| MADiSON | A tool that exposes | Using the camera | Authored | Hand mirror as risk | Summoning photos |
| The Mortuary Assistant | Menial task as distraction; haunt variety | Routine work | Systemic | Care tasks hold the eyes down | Sigils, demon mystery |
| Devotion | A family's love curdling, in specific objects | Exploring one home | Authored | Cultural specificity as dread | Year loops, a cult |

---

## 3. The breath (C20): what three of the twelve point to at once

Outlast's body presence, Alien: Isolation's self-made noise and Amnesia: The Bunker's sound economy agree on one thing Mary was missing: **the player's own body as a sound source they cannot switch off.** Before this overhaul, Paul's breath existed only in voice lines and in the held-breath mechanic after the fuse (`silence.luau`). Between those, he was silent, which is the "flying camera" problem that body-awareness discussion describes.

The overhaul adds `scripts/breath.luau` (pure rules, tested) and its behaviour in `paul.luau`:

- **Rate and depth follow the body.** Resting about 14 breaths a minute; walking 18; hurrying and stairs push it up and it takes 20 to 40 s to come back down; low Nerve adds a faster, shallower pattern with occasional shaky inhales (the recorded CC0 breaths already in the voice pipeline, `tools/voice/humanize.py`).
- **It is quiet.** Mixed at the level of a real breath heard from inside the head, below the rain. Most players will never consciously notice it, which is the point.
- **It is a sound in the world.** After the fuse, breaths count for the Sweetheart the way steps do (a hard, gasping breath after hurrying is 0.1 m of ground for it), so hurrying upstairs in the dark has a real cost that lasts after the hurrying stops. Holding the breath (existing) silences it.
- **It stops when hers does.** In Stage III, when Mary's breathing pauses (apnoea), Paul's breath catches too: he holds it without being told, for as long as she does, up to 8 s. This is the scene the audio document asks for (`AUDIO_DESIGN §2.2`) done with the body instead of the score.

## 4. Audit: does Mary ever force the player's look? (C21)

Searched every script that writes the eye camera rotation (`paul.luau`, `opening.luau`, `epilogue.luau`, `paralysis.luau`, `cellar_1943.luau`).

| Where | Takes the camera? | Verdict |
|---|---|---|
| Opening (38 s, now 52 s) | Yes, fully | Allowed: he is asleep and waking. Skippable on replay. |
| Paralysis (the Hag) | Look slowed to a third, body locked | Allowed: the eyes still answer the player. |
| Holding her hand | Body pinned, head pitch limited | Allowed: posture of the action. |
| Endings | `lock {look = true}`: body taken, eyes free | Allowed. |
| Cellar 1943 | Does not turn the camera | Correct. |
| Care tasks (C23, new) | Pitch clamped toward the bed for 3 to 4 s, yaw free within 25 degrees | Allowed: the posture of the task; never used to point at the Sweetheart. |

No script turns the player toward the Sweetheart. This is now a rule in the production bible (§5.3).

## 5. Engine notes from this study

- **Grain (C22):** VICTUS already has film grain in its post stack (`Environment.film_grain`, alongside lens distortion, chromatic aberration and vignette); the scene sets 0.06. No overlay is needed: `atmosphere.luau` drives the existing parameter, which costs nothing extra on any tier.
- **Shadow-only layer (C10, R-08):** still the most valuable engine feature for the Sweetheart; unchanged.
- **Binaural (R-04):** unchanged; the overhaul's breath and the Sweetheart's whisper use the engine's spatial panner with the source placed 0.25 m behind the left ear, which already gives a usable interaural level difference.

## 6. Numbered changes from this study

| # | Change | From | Status in the overhaul |
|---|---|---|---|
| C19 | Rule 2 rewritten: it wears the face of whoever will stand behind you at the end. Fixes the 1943 contradiction (`09 §Workstream 3`). | P.T., SH2 (monster is about you) | Done: story bible §3, towels, Walter's notebook |
| C20 | Paul's breath as body, sound and noise | Outlast, Alien, Bunker | Done: `breath.luau`, tests |
| C21 | No forced looks, audited | Fatal Frame II | Done: §4, bible §5.3 |
| C22 | Faint grain, thicker when it is close | Fatal Frame II | Done: `Environment.film_grain` driven by `atmosphere.luau` |
| C23 | Care tasks hold the eyes on the bed | Mortuary Assistant, Grip | Done for the turn and the swab |
| C24 | Required Slovak-American set dressing | Devotion, RE7 | Bible §3; props in the builder |
| C25 | Rehearsal stills before keyframes | RE7 | `tools/shoot.py` blocking cameras |
| C26 | Explicit first objective; no content growth | Visage | Lorraine's note, scope rule in bible §1 |
| C27 | One frame-wide motif: night glass | SH2 | Bible §2 |
| C28 | The Director never cheats (re-verified) | Alien | Existing; test kept |
| C29 | Falling-pitch oxygen hiss after the fuse | Bunker | Scheduled (needs per-source pitch automation; it uses `audio.set_pitch` if present) |
| C30 | The ENOUGH input stays a held draw, never a menu | SOMA | Existing |
| C31 | The hand mirror stays dangerous | MADiSON | Existing |
| C32 | Bedside talk that changes across the night (memories, not exposition) | Devotion, SOMA | Done: `dialogue.json` additions |

## 7. What this study does not prove

None of this proves Mary is frightening. The twelve games show principles that worked for them, under their conditions. The only evidence that counts is the playtest plan in `research/09A §14`. Until that runs, every number in this document (breath rates, grain opacity, the 3 to 4 s posture) is a starting value.
