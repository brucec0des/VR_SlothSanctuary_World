# Quest 3 rill terrace water

Blender 5.3.1 procedural sources, exchange FBXs, water maps and geometry checks for the rill terrace
pool, spa, infinity edge and waterfall, prepared for the Quest 3 water test.

- `Water/Exchange/Q3_Terrace.fbx`: 51 visual meshes, 26,562 placed triangles, seven materials.
- `Water/Exchange/Q3_Optional_Glints.fbx`: optional moving ripple highlights, 120 triangles.
- `Water/Exchange/Q3_Collisions.fbx`: the eleven preserved collision guides, including two water volumes.
- `Water/Exchange/Water_Settings.json`: BS/Mobile material settings, Day and Night, in linear colour.
- `Water/Maps/`: 512 px repeat maps. RippleN is a tangent normal map; the others are sRGB.
  TEX_Q3_Caustic belongs to the first trial only.
- `Water/Checks/`: geometry, exchange, channel, map and policy checks from Blender.

The shared TEX_Surface, TEX_Normal and TEX_Light maps are the ones in `../Mobile/Textures`.
The editable Blender scene files and comparison renders are kept separately, as for the rest of
Forest Rooms. The Unity test and its results are in `Documentation/Testing/Q3_Rill_Terrace_Quest3_Test.md`.
