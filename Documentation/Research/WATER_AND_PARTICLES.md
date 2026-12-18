# Water and particles

No dedicated water shader is listed in the [official BS/Mobile shader inventory](https://altvr.app/docs/shaders/overview). Do not assume a generic Unity URP water pack, scene-color/depth effect or Shader Graph survives the Altspace export/runtime. Prove a static fallback surface in a scratch world first; test any texture animation independently by checking that it actually plays after export as a visitor. If animation disappears, keep the static fallback and evaluate [native additive](https://altvr.app/docs/shaders/particles-additive) or [alpha-blended](https://altvr.app/docs/shaders/particles-alpha-blended) particles separately, with overlap and GPU time checked on device. See [reference review](REFERENCE_WORLDS.md) for the visible cues. No paid dependency or external asset acquired.

## Pool and hot tub: reference-backed test order

1. Start with an opaque turquoise surface and bright rim. Export and inspect from the pool edge and seated inside; check depth and tiling before adding motion.
2. Add one localized turbulence patch or narrow waterfall layer, not a full second transparent surface. Test that it animates in the visitor client, then measure GPU time looking along the widest stretch of water.
3. Test bubbles, caustics and steam individually. Keep steam close to its emitter; turn it off for the baseline and compare the worst-case surface overlap. No particle budget or headset result has been validated.

## Preserve the existing water before trying replacements

If the current pilot already shows reflections and caustics on the headset, keep that setup as the A/B baseline. The opaque test above is a fallback for a missing or incompatible effect, not an instruction to replace working water. First compare a closer, more continuous waterfall silhouette on the same view. Change only one effect at a time and keep the current version if the new version costs GPU time without visibly improving the fall.

The isolated terrace test already has a portable native water configuration: BS/Mobile/PBR for the transparent rippled surface; BS/Mobile/Unlit with base-map UV scroll for the opaque interior/runoff. Reuse that baseline for the closest waterfall view. Geometry and configuration were read, not exported or tested again. Use a simpler opaque fallback only if the native effect fails on the target client or misses the frame budget.

### Quest constraint: skip scene-color and scene-depth effects

The [official rendering docs](https://altvr.app/docs/components/rendering) say the Quest app disables opaque/depth textures, so Shader Graph Scene Color and Scene Depth do not supply the scene. Do not spend time adapting desktop screen-space refraction, depth-based foam or depth-faded soft particles as the Quest baseline. Use the existing UV-scrolling normals or surface pattern and local geometry/texture for the bright rim and turbulence instead. If a desktop-only variation is warranted, the [Platform Filter](https://altvr.app/docs/building-in-unity/platform-filter) can separate its renderer from the Android fallback; don't assume filtering reduces the bundle download size. Check both eyes and both hardware tiers after export. No package or tool purchase and no measured performance claim.

### Acquisition decisions: do not import either shortlisted pack into the pilot

| Source | License, cost, dependency | Decision |
| --- | --- | --- |
| [ChiliMilk URP_Water](https://github.com/ChiliMilk/URP_Water) | [MIT](https://github.com/ChiliMilk/URP_Water/blob/master/LICENSE), $0; preserve notice when redistributing; Unity URP and Shader Graph. | The actual [Water graph](https://github.com/ChiliMilk/URP_Water/blob/master/Assets/Shaders/Water.shadergraph) declares Scene Depth and `_CameraOpaqueTexture`. Those inputs are unavailable on the Quest visitor app. Reject as a drop-in. No reason to port it while the native terrace baseline exists. |
| [PolyOne Free Pack – Water Shader URP](https://assetstore.unity.com/packages/vfx/shaders/free-pack-water-shader-urp-352382) | $0, [Unity Asset Store EULA](https://unity.com/legal/as-terms); listed v1.0, 121.7 MB, authored in Unity 2022.3.3. | No package source, pinned SDK export evidence or Quest visitor validation checked. Marketing URP compatibility is not Creator SDK compatibility. Don't import the pack or publish its binaries on this evidence. |

No batches downloaded or archived. Geometry and texture costs not applicable to the graph decision; bundled content and performance were not measured.

## First hot-tub steam pass: cap quads and test the turn back

Use a native Unity Particle System with [BS/Mobile/Particles/Alpha Blended](https://altvr.app/docs/shaders/particles-alpha-blended) and one existing soft-edged smoke card. Author softness into the alpha mask; the shader does not support depth-faded soft particles or flipbook blending. Steam uses alpha; reserve the [additive shader](https://altvr.app/docs/shaders/particles-additive) for sparks and fireflies, not a thick white haze. Start with local motion, no collision, trail, lights, subemitters, or scripts. Keep cards away from the waterline and fade in their first few frames so the unsupported depth fade isn't needed to hide an intersection.

- **Scratch settings, not a platform limit:** one looping emitter, 4 particles/s, 2 s lifetime, Max Particles 12 and no burst. Rough steady state is eight visible live particles before culling, about 16 billboard triangles for one view; twelve quads is the cap, not a draw call or GPU-time estimate. Try 128² alpha texture from an existing cleared source or a scratch radial mask. Full mip chain estimates: ~85 KiB RGBA32 or ~10.4 KiB ASTC 6×6 with block rounding, before engine overhead; verify platform override after export.
- **Culling:** start with explicit **Pause** for continuous decorative steam. [Unity 6000.3](https://docs.unity3d.com/6000.3/Documentation/Manual/PartSysMainModule.html) documents that **Pause And Catch-up** can incur a large step on re-entry. Automatic uses Pause for looping systems and Always Simulate for nonlooping ones; don't assume automatic culling holds for every module. Prefer a bounded decorative emitter that can pause; check if the resumed look is acceptable before replicating it.
- **Gate:** after Android Builder export, compare no steam, 4/s, and (only if needed) 8/s at the same approach and seated view, including turning away and back. At a fixed count, shrink screen coverage as a separate comparison; low geometry can still cover much of both eyes with blended pixels. Log frame time and stale frames in the target Quest client. Check both eye views at the waterline and with a second visitor. The steam is local ambience, not a networked particle simulation.

Cost $0 incremental using the installed engine and native materials. No external package, model, or asset acquired. The published settings are source-verified; this emitter and the measured performance have not been verified in the project.

## Underwater jet: avoid mixed axis curves and transparent sorting surprises

Reuse the existing runoff UV animation and pool surface. Qualify **one** submerged jet before any multi-nozzle layout. A short, opaque/cutout UV-scrolling mesh works as the no-particle control. Then add a tight column of bubbles on local billboards with the native [alpha-blended particle shader](https://altvr.app/docs/shaders/particles-alpha-blended). Keep bubbles below the water plane and fade the last portion of their lifetime; use a separate surface effect only if needed. Do not expect depth-texture intersection fade or an alpha-blended water surface to sort two intersecting transparent layers perfectly.

- Start at 6/s, 1.2 s lifetime and a **10-particle cap** (~7.2 live on average before view culling; up to 20 authored billboard triangles for one view). One small 128² bubble mask can reuse the steam texture budget; verify crop and legibility rather than increasing coverage. No physics colliders or networked particles. Use simple initial speed/shape, or use [local Velocity over Lifetime](https://docs.unity3d.com/6000.3/Documentation/Manual/PartSysVelOverLifeModule.html) with **the same mode on X/Y/Z**. [Builder's particle diagnostic](https://altvr.app/docs/building-in-unity/builder?id=the-build-checklist) warns that mixed curve modes spam the runtime log and cost Quest frame time. If using Constant, invariant axes can be zero constants.
- Check **at eye level over the surface**, seated looking across it, and at the permitted underwater camera position if the world has one. Compare no jet, UV-only and capped bubbles; note either-eye disappearance, popping through the surface, bright spots from overlaps, app GPU time and stale frames. If particles disappear under the transparent pool or repeat a log warning, fall back to the simpler UV-only or localized surface turbulence. Do not build a custom depth/refraction pass to solve the effect.

These are $0 scratch values, not production limits or measured device results. Existing textures/geometry are the first choice; no extra asset, plugin, physics behavior or cloud service is required.
