# 06. Genre Study: What MARY Takes, What It Refuses, What Nobody Has Done

**Evil Banana. Internal.** Research for the full redesign. Covers immersive sims, deduction and puzzle games, database and narrative games, survival horror AI, and an originality audit of our own story.

---

## 1. Originality audit (read this first)

**Problem found.** *Silent Hill 2* (2001) is about James Sunderland, whose terminally ill wife is named **Mary**, and whose central reveal is that he **smothered her with a pillow** ([Wikipedia](https://en.wikipedia.org/wiki/Silent_Hill_2)). Its themes are guilt and the inequity of caregiving ([With a Terrible Fate](https://withaterriblefate.com/2017/06/29/from-pax-aus-2016-guilt-inequity-in-silent-hill-2/)). Our previous draft had a dying woman named Mary, a caregiver alone with her, a pillow on the recliner, Earl's line "I put the pillow", and an ending called PILLOW. Any player who knows Silent Hill 2 would read MARY as a tribute act.

**What was already distinct, and stays:**

- Paul is Mary's **son**, not her husband. The relationship is a parent who once tried to drown her child, not a marriage.
- The supernatural premise is our own: the Halloween husband-divining ritual, walking backwards down the cellar stairs with a candle and hand mirror. It is documented in Indiana newspapers of the 19th century ([Indiana State Library](https://blog.newspapers.library.in.gov/halloween2016/)), in a Vermont oral history ("if you went down the cellar stairs backward... you would see the face of the man you was going to marry", [Vermont Folklife](https://www.vtfolklife.org/fieldnotes/visions-of-the-future-halloween-in-the-vt-folklife-archive-2024)), and on hundreds of postcards from 1900 to 1920 ([Journal of American Culture](https://onlinelibrary.wiley.com/doi/full/10.1111/jacc.13580)). A 1916 Juneau paper lists "walk down the cellar stairs backward, hold a candle before a mirror to see their future husbands" as ordinary children's Halloween play ([Anchorage Daily News](https://www.adn.com/alaska-life/2026/10/25/when-halloween-was-for-lovers-and-the-forgotten-spooky-matchmaking-parlor-game/)). The skull variant (you see Death if you will die unmarried) is the bridge to dread ([Wikipedia: Bloody Mary](https://en.wikipedia.org/wiki/Bloody_Mary_(folklore))).
- The face over Mary's shoulder in 1943 was her own future son. That is a time-loop of guilt that is not in any game we have found.
- **The name.** Folklorist Alan Dundes noted that the mirror figure is in some sense a self-image, and that the ritual belongs to girls aged roughly seven to twelve ([Dundes 1998, Western Folklore](https://home.iscte-iul.pt/~fgvs/Dundes%20bloody.pdf)). Indiana's preferred name for the mirror ghost is "Bloody Mary Whales" ([Edgepedia](https://www.edgepedia.org/bloody-mary-folklore)). Our Mary did the ritual at 12, in Indiana. The title points at the folklore, not at Silent Hill.

**Second problem (December 2026, `08 §4`).** *Mouthwashing* (2024) has a mute, maimed man in bed dosed with painkillers by the protagonist, and a painkiller overdose. The separation rules are in `08_DISTURBING_STUDY.md` C9.

**Decision.** The pillow is removed from the game entirely. Earl's act and the player's darkest option both move to the hospice comfort kit, which the player already uses all night (see section 7 and `story/STORY_BIBLE.md §6`). This is also better design: the same tool that comforts her can kill her, so the choice grows out of a verb the player has practised, not out of a prop that appears with a prompt.

## 2. Immersive sims: rules, not scripts

**What the genre teaches.** Immersive sims present problems rather than puzzles: a situation and a set of consistent rules, with many solutions the designer did not enumerate ([Springer, Immersive Sim chapter](https://link.springer.com/chapter/10.1007/978-3-031-05311-5_2); [Wikipedia](https://en.wikipedia.org/wiki/Immersive_sim)). Warren Spector's rule is to never judge the player for the solution they chose ([GamesBeat](https://gamesbeat.com/never-judge-your-player-and-other-game-design-tips-from-warren-spector/)).

**What MARY takes.**

- **The light-and-glass rule is a physical system.** Uncoated glass reflects about 4% of light per surface ([Arizona optics course](https://wp.optics.arizona.edu/visualopticslab/wp-content/uploads/sites/52/2018/09/201HW2_2018Solutions.pdf)); at night, when the room is brighter than outside, the reflection wins and the window becomes a mirror; "when you turn off the lights, your reflection mostly disappears." The Sweetheart comes in through reflections. So **every light the player turns on to care for Mary turns every window in that room into a door.** Darkness is safe from it and useless for care. This one rule, which players already know from life, generates the whole night's tension without scripting.
- **Mirrors can be covered, turned, carried and broken.** Dish towels are finite physical objects. A towel can fall, be moved to another mirror, or be used for the wound dressing instead. Breaking a mirror removes it as a door and leaves glass on the floor (bare feet are not a factor, but noise is).
- **The oxygen is a resource with real numbers.** A full E cylinder lasts about 4 hours at 2 L/min, and the gauge reads in psi ([MDICU](http://mdicu.com/oxygen-tank/Oxygen-Tank-Duration-at-2-LPM.php); [Winnipeg Health table](https://professionals.wrha.mb.ca/files/covid-19-cylinder-timetable.pdf)). Ours is half full (about 1,000 psi, about 2 hours), which is plenty, unless the valve is left open from Stage I or the player turns the flow up to ease her breathing.

**What MARY refuses.** No skill trees, no inventory grid, no stealth. Systems exist only where a real house has them.

## 3. Deduction games: knowledge as the only progression

**Return of the Obra Dinn** distributes clues across scenes and confirms identities only three at a time, so guessing is unrewarded ([Wikipedia](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn); a real detective's critique in [Eurogamer](https://www.eurogamer.net/interrogating-detective-mechanics-with-a-real-life-detective)). **Outer Wilds** gates progress only by what the player knows; nothing in the world changes, the player does ([Edgepedia](https://www.edgepedia.org/outer-wilds); [Game Industry Library](https://gameindustrylibrary.com/documents/sparking-curiosity-driven-exploration-through-narrative-in-outer-wilds)).

**What MARY takes.** One night, but with knowledge that changes what the player can do:

- **The Sweetheart's five rules are never told; they are learned** from the house: embroidered towels (Mary stitched a rule on each), Walter's 1984 notebook, Tess's answering-machine messages, Lorraine's notes, and the Strange Face sequence. A player who knows rule 5 ("it goes to whoever is looking at it") can choose their ending deliberately. A player who does not will get a verdict.
- **Knowledge carries across replays,** as in Outer Wilds. A second playthrough is shorter in nothing and richer in everything: the player who knows that the Sweetheart answers to a name will treat the 1943 cellar completely differently.
- **No deduction UI.** Obra Dinn's logbook would break MARY's single take. Our "confirmation" is diegetic: the house reacts when you act correctly on a rule (covering the right glass, answering with the right name).

## 4. Database narrative: the answering machine as Her Story

**Her Story** let players search clips out of order, and its writer argues that powerful stories require ambiguity; balancing how clips connect was most of the work ([Game Developer](https://www.gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-); [PocketGamer.biz](https://www.pocketgamer.biz/making-of-her-story/)).

**What MARY takes.** The kitchen answering machine and Walter's microcassettes are a small database the player can play, rewind and fast-forward in real time, while the night keeps moving. Tapes are fragments in no order. **Listening costs minutes you do not have.** This is the Pathologic lesson (section 6) applied to story.

## 5. Survival horror AI: the two brains

**Alien: Isolation** runs a director (the macro brain) that always knows where the player is, and an alien (the micro brain) that must sense the player legitimately. A **menace gauge** fills while the threat is near and visible; when full, the director sends the creature away (backstage), then cools down before allowing it frontstage again ([Game Developer](https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation); [AI and Games](https://www.aiandgames.com/p/revisiting-alien-isolation); [Game Studies](https://gamestudies.org/2002/articles/jaroslav_svelch/)). Reverse-engineered parameters include `menace_gauge_seconds_to_fill`, `max_menaces` and `menace_cool_down_time` ([AIO two-brains research](https://github.com/zeljkovranjes/aio-twobrains-system-research/blob/main/docs/ARCHITECTURE.MD)).

**Amnesia: The Bunker** pairs a stalker with a generator that must be fed fuel: light is a resource, and noise summons the threat. Frictional's goal was readable rules plus uncertainty ([GamingBolt](https://gamingbolt.com/amnesia-the-bunker-interview-semi-open-world-structure-stalker-and-more); [SUPERJUMP](https://www.superjumpmagazine.com/the-making-of-amnesia-the-bunker/)). Its weakness was that players found a safe exploit (hiding under a table) that dissolved fear ([IGN](https://www.ign.com/articles/amnesia-the-bunker-review)).

**What MARY takes.**

- **Backstage is a place.** For the Sweetheart, backstage is "behind Mary": standing where only her eyes can see it. Frontstage is "behind Paul". The Director moves it between the two. Mary's gaze is therefore a live readout of where the threat is, which is how the player learns to read her.
- **Menace gauge, cooldowns, a cap on menaces per Stage.** Already in `director.luau`; now formalised in `design/GAME_DESIGN.md §3`.
- **No safe exploit.** Every safe place has a cost: darkness stops care, the street leaves her alone, the bathroom has the biggest mirror. If players find a loophole in playtests, the house closes it diegetically (a towel slips).

## 6. Pathologic 2: designed to be incomplete

Pathologic 2 is built so the player cannot do everything; scarcity of time is the difficulty and the theme ([EGM](https://egmnow.com/a-russian-crucible-pathologic-2-and-the-problem-of-video-game-difficulty/); [Rock Paper Shotgun](https://www.rockpapershotgun.com/the-difficulty-with-pathologic-2s-difficulty)).

**What MARY takes.** 72 real minutes, and more than 72 minutes of things worth doing: care tasks, the phone call before 2:23, the tapes, the cellar, the towels, the fuse. **Every playthrough is a set of omissions.** The game never tells you what you missed. The ending verdict reads what you chose to do with the time.

## 7. Complicity and the unreliable self

**Mouthwashing** makes the player perform the acts the narrator later lies about ([Rock Paper Shotgun](https://www.rockpapershotgun.com/mouthwashing-is-the-most-horrifying-game-of-2024); [The Guardian](https://www.theguardian.com/games/2024/dec/17/mouthwashing-review-2024s-most-difficult-game-but-not-in-the-way-you-might-expect)).

**What MARY takes.** Paul does not remember the bathtub. The player never sees 1966 from Paul's side; they piece it together, and in Stage IV they learn that the thing they have been afraid of all night is the shape of their own life. The dark option uses the morphine the player has been dosing all night. **The game never names it.** The dropper simply keeps working past 0.5 mL, Lorraine's dose. Each additional 0.25 mL is a held input. Earl, on the monitor at 2:40, has just done the same: *"I gave her the whole little bottle, June."* This rests on a real tension in hospice care, the doctrine of double effect, which we must handle with clinical consultation.

## 8. Anomaly attention: the Exit 8 lesson

**The Exit 8** shows the player a realistic, repeated baseline and asks them to notice anomalies; its creators call it "borderline horror", and its power comes from the guilt of having looked away ([The Guardian](https://www.theguardian.com/games/2026/apr/24/exit-8-game-film-genki-kawamura); [AUTOMATON](https://automaton-media.com/en/news/20240214-27192/); [Wikipedia](https://en.wikipedia.org/wiki/The_Exit_8)).

**What MARY takes, without the loop.** Stage I is the baseline. The house has about 40 **baseline facts** (which doors are shut, which towels cover which glass, the order of the five hallway photos, where Paul left the dropper). The Sweetheart can only change things behind the player, so every anomaly is evidence of where it stood. **Players who learn the house can track it by what moved.** That is the investigation, live.

## 9. Restricted senses: Iron Lung and the camera games

**Iron Lung** denies the player a view and gives them only a slow camera, and the fear comes from obfuscation ([Games and Culture](https://journals.sagepub.com/doi/10.1177/15554120241235437)). MADiSON and Fatal Frame make the camera the weapon and the risk (see `research/05_TOP_SCARIEST_GAMES.md`).

**What MARY takes.** Two tools that see what the eye cannot:

- **The hand mirror** (Zuzana's, from the hat box). Raising it shows what is behind Paul. It is the only safe way to look back, and it is a reflection, so using it lets the Sweetheart see Paul too (Gaze rises).
- **The baby monitor** hears Mary's room from anywhere. Through it, the player hears her say "Who's that?" in the whisper intonation while Paul is downstairs. Something is in the room with her, behind her, and the monitor is the only sense that reaches.

## 10. The voice that is heard

**Phasmophobia** listens to the player's microphone and lets spirits respond to spoken words ([Wikipedia](https://en.wikipedia.org/wiki/Phasmophobia_(video_game))). For MARY the microphone is optional and never required (accessibility, privacy). When on, Mary hears Paul's real voice; humming at the bedside counts as Speak; and in the 1943 cellar, the answer to "Who's that?" can be spoken.

## 11. Synthesis: MARY's original mechanics

| Mechanic | Why it is ours |
|---|---|
| **Light makes doors** | Every lit room turns its windows into mirrors. Care needs light; light lets it in. Grounded in the 4% Fresnel reflection everyone has seen. |
| **Behind is the only place it can be** | Felt presence is located behind the body (Blanke). The Sweetheart never cheats: it occupies only space the player cannot see. |
| **Her eyes are the radar** | Mary looks where it stands. Learning to read her gaze and her one phrase is the skill the game teaches. |
| **The house remembers what moved** | Exit 8 attention without a loop: anomalies are evidence of where it stood. |
| **Knowledge, not keys** | The five rules are learned from the house and change what the player can do, including across replays. |
| **Care is the clock** | Pathologic scarcity, measured in a real dying body. |
| **The comfort kit is the choice** | The verb you practise all night is the verb that could end it. No prop, no prompt. |

## 12. Engine requirements derived from this study

1. **Planar mirrors on arbitrary planes** (walls, windows, the hand mirror), several per frame, with oblique clip planes so nothing behind the glass leaks in.
2. **Render layers:** a mesh visible only in reflections (the Sweetheart), and one hidden only from the main view.
3. **Window reflectance driven by the lighting contrast** (interior versus exterior luminance), so the rule in section 2 is physical, not scripted.
4. **Binaural cues** for the voice at the ear (HRTF or near-field ILD/ITD approximation).
5. **Per-source filtering** (the baby monitor band-pass, the phone line).
6. **Optional microphone input** with voice activity detection.

These are tracked in `ROADMAP.md`.
