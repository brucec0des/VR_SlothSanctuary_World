# Research status | 2026-12-18

## Ready for the next build

1. **Pin the baseline:** Unity 6000.3.21f1, Creator SDK 4.0.46; installed URP 17.3.0 vs 17.4.0 requested by the SDK. Do not change production to resolve a version discrepancy before checking the isolated export. Retain Android Forward and a fixed origin; the pilot path data does not justify a floating-origin system. See [optimization](OPTIMIZATION.md) and [private QA](PUBLICATION.md).
2. **Reuse the isolated terrace:** 65 named vegetation objects, 17 serialized LODGroups and existing native pool/water materials. Qualify Grove_15 and the waterfall before buying or redesigning assets. [Vegetation](VEGETATION.md) · [Water and steam](WATER_AND_PARTICLES.md).
3. **Run one headset route:** Verify the scene revision after the visitor cache, then record warm solo and multiplayer frame times and stale frames. Compare one change at a time: foliage transition, waterfall and submerged jet, path glow/steam, one drink spawn. [Stock-client CSV capture](OPTIMIZATION.md#capture-the-stock-quest-client-before-changing-world-settings) separates app FPS, refresh, and stale frames. The 72 Hz target allows 13.89 ms; there are **no measured headset results** in this research branch.
4. **Use the native tests:** [Props, seats, swings, tossing and roast state](INTERACTIVE_PREFABS.md) · [Market lights, glow and flames](SHADERS_AND_LIGHTING.md) · [Shared-clock and fixed baked-light baseline](DAY_NIGHT_CYCLE.md) · [Imported sound and volume](ENVIRONMENTAL_AUDIO.md).

## Completed and archived

- Reviewed all 50 available reference images, recording only observable cues and testable recommendations. [Reference review](REFERENCE_WORLDS.md).
- Verified checked-in foliage counts and isolated scene reuse; recorded material starts and Android texture payload estimates for the bamboo floor, timber and stone. Ruled out depth/opaque-buffer-dependent water for Quest. Documented compatible native material/culling tests without editing the project. [Materials](MATERIALS.md).
- **Skyboxes:** two original 2K CC0 forest HDRIs and Blue Nebulae 1 PNG master, plus a verified 2K night-sky derivative. **Environmental Audio:** two mono waterfall originals, a public-domain rainforest daytime fallback and a mono CC0 campfire original, plus a CC BY 3.0 insect-only temporary nighttime layer and a CC BY 4.0 Niger Delta wetland chorus for a night test and a mono CC0 bubble recording for the hot tub. **Interactive Props:** CC0 soda and Kenney coconut/cocktail GLBs; CC BY 3.0 popcorn and beach-ball originals with attribution; CC0 RayB2 dartboard and darts art, not a playable prefab. **Vegetation:** one small licensed butterfly source with no supplied animation, and an 80-triangle CC0 mushroom for selective cave glow. Original checksums and provenance are recorded; no restricted binaries in Git. [Asset registry](ASSET_REGISTRY.md).
- Source verified but not archived: dense 3,134-triangle palm unsuitable for bulk planting; two evaluated water packs not selected; preferred night Ecuador WAV behind publisher login. No verified complete compatible bartender prefab.

## Current, next and blocked

- **Current:** separate device-verifiable methods from untested assumptions; qualify the documented native Video Player controls in the pinned export, then test the living-tree overlay and proximity media and capped stage rings; qualify one native darts board (no drop-in prefab verified) and continue looking for tropical alternatives beyond the temporary night ambience, cinema props and umbrella drink; the beach ball is ready for import and native grip testing. Continue using archives and earlier approved assets before new modeling.
- **Next:** private isolated export of the unchanged baseline, one Quest pass, then an approved two-visitor test. Confirm the supported project artwork crop/upload requirements in the actual editor and recover editable foliage source only if changes are needed.
- **Open:** Headset timing and ordinary-visitor behavior are not proven, exact artwork format/dimensions, video pause/seek and YouTube visitor playback remain unverified, and the original Ecuador WAV requires an authorized session. Keep the release audience and original Drive files private unless explicitly approved. Euphoria figures are owner-reported directory values, not measured device evidence. No production changes.

**Latest research commit:** [Research branch history](https://github.com/brucec0des/VR_SlothSanctuary_World/commits/research/dot/) · [Review PR #1](https://github.com/brucec0des/VR_SlothSanctuary_World/pull/1).
