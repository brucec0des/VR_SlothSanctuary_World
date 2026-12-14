"""Procedural low-poly bamboo construction asset."""

import bpy
import math
import argparse
import json
import sys
import hashlib

from pathlib import Path
from mathutils import Vector


def generate_bamboo(height=3.0, radius=0.06, sides=12):
    vertices = []
    faces = []

    rings = [
        (0.0, 1.0),
        (height, 0.8),
    ]

    for fraction in (0.15, 0.32, 0.49, 0.66, 0.83):
        z = height * fraction
        taper = 1.0 - 0.2 * fraction

        rings.extend([
            (z - 0.015, taper),
            (z, taper * 1.12),
            (z + 0.015, taper),
        ])

    rings.sort()

    for z, multiplier in rings:
        for i in range(sides):
            angle = 2 * math.pi * i / sides

            vertices.append((
                math.cos(angle) * radius * multiplier,
                math.sin(angle) * radius * multiplier,
                z,
            ))

    for ring in range(len(rings) - 1):
        for i in range(sides):
            a = ring * sides + i
            b = ring * sides + (i + 1) % sides

            faces.append((
                a, b, b + sides, a + sides
            ))

    faces.append(tuple(reversed(range(sides))))

    last = (len(rings) - 1) * sides

    faces.append(tuple(last + i for i in range(sides)))

    mesh = bpy.data.meshes.new("ARC_Bamboo_Pole_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.validate()

    obj = bpy.data.objects.new(
        "ARC_Bamboo_Pole_01", mesh
    )

    bpy.context.collection.objects.link(obj)

    uv = mesh.uv_layers.new(name="UVMap")

    side_faces = (len(rings) - 1) * sides

    for polygon in mesh.polygons:
        if polygon.index < side_faces:
            ring = polygon.index // sides
            side = polygon.index % sides

            v0 = rings[ring][0] / height
            v1 = rings[ring + 1][0] / height

            u0 = side / sides
            u1 = (side + 1) / sides

            coords = [
                (u0, v0), (u1, v0),
                (u1, v1), (u0, v1)
            ]

            for loop, coord in zip(
                polygon.loop_indices, coords
            ):
                uv.data[loop].uv = coord

            polygon.use_smooth = True

        else:
            for loop in polygon.loop_indices:
                vertex = mesh.vertices[
                    mesh.loops[loop].vertex_index
                ].co

                uv.data[loop].uv = (
                    0.5 + vertex.x / (2 * radius),
                    0.5 + vertex.y / (2 * radius)
                )

    material = bpy.data.materials.new(
        "MAT_Bamboo_Natural_01"
    )

    color = (0.23, 0.35, 0.09, 1.0)
    material.diffuse_color = color

    nodes = material.node_tree

    if nodes:
        shader = nodes.nodes.get("Principled BSDF")

        if shader:
            shader.inputs["Base Color"].default_value = color
            shader.inputs["Roughness"].default_value = 0.72

    mesh.materials.append(material)

    mesh.calc_loop_triangles()

    assert len(mesh.loop_triangles) <= 500
    assert len(mesh.uv_layers) == 1
    assert len(mesh.materials) == 1

    return obj


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)

    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1:]
    )

    root = Path(args.output)

    if not root.is_dir() or any(root.iterdir()):
        raise RuntimeError("Output directory must be empty")

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1

    obj = generate_bamboo()

    bpy.ops.object.camera_add(location=(4, -6, 3.2))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 3.6
    camera.rotation_euler = (
        Vector((0, 0, 1.5)) - camera.location
    ).to_track_quat("-Z", "Y").to_euler()

    scene.camera = camera

    bpy.ops.object.light_add(
        type="AREA", location=(3, -4, 5)
    )

    light = bpy.context.object
    light.data.energy = 800
    light.data.size = 4
    light.rotation_euler = (
        Vector((0, 0, 1.5)) - light.location
    ).to_track_quat("-Z", "Y").to_euler()

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16

    scene.render.resolution_x = 768
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True

    blend = root / "ARC_Bamboo_Pole_01.blend"
    fbx = root / "ARC_Bamboo_Pole_01.fbx"
    png = root / "ARC_Bamboo_Pole_01.png"

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bpy.ops.wm.save_as_mainfile(filepath=str(blend))

    bpy.ops.export_scene.fbx(
        filepath=str(fbx),
        use_selection=True,
        object_types={"MESH"},
        axis_forward="-Z",
        axis_up="Y",
        add_leaf_bones=False
    )

    scene.render.filepath = str(png)
    bpy.ops.render.render(write_still=True)

    obj.data.calc_loop_triangles()
    triangles = len(obj.data.loop_triangles)

    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.fbx(filepath=str(fbx))

    imported = [
        o for o in bpy.data.objects
        if o.name not in before and o.type == "MESH"
    ]

    assert len(imported) == 1

    imported[0].data.calc_loop_triangles()

    assert len(imported[0].data.loop_triangles) == triangles

    report = {
        "status": "PASS",
        "asset": obj.name,
        "vertices": len(obj.data.vertices),
        "triangles": triangles,
        "reimported_triangles": triangles,
        "dimensions_m": list(obj.dimensions),
        "files": {
            p.name: {
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(
                    p.read_bytes()
                ).hexdigest()
            }
            for p in [blend, fbx, png]
        }
    }

    (root / "generation_report.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print(json.dumps(report, indent=2))
    print("PASS: Procedural bamboo generated and exported")
    print("OUTPUT:", root)


if __name__ == "__main__":
    main()
