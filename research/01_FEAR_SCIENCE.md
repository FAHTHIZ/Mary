# Fear Science for *Mary*

This is the peer-reviewed and journalistic evidence base for each system in the game. Every claim links to its source. Where we turn a finding into a design rule, the rule is marked **RULE**.

---

## 1. Uncertainty is worse than pain

- In de Berker et al. (2016), participants were most stressed when the chance of a shock was about 50%. Certainty either way (0% or 100%) was less stressful. Pupil dilation and skin conductance tracked the uncertainty, not the pain ([Nature Communications](https://www.nature.com/articles/ncomms10996), [UCL summary](https://www.ucl.ac.uk/brain-sciences/news/2016/mar/uncertainty-can-cause-more-stress-inevitable-pain)).

**RULE: the Director holds the player's subjective "it will happen" estimate near 0.5.** Long runs of nothing push the estimate down, so we add a cue. A run of scares pushes it up, so we add a fake-out or an empty room. See `design/GAME_DESIGN.md`, section Director.

## 2. The presence is behind you, and it is made of you

- Patients with lesions in temporoparietal, insular and frontoparietal cortex report a "feeling of a presence," and it is felt **close to and behind the body** in every case. In Blanke et al. (2014), a robot that touched healthy volunteers' backs 500 ms out of sync with their own movement made about a third of them feel someone standing behind them. Some counted up to four people when nobody was there ([Current Biology](https://www.cell.com/current-biology/fulltext/S0960-9822(14)01212-3), [Science](https://www.science.org/content/article/robot-makes-people-feel-ghost-nearby), [BBC](https://www.bbc.com/news/science-environment-29939672)).
- The mechanism is the brain misattributing **your own** sensorimotor signals to another person ([PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/25447995/)).

**RULE: the Sweetheart is placed behind the camera. It is driven by the player's own movement, echoed back with a delay.** The footstep system plays the player's footsteps a second time about 450–600 ms late, from behind, at low gain. This is the robot experiment rebuilt in audio. Players will not know why the hallway feels occupied.

**RULE: the story's answer to "what is the Sweetheart" matches the science: it is assembled from the person it stands behind.**

## 3. Mirrors in dim light produce strange faces in healthy people

- Caputo (2010): under low light (about 0.8 lux on the face), people who stared at their own reflection began seeing **strange faces after roughly one minute**. Apparitions came about 1.8 times per minute and lasted about 7 seconds each. Over a 10-minute session, 66% saw large deformations of their own face, 18% saw a relative's face with altered features (10% a deceased relative), 28% saw an unknown person, 28% saw an archetypal face such as an old woman or a child, 18% saw an animal, and 48% saw monstrous beings ([Perception / Urbino repository](https://ora.uniurb.it/handle/11576/2502312), [PubMed](https://pubmed.ncbi.nlm.nih.gov/20866001/)).
- Observers report "that a strange person was watching them from within or beyond the mirror" ([SAGE](https://journals.sagepub.com/doi/abs/10.2466/pms.110.C.1125-1138)).
- Brighter light reduces the frequency and delays onset ([PubMed](https://pubmed.ncbi.nlm.nih.gov/20866001/)).

**RULE: mirror gazing is a mechanic.** The Gaze meter fills while the player holds the reflection in view. Reflections start altering after about 60 s of cumulative gaze in a room below a set light level. The order of alterations follows Caputo's categories: own-face deformation, then a relative (Mary young, then Walter), then an unknown face, then the monstrous. The flashlight on the mirror resets the effect, as in the light finding. Gaze is a hidden metric that steers the ending.

## 4. The hag on the chest

- About 30% of people worldwide experience sleep paralysis ([PMC review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12349844/)). Felt presence occurs in **about 80% of episodes** and causes the most fear. It is typically "shadowy," with unclear features ([arXiv review, Cheyne 1999](https://arxiv.org/pdf/1704.02342)).
- In Newfoundland the experience is called the Old Hag: a figure that sits on the chest ([Wikipedia](https://en.wikipedia.org/wiki/Sleep_paralysis)). Irish respondents describe faceless intruders and "an old woman in the top right corner of my room" who "just stared at me for what seemed like ages" ([University of Galway](https://www.universityofgalway.ie/about-us/news-and-events/news-archive/2016/november2016/demons-silent-screaming-and-multiple-attackers--researchers-explore-the-nightmare-that-is-sleep-paralysis.html)).

**RULE: one loop inverts the roles.** Danny falls asleep in the chair by Mary's bed, and the player wakes paralysed: camera locked, input dead except for looking. A figure stands in the top right corner of the room. It is shown only in peripheral vision and moves only when it leaves the centre of the screen.

## 5. Uncanny faces: the upper face is where it breaks

- Characters with too little expression in the **upper face** (eyes, brows, forehead) during speech read as uncanny. This is significant for fear, sadness, disgust and surprise ([Tinwell et al. 2011](https://dl.acm.org/doi/10.1016/j.chb.2010.10.018)).
- Characters with **no startle response to a scream** were rated most uncanny and read as psychopathic ([Tinwell et al. 2013](https://dl.acm.org/doi/10.1016/j.chb.2013.01.008)).
- Characters whose lip sync is least synchronised were rated **most frightening** ([Tinwell, Grimshaw, Williams 2010](https://vbn.aau.dk/en/publications/uncanny-behaviour-in-survival-horror-games/)).

**RULE: the Sweetheart wearing a loved face is animated with a frozen upper face and a normal mouth.** When it speaks, lip sync drifts by 2–6 frames. When a loud noise happens, everyone in the scene flinches except the Sweetheart.

## 6. Disgust and the abject

- Kristeva defines the abject as what "disturbs identity, system, and order." The corpse is its supreme form ([DiVA thesis summary](https://www.diva-portal.org/smash/get/diva2:2011302/FULLTEXT01.pdf)).
- Critical warning: horror games routinely make the female body the monster and make the player its "procedural executor" ([DiVA thesis](https://www.diva-portal.org/smash/get/diva2:2011302/FULLTEXT01.pdf)). P.T.'s Lisa, Silent Hill 2's nurses and the Bloody Mary legend all lean on this.

**RULE: Mary is never the monster.** Her body is abject because it is dying and because of what was done or not done to it. The player's job is to care for that body, not to purge it. Players who are disgusted and keep caring anyway get the best ending.

## 7. Infrasound

- Vic Tandy traced a lab "ghost" to an 18.98 Hz standing wave ([Guardian](https://www.theguardian.com/science/2003/oct/16/science.farout)). In a 2003 concert experiment, 22% of listeners reported unease ([Wikipedia](https://en.wikipedia.org/wiki/Infrasound)). A 2026 study found 17–19 Hz raised cortisol and irritability even when it could not be heard ([Ars Technica](https://arstechnica.com/science/2026/04/that-spooky-sensation-likely-due-to-rumbling-pipes-not-spirits/)). The effect is modest and not universal ([Munchrd](https://munchrd.com/why-can-infrasound-make-you-feel-dread)).

**RULE: treat infrasound as seasoning, never the meal.** Most headphones and laptop speakers cannot reproduce 19 Hz. We ship a 19 Hz sine component on the "Presence" bus for subwoofer owners. Everyone else gets audible stand-ins: a 38 Hz component (the second harmonic) and a 0.5–3 Hz amplitude modulation on the room tone, which reads as "pressure."

## 8. Screams, roughness and nonlinear sound

- Horror soundtracks use more **nonlinear noise** (deterministic chaos, sidebands, subharmonics), the "roughness" found in animal alarm calls ([Blumstein et al. 2010, Biology Letters](https://royalsocietypublishing.org/doi/full/10.1098/rsbl.2010.0333)).
- Stingers placed before visual shocks increase stress ([The Conversation](https://theconversation.com/what-makes-a-film-score-frightening-expert-explains-the-techniques-that-build-tension-and-make-us-jump-216121)).

**RULE: every Sweetheart vocalisation is processed toward roughness.** That means amplitude modulation in the 30–150 Hz band (the "rough" zone), added subharmonics, and a pitch that breaks into chaos at its peak.

## 9. Startle mechanics (craft consensus)

- The setup matters more than the scare. Audio and visual must sync within about 100 ms. The startle comes from the **volume contrast** with what came before, not absolute loudness. Closeness to the camera multiplies the impact ([Game_Dev research notes](https://github.com/parthalon025/Game_Dev/blob/main/2026-03-21-gamedev-72-horror-game-design.md)).
- Fake out more often than you scare ([DEV Community](https://dev.to/aplusgamesstudio/how-to-make-a-horror-game-design-techniques-that-work-25jd)). Cap the frequency, vary the channel, never punish inspection, and always follow a scare with release ([Solana Garden guide](https://solana.garden/guides/game-horror-design-explained/)).
- Alien: Isolation's lead writer used dummy scares to tell players they could breathe ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)).
- MADiSON's designer: "focus the audience on something and then attack when they don't expect it" ([Eurogamer](https://www.eurogamer.net/the-anatomy-of-a-scare-how-do-games-frighten-you)).
- Outlast's Philippe Morin: stretch the tension "to the point that the player almost wants the jump scare to happen" ([PC Gamer](https://www.pcgamer.com/what-horror-game-creators-think-about-jump-scares/)).

## 10. Heart rate benchmarks

- In the Science of Scare study, P.T. averaged 34 BPM above resting with a 135 BPM peak and ranked highest overall. MADiSON, Amnesia: The Bunker and Alien: Isolation followed ([MoneySuperMarket](https://www.moneysupermarket.com/broadband/features/science-of-scare/scariest-games/)).

**Target for Mary:** beat P.T.'s average elevation in internal playtests. Measure with a consumer chest strap and log it against Director events (see the `telemetry` script).
