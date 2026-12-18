# Sloth Sanctuary research

Target: SideQuest's Altspace Creator SDK world running inside the Altspace client on Quest 3, not a standalone APK. This folder supplements [the production policy](../Optimization/VR_OPTIMIZATION_POLICY.md), [the asset-first queue](../Optimization/ASSET_FIRST_PRODUCTION.md) and [the Forest Rooms acceptance criteria](../Architecture/Forest_Rooms_Quest_3.md).

Start with [status](STATUS.md), [SDK and performance gate](OPTIMIZATION.md), and [asset registry](ASSET_REGISTRY.md). Each asset record should capture source, cost, license/redistribution, dependencies, SDK import and device verification, triangles/materials, texture size and estimated memory, expected cost, implementation, archive status, limitations and next step. Source verification, Builder acceptance and headset performance are separate gates. Only public sources and approved public references belong in Git; restricted binaries and private links stay out until audience and rights are confirmed.

For the first device pass, follow the [isolated Builder and visitor QA sequence](PUBLICATION.md#get-a-trustworthy-quest-result-without-changing-the-live-world). Verify the visible scene revision before taking Quest metrics; local multiplayer is a preflight, not permission or headset certification.
