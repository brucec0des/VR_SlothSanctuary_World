# Rill terrace and Seedwing test world on Meta Quest 3

Status: the first private headset visit has been made; no headset measurements are logged yet. The revision after
that visit (spa collision, seats, swinging, night amber) is described in `Q3_Post_Headset_Revision.md`, with the
next headset test and the 72 FPS procedure. Every result below is an editor build, an editor render or an editor
physics check.

The test world checks the pool, spa, infinity edge and waterfall of the rill terrace on Quest 3, together with
the Seedwing lounge, bridge A and the bioluminescent forest around them. It is an inspection rig for one part of
the loop, not the whole sanctuary, so its timings are not full-world timings.

## What is in the Unity project

| Path | What it is |
|---|---|
| `Unity Project/Assets/SlothSanctuary/Scenes/Q3_Terrace_Test.unity` | The test world scene |
| `Unity Project/Assets/SlothSanctuary/Q3_Terrace/` | Terrace, optional glint layer and collision FBXs, maps and materials |
| `Unity Project/Assets/SlothSanctuary/Seedwing/` | The Seedwing lounge, bridge A and forest FBX and its collision FBX, the same files as `Blender Project/Scenes/Forest_Rooms_v1/Mobile/Integration` |
| `.../Q3_Terrace/Derived/`, `.../Seedwing/Derived/` | Meshes the scene builder derives from the FBXs for the fixes below. The FBXs themselves are unchanged |
| `Unity Project/Assets/SlothSanctuary/Editor/` | Import rules, scene builder, Day/Night run switch, route check |
| `Unity Project/Assets/Editor/SlothBaseline/` | Unattended Creator SDK checklist and build, used for every build result below |
| `Documentation/Testing/Q3_Water_Runs.csv` | The measurement log to fill in on the headset |
| `Documentation/Testing/Q3_Stills/` | Unity editor renders of run 6 (Night) and run 2 (Day) |

Everything uses the stock BS/Mobile shaders and Creator SDK components. The world has no custom shaders and no
runtime C#. The caustics, overflow and falls move with the shaders' own UV scroll. The forest uses Unity LOD
groups, which the Creator SDK allows.

## What changed since the first terrace rig

- **Pool floor and night pool centre.** Most of the pool and spa lining floors were exported facing down. With
  back-face culling the floor disappeared and you looked through the pool to the dark ground below, which is what
  made the pool centre dark at night. The lining material is now two-sided (it is unlit, so the downward normals
  do not matter). For Night only, a copy of the lining lifts the dim end of the baked lens falloff so the floor
  reads as softly lit by the same lenses; the walls are unchanged and no lights were added.
- **Pool rim.** The original lodge pool shell is still inside `ARC_06_Lodge`. Where it sat on the new lining it
  poked through at the waterline as a ragged line and in patches on the floor. The builder removes 24 shell
  triangles that face into the pool below the lining's top and cuts 258 back to it. The lodge goes from 10,815
  to 10,791 triangles; nothing was added.
- **Seedwing section joined to the terrace.** The lounge, bridge A, the seven firefruit lanterns, hammocks,
  swing seats and the forest are placed in the terrace's frame. Bridge A lands on the terrace deck. The
  temporary return landing and its guards, which overlapped the terrace deck, are removed there; the east
  closure stays. 340 Seedwing land triangles that lay on the terrace's own land are removed so the two crops do
  not fight in depth. The forest has 16 LOD groups (0.45 and 0.16 screen height, last level held, no crossfade)
  and 5 single-level cells.
- **Pool floor support.** The pool-floor collider is the lining in both windings, so a player who steps into the
  pool stands on the floor and steps.

## The eight runs

Pick each run from **Sloth Sanctuary > Q3 Terrace Test** in Unity. The menu sets the materials, the light, the
ambient colour, the reflection probe, the glint layer and the night pool floor, and re-bakes the probe.

