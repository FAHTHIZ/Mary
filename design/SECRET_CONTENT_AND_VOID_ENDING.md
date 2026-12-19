# MARY: Evil Banana Collectibles, Ambiguity and the VOID Ending

**Status:** Approved design direction and implementation brief. The logo reference and design documentation are committed. The collectible objects, persistent collection, ritual and VOID epilogue are **not implemented yet**.

**Repository:** `FAHTHIZ/Mary`  
**Exact brand reference:** `game/assets/branding/evil_banana_studios_logo.webp`

![Exact Evil Banana Studios logo reference](../game/assets/branding/evil_banana_studios_logo.webp)

---

## 1. Intent and boundaries

MARY should present people, dialogue, objects and spaces with convincing physical and human realism. That does not mean explaining every event. The distinction is:

- **Make the immediate experience clear.** The player should be able to tell what Paul heard, what he touched, what Mary did, what changed in the room and what action they took.
- **Leave the larger interpretation open.** A clue can support more than one explanation. The player may debate whether a pattern is supernatural, psychological, coincidence, family memory or some combination.
- **Do not confuse ambiguity with missing information.** If a player cannot tell what an interaction does, that is poor feedback. If they understand what happened but disagree about what it means, that is productive ambiguity.

Keep the current Story Bible rule: the Sweetheart's nature is never conclusively explained. Do not add a character who explains its origin, a final lore document that settles the debate, or a twist that invalidates the human story. Do not use mental illness as a lazy synonym for evil or as a definitive answer that dismisses Mary's experience.

Dialogue should sound like people who know each other. Use contractions, specific remembered details, incomplete thoughts, interruptions, avoidance, awkward pauses, different speech rhythms and subtext. Paul already has steady, shaken and breaking line variants tied to Nerve; preserve that system and make the performances feel lived-in. Do not turn people into lore-delivery machines. Photorealistic character art is only half the work: voice performance, timing, gaze, breath, posture, listening, hand behaviour and reaction must agree.

## 2. Audit of the current project

This brief extends existing systems. It does not authorize a parallel sanity or collectible framework.

| Existing system | Current repository evidence | Requirement |
|---|---|---|
| Nerve | `scripts/state.luau` stores a hidden 0–100 value; `scripts/nerve.luau` derives breath rate, tremor, movement and dialogue state. | Keep it invisible. No sanity bar, numeric meter, blinking icon or fear percentage. |
| Nerve tuning | `design/GAME_DESIGN.md` and `scripts/nerve.luau` currently disagree on the dark-room drain rate. | Reconcile the documented and implemented values using tests and playtests before changing balance. |
| Notes | GDD §10 describes 23 authored, diegetic notes. `scripts/notes.luau` implements a small set of conditional Lorraine notes with a cap. | Keep story documents separate from Evil Banana pickups. Do not pad the story's note count with collectibles. |
| Rule discovery | Five embroidered towels, Walter's notebook and Tess's message teach the Sweetheart rules. No player checklist is intended. | Preserve knowledge-through-discovery. |
| Endings | `scripts/endings.luau` has six IDs: PALKO, VIGIL, STRANGER, ALONE, ENOUGH and SWEETHEART. | Preserve all six. Story Bible §6 is missing STRANGER and must be brought into agreement with code. |
| Save flow | The night state is autosaved and deleted when the ordinary night ends. | Collection progress needs separate persistent profile/meta storage. Do not put it only in the disposable night save or telemetry. |
| Collectibles | No Evil Banana collection system or VOID result was found in the current scripts. | Treat this as new work. Do not report it as already implemented. |

## 3. The exact Evil Banana reference

Use the committed WebP artwork as the authoritative visual reference. The uploaded source image is 1536 × 1024. The committed repository WebP is a proportion-preserving 384 × 256 derivative made for compact source control and reference viewing; it retains the complete composition without cropping. Treat the supplied chat attachment as the full-resolution source if a larger art-production master is needed.

Recognisable elements:

- A bright yellow, curved banana mascot.
- An angular, angry black eye/face treatment.
- Three dark stitch-like marks on the peel.
- Rough brush lettering, with white “EVIL”, yellow “BANANA” and white “STUDIOS”.
- A black background.

The uploaded image is reference artwork, not a wall poster that should be pasted repeatedly into the house. Translate the mascot into small physical objects that read clearly at close range and remain subtle at normal viewing distance. Keep the silhouette, eye expression and stitch marks recognisable. Do not redraw the logo as a different mascot, replace the reference with generated art, or crop away the details that make it identifiable.

