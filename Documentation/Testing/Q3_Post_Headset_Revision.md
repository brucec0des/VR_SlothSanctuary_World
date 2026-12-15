# Rill terrace and Seedwing test world: post-headset revision

Status: built and checked in the Unity editor only. Nothing here is a headset measurement. Every result is an
editor build, an editor render, an editor physics check or a read-only inspection of the Blender sources.

This revision follows the first private headset visit. It changes only the test world built by
`Q3TerraceSetup.BuildScene`: the FBX exports, the Blender sources and the approved furniture, water, caustics and
bridge designs are unchanged. New behaviour uses stock Creator SDK components and Unity physics that a world
bundle carries, and no runtime C#. Each item below names its evidence file under `Unity Project/BaselineEvidence/`
(kept outside Git) and its code under `Unity Project/Assets/SlothSanctuary/Editor/`.

## 1. Where the bar, pool wall and foliage problems come from

Read-only probe: `Q3RevisionProbe.Run` writes `q3_revision_probe.txt` and the `Probe_*` renders. The Blender
files were opened read-only in the background and their SHA-256 hashes matched before and after every run.

| Problem | Origin | Evidence |
|---|---|---|
| Malformed bar surfaces | **Blender source geometry** | The 1,240 lodge triangles inside the bar footprint in Unity match the 1,240 in `Forest_Water.blend` one to one, worst 0.82 mm, so the export and import are faithful. The source has 527 open (boundary) edges there and 6 pairs of back-to-back faces in the same place, 3 of them large (1.1, 1.48 and 1.84 m², 4.07 to 4.54 m up, around the counter and shelves). Coincident faces flicker against each other and open shells show gaps from some angles. Rendering the bar with and without back-face culling gives the same picture in Unity and in Blender, so culling is not the cause |
| Pool wall penetrations | **Blender source geometry** | In the source, 135 lodge triangles inside the rill lining reach below its top (26 wholly below), 38 spa triangles reach into the spa lining (13 wholly below) and 94 lodge triangles sit wholly below the spa lining. The FBX carries them as they are. The earlier Unity rim fix only trims what shows at the waterline |
| Missing foliage | **FBX export selection** | The terrace export takes only zone `06` meshes plus `ENV_Land_Cliff`. The 2,234 vegetation objects in the source are in zones Near, Far and `11`, so none are exported. 391 of them (11,987 triangles: calathea, bromeliad, rain chains, crowns, tree ferns, ceiba, lianas) stand within the terrace footprint. None has a modifier, so nothing is lost to modifier settings |

Recommendation, not done here: fix the bar shells and the lodge and spa meshes that cut the pool linings in the
Blender source, and decide which foliage collections the terrace export should take. Both touch the environment
redesign, so they wait for that work rather than being patched in Unity.

## 2. Hot tub interior wall collision (repaired)

Cause: the spa's collision rim `COL_06_spa_breast` has only an outer wall (88 triangles, 1.93 to 2.26 m from the
spa centre), all facing away from the water. The visible inner wall is 1.00 to 1.89 m out. A bather could walk
through the visible wall and meet the rim from behind 0.1 to 1 m further out.

Repair (`Q3Interaction.cs`, `SpaInterior`): the visible spa lining is now also the spa's inside collision, in
both windings (1,952 triangles), exactly as the pool lining already was. Check in `q3_import_validation.txt`: the
floor under the spa centre is at 3.521 m, and walking out from the centre in 36 directions the first solid wall is
1.00 to 1.87 m out, the visible wall, in all 36. The route check still reaches every deck, tread and bridge with
no fall edges.

## 3. Seats: pointing, highlighting and trigger seating

