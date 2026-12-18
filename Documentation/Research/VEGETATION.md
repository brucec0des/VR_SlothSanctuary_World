# Vegetation

Recover the already-modeled terrace vegetation first per the existing asset-first policy. [Registry](ASSET_REGISTRY.md) records one backup technical candidate. Visual fit, import, runtime and performance are not yet verified.

The [archive review](REFERENCE_WORLDS.md) favors a dense hanging silhouette with small saturated accents, not uniformly glowing leaves. Restore the existing terrace silhouettes first. In a scratch copy, compare grouped hanging foliage built from opaque/cutout cards with the same camera view using full leaf geometry; pair each with explicitly authored low-detail meshes if the pinned SDK preserves their LOD transitions. Check the overhead view and eye-level path on Quest before selecting the import format or density.

## Reuse inventory: Forest Rooms mobile foliage

- [Prototype LOD data](https://github.com/brucec0des/VR_SlothSanctuary_World/blob/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Mobile/Checks/LOD.json): 29 existing prototypes, including tree ferns, bromeliads, calathea, crown foliage and rainchains. Example LOD0/1/2 triangle counts: TreeFern_0 168/12/10, Bromeliad_0 39/24/11, Rainchain_0 46/20/8. These are authored mesh counts, not render cost.
- [Slice vegetation report](https://github.com/brucec0des/VR_SlothSanctuary_World/blob/b539e809d8ebdabf116f79fbce9deda88e4fc5d7/Blender%20Project/Scenes/Forest_Rooms_v1/Mobile/Checks/SliceVegetation.json): 889 placements across 21 cells and 26,967 triangles if all cell LOD0 meshes are counted. The largest cell, VEG_Grove_15, is 3,451/1,343/312 triangles across LOD0/1/2. Start the comparison there before touching terraces or buying plant packs.
- **Recovery:** Main contains source scripts and validation reports, not the editable Forest Rooms mobile .blend or a dedicated vegetation FBX. Inspect the existing Unity handoff and locate the named mobile collection or export first. Compare one cell and material before bulk import. If missing, recover the editable mobile checkpoint and export the cell by name in a scratch copy; use the report for a count/placement comparison. Do not substitute a benchmark rerender for the mesh.
- **Verification:** No new acquisition cost or third-party Unity dependency identified for this reuse path. Texture estimates, distribution clearance, import status and runtime performance still require checking the files actually used. Confirm LOD transitions survive the configured Creator SDK export, then compare GPU frame time with the same near and far camera angles. Do not publish source binaries without confirming rights.

## Existing terrace scene verified

The existing isolated Unity terrace scene already contains 65 named vegetation objects and 17 serialized Unity LODGroup components. All three named VEG_Grove_15 levels are present. These are scene/serialization counts, not a count of distinct meshes or rendered objects. Test this cell in place in a scratch copy; do not rebuild or purchase substitute foliage just to run the 72 Hz check. If editing the source is needed, recover the editable Blender checkpoint separately; the Unity scene does not establish its recovery. No changes to the checked scene.

## Third-party palm: verified bytes, not a mass-planting choice

[Quaternius Palm](https://poly.pizza/m/A6cKJYFsIb) lists CC0, $0, no required attribution or restriction on redistribution. Its [served GLB](https://static.poly.pizza/4c17decd-3087-4afe-9611-cfd92cca47cd.glb) is 118,032 bytes, but the mesh has **3,134 triangles**, one material, one 1024×1024 RGB texture and no authored LOD in the file. One RGBA8-sized import with mips would be about 5.33 MiB before platform compression. File inspection is not Unity or Quest verification. Keep existing terrace foliage first; reserve this candidate for an isolated hero-palm comparison only if it fills a specific silhouette gap. No Drive archive or production import.