The objects are a deliberate studio tribute, so they may be slightly out of place in a 1998 home. Make that oddness feel intentional and consistent rather than scattering modern branded merchandise around the house without explanation.

## 4. Eight hidden physical collectibles

Create **eight unique Evil Banana collectibles**. Eight is the complete set; no random duplicates and no procedurally changing count.

Each item must be a physical, inspectable and interactable object in the world. It must clearly belong to the same mascot family, but its physical form can vary:

- A tiny painted wooden or ceramic mascot.
- A small enamel-style pin or charm.
- A yellow-and-black sticker attached to the underside of an ordinary object.
- A hand-sewn patch.
- A little handmade figurine.
- A small paper cut-out or doodle mounted on a real object.

These are examples, not a mandate to use every form. Every pickup should be legible as an Evil Banana when inspected. Avoid eight identical floating yellow icons.

### Placement

Distribute the set through different parts of the actual house. A starting target is three upstairs, three on the ground floor and two in the cellar or another accessible peripheral area. This is a coverage target, not permission to place an object in an unreachable or implausible space.

The agent must inspect `tools/build_house.py` and the generated scene, then produce a placement map with all eight IDs, room, precise host object or surface, approximate world position, visibility angle, interaction distance, clue or hint, and validation result. Suggested hiding styles include the underside of a drawer, behind a familiar object, inside a container the player can open, tucked into an ordinary shelf arrangement, or attached to the back of a picture frame. Do not place a pickup inside a wall, behind permanently fixed furniture, inside medical equipment, on Mary's body, or among care supplies. At least one should reward someone who revisits a familiar room and looks at an object from a different angle.

The player should find them by noticing a silhouette, unusual yellow/black detail, a repeated stitch pattern or a small inconsistency in the room. Avoid pixel-hunting. A careful player should have a fair chance of seeing each item, and the interaction target must work with the game's existing desktop and touch controls.

### Pickup feel

Use the existing interaction conventions. Paul should physically reach, take or pocket the item where feasible. Give each pickup a restrained tactile/audio response: a tiny object sound, hand movement or subtle cloth/paper sound. Do not play a celebratory jingle. Do not add a persistent HUD counter, quest log, inventory screen, achievement toast or bright pickup banner. The player should know an object was taken, but not be told “3/8” or “collect them all”.

A rare, quiet Paul reaction is acceptable only if it feels like something he would actually say in that moment. Most pickups should be silent.

### Persistence

The eight collected IDs must persist across completed nights, crashes, restarts and new runs. Inspect VICTUS's supported save/profile API before implementation. Use a separate meta/profile record, distinct from:

- the current-night autosave, which is deleted at the end of the night;
- per-run telemetry, which is not a progression system.

Collection writes must be local and minimal. Do not transmit them, inspect player files, read a username or depend on an online account. Pickup should be idempotent: taking the same object twice cannot increment the set twice. A corrupted or missing meta record should fail safely without damaging ordinary night saves. If the engine does not currently support an appropriate persistent profile record, document the missing capability and add a supported, tested mechanism rather than pretending the existing night snapshot is sufficient.

## 5. A secret clue chain, not a checklist

Players need a discoverable route to the ritual without a HUD objective. Use layered, diegetic hints:

1. The eight collectibles carry tiny marks, letters or symbols that reward close inspection.
2. When the eight clues are considered together in the intended order, they indicate **UPSTAIRS**. The order must be inferable from repeated visual language or a clue in the house, not from an arbitrary external guide.
3. A secondary clue found among the set suggests a circle/ring and salt. Another small detail suggests a five-minute wait. Do not write an explicit instruction card that gives the whole secret away.
4. The final room should be discoverable from the clue chain. The proposed location is Paul's childhood bedroom on the second floor, subject to verification against the actual scene hierarchy and floor layout. If that exact room is not on the second floor in the current build, choose a valid second-floor room and document the reason.

Clues should be funny or uncanny in hindsight, but not so opaque that the ritual becomes guesswork. The collection is optional. None of these objects should be required to understand Mary's story, the Sweetheart rules, or any of the six standard endings.

The final placement map must include at least one sentence explaining why a blind player could reasonably discover each object. Run a blind discoverability playtest and revise placements or clue legibility based on results.

## 6. The VOID ritual

