# VR OPTIMIZATION POLICY

Version: 1.1.0
Project: Sloth Sanctuary
Status: Quest 3 production targets, subject to profiling

## Primary objective

Deliver a visually rich rainforest environment while
prioritizing standalone Quest 3 performance and comfort.
Quest 2 compatibility is optional and must preserve Quest 3 quality.

## Initial budgets

| Measurement | Target |
|---|---|
| Frame rate | 72 FPS |
| Frame time | 13.89 ms |
| Unique world triangles | 250,000-350,000 |
| Estimated texture memory | Under 256 MiB |
| Combined world bundle | Under 300 MB where practical |
| Standard textures | 512-1024 px |
| Exceptional textures | Up to 2048 px |

These are internal engineering targets, not official
Altspace hard limits or guaranteed performance.

## Geometry

Use efficient topology, shared meshes, appropriate
levels of detail and simplified collision geometry.
Measure evaluated triangles, including modifiers.

Keep static architecture separate from moving parts.
Preserve meaningful pivots for doors, swings and
other interactive objects.

## Materials and lighting

Prefer shared materials, texture atlases, baked lighting,
mobile-compatible shaders and emission masks.

Avoid unnecessary realtime lights, realtime reflections,
expensive transparency and screen-space effects that
are unavailable on Quest.

## Vegetation

Use reusable tropical foliage assets, simplified distant
geometry, selective wind animation and emissive textures.

Bioluminescence should not require a realtime light on
every glowing plant.

## Interactive objects

Prefer native SDK components and approved scripting.
Keep physics assemblies simple. Test multiplayer
ownership, attachment, synchronization and dismounts.

## Validation

Every production asset requires geometry inspection,
material inspection, scale verification, export
validation and SHA-256 checksums.

Unity import, SDK Builder checks and actual Quest 3
testing at 72 FPS or better are required before final approval.

The initial 75,000 cluster and 300,000 world triangle allocations are provisional.
Reassess geometry, texture memory, materials, lightmaps, draws and shader cost with
measured CPU and GPU frame times. Document visual gains and cost before raising budgets.
See the [water and environment requirements](../Architecture/Forest_Rooms_Quest_3.md).

## Known unresolved items

- URP 17.3.0 versus SDK dependency 17.4.0.
- Strict owner-only day/night authorization.
- Actual publishing server size limit.
- Runtime swing comfort and multiplayer behavior.

## Source references

Installed Creator SDK 4.0.46:
- Docs/reference/performance.md
- Docs/shaders/overview.md
- Docs/components/joints.md
- Docs/building-in-unity/seats.md
- Editor/Scripts/BuildChecks/

Official documentation: https://altvr.app/docs/
