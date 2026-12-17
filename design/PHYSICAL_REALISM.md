# MARY: Physical Realism and Collision Standard

Evil Banana. Engine: VICTUS (Jolt `CharacterVirtual`).

Most games break immersion in small physical ways: a 1 cm gap you cannot walk through, an invisible wall at the end of a street, a door that shoves you across the room, a hand that picks up a cup through a wall. In a horror game, every one of those moments tells the player "this is a game," and the fear drops. **This document is the rule book that stops that.** Every rule here is testable, and §8 describes the tool that tests it.

---

## 1. The house is built to real dimensions

1418 Ondrej Street is a 1922 American two-storey frame house. Everything is modelled at 1 unit = 1 metre, to the dimensions a real house of that era would have.

| Element | Real dimension | In engine |
|---|---|---|
| Interior doors | 32 × 80 in (standard US interior door) | 0.813 × 2.032 m leaf; frame opening 0.83 × 2.05 m |
| Front and back doors | 36 × 80 in | 0.914 × 2.032 m |
| Ceiling height | 8 ft 4 in clear | 2.54 m ground floor and upstairs. A 9 ft ceiling does not fit a 14-riser flight: 14 x 0.197 m = 2.758 m floor to floor, minus 0.218 m of floor structure (2x10 joists and boards) leaves 2.54 m (`tools/build_house.py`: CEIL, JOIST, STOREY) |
| Cellar | 10 risers of 0.216 m | floor at -2.16 m, joists at -0.218 m: 1.94 m headroom, enough for Paul (1.80 m) with 14 cm to spare |
| Stair riser | 7¾ in | 0.197 m. This is the maximum modern US code allows ([IRC R311.7.5, City of Boise](https://www.cityofboise.org/media/14405/437-treads-risers_march-2022.pdf)), and old houses are often at or past it. |
| Stair tread | 10 in | 0.254 m ([IRC R311.7.5, City of Boise](https://www.cityofboise.org/media/14405/437-treads-risers_march-2022.pdf)) |
| Stair flight | 14 risers | 14 × 0.197 = 2.758 m floor to floor (upstairs floor at 2.758 m) |
| Stair width | 36 in | 0.914 m, between the wall and the balustrade |
| Hallway width | 36–42 in | 1.0 m |
| Cellar stairs (1943) | Steeper, open risers, 8½ in | 0.216 m riser, 0.23 m tread, no nosing |
| Hospital bed | 36 × 80 in, height-adjustable | 0.91 × 2.03 m, mattress top at 0.66 m |
| Kitchen counter | 36 in | 0.914 m |
| Light switch | 48 in above the floor | 1.22 m |

**Rule 1.1:** no "game-scale" geometry. Doorways are not widened, and hallways are not stretched to make movement easier. The house should feel slightly too small for a grown man, because it is.

## 2. Paul's body

| Property | Value | Why |
|---|---|---|
| Height | 1.80 m | |
| Eye height | 1.68 m | Eyes sit about 12 cm below the top of the head |
| Capsule radius | **0.23 m** | A real man's shoulders are about 0.46 m wide. The VICTUS default of 0.3 m (0.6 m wide) would not fit through a 0.83 m door with any clearance and would make him scrape every frame. |
| Capsule height | 1.80 m | |
| Crouch height | 1.15 m, eyes at 1.03 m | Kneeling at the bedside or the fuse box |
| Step height | **0.22 m** | Clears a 0.197 m stair riser and a 0.216 m cellar riser with a little margin. The VICTUS default of 0.35 m would let him climb onto the kitchen chairs without jumping. |
| Max slope | 40° | The street and the porch steps |
| Mass | 82 kg | |
| Push force | 60 N | He nudges a chair; he does not shove the hospital bed. |
| Walk / hurry | 1.1 / 1.6 m/s | There is no run (`GAME_DESIGN.md §2`). |
| Jump | None | A 38-year-old man in his mother's house does not jump. |

These go into the CharacterControllerComponent, overriding the engine defaults (radius 0.3, step height 0.35, push force 200, in `engine/physics/include/victus/physics/physics.hpp`).

## 3. Collision rules

**Rule 3.1: the collider is the thing you see.** Every collision proxy must match its render mesh within **1 cm** on every face the player can touch. A wall is a wall to its painted surface, not 5 cm in front of it. A table's collider is its top and its legs, not a box around it.

**Rule 3.2: no invisible walls, ever.** Every place the player cannot go has a visible, physical reason:

| Boundary | Visible cause |
|---|---|
| East on Ondrej Street | The fallen elm across the road and the live power line arcing in the ice |
| West on Ondrej Street | The stalled Calder Works freight train across the crossing |
| Yards and gaps between houses | Chain-link fence, 4 ft, with ice on the top wire; the Pruitts' hedge |
| The Buick | Ice-sealed doors (the player can pull the handle: it is frozen) and a dead battery |
| Locked rooms | None. Every door in the house opens. |

If a playtester finds a place they cannot go without seeing why, that is a bug.

**Rule 3.3: gaps are honest.** If a gap looks passable, it is. A gap is passable when it is at least the capsule diameter plus 2 cm (0.48 m). Any gap narrower than that must look narrower: geometry is modelled so the eye reads it correctly. There is never a 1 cm sliver that blocks you.

**Rule 3.4: no snagging.** Door frames, furniture corners and stair nosings use bevelled colliders (2 cm chamfer) so the capsule slides along edges instead of catching. Skirting boards are part of the wall collider, not a separate ledge.

**Rule 3.5: nothing falls through anything.** Small props (the dropper, the swab, the fuse, the hand mirror) use continuous collision detection when thrown or dropped. A dropped object lands where a real one would and stays findable: if it rolls under the bed, the player can crouch and see it.

## 4. Doors

- Doors are physics bodies on **hinge joints** to the world, with real mass (a 1922 solid-wood door is about 20 kg), 3 cm of jamb clearance at the hinge, and friction in the hinge (a zero-speed motor holds the leaf where it stops; Paul can still push it). `victus check` rejects a joint that is connected to a body-less entity, the mistake that kept every door shut until D-29.
- The player opens a door by interacting with the knob, then pushing or pulling with movement, so the door swings as fast as the player pushes it.
- **A door can never trap the player.** If a door would close against the capsule, it stops and rebounds 5°. If the player is standing in a door's swing, the door cannot be closed by anything, including the Sweetheart or a script.
- **A door can never launch the player.** Door-to-character impulses are clamped so a door at full swing moves the player no more than 3 cm.
- Doors that the story needs closed (Mary's door, seen open in the mirror) are closed by Paul or found closed. They are never slammed by a script while the player is within 1.5 m.

## 5. Interaction

- **Reach is 0.75 m** from the eye, about a real arm's length. The player must walk up to things.
- Interaction uses a raycast from the eye. **It never passes through a wall, a door or a closed lid.** If you cannot see the knob, you cannot use it.
- Hands are physically present. When Paul turns Mary, his hands are on her shoulder and hip; when he gives the morphine, the dropper is at her mouth. No floating prompts at objects across the room.
- Hold interactions (turning Mary, opening the oxygen valve, screwing in the fuse) take the real time they take: the fuse takes 4 turns.

## 6. Light

Light uses physical values, so that darkness is real darkness and Nerve can be computed from actual illuminance at Paul's eyes.

| Source | Real value | In engine |
|---|---|---|
| Ceiling and lamp bulbs | 60 W incandescent: about 800 lumens, about 2700 K ([Energy Star study](https://www.energystar.gov/sites/default/files/EPA%20LED%20Light%20Distribution%20Study_Final.pdf), [Consumer Reports](https://www.consumerreports.org/cro/news/2015/08/how-to-read-a-lightbulb-label/index.htm)) | 800 lm point light, 2700 K, inverse-square falloff |
| The dead hallway bulb | 0 | 0 |
| 1998 flashlight (2 D cells) | Dim, yellow | 3 lux at 1 m, 2900 K, battery sag over the night |
| Mill floodlights through windows | Low-pressure sodium, monochromatic orange | 589 nm tint, 0.5–2 lux on interior walls |
| Moonlight through cloud and ice | Very low | About 0.01 lux |

**Rule 6.1:** Nerve, the Director's darkness input and the mirror threshold all read the **measured illuminance at Paul's eyes** from the light probe, not a hand-set "dark zone" volume.

**Rule 6.2:** exposure is fixed to a real eye response with slow dark adaptation (about 20 s to adapt from the kitchen to the cellar), so walking into the dark is actually dark for a moment.

## 7. Sound propagation

- Sound is occluded through walls, floors and doors by material: a closed solid door removes about 25 dB of highs; the floor between upstairs and the cellar removes nearly everything but the furnace and the fuse pop.
- Mary's breathing is heard **through the wall** unfiltered only within 3 m of it; beyond that, the player relies on the monitor.
- Footsteps are generated from the actual floor material under the foot (fir board, runner rug, linoleum, oak tread, concrete, ice), at the actual step cadence.

## 8. Validator (planned tool)

`tools/validate_scene.py` will check a `.vscene` file and fail the build on:

1. **Collider mismatch:** any collider face further than 1 cm from its render mesh, sampled at 5 cm intervals on the visible surface.
2. **Sliver gaps:** any gap between colliders narrower than 0.48 m but wider than 0 that is not also closed in the render mesh (a gap you can see but cannot use).
3. **Invisible blockers:** any collider without a render mesh, unless it is tagged with the visible object that explains it (`cause: "fallen_elm"`).
4. **Unreachable interactables:** any interactable whose nearest walkable point is further than 0.75 m from its handle, or whose handle is occluded from every walkable eye position.
5. **Door safety:** any hinge joint without the anti-trap and impulse-clamp components.
6. **Step and slope:** any walkable surface edge between 0.22 and 0.5 m high that is not a stair (the player would expect to step up and cannot).

Every failure prints the object name and the world position, so it can be fixed in the editor.