**VOID** is a deliberately out-of-world Evil Banana studio easter egg. It is not a seventh explanation of the supernatural, not a secret “true truth” about Mary, and not a replacement for PALKO, VIGIL, STRANGER, ALONE, ENOUGH or SWEETHEART. It should feel like the player has found a stray piece of the production itself.

### Preconditions

The secret branch is available only when all eight unique collectible IDs are persistently recorded. The player must also locate a real salt container in the house. Audit whether a suitable salt prop already exists; reuse it if appropriate, or add a period-plausible container and make it reachable. Do not spawn salt directly into the player's hand.

### Room and ring

The player must reach the designated second-floor room, provisionally Paul's childhood bedroom. They must pour salt in a **closed ring around Paul** using the salt container. Implement this as a physical action, not a single magic button: the player holds the pour input and traces a full circle with the view/body. The salt trail should appear on the floor, remain visible and join its ends with a small overlap. A visibly open gap is not a completed ring.

Use a practical tolerance for the traced circle; the player should not need mathematically perfect mouse movement or a full-width mobile gesture. The implementation should validate that Paul is inside the circle, that the trail is on a walkable floor surface, that the ring is closed and that the salt is genuinely being poured. The agent should tune the size using the actual room and player collision capsule.

### Five uninterrupted minutes

Once the ring is accepted, Paul must stay inside it for **five full minutes of unpaused gameplay time**. This intentionally chooses the upper end of the user's three-to-five-minute idea. No HUD timer or progress bar. The room remains quiet; small environmental shifts may occur, but do not introduce unrelated scares during the wait.

If Paul leaves the ring/room, breaks the circle, or performs an incompatible interaction, cancel the current ritual attempt. Collected items remain collected; the player does not need to find them again. Pausing must remain reliable: the timer freezes while the game is paused and resumes from the exact elapsed time. Never consume the five minutes behind a pause menu. The player can always pause and quit normally.

### Ten-second transition

After five uninterrupted minutes, the room darkens progressively over **exactly ten seconds**. This should feel like the house losing its light rather than a flashy portal effect. Fade the practical lights, window reflections and environmental visibility coherently; let the audio perspective narrow and become unnaturally quiet. Then transition to the void scene. No loud sting is required.

This is an explicit, carefully isolated fourth-wall exception. It does not rewrite the Sweetheart's ordinary rule that it stands behind Paul, and it must not make the rest of the house behave like a game-within-a-game.

### Fit with the 72-minute night

The ordinary game remains a continuous 72-minute night from 1:58 to 3:10. Do not casually pause or rewrite the central clock to fit the easter egg. The safest proposed window is Stage V, beginning at 3:02: the player can begin the five-minute ritual early enough for the 10-second transition to complete before the ordinary 3:10 verdict. Define and test the latest valid start time (five minutes plus ten seconds must remain). If the current scheduler/ending architecture cannot safely support this, report the limitation and propose a minimal, explicit exception before changing it. Never let an incomplete ritual accidentally suppress a normal ending. VOID may take precedence only after every precondition and the full transition succeed.

## 7. The void room and developer gag

The void contains one modest, photorealistic room: a desk, computer monitor, keyboard, chair and one anonymous developer figure. It should look like a real person and real desk in a real space, not a cartoon mascot scene. The comedy comes from the impossible context and deadpan performance.

The developer is a fictional, anonymous studio stand-in. Do not model the user, use their real name, reproduce private information or imply that the character is literally the user. Animate frustration without injury: rapid typing, rubbing tired eyes, a facepalm, leaning back, slumping in the chair, then noticing Paul. **Do not animate repeated head impacts or injury.**

Possible dialogue direction; the agent may polish the exact wording but should keep it brief and conversational:

- Developer, to the monitor: “When the hell is this game going to be finished?”
- A pause. He notices Paul.
- Developer: “Wait. You’re not supposed to be in this build.”
- Paul: “Who’s that?”
- Developer: “I was about to ask you the same thing.”
- He notices the banana objects.
- Developer: “You found all eight. Of course you did.”
- Developer: “Fine. Thanks for playing. Now let me finish this thing.”

Keep the delivery dry and human. No long explanation of the engine, no lore dump and no exposition about the real development process. A short final card may read:

**AN EVIL BANANA PRODUCTION**  
**Thanks for finding us.**

Use the existing credits pipeline where practical. Do not invent credits or imply that an uncredited person contributed. The VOID label is written to local ending telemetry for testing, but it should not appear as a menu choice or an ordinary ending selector.

