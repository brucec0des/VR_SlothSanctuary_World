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
