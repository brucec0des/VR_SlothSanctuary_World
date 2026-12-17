# Interactive prefabs

## Reuse SDK presets before sourcing a package

[SideQuest Easy Prefabs](https://altvr.app/docs/building-in-unity/easy-prefabs) documents **Ball**, **Cylinder**, **Point**, and **Soft** grab presets. Use Ball to qualify a beach-ball interaction with a sphere collider before adding any art. Use Cylinder or Point as a reusable grip baseline for a drink container or roasting stick; these are grips, not a bartender, roasting, or consumption system. Keep the Rigidbody root at unit scale and resize collider/visual children. Retain stable unique IDs and the preset's stock sync/ownership components. [Official Seat preset](https://altvr.app/docs/building-in-unity/seats): put its origin at the seat cushion and check orientation and a clear exit; furniture supplies separate collision. Do not assume a static seat test proves moving swing comfort.

Run [local multiplayer](https://altvr.app/docs/multiplayer/local-testing) where available in the installed SDK, then test in the intended Quest client with two people: simultaneous pickup, remote throw, ownership transfer on disconnect, late join and reset, plus repeated sit/dismount. SDK-documented; installed 4.0.46 behavior, comfort and device cost untested. No separate purchase; no asset redistribution proposed; triangles/textures depend on the attached mesh. No verified bartender/community prefab yet.
