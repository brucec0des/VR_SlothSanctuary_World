# Sloth Sanctuary research

Target: SideQuest's Altspace Creator SDK world running inside the Altspace client on Quest 3, not a standalone APK. This folder supplements [the production policy](../Optimization/VR_OPTIMIZATION_POLICY.md), [the asset-first queue](../Optimization/ASSET_FIRST_PRODUCTION.md) and [the Forest Rooms acceptance criteria](../Architecture/Forest_Rooms_Quest_3.md).

Start with [status](STATUS.md), [SDK and performance gate](OPTIMIZATION.md), and [asset registry](ASSET_REGISTRY.md). Each asset record should capture source, cost, license/redistribution, dependencies, SDK import and device verification, triangles/materials, texture size and estimated memory, expected cost, implementation, archive status, limitations and next step. Source verification, Builder acceptance and headset performance are separate gates. Only public sources and approved public references belong in Git; restricted binaries and private links stay out until audience and rights are confirmed.

For the first device pass, follow the [isolated Builder and visitor QA sequence](PUBLICATION.md#get-a-trustworthy-quest-result-without-changing-the-live-world). Verify the visible scene revision before taking Quest metrics; local multiplayer is a preflight, not permission or headset certification.

## First build handoff

[Historical Android and Windows platform reports succeeded](PUBLICATION.md#historical-platform-reports-succeeded-the-final-package-still-needs-a-matched-revision), but the existing final package predates both reports. Verify the current scene and rebuild locally with upload off. Do **not** run the [water preset or capture tools](WATER_AND_PARTICLES.md#the-built-in-water-presets-save-the-scene-and-can-rebake-textures) before the unchanged baseline: they save scene and asset changes.

The next decision is whether the **unchanged isolated terrace** exports and runs well enough to add any feature. Don't wait for the asset queue or build the other rooms to answer it.

| Gate | Do now | If it fails |
| --- | --- | --- |
| **1. Local build** | Record isolated scene, checkout revision, Editor `6000.3.21f1`, installed SDK and resolved URP/Core/Shader Graph versions. Verify **Upload after building** is off. Run Re-check, save the report, and build the single scene locally. | Stop at the first blocking error. If it points to package resolution, compare a clean SDK scratch checkout with the existing pin as a separate run. Don't upgrade production to clear a warning. |
| **2. Private Quest baseline** | After a separately approved private upload, verify the in-scene revision and actual display refresh. Run one warm solo route: terrace arrival → pool edge with waterfall → Grove 15 reveal → lounge. At matched stops record app FPS, stale frames and app GPU time; note any late loads or pink materials. | If the build or the revision is wrong, don't time it. If the baseline drops frames, identify a repeatable stop before adding water, lighting, or particle features. |
| **3. One visitor feature at a time** | Start with a repeat pass on the unchanged baseline and an approved two-visitor round with **one native dispenser**. Use the existing coconut or soda, not a bartender package. Confirm both see pickup, release and reset; try a third visitor late join only if approved and practical. Try foliage hard switch or one capped steam/glow variant separately, not in that build. | Keep the native static/idle version or manual reset as fallback. A clean solo run can't clear another visitor's ownership or load. Do not add games, browser screens, or more rooms to compensate. |

**Capture card:** revision · headset/client build · display Hz · warm-up and route duration · visitor count · app FPS/stale frames/GPU sample series · visual/ownership result · next single change. Use [measurement definitions](OPTIMIZATION.md), [private publishing safeguards](PUBLICATION.md) and the [native prop tests](INTERACTIVE_PREFABS.md). Put the first actual run's evidence in the coordinator's review; don't fill the card with authoring estimates. No private publish or headset test has been done by this research.
