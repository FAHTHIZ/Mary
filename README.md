# MARY: THE HOUSE OF ORRIS

**An Evil Banana production.** First-person psychological survival horror, built on VICTUS, our in-house open-source (Apache-2.0) engine.

**Official working title:** MARY: THE HOUSE OF ORRIS. The protagonist is Paul Orris; Mary Orris is his mother. See [`PUBLISHING_AND_PROJECT_IDENTITY.md`](PUBLISHING_AND_PROJECT_IDENTITY.md) for the locked naming decision, agent instructions, and the early itch.io publishing plan (announcement page first, genuine screenshots, playable demo later).

> "Who's that?"
> - the only words Mary Orris can still say

---

## What this is

*Mary* is a single-location, real-time first-person horror game. It is one night in one house in Calder, Indiana: November 21, 1998, from 1:58 to 3:10 AM, played in real time as one continuous take. There are no loops, no levels and no cuts. Mary's dying body is the clock.

You are Paul Orris, 38. You moved home to care for your mother, Mary, who is bedbound and dying after a stroke. Her stroke left her with aphasia; she can say only one phrase. A hospice nurse comes during the day. The nights are yours.

Something has stood behind Mary since she was twelve. Tonight she is dying, and it is looking for somewhere new to stand.

The design goal is blunt: **the most frightening game anyone has played.** We study P.T., Silent Hill 2, Amnesia, Alien: Isolation, Dead Space, Fatal Frame, Hellblade, Visage, Iron Lung, MADiSON, The Mortuary Assistant and RE7, along with the peer-reviewed science of fear. Then we build something they did not do.

## Repository map

| Path | Contents |
|---|---|
| `research/` | Studio research: game teardowns, fear science, the scariest games, genre study, weakness audit, the disturbing study (`08`), the horror excellence study of 12 games (`10`), the experience audit and vertical slice (`11`) |
| `story/` | Story bible: world, characters, backstory, the night stage by stage, endings |
| `design/` | Game design document, audio design document (with notes, frequencies, mix rules), the production bible (`PRODUCTION_BIBLE.md`: visual, asset, lighting, cinematic, audio and performance standards), the scare catalogue (`JUMPSCARE_CATALOGUE.md`), and `SECRET_CONTENT_AND_VOID_ENDING.md` (Evil Banana collectibles and optional VOID easter egg) |
| `game/` | The VICTUS project (`victus.project`, scenes, Luau scripts, assets), including the Evil Banana logo reference in `game/assets/branding/` |
| `tools/` | `build_house.py` (generates the house scene to real dimensions, stable uuids), `bake_house.py` (bakes the bounce light for each lamp state; re-run after changing the house), `make_sweetheart.py` (the Sweetheart's mesh), `make_mary.py` (Mary: MakeHuman CC0 base mesh aged, posed, dressed and put to bed, with baked textures), `make_lino.py` (the 1979 kitchen vinyl), `shoot.py` (art-review stills), `synth_sfx.py` (synthesised placeholder effects), `test_luau.py` (Luau unit tests), `validate_scene.py` (physical checks: buried or unreachable interactables, stairs, doors, overlaps), `voice/` (Kokoro TTS pipeline) |
| `third_party/` | Vendored CC0 data with its upstream, commit and licence (`makehuman_old`: the old-age MakeHuman targets Mary is built from) |
| `ROADMAP.md` | Record of completed work and the ordered list of what is next, for Mary and VICTUS |

## Pillars (short form)

1. **It is always behind you.** The threat's home is the space you cannot see. This is borrowed from P.T.'s Lisa, and grounded in the neuroscience of "felt presence," which is felt behind the body.
2. **Care is the gameplay.** You turn her, medicate her, clean her and answer her. Every minute spent caring is a minute spent exposed. Neglect has visible, physical consequences on her body.
3. **Light makes doors.** It comes in through glass, and at night every lit window is glass that reflects. Caring for her needs light.
4. **The house remembers.** Hidden metrics track how you treat Mary, how long you look into mirrors, and whether you answer the thing. The ending is a verdict, not a choice.
5. **Uncertainty, not shock.** Scares are scheduled so the player's estimate of "something will happen" sits near 50%, the point where measured stress peaks.
6. **Gore with a reason.** Every wound in this game was caused by someone, often the player. Nothing is there for decoration.
7. **Silence is a weapon.** Long quiet passages, a hard dynamic range, and stingers placed against expectation.

## Engine

VICTUS (C++20, Luau scripting, clustered PBR, volumetric fog, spatial audio with occlusion and reverb sends). See `game/README.md` for build and run steps.

## Studio

Evil Banana. All story, characters and design in this repository are original work for *Mary*.
