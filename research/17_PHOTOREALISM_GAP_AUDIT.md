# 17. Photorealism gap audit: is it the engine or the execution?

December 2026. The question from the project owner: "Take a look inside the house and compare it
against ILL, Silent Hill, P.T. and other photorealistic games. Is it my engine's problem or the
execution?" This document answers that, records what the reference games actually do (from their
trailers and store screenshots), and turns the gap into an ordered work list. Items marked DONE
have landed on `main`.

## 1. Verdict

**Mostly execution, not the engine.** VICTUS already has the rendering features that P.T.,
Visage, RE7 and MADiSON were built on. What it lacks (dynamic GI, virtual geometry, hardware ray
tracing) is what separates ILL and Hellblade II from that tier, and none of the RE7/Visage-tier
games needed it. The house looks like a game set because of how it is built, not what renders it.

| Feature | VICTUS | P.T. (Fox, 2014) | RE7 (RE Engine, 2017) | Visage / MADiSON (UE4) | ILL / Hellblade II (UE5) |
|---|---|---|---|---|---|
| PBR materials, ACES, auto exposure | yes | yes | yes | yes | yes |
| Baked GI (lightmaps, per-lamp states) | yes | yes | yes | yes | Lumen (dynamic) |
| Reflection probes, SSR, planar mirrors | yes | yes | yes | yes | + ray-traced |
| TAA, SSAO, contact shadows, bloom | yes | yes | yes | yes | yes |
| Volumetric fog with local lights | yes (froxel, ADR-0098) | no | yes | yes | yes |
| Film grain, CA, vignette, lens distortion | yes | yes | yes | yes | yes |
| Skin SSS, cloth sheen, wetness | yes | n/a | yes | partial | yes |
| Dynamic GI / virtual geometry / RT | no | no | no | no | yes |

What the scene itself measured (tools/build_house.py output before this audit):

- 1,555 mesh renderers: **1,286 are primitive cubes, cylinders and spheres**; 462 of them have no
  texture at all (a flat colour). Only 269 renderers use real models, from 71 distinct meshes.
- Almost every texture is 1K (61 of 62 diffuse maps).
- Doors were plain plank slabs with no knob, hinge, or panel.
- Clutter density is a fraction of the references: RE7, Visage and MADiSON put 20 to 60 small
  objects in a room; most of Mary's rooms have under 10.
- The camera had head bob and a sine-wave sway, but no shake, no inertia, no footfall impact.