## 8. Implementation plan for the agent

Do not begin by scattering eight meshes through the house. Work in this order:

1. **Audit.** Read the house builder, scene hierarchy, interaction scripts, save API, end manager, epilogue player and current tests. Confirm the second-floor room and salt prop. Record the current six ending paths and baseline test results.
2. **Resolve existing inconsistencies.** Add STRANGER to Story Bible §6 to match `scripts/endings.luau`. Reconcile the Nerve dark-room drain mismatch between GDD and code. Do not change behavior without documenting why and updating tests.
3. **Asset preparation.** Use the committed image as the exact art reference. Build a small set of low-cost physical mascot variants. Avoid unnecessarily expensive materials, high-poly meshes, dynamic lights or always-ticking scripts.
4. **Scene placement.** Add eight stable-ID items through the house builder, with valid colliders/interactions and no overlap or reachability failures. Produce the final placement map.
5. **Collection state.** Implement a set of unique IDs and save it in a separate durable local profile record. Verify load, save, duplicate pickup, crash/restart and completed-run behavior.
6. **Clue chain.** Add the subtle physical marks and the room/salt/wait clues. Test with players who have not read this document.
7. **Ritual.** Implement physical salt pouring, closed-ring validation, inside-ring check, five-minute unpaused timer, interruption/reset behavior and ten-second darkening transition. Test desktop and touch controls.
8. **VOID epilogue.** Add the minimal void room, anonymous developer performance and dialogue. Integrate an explicit VOID result without mutating the six base endings.
9. **Regression.** Replay or simulate every standard ending and confirm their resolver, script, final state and credits path are unchanged. Run scene validation, Luau tests, headless playthroughs and the relevant VICTUS checks.
10. **Polish.** Profile the new objects and room. The collectible system must not add noticeable frame-time, memory or loading cost. Test a lower-end target and mobile input if the build supports it.

Suggested script boundaries (inspect conventions before choosing final names): one small collectible registry/controller, one ritual state machine, and a VOID epilogue script. Keep pure validation logic separate from engine-facing interaction code so it can be unit-tested.

## 9. Required tests and evidence

At minimum, add automated tests for:

- Exactly eight unique IDs; duplicate interaction never changes count.
- Every collectible is reachable, interactable, visible from a fair search angle and persists after restart/new night.
- The meta collection survives deletion of the ordinary `night` save and does not contaminate telemetry.
- Fewer than eight items cannot begin the ritual; all eight can.
- An open salt ring fails; a closed ring succeeds; Paul must be inside it.
- Leaving the ring/room resets only the ritual wait; pausing freezes elapsed ritual time; resume continues correctly.
- Five full minutes are required; no early transition.
- Darkening lasts ten seconds and cannot be skipped by frame-rate changes.
- VOID cannot win unless every precondition and transition succeeds.
- PALKO, VIGIL, STRANGER, ALONE, ENOUGH and SWEETHEART still resolve and play correctly on their existing conditions.
- Normal runs with no collectibles or no ritual retain the existing 72-minute ending behavior.

Also provide: the placement map; the clue solution written for developers; the final dialogue/animation beat sheet; test output; scene validator output; one set of reference screenshots; a lower-end performance comparison; and a brief blind-playtest report.

## 10. Acceptance criteria

This work is complete only when all eight pickups exist in the actual scene, the exact logo reference is in the repository, the clue chain is fair, progress persists correctly, the salt ring and wait are fully playable, the VOID scene works, and all ordinary endings pass regression tests.

A markdown brief, placeholder mesh, screenshot or passing unit test alone is not proof that the complete feature works in the game. Keep the distinction clear: **designed, implemented, headless-tested, runtime-verified and playtested** are separate statuses.

## 11. Implementation record

### Status (December 19, 2026)

| Part | Status |
|---|---|
| Eight physical tributes in the house (`tools/make_banana.py`, `build_house.py evil_banana()`) | Implemented, scene-validated |
| Collection state in its own `profile` save slot (`scripts/collection.luau`, `scripts/collectible.luau`) | Implemented, unit-tested (`test_collection`) |
| Clue chain (stitch counts 1-8 spell UPSTAIRS; ring and five-minute clues) | Implemented in the item texts |
| Salt container, ring, five-minute wait, ten-second darkening (`scripts/salt.luau`, `scripts/ritual.luau`) | Implemented, unit-tested (`test_ritual`), end-to-end in `tools/play_night.py` (VOID scenario, real time from 3:00) |
| VOID room and developer (`build_house.py void_room()`, `tools/make_developer.py`, `epilogue.luau`, `endings.luau`) | Implemented. The developer is a MakeHuman CC0 stand-in split into flat-coloured parts (skin, hoodie, jeans, shoes, hair, eyes; `materials/developer/`), cloth lifted off the skin, not a textured likeness; five held poses, no animation blending |
| Touch controls for pouring | Untested (Hold is the same action as the hand-hold, so it should map, but no device run) |
| Blind discoverability playtest | Not yet run (no human playtest has happened; research/11 §4) |