| Menu | Water surface | Reflection probe | Glint layer |
|---|---|---|---|
| 1 Day - Mobile, 5 Night - Mobile | Original mobile water material (Standard Lit) | Off | Off |
| 2 Day - PBR NoProbe, 6 Night - PBR NoProbe | Transparent PBR skin, reflections off | Off | Off |
| 3 Day - PBR Probe, 7 Night - PBR Probe | Transparent PBR skin | One baked box probe over both basins, water excluded | Off |
| 4 Day - PBR Probe Glints, 8 Night - PBR Probe Glints | As 3 | As 3 | On, drawn after the skin |

Day and Night are two fixed presets. Automatic day/night cycling is not part of this test. Start with run 6:
it is the cheapest PBR water and shows the night lighting.

## Upload and enter the world (private)

You need Unity 6000.3.21f1, the project on the `dev/q3-rill-terrace` branch, your SideQuest account and the
Quest 3 with the app installed and signed in to the same account.

1. Pull the branch and open `Unity Project` in Unity 6000.3.21f1. Let the import finish.
2. Choose **Sloth Sanctuary > Q3 Terrace Test > 6 Night - PBR NoProbe**. The scene is saved in this state already;
   choosing it again is harmless (run 6 has no probe to bake).
3. Open **Creator SDK > Builder**. Click **Sign in**. Your browser opens https://altvr.app/link with a code filled
   in; sign in with your SideQuest account and approve it. The Builder then greets you by name.
4. Drag `Assets/SlothSanctuary/Scenes/Q3_Terrace_Test.unity` from the Project window onto the Builder's drop area.
5. In the **World** dropdown press **Create one** and name it, for example *Sloth Sanctuary Q3 Test*. A world the
   Builder creates is **Private**: only you can enter it. Do not pick the public Sloth Sanctuary world.
6. Read the checklist. One warning is expected: *This project has 1 other scene(s)* (SampleScene). Nothing
   blocks the build. Do not press **Fix All**.
7. Tick **Upload after building** and press **Build & upload**, then **Build anyway** in the confirmation. The
   build takes about a minute; wait for the Logs pane to report the upload as finished.
   (The same run 6 build is already in `Assets/WebRoot/asset.world`, build id `1896c5af80b0`. **Upload all**
   sends that file without rebuilding, if you prefer to upload exactly the build these notes describe.)
