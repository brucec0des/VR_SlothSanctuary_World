# Materials

Reuse existing sources before shopping. The [reference review](REFERENCE_WORLDS.md) shows warm timber and restrained local lights under the canopy; texture reuse here is a test, not a replacement of the approved palette.

| Candidate | Existing evidence | Estimated memory at RGBA8 with mips |
| --- | --- | --- |
| [Bamboo Construction Kit](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Models/Bamboo_Construction_Kit_v1) and [golden bamboo benchmark texture](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Benchmark/Textures) | Six mesh families with 18 variants in the kit manifest; straight pole 404/108/20 tris, rope joint 440/246/100 and cross brace 1,616/432/80. Benchmark golden bamboo is 512×512 RGB PNG. | About 1.33 MiB for that one map. |
| [Heartwood and lava stone benchmark maps](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Benchmark/Textures) | Each has a base-color and a normal map at 1024×1024 RGB PNG, checked against local PNG headers. Textures have no polygons of their own. | About 10.67 MiB per two-map pair, before platform compression. |

Existing project assets, $0 acquisition and no additional Unity package. Confirm original ownership/redistribution terms before export outside the project or any public binary sharing. The kit manifest records Blender FBX round-trip checks, not Unity import or Quest runtime. Stored PNG size is not GPU memory; calculate from imported settings, format, mips and duplicated variants.

**Next test:** mock up one short run of rounded bamboo flooring with the existing golden map. Reuse one shared material and reserve actual rope geometry for near-view lashings; test the existing lower mesh levels from the deck sightline. Put heartwood and lava swatches under the same light and compare base color alone versus base plus normals in the pinned SDK. Don't expand to production scenes until visitor screenshots and Quest frame timing confirm whether the extra detail is justified.

## Android texture trial: share tiling maps before building an atlas

