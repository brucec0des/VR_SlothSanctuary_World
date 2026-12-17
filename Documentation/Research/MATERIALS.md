# Materials

Reuse existing sources before shopping. The [reference review](REFERENCE_WORLDS.md) shows warm timber and restrained local lights under the canopy; texture reuse here is a test, not a replacement of the approved palette.

| Candidate | Existing evidence | Estimated memory at RGBA8 with mips |
| --- | --- | --- |
| [Bamboo Construction Kit](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Models/Bamboo_Construction_Kit_v1) and [golden bamboo benchmark texture](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Benchmark/Textures) | Six mesh families with 18 variants in the kit manifest; straight pole 404/108/20 tris, rope joint 440/246/100 and cross brace 1,616/432/80. Benchmark golden bamboo is 512×512 RGB PNG. | About 1.33 MiB for that one map. |
| [Heartwood and lava stone benchmark maps](https://github.com/brucec0des/VR_SlothSanctuary_World/tree/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Benchmark/Textures) | Each has a base-color and a normal map at 1024×1024 RGB PNG, checked against local PNG headers. Textures have no polygons of their own. | About 10.67 MiB per two-map pair, before platform compression. |

Existing project assets, $0 acquisition and no additional Unity package. Confirm original ownership/redistribution terms before export outside the project or any public binary sharing. The kit manifest records Blender FBX round-trip checks, not Unity import or Quest runtime. Stored PNG size is not GPU memory; calculate from imported settings, format, mips and duplicated variants.

**Next test:** mock up one short run of rounded bamboo flooring with the existing golden map. Reuse one shared material and reserve actual rope geometry for near-view lashings; test the existing lower mesh levels from the deck sightline. Put heartwood and lava swatches under the same light and compare base color alone versus base plus normals in the pinned SDK. Don't expand to production scenes until visitor screenshots and Quest frame timing confirm whether the extra detail is justified.
