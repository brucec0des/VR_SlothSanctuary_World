"""Sloth Sanctuary Blender asset inspection toolkit."""

import bpy
import argparse
import hashlib
import json
import math
import sys

from pathlib import Path


def inspect_asset(policy, allow_test=False):
    depsgraph = bpy.context.evaluated_depsgraph_get()

    objects = []
    warnings = []
    errors = []
    materials = set()
    source_meshes = set()

    total_triangles = 0

    prefixes = tuple(
        prefix + "_"
        for prefix in policy["asset_prefixes"]
    )

    if allow_test:
        prefixes += ("TEST_",)

    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue

        source_meshes.add(obj.data.name)
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()

        try:
            mesh.calc_loop_triangles()

            triangles = len(mesh.loop_triangles)
            total_triangles += triangles

            if not obj.name.startswith(prefixes):
                warnings.append(
                    f"Unexpected asset name: {obj.name}"
                )

            if not mesh.uv_layers:
                warnings.append(
                    f"No UV layer: {obj.name}"
                )

            if not mesh.materials:
                warnings.append(
                    f"No materials: {obj.name}"
                )

            for mat in mesh.materials:
                if mat:
                    materials.add(mat.name)

            dimensions = list(obj.dimensions)
            scale = list(obj.scale)

            if not all(math.isfinite(v) for v in dimensions + scale):
                errors.append(
                    f"Invalid transform: {obj.name}"
                )

            if any(abs(v - 1) > 0.0001 for v in scale):
                warnings.append(
                    f"Non-unit scale: {obj.name}"
                )

            if triangles == 0:
                errors.append(
                    f"Empty mesh: {obj.name}"
                )

            objects.append({
                "name": obj.name,
                "source_mesh": obj.data.name,
                "vertices": len(mesh.vertices),
                "triangles": triangles,
                "dimensions_m": dimensions,
                "scale": scale,
                "material_slots": len(mesh.materials),
                "uv_layers": len(mesh.uv_layers),
            })

        finally:
            evaluated.to_mesh_clear()

    textures = []

    maximum = policy["texture_resolution"]["exception_max"]

    for image in bpy.data.images:
        if image.users == 0:
            continue

        if image.type in {"RENDER_RESULT", "COMPOSITING"} or image.source == "VIEWER":
            continue

        width, height = image.size

        if width == 0 or height == 0:
            warnings.append(
                f"Image dimensions unavailable: {image.name}"
            )
            continue

        textures.append({
            "name": image.name,
            "width": width,
            "height": height,
        })

        if max(width, height) > maximum:
            warnings.append(
                f"Oversized texture: {image.name}"
            )

    if not objects:
        errors.append("No mesh objects found")

    if total_triangles > policy["world_triangle_target"]["upper"]:
        warnings.append(
            "Evaluated object triangles exceed provisional world target"
        )

    if bpy.context.scene.unit_settings.system != "METRIC":
        warnings.append("Scene is not configured for metric units")

    if abs(bpy.context.scene.unit_settings.scale_length - 1) > 0.0001:
        errors.append("Scene unit scale is not 1 meter")

    blend_path = Path(bpy.data.filepath)

    return {
        "status": (
            "FAIL" if errors else
            "REVIEW" if warnings else "PASS"
        ),
        "policy_version": policy["version"],
        "blender_version": bpy.app.version_string,
        "source_file": blend_path.name,
        "source_sha256": hashlib.sha256(
            blend_path.read_bytes()
        ).hexdigest(),
        "mesh_objects": len(objects),
        "unique_source_meshes": len(source_meshes),
        "evaluated_object_triangles": total_triangles,
        "unique_materials": len(materials),
        "textures": textures,
        "objects": objects,
        "warnings": warnings,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--policy", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--allow-test", action="store_true")

    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1:]
    )

    policy = json.loads(
        Path(args.policy).read_text()
    )

    report = inspect_asset(
        policy,
        allow_test=args.allow_test
    )

    output = json.dumps(report, indent=2) + "\n"

    with Path(args.report).open("x") as f:
        f.write(output)

    print(output)

    if report["errors"]:
        raise RuntimeError("Asset validation failed")


if __name__ == "__main__":
    main()