Each swing and each hammock now has a **BS Seat** made from the SDK's own Seat prefab (`GameObject > BS > Player >
Seat`), so pointing, the hover highlight, the "Trigger to sit" hint and sitting with the trigger or a click are the
app's own. Each seat has a fixed object id (`sloth-q3-swing-a-seat` and so on) so it is the same seat for every
player. Its clickable box is on the UI layer and sits above any solid collider, so the pointer reaches it first.

| Seat | Where | Reach | Get off to | View |
|---|---|---|---|---|
| Swing A, B | on the cushion at the design seat point, facing the boarding side | 3.0 m | the swing's design exit point on the deck | horizon stays level (Upright Follow Yaw) |
| Hammock A, B | in the lowest point of the sling (3.58 m), lying back | 2.6 m | clear deck at the foot end, checked with a standing capsule | horizon stays level |

Moving the thumbstick or jumping gets the player off. Check in `q3_interaction_check.txt`: from where a player
stands, the pointer meets each seat's zone first (1.41 m from a swing seat, 2.30 m from a hammock seat), each
exit is on the walkable deck with room to stand.

## 4. Swing chair and hammock colliders

- Swings: a seat base matching the Blender cushion proxy and a back shell. The ropes and brass suspension stay
  without collision.
- Hammocks: the test furnishing proxy had one box over both hammocks up to 4.36 m. That box is removed and its
  other three boxes kept. Each hammock now has a solid box from the deck to just under the sag (0.47 m high,
  above the step height), so walkers stop at it while the seat above is clear.
- Both are on UserLayer9: the body and hands bump into them, but nobody stands on, teleports onto or teleports
  past them.

## 5. Hammock reclining

The hammock seat pose tips the hips back 32°, lays the legs along the sling with the feet raised, and leans the
chest back on to the pillow end (`chestHint`). Every player sees the seat's pose (Use Seat Pose). The leg preview
hologram is on so the pose is visible before sitting. Entry is from the side or the foot end within 2.6 m; exit
puts the player on clear deck at the foot end. How the pose looks on real avatars needs the headset.

## 6. Swinging and seated avatar sync (prototype and findings)

Prototype: each cocoon turns on a Unity hinge about its axle, limited to ±15° as the Blender design says, with a
60 kg body hung 2.95 m below the axle and a hinge damper. The swing is a **BS Synced Object**: whoever sits
becomes its owner and simulates it, everyone else follows; a player who touches it takes it over while touching,
which is how a push travels; walking past never claims it. The seat is a child of the swing, so the SDK carries
the rider with it, and other players see the rider's hips held on their own copy of the seat. That is the SDK's
seated sync; nothing custom is needed.

Editor physics (`q3_interaction_check.txt`): released from 12° it swings with a 3.5 s period and stays within the
15° limit; a firm push (40 N s at the seat) gives about 5°; the axle does not drift. Found: with Unity's default
sleep threshold (0.005), which is not saved in a world and so is what the app uses, the swing falls asleep at the
end of a sway and stops 1 to 3° off level. With the threshold at zero it settles level in about 13 s. Visual
Scripting may set `Rigidbody.sleepThreshold` (it is on the SDK's allowed list), so a one-node graph on start
could fix this; that is not built yet.

Not known until the headset: comfort while swinging with Upright Follow Yaw, whether the rider's own motion
pushes the swing, and how smooth other players see it. If any of these is poor, the fallback is to keep the
seats and make the swings fixed again by removing the hinge.

## 7. Day/night panoramic sky (investigation, nothing built)

| Option | How | Cost on Quest | Notes |
|---|---|---|---|
| `scene.SetSkybox(url)` from the world page | an equirectangular 2:1 picture over http(s), for example a `.jpg` in `Assets/WebRoot` | The app loads it with `UnityWebRequestTexture`: uncompressed RGBA32 with mipmaps, about 43 MB for 4096 by 2048, 11 MB for 2048 by 1024 | One call per client. An empty address restores the app sky |
| Sky dome in the world bundle | an inside-facing sphere with an unlit material and a 2048 by 1024 panorama per lighting, compressed ASTC 6x6 | about 1.2 MB per sky with mipmaps | Smallest; switch by turning the two domes on and off |

Synchronised switching: the world page writes the choice as **protected** space state
(`scene.SpaceStateSet("sky", "night", {protected: true})`), which only the world's owner and group
owners/moderators may write, and every client applies it from the `space-state` event: `SetSkybox`, or
`SetActive` on the day and night objects found with `scene.Find` (each needs a BS Object Id). Protected world
state (`WorldStateSet`) keeps the choice between visits. The run's lighting (sun, ambient, materials) is still
set in the editor today, so a full day/night switch also needs those changes made from the page. The panorama
art belongs to the environment redesign and is not made here.

## 8. Warm amber lighting and soft glow (prototype, Night only)

- The lodge, bridge and seat light maps are tinted amber at the same brightness.
- 17 soft glows: camera-facing quads with a Gaussian falloff on the SDK's cheapest shader
  (BS/Mobile/Particles/Additive), at the braziers, rattan orbs and firefruit lanterns. 34 triangles, one 128 px
  ASTC texture.
- 4 amber point lights over the bar, spa, lounge and bridge end, rendered per vertex, no shadows.
- Built off; the Night run turns it on. The menu item *Night amber prototype OFF (compare)* and `-slothNoAmber`
  give the earlier night for comparison.

Stills: `Night_PBR_Probe_Before_*` and `Night_PBR_Probe_Amber_*` in `BaselineEvidence/Screens`. The water,
caustics, recessed lenses, bridge and furniture render as before; the decks and furniture pick up a warm wash.

## 9. Quest 3 performance procedure (72 FPS)

The target is 72 FPS, 13.89 ms per frame, at the default render scale.

1. Before uploading, open *Builder > Bundle Analyzer* and note the build's size, triangle count and texture
   memory. Stay under about 1M triangles and 1,024 MB of textures, with Android textures 2048 px or less.
2. In the headset, start the OVR Metrics Tool overlay (or Meta Quest Developer Hub's performance view) showing
   FPS, CPU and GPU frame time, stale frames and the temperature level. Keep 72 Hz.
3. Stand at the spawn for 30 seconds, then walk the route in `Q3_Rill_Terrace_Quest3_Test.md` for 3 minutes,
   including sitting in a swing and a hammock for 30 seconds each and being pushed on the swing.
4. Write the row in `Q3_Water_Runs.csv`: CPU and GPU p95 and p99, stale frames, temperature, build id.
5. To cost one feature, build the same run with only that feature changed (for example amber on and off) and
   repeat steps 2 to 4 back to back. Change nothing else.
6. A frame over 13.89 ms is a miss. A run passes when p99 stays under 13.89 ms on the route and no hitch lasts
   longer than a few frames.

The Unity Profiler in the editor does not represent Quest and is used only to find what to measure.

## 10. Next headset test

Upload the revised run 6 (Night, `PBR_NoProbe`, amber on) to the same private world and check:

1. Spa: step in and walk to the wall in several directions. You should stop at the visible wall.
2. Swings: point at each cocoon from in front. It should highlight with "Trigger to sit"; sit with the trigger.
   Check comfort while still, while pushing yourself, and while another player pushes. Check the swing ends
   level or nearly level. Move the thumbstick to get off at the deck exit.
3. Hammocks: point, sit and check the reclined pose and view. Get off and check you land on the deck at the
   foot end.
4. With a second player: do they see you seated and swinging smoothly, and the swing in the same place?
5. Amber and glows: does the night read warmer without losing the cyan pool lights; do the glows look soft or
   flat, and do they flicker at the edges?
6. Measure as in section 9 and log it.
7. Look again at the bar and pool walls: they are unchanged, so expect the same faults (section 1).
