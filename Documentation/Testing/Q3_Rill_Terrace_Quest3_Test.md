# Rill terrace water test on Meta Quest 3

Status: ready for headset testing. Nothing in this document is a headset measurement yet.
Every result below is an editor build, an editor render or an offline count.

This test checks the pool, spa, infinity edge and waterfall of the rill terrace on Quest 3 before the
water design is used anywhere else. It is an inspection rig: the terrace only, without the rest of the
loop or the forest, so its timings are not full-world timings.

## What is in the Unity project

| Path | What it is |
|---|---|
| `Unity Project/Assets/SlothSanctuary/Scenes/Q3_Terrace_Test.unity` | The test scene |
| `Unity Project/Assets/SlothSanctuary/Q3_Terrace/` | Terrace, optional glint layer and collision FBXs, maps and materials |
| `Unity Project/Assets/SlothSanctuary/Editor/` | Import rules, scene builder, Day/Night variant switch and checks |
| `Unity Project/Assets/Editor/SlothBaseline/` | Unattended Creator SDK checklist and build, used for every result below |
| `Documentation/Testing/Q3_Water_Runs.csv` | The measurement log to fill in on the headset |

Everything uses the stock BS/Mobile shaders and Creator SDK components. The world has no custom shaders
and no runtime C#. The caustics, overflow and falls move with the shaders' own UV scroll.

## The eight runs

Pick each run from **Sloth Sanctuary > Q3 Terrace Test** in Unity. The menu sets the materials, the light,
the ambient colour, the reflection probe and the optional glint layer, and re-bakes the probe.

| Menu | Water surface | Reflection probe | Glint layer |
|---|---|---|---|
| 1 Day - Mobile, 5 Night - Mobile | Original mobile water material (Standard Lit) | Off | Off |
| 2 Day - PBR NoProbe, 6 Night - PBR NoProbe | Transparent PBR skin, reflections off | Off | Off |
| 3 Day - PBR Probe, 7 Night - PBR Probe | Transparent PBR skin | One baked box probe over both basins, water excluded | Off |
| 4 Day - PBR Probe Glints, 8 Night - PBR Probe Glints | As 3 | As 3 | On, drawn after the skin |

Day and Night are two fixed presets. Automatic day/night cycling is not part of this test.

## Headset procedure

1. Open `Unity Project` in Unity 6000.3.21f1 on the Q3 rill terrace development branch.
2. Open **Creator SDK > Builder** and sign in. Use a private test world, not the public Sloth Sanctuary world.
3. Choose menu item **1** under **Sloth Sanctuary > Q3 Terrace Test**.
4. Drop `Assets/SlothSanctuary/Scenes/Q3_Terrace_Test.unity` on the Builder, tick **Upload after building**
   and press **Build**. The checklist will show one expected warning about the project having two scenes.
5. On the Quest 3, keep the refresh rate at 72 Hz and do not change render scale between runs.
   Start the OVR Metrics Tool overlay (or Meta Quest Developer Hub's performance view) with CPU and GPU
   frame time, FPS and stale frames visible.
6. Visit the test world. Stand still at the spawn for 30 seconds, then walk the route: spawn, spa stairs,
   infinity edge, back to the spawn. Repeat the route for about 3 minutes.
7. Write the results into the run's row of `Q3_Water_Runs.csv`: CPU and GPU p95 and p99 in milliseconds,
   dropped frames, batches if the overlay shows them, the headset temperature state and anything that
   looked wrong. 72 FPS is the target, which is 13.89 ms per frame.
8. Repeat steps 3 to 7 for menu items 2 to 8. Change nothing else between runs.

### What to look at

- From the stair lip, the spa and the opposite approach: is the water readable, and do both eyes agree?
- Does the transparent skin sort correctly against the opaque interior from both sides of the pool?
- With the glint layer on: does it shimmer pleasantly or flicker at grazing angles, and what does it cost?
- At night: do the 15 recessed lenses read as cyan and turquoise light on the walls and steps without
  washing out the garden? The lenses are emissive with a baked falloff; there are no realtime lights.
- Look at the overflow from below the infinity edge.
- Walk every deck edge. The isolated terrace has invisible test walls (`TEST_Closures`) where it would
  normally join the loop. Report any place you can still fall off.
- The pool has no swimming. If you step in you land on the pool floor about 1.5 m down and can teleport out.

## Results so far

| Check | Kind of evidence | Result |
|---|---|---|
| Unchanged project, Creator SDK build for Android and Windows | Editor build | Passed. URP 17.3.0 resolved, the SDK's 17.4.0 declaration caused no package or build error |
| Terrace, glints and collisions import | Editor import | 53 visual meshes, 26,682 triangles, 8 materials, all with UVs, colours, normals and tangents, no degenerate triangles; counts match the Blender export exactly |
| Shared material index warnings from Blender | Editor import | Every imported mesh has one submesh with the expected material |
| Deck edges and pool support | Editor physics queries | Open deck edges closed for the test rig; pool floor support added |
| Eight run builds | Editor build | All eight passed the SDK checklist (one expected warning: the project still has SampleScene) and built for Android and Windows: 9.2 MB with the mobile water, 10.3 MB with the PBR water. The Build column of `Q3_Water_Runs.csv` lists these reference builds; replace it with the build id the Builder shows when you upload |
| Day and Night stills | Editor render | Unity renders from the spawn, the spa and the overflow look as intended by day. At night the lining glow reads cyan near the walls and the pool centre is dark; check the pool rim, where the lining edge looks jagged in the stills |
| Quest 3 frame time, frame pacing, temperature | Headset | Not measured yet |

Still open and not validated: multiplayer synchronisation, automatic day/night cycling, strict
owner-only controls, functional swings and full-world visibility.

## Credits

The bamboo surfaces come from the project's Bamboo Construction Kit v1. Third-party notices, including
EmojiOne, remain in the Unity project. No Creator SDK source is redistributed.
