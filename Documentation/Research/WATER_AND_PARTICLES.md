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