RE7 is the clearest precedent: Capcom says more than half of its assets were photoscanned, and
the art director put "all kinds of extremely high quality objects" in the Baker house to make it
frightening ([Eurogamer on the CEDEC 2016 talk](https://www.eurogamer.net/heres-some-of-the-delightful-folks-youll-meet-in-resident-evil-7),
[RE7 Document File](https://dn720006.ca.archive.org/0/items/resident-evil-7-document-file/Resident%20Evil%207%20Document%20File_text.pdf)).
Capcom also notes that "even a simple dresser can have doors that open and drawers that pull
out, so you need each of those separate parts" ([Capcom interview, Jun Takeuchi](https://www.capcom.co.jp/ir/english/interview/2016/vol03.html)).
P.T. ran on a PS4 with the Fox Engine; reviewers credit its soft lighting, film grain and
detailed household objects, not exotic tech ([Idle Thumbs forum thread](https://www.idlethumbs.net/forums/topic/9560-pt-playable-teaser-for-silent-hills/?page=2),
[case study](https://jachonoursproj.wordpress.com/category/case-studies/)). People who studied
Unrecord's look say the same: lighting, materials, camera tracking, depth of field, lens
distortion and grading matter more than raw assets ([r/unrealengine](https://www.reddit.com/r/unrealengine/comments/16684tc/how_is_the_graphics_made_in_unrecord/)).

## 2. What the references do (frames studied)

Frames were taken every 6 s from each game's Steam trailers, plus all store screenshots, and
compared side by side with renders of the house. Steam media is copyrighted, so the frames are
not committed; the pages are linked instead.

| Game | Where | What to take from it |
|---|---|---|
| ILL ([Steam](https://store.steampowered.com/app/1757350/ILL/), [story trailer](https://www.ign.com/videos/ill-official-story-trailer-state-of-play-2026)) | UE5: Lumen, Nanite, RT ([Gamepressure](https://www.gamepressure.com/newsroom/ill-gameplay-on-unreal-engine-5-available/z53e85)) | Wet speculars on every floor, dense clutter, practical low-key light, visible hands, a teal-desaturated grade, tactile materials ([80.lv](https://80.lv/articles/how-ill-combines-body-horror-physics-and-binaural-audio-to-terrify-players)). |
| P.T. (not on Steam) | Fox Engine, PS4 | One hallway, four-panel doors with ball knobs, thick trim, sconces and pendants, herringbone floor ([architecture analysis](https://manechikuunauyo.wordpress.com/2026/06/02/pt-story-and-architecture-analysis/)); radio, phone, clock, lamps and photo frames are the props ([case study](https://jachonoursproj.wordpress.com/category/case-studies/)). |
| Visage ([Steam](https://store.steampowered.com/app/594330/)) | UE4, 1980s house | Closest analogue to Mary's house. Every room fully furnished, wallpaper, framed pictures, practical lamps as the only light, deep blacks. |
| RE7 ([Steam](https://store.steampowered.com/app/418370/)) | RE Engine | Photoscanned clutter on every flat surface, hands in frame, god rays through grimy windows. |
| Silent Hill 2 ([Steam](https://store.steampowered.com/app/2124490/)) | UE5 | Fog as a material, wet streets, dense small offices lit by desk lamps. |
| MADiSON ([Steam](https://store.steampowered.com/app/1670870/)) | UE4, house | Wainscot with a chair rail, wall sconces in pairs, panelled doors with deep casings, candles, framed photos, hands holding the camera. |
| Unrecord ([Steam](https://store.steampowered.com/app/2381520/)) | UE5 | Wide lens with barrel distortion, over-exposed windows and exposure adaptation ([GamingBolt](https://gamingbolt.com/unrecord-just-what-is-going-on)), paper and debris on the floors, built-in shelves, a fireplace with a mantel. |
| Bodycam ([Steam](https://store.steampowered.com/app/2406770/)), Paranormal Tales ([Steam](https://store.steampowered.com/app/2193600/)) | UE5 | Camera motion sells realism as much as rendering does (section 4). |
| Layers of Fear ([Steam](https://store.steampowered.com/app/1946700/)), Still Wakes the Deep ([Steam](https://store.steampowered.com/app/1622910/)), Hellblade II ([Steam](https://store.steampowered.com/app/2461850/)) | UE5 | Period interiors dressed to the ceiling; heavy use of local volumetric light. |

Common to all of them, and missing or weak in the house:

1. Clutter. Flat surfaces are never empty: mail, cups, pill bottles, newspapers, ashtrays.
2. Hardware and joinery: knobs, hinges, switch plates, outlet covers, panelled doors, built-ins.
3. Light you can see: dust in a lamp beam, a window's cold spill, a hall bulb glow.
4. A camera that behaves like a head or a hand-held lens.
5. Hands, or at least the sense of a body.

## 3. The house: period architecture

Mary's house at 1418 Ondrej Street, Calder (a fictional Lake County steel town), was built in
the 1920s for a mill family, furnished by Mary in the 1950s and 60s, with a 1979 kitchen.

- **Plan.** Gary and Whiting mill-worker houses of the period are two storeys over a full
  basement with a front porch: living room at the front, often with a fireplace; dining room in
  the centre with a built-in shelf and cabinet; kitchen at the rear with the back door; bedrooms
  and bath around the upstairs stair hall ([NRHP Polk Street Terraces](https://npgallery.nps.gov/GetAsset/cd822dce-cd4e-4e22-8672-d57febc796b0),
  [Edison Concept Houses](https://npgallery.nps.gov/GetAsset/911d076a-fb55-4418-9950-2c8cc9bdd4d8),
  [Gary First Subdivision](https://discoverindianahistory.org/items/show/602)). Slovak families
  in Whiting often had one family downstairs and another upstairs ([Whiting-Robertsdale Historical Society](https://www.wrhistoricalsociety.com/slovaks)).
- **Fabric.** Lath and plaster, panelled doors, and milled casings in stock patterns
  ([NRHP nomination text](https://npgallery.nps.gov/NRHP/GetAsset/NRHP/64500721_text)).
- **Doors.** The stock fir door of the 1910s and 20s is the five-cross-panel (five horizontal
  panels), hung on two ball-tipped butt hinges, with a mortise lock: a knob on a tall escutcheon
  with a keyhole. DONE: every door leaf now has its stiles, rails, panel beads, escutcheon,
  keyhole, knob and hinges (they swing with the leaf).
- **Trim.** Baseboards with cap and shoe, casings with head and cap, window stools and aprons,
  three-over-one sashes and a picture rail were already in (research/15 P2).
- **The 1998 layers.** By 1998 a widow in such a house would have wall-to-wall carpet over the
  oak upstairs, aluminium storm windows outside the wood sashes, a 1970s wood-panel basement
  corner, a plastic runner on the hall carpet (already in), and medical equipment for her care.

## 4. Camera, animation and interaction

- **Shake.** Squirrel Eiserloh's GDC talk ([slides](https://media.gdcvault.com/gdc2016/Presentations/Eiserloh_Squirrel_JuicingYourCameras.pdf)):
  keep a trauma value in [0, 1] that events add to and that decays linearly; shake = trauma^2
  (or ^3) times smooth noise per axis; in 3D shake only rotation. DONE (camera_feel.luau): scares
  add trauma scaled by their Nerve cost.
- **Body-cam feel.** Modders who rebuilt the Unrecord look describe an under-damped spring
  between body and camera (the view trails a turn and overshoots slightly), roll into turns,
  a footfall thump, and hands that lag about half a second ([Steam Workshop camera mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3779403128));
  Unrecord's camera reads as if it were unlocked from the arms ([Creative Bloq](https://www.creativebloq.com/news/unrecord-is-an-optical-illusion)).
  DONE: head inertia (spring k 120, d 16, up to 6 degrees), roll up to 2.5 degrees, a 6 mm
  footfall dip, a 2 mm breathing rise when still, and noise (not sines) for the fear sway.
  The head bob option scales all of it.
- **Interaction.** Every reference lets you pick things up and turn them over; RE7 and Visage
  make drawers and doors physical. Mary's doors are already physical hinges; drawers and
  examine-in-hand are the next interaction work.

## 5. Ordered work list

1. DONE: camera feel (trauma shake, inertia and roll, footfall, breath).
2. DONE: five-panel door leaves with knobs, escutcheons, keyholes and hinges.
3. DONE (D-74): push-button switch plates (brass, pearl and black buttons) 1.22 m up on the
   latch side of every interior door, both faces, and a duplex outlet 0.30 m up on each long
   partition (tools/build_house.py switches_and_outlets). Cast-iron floor registers in the front room, dining room and Paul's room (registers()); Mary's room still has none.
4. DONE (D-74): first clutter pass (tools/make_clutter.py, our own meshes): pill bottles, a
   water tumbler, the call bell, tissues, vigil candle and lotion in Mary's room; mug, saucer,
   bowl, newspaper (procedural front page), mail and pills in the kitchen; candy dish, mug and
   paper in the front room. Second pass (D-74): rosary, chux sleeve, ashtray, TV WEEK, bathroom
   shelf with denture cup and toothbrushes, soap dish, hospice binder, monitor receiver,
   cassettes, paperback, laundry basket; soft bedding meshes.
4a. DONE: period wallpaper (tools/make_wallpaper.py): rose sprig in Mary's room, trellis in the
   front room and dining room, stripe in the hall and stairs, at one 20.5 in roll width per
   repeat, between the baseboard and the picture rail, with seams and ageing.
5. Built-ins: the dining-room china cabinet and the front-room fireplace with a mantel.
6. PARTLY DONE (D-75, D-76): 1998 layers: carpet in the upstairs hall under the runner, aluminium
   storm windows on all fifteen exterior windows. Basement panelling is
   not built: the story bible's cellar is fieldstone, and the 1943 scene plays there.
7. Light you can see: enable local volumetric fog on lamp cones and the window spill.
8. DONE (D-77): Textures: 2K for the surfaces that fill the frame (walls, floors, doors).
9. Mary's face (R16-6) and Paul's hands and body (R16-7).