### The objects

The mesh is ours (`tools/make_banana.py`, CC0): the upright curved banana of the logo, 7.5 cm, on a flat cut through its flower end, with a separate black marks mesh carrying the angular eye, its heavy brow and the stitches across the peel. The flat variant is the same silhouette as a 3.2 mm plate for the pin, sticker, patch and paper cut-out. The black marks are a child entity so the yellow body stays one material.

Taking one: Interact, one caption (what Paul sees in his hand, which is where the clue is), a small dry sound at the object, and it is gone. No counter, no jingle, no banner. An item taken on an earlier night is not in the house on the next.

### Placement map

Positions are the object's origin in world metres (x east, y up, z north; `UP` = 2.758, `CELLAR` = -2.16).

| # | ID | Room | Host | Position | Form | Clue | Why a careful player can find it |
|---|---|---|---|---|---|---|---|
| 1 | `eb_cellar_shelf` | Cellar | Canning shelf board, beside the oil lamp | (0.50, CELLAR+1.10, 9.00), faces the room | Carved figure | One stitch, U | The fuse can and the oil lamp bring every player to this shelf; it stands at eye level in the lamp's light |
| 2 | `eb_furnace` | Cellar | Floor at the furnace's front foot | (3.40, CELLAR, 5.74) | Enamel figure | Two stitches, P | The furnace is the cellar's landmark and the route to the fuse box passes it; yellow on grey stone |
| 3 | `eb_kitchen_counter` | Kitchen | Sticker on the counter's east end panel, low | (2.60, 0.36, 9.75), faces east | Flat sticker | Three stitches, S | Seen on the way to the back door and the fridge (the comfort kit), and from a crouch; the one that rewards looking low in a room the player already knows |
| 4 | `eb_front_clock` | Front room | Behind the mantel clock on the Zenith | (0.43, 0.85, 4.47) | Figure | Four stitches, T; the clock face with hands five minutes apart (the wait) | Hidden from the room by the clock, seen from the side: rewards revisiting the TV (house memory moves the Zenith) from another angle |
| 5 | `eb_dining_tea` | Dining room | Table top, beside the tea set | (5.47, 0.76, 2.06) | Glazed china figure | Five stitches, A | The only room that was empty before D-69; a yellow figure among white china reads at once |
| 6 | `eb_tess_shelf` | Back bedroom | Lying on top of Tess's painted shelves | (3.62, UP+1.13, 8.90) | Felt patch | Six stitches, I | On the top of a waist-high shelf, below eye level, in a room with nothing else bright |
| 7 | `eb_linen_closet` | Linen closet | Glued to the front edge of shelf 3 | (3.15, UP+1.445, 5.40), faces the door | Paper cut-out | Seven stitches, R; the ring of white grains (salt) | Every player opens this closet (towels, dressing, hat boxes); it sits at eye height facing the door, on a different shelf from the dressing supplies |
| 8 | `eb_pauls_box` | Paul's room | On top of his stacked boxes by the window | (4.42, UP+0.62, 0.35) | Figure | Eight stitches, S | The night starts in this room; the boxes are by the window the opening turns him to |

### Clue solution (developers only)

Order the eight by their stitch count (the logo's own stitches, counted out from one to eight): U P S T A I R S. The paper cut-out has a ring of white grains drawn round its feet (salt, a closed ring). The figure behind the mantel clock has a clock face whose hands are five minutes apart (the wait). The room is Paul's childhood bedroom (`Zone Paul's Room`, x 4.0-7.3, z 0-4.2, upstairs), confirmed on the second floor in the current scene. The salt is the Morton Salt canister on the kitchen counter (0.76, 0.914, 9.80): take it, carry it upstairs, stand on clear floor in Paul's room (not on the rug, not where the door swings) and hold Hold while turning on the spot once. The ring must close with no gap, every grain 0.30-1.10 m from him.