The [Creator SDK Android texture guidance](https://altvr.app/docs/reference/performance) flags textures over 2048 and large uncompressed imports. Start with the exact archived/verified existing maps, not a duplicate 2K atlas. These are **estimated GPU block payloads** with full mip chains, using [Unity's format reference](https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/textures/textures-getting-started/texture-compression-formats/texture-formats-reference); each mip is rounded up to whole 16-byte blocks. No CPU duplication, padding, import fallback or residency accounting is included.

| Existing map size | RGBA8 | ASTC 4×4 | ASTC 6×6 | ASTC 8×8 |
| --- | ---: | ---: | ---: | ---: |
| 512² golden bamboo | 1.33 MiB | 0.33 MiB | 0.15 MiB | 0.08 MiB |
| 1024² base color or normal | 5.33 MiB | 1.33 MiB | 0.60 MiB | 0.33 MiB |
| 2048² comparison atlas | 21.33 MiB | 5.33 MiB | 2.38 MiB | 1.33 MiB |

1. Test Android ASTC 6×6 on the existing 512² golden bamboo and 1024² heartwood/lava base colors. Keep the normal importer type and no color-space reinterpretation; try 4×4 only where a 6×6 normal shows artifacts in a grazing view. On materials that still read well at night, compare removing the normal entirely. Inspect the resolved Android format after import and verify exported appearance; do not assume effective texture residency or equal results in Windows.
2. Keep **repeat-UV bamboo planks** on a shared tiling material. A standard atlas using remapped UVs does not tile each subrectangle the way a stand-alone repeating texture does. Likewise, a single 2048² atlas at 6×6 can cost more than two existing 1024² maps at the same format. Pooling atlassed and standalone copies defeats the goal.
3. If draw submissions are the measured problem, trial a padded atlas only for compatible **non-tiling** details (for example lashing trim), with mip-safe border extrusion and matching UV remap for any normal map. Do not replace baked lightmap UVs while changing base-color UVs. Compare the deck reveal and near handrail for mip bleed, grain direction, repeat seams, memory and GPU time. Keep the shared-material un-atlased version if it already meets the route budget.

Existing assets only, $0 incremental and no additional Unity package. Asset geometry unchanged. Pixel sizes and format estimates are verified separately from headset cost. No atlas or Android override was changed in production.

## Check channels before importing a packed material as native PBR

The [publisher's BS/Mobile/PBR guide](https://github.com/SideQuestVR/CreatorSDK/blob/2ed1ca8a196a8e539d18ddda193c13bbb59e87f1/Docs/shaders/pbr.md#the-mask-map) defines `_MaskMap` as **R metallic, G occlusion, A smoothness**, with **B unused** and **sRGB off**. The constants multiply mask values. The converter from Unity URP or Standard reuses the metallic texture but starts **Occlusion Strength** at 0 because that source's green channel doesn't contain AO. A plausible preview therefore doesn't establish correct exported occlusion, and a generic ORM or roughness image is not directly interchangeable.

In the existing materials test, inspect one wet-stone source and its converted mask before adding more textures. Use an existing map only after verifying channel identity; if the source is *roughness* rather than smoothness, invert it for the alpha channel. Keep the original file and compare one converted 512² swatch against the current stone under the same light. For matte bamboo, keep the existing baseline rather than introducing another mask or PBR wrapper just to reuse a map. One 512² ASTC 6×6 full mip chain is about 0.15 MiB before overhead; there is no additional geometry, paid package or assumed GPU saving. Verify exported texture/alpha and Quest appearance before any rollout.

## Water maps already have Android overrides; inspect actual imports before resizing

At the [pinned texture directory](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/fc23ccc649a5b4a0c999d649f06048cd351c9cfc/Unity%20Project/Assets/SlothSanctuary/Q3_Terrace/Water/Maps), all five Unity source PNGs are Git LFS assets. Their metadata enables repeat and mipmaps and caps Android import at **2048**, which is a maximum, not the source resolution. Flow, Glints, Skin and Soft are marked sRGB color and Android **ASTC 6×6**; RippleN is marked a linear Normal Map and Android **ASTC 4×4**. The ASTC values were checked against [Unity's 6000.3 importer enums](https://github.com/Unity-Technologies/UnityCsReference/blob/6000.3/Editor/Mono/AssetPipeline/TextureImporterEnums.cs). The source payload sizes are 308,680 / 28,767 / 371,578 / 187,471 / 236,578 bytes respectively; PNG disk bytes do not establish Unity dimensions or runtime memory.

Don't substitute Clamp on the repeating flow and don't flip sRGB on the normal. Verify actual imported Android dimensions and formats after verifying the LFS assets in the isolated project. If mip/bundle pressure survives baseline profiling, compare **RippleN only**, at the same dimensions and normal-map settings with ASTC 4×4 vs 6×6. As a planning example only, a 1024² full mip chain is about **1.33 MiB** at 4×4 and **0.60 MiB** at 6×6 before overhead or residency variations; those are not the measured or known sizes of this texture. Compare highlight stability from both eyes and lookout distances. Keep the normal unchanged if the savings do not justify shimmer or visible blocks. No original downloads, new assets, licenses or cost; imported pixels and headset result unverified.

### Verify source hydration separately from packed texture cost

The isolated local scene matched the pinned development Git blob byte-for-byte. Its existing Flow and RippleN PNGs also matched the two development LFS payload digests, so these particular files are not unhydrated pointers in that checkout. Other dependencies were not individually verified. The [historical platform reports](PUBLICATION.md#historical-platform-reports-succeeded-the-final-package-still-needs-a-matched-revision) list Android packed entries of **158,556 bytes** for Flow, **349,680** for RippleN and **2,356,896** for the occlusion data. These are report entries in a historical platform build, not final download cost or resident GPU/CPU memory. Neither live texture dimensions/format nor headset acceptance is proven. Use the same report fields from the fresh and scratch builds for any selected texture A/B, then compare headset behavior separately.
