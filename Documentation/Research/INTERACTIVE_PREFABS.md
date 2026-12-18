# Interactive prefabs

## Reuse SDK presets before sourcing a package

[SideQuest Easy Prefabs](https://altvr.app/docs/building-in-unity/easy-prefabs) documents **Ball**, **Cylinder**, **Point**, and **Soft** grab presets. Use Ball to qualify a beach-ball interaction with a sphere collider before adding any art. Use Cylinder or Point as a reusable grip baseline for a drink container or roasting stick; these are grips, not a bartender, roasting, or consumption system. Keep the Rigidbody root at unit scale and resize collider/visual children. Retain stable unique IDs and the preset's stock sync/ownership components. [Official Seat preset](https://altvr.app/docs/building-in-unity/seats): put its origin at the seat cushion and check orientation and a clear exit; furniture supplies separate collision. Do not assume a static seat test proves moving swing comfort.

Run [local multiplayer](https://altvr.app/docs/multiplayer/local-testing) where available in the installed SDK, then test in the intended Quest client with two people: simultaneous pickup, remote throw, ownership transfer on disconnect, late join and reset, plus repeated sit/dismount. SDK-documented; installed 4.0.46 behavior, comfort and device cost untested. No separate purchase; no asset redistribution proposed; triangles/textures depend on the attached mesh. No verified bartender/community prefab yet.

## First playable bar prop: native Spawner Object

Use the SDK's built-in [Spawner Object](https://altvr.app/docs/components/special?id=spawnerobject), verified in the installed 4.0.46 source and docs. It is a no-additional-cost starter, not a third-party bartender or a complete consumable system. The project already has native seat and sync integration in the isolated pilot; don't reinstall seat prefabs to test the bar.

1. In a scratch scene, choose **GameObject > BS > Objects > Spawner Object**. Replace the demo mesh with one existing cup or coconut, retain a simple Grabbable-layer collider and the supplied components, and leave the dispenser kinematic.
2. Set `maxSpawned` to **3** for the first trial. The fixed dispenser stays in place; generated copies sync as separate objects. Test two visitors grabbing at once, handing one off, dropping it, and leaving/rejoining. The native cap can briefly be exceeded during simultaneous grabs; reuse or cleanup of the oldest unheld copy is not a hard global physics budget.
3. Stop after the prop pickup works as a Quest visitor. Add serving choices, stateful consumption, or marshmallow heating as separate tests; native spawning does not implement them. Do not buy or import a generic bartender framework before verifying it works under the world SDK.

Cost: $0 incremental; no extra package. Geometry/texture and redistribution depend on the chosen art; use existing assets with verified rights. Expect dynamic physics and bandwidth to rise with live copies; no device measurements. Official resources point to built-in samples and a community channel, but no compatible, redistributable complete bartender prefab was established.

## Cornhole: prove prop contact before shared scoring

Use one throwable synced rigidbody, one board collider and one child trigger for the hole. The [official ColliderEvents docs](https://altvr.app/docs/components/physics?id=colliderevents) distinguish object events from player-only scene contact events and require at least one Rigidbody. Start with the **hole object's** `trigger-enter` and only log a known bag ID; do not increment a score from the scene-wide player contact or every client's local simulation.

1. Start with a neutral scratch board and one simple bag collider. Disable incidental proximity/collision ownership transfer for the bag when appropriate, then check grab, release and landing with a second visitor standing nearby.
2. Test bag, hand, avatar and duplicate-enter cases. Check whether the evaluating client sees the remote bag event and identifies the same stable bag ID. If not, leave scoring manual rather than guessing from a client-reported collision.
3. Once verified, use a single scorer and a round/throw ID to deduplicate; test re-entry, owner departure, reset and late join. For one match in one room, use **space state**, not cross-overflow world state. [Protected writes](https://altvr.app/docs/javascript-api/scene-api?id=what-quotprotectedquot-means) require the verified role; do not treat public keys or client flags as trusted scores. Use an opt-in manual referee fallback if there is no eligible authority. This is a test protocol, not a verified automated scoreboard.

Cost $0 incremental; no shop prefab, added textures or external Unity package. Production art polygon count and runtime costs not assessed. Test two ordinary visitors before expanding to beach balls, multiplayer scoreboards or timed consumables.

## Soda art available for the native spawner test

[Quaternius Soda](https://poly.pizza/m/IqXSdKUMnY) is $0 and CC0. The [GLB](https://static.poly.pizza/7190956b-a23e-4f35-ba10-c8ffcc6fad1e.glb) original is 27,684 bytes: one mesh, two primitives/materials, **472 triangles**, no texture images. The checksum-matched original and license provenance are in Asset Library / 06 — Interactive Props. It is visual art only: no behavior, collider, liquid or dependency scripts.

In the scratch project use the existing supported GLB import path or a local game-mesh conversion, replace only the spawner's mesh, and verify scale, grip clearance and material appearance. Use a simple collider plus the native capped spawn behavior. A fully populated three-copy trial adds 1,416 mesh triangles before the stationary dispenser if all three props are rendered; two material slots per prop are not two measured draw calls. No device timing, import or aesthetic approval. Do not import an entire food pack just to test the first grab.

## Campfire: prove one roast, not a consumables framework

No ready-to-import, licensed Creator SDK campfire prefab was established. The archived reference still shows the social layout, not how its roasting logic works. Use a disposable scratch scene with a stock Cylinder grip, one stick, a small trigger at its tip and a fixed heat-zone collider. Keep one stick out of the spawner until this test passes. Use untextured pale and toasted cap meshes (or material variants) as placeholders. Do not add a light or particle system to test the logic.

1. Use the stick's synced Rigidbody and [object ColliderEvents](https://altvr.app/docs/components/physics?id=colliderevents). Recognize only the known heat collider, not hands or player presence; check that tip contact can be distinguished from handle contact before implementing progression. Only the current holder/owner evaluates and times contact; stop or reset when the tip leaves, the stick is dropped, the owner changes, or the stick is reset. [The official ownership guide](https://altvr.app/docs/multiplayer/overview?id=ownership) documents `DoIOwn()` and how grab ownership differs from proximity/collision ownership. Use one timed transition from raw to toasted, not per-frame writes.
2. Gate on one local bake first. Syncing a Rigidbody's pose does **not** sync a material change. For replayable, noncompetitive shared art with one fixed test stick ID, use documented [space state and change events](https://altvr.app/docs/multiplayer/overview?id=space-state) for the stage and session identifier. Apply the same change callback to local, remote and late-joining visitors. Public space state is editable by other visitors and can outlive an empty room for 24 hours: reset or expire old state explicitly, and do not use this method for scores, entitlements or permanent inventory. If it doesn't survive two-device handoff cleanly, keep the cosmetic test local and leave shared consumption deferred.
3. Test a false touch against the handle, interrupted heating, a completed roast, a second visitor seeing the change, drop/re-grab, abrupt owner departure and late join after restart. Only add a bite interaction after the synchronized visual stage is reliable.

Cost $0 incremental, no external asset or package. SDK APIs are documented; 4.0.46 Builder/Quest behavior and performance have not been measured. Scratch placeholders need no textures; final mesh counts depend on approved art. An attributed public-domain popcorn index listing was not treated as acquired source art because the original author/download provenance was not independently established.

## Swing: separate a pushable seat from a moving platform

The current [SDK multiplayer guide](https://altvr.app/docs/multiplayer/overview?id=ownership) says a touch can temporarily take ownership from a seated rider when collision ownership is on; for a ridden object, proximity alone does not take it. Collision ownership off prevents a bystander from taking control by contact. Don't copy a fixed seat's behavior onto a pushable swing or change all seats. In a scratch copy of the existing swing, test seated rider + one pusher with proximity ownership off; compare collision ownership on versus off, and stop if dismount or horizon comfort is poor. Test join, touch-release, seated remote appearance and rider exit before adding decorative colliders. This is documented SDK behavior to validate on Quest, not a measured comfort result.