8. Put on the Quest 3, open the app, open the menu's **WORLDS** section, choose **MY WORLDS** and select the test
   world. (Or open the world's page on altvr.app and choose **Enter world**.)
9. Leave **Who can join** on Private. Making the world Friends or Public is a separate decision.

You arrive on the terrace deck on the lodge side of the pool, facing the infinity edge.

## Measure each run in the headset

1. Keep the refresh rate at 72 Hz and do not change render scale between runs. Start the OVR Metrics Tool overlay
   (or Meta Quest Developer Hub's performance view) with CPU and GPU frame time, FPS and stale frames visible.
2. Stand still at the spawn for 30 seconds. Then walk the route: spawn, round the pool to the spa stairs, the
   infinity edge, back past the spawn, across bridge A to the lounge, between the two swing seats, and back to
   the terrace. Repeat for about 3 minutes, and look up into the canopy once on the bridge.
3. Write the run's row in `Q3_Water_Runs.csv`: CPU and GPU p95 and p99 in milliseconds, dropped frames, batches if
   the overlay shows them, the headset temperature state, the build id the Builder showed, and anything that
   looked wrong. 72 FPS is the target, which is 13.89 ms per frame.
4. For the next run, choose its menu item, **Build & upload** to the same private world, wait about five minutes
   (the app trusts a copy of the world it checked in the last five minutes), then rejoin and repeat steps 1 to 3.
   Change nothing else between runs.

### What to look at

- From the stair lip, the spa and the opposite approach: is the water readable, and do both eyes agree?
- Does the transparent skin sort correctly against the floor and walls from both sides of the pool?
- The pool rim at the waterline: is it a clean line now? A few small dark slivers remain in the Unity renders on
  the west wall near the spawn; note whether you can see them.
- At night: do the 15 recessed lenses read as cyan and turquoise light on the walls and steps, and is the pool
  floor now visibly lit without washing out the garden? There are no realtime lights.
- With the glint layer on (runs 4 and 8): does it shimmer pleasantly or flicker at grazing angles, and what does
  it cost?
- Look at the overflow from below the infinity edge.
- Bridge A and the lounge: the bioluminescent flowers, firefruit lanterns and the forest at night. Watch for
  forest LOD popping while you walk the bridge, and leaf backs from below.
- Walk every deck edge and both bridge sides. The terrace has invisible test walls (`TEST_Closures`) where it
  would normally join the rest of the loop. Report any place you can still fall off.
- The pool has no swimming. If you step in you land on the pool floor about 1.5 m down and can teleport out.
- The swings and hammocks have SDK seats, and the swings swing (see `Q3_Post_Headset_Revision.md` for what to
  check).

## Results so far

| Check | Kind of evidence | Result |
|---|---|---|
| Unchanged project, Creator SDK build for Android and Windows | Editor build | Passed. URP 17.3.0 resolved; the SDK's 17.4.0 declaration caused no package or build error |
| Terrace, glints and collisions import | Editor import | 53 visual meshes, 26,682 triangles, 8 materials, all with UVs, colours, normals and tangents, no degenerate triangles; counts match the Blender export exactly |
| Seedwing import | Editor import | 81 meshes, 79,434 placed and 72,416 unique triangles, 6 materials, all with UVs, colours, normals and tangents; collisions 6 meshes and 892 triangles; counts match the Blender export exactly. The lounge datum is 1.000 m from the lodge origin |
| Shared material index warnings from Blender | Editor import | Every imported mesh has one submesh with the expected material |
| Route and floor collisions | Editor physics check on a 0.25 m grid with a 0.2 m by 1.6 m capsule, steps up to 0.35 m | From the spawn, the terrace deck, the spa treads, all of bridge A and the lounge deck are reachable, including both board and exit points of the swings. No fall edges outside the pool and spa rims |
| Deck edges and pool support | Editor physics check | Open terrace edges closed for the test (52 invisible boxes); the pool floor holds a player at 1.95 m |
| Run 6 world package | Editor build through the SDK's own bundle build | Checklist: one expected warning. `asset.world` 22,976,936 bytes, build id `1896c5af80b0` |
| Run 2 (Day) build for the stills | Editor build | 22,973,528 bytes, build id `b20b761aa9b6`; kept outside Git |
| Runs 1, 3, 4, 5, 7, 8 | Not rebuilt | The earlier terrace-only reference builds do not include the fixes or the Seedwing section. Build each from its menu item when you test it |
| Day and Night stills | Editor render, not a headset capture | Clean rim line and a visible, lit pool floor at night; bridge, lounge and forest render with their night emission |
| Spa inside collision | Editor physics check | Repaired: a bather stops at the visible spa wall in 36 of 36 directions |
| Seats and swings | Editor physics check | 4 SDK seats; each is reached by the pointer first and each exit is clear deck. Swings stay within ±15° and come to rest 1 to 3° off level with the default sleep threshold |
| Revised run 6 world package (Night, amber on) | Editor build through the SDK's own bundle build | Checklist: one expected warning. 23,084,616 bytes, build id `bdd87471b087` |
| Bar, pool walls, foliage | Read-only source inspection | All three start in the Blender source or the export selection, not in Unity |
| Quest 3 frame time, frame pacing, temperature | Headset | Not measured yet |

Still open and not validated: multiplayer synchronisation, day/night switching, owner-only controls, how the
seats and swings feel and sync in the headset, and full-world visibility.

## Credits

The bamboo surfaces come from the project's Bamboo Construction Kit v1. Third-party notices, including EmojiOne,
remain in the Unity project. No Creator SDK source is redistributed.
