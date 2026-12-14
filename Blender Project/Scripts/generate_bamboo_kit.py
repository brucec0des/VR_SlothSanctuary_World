"""Sloth Sanctuary procedural bamboo construction kit."""

import bpy
import math
import json
import hashlib
import random
import sys
import argparse

from pathlib import Path
from array import array
from mathutils import Vector

NODES = (0.14, 0.31, 0.49, 0.65, 0.84)

BUDGETS = {
    "Straight": 500,
    "Curved": 600,
    "Column": 600,
    "Railing": 250,
    "CrossBrace": 1800,
    "RopeJoint": 500,
}


def bamboo_geometry(start, end, radius, sides,
                    detail, curvature=0.0):

    start = Vector(start)
    end = Vector(end)
    direction = end - start
    length = direction.length
    axis = direction.normalized()

    reference = Vector((0, 1, 0))

    if abs(axis.dot(reference)) > 0.95:
        reference = Vector((1, 0, 0))

    u = axis.cross(reference).normalized()
    v = axis.cross(u).normalized()

    rings = [(0.0, 1.0), (1.0, 0.82)]

    if detail == 0:
        for fraction in NODES:
            taper = 1.0 - 0.18 * fraction
            rings.extend([
                (fraction - 0.006, taper),
                (fraction, taper * 1.16),
                (fraction + 0.006, taper),
            ])

    elif detail == 1:
        for fraction in NODES:
            taper = 1.0 - 0.18 * fraction
            rings.append((fraction, taper * 1.08))

    elif curvature:
        rings.extend([
            (0.33, 0.94),
            (0.66, 0.88),
        ])

    rings.sort()

    vertices = []
    faces = []
    coordinates = []

    for t, multiplier in rings:
        center = (
            start + direction * t
            + u * math.sin(math.pi * t) * curvature
        )

        for i in range(sides):
            angle = 2 * math.pi * i / sides

            point = center + radius * multiplier * (
                u * math.cos(angle)
                + v * math.sin(angle)
            )

            vertices.append(tuple(point))

    for r in range(len(rings) - 1):
        for i in range(sides):
            a = r * sides + i
            b = r * sides + (i + 1) % sides

            faces.append((
                a, b, b + sides, a + sides
            ))

            coordinates.append([
                (i / sides, rings[r][0]),
                ((i + 1) / sides, rings[r][0]),
                ((i + 1) / sides, rings[r + 1][0]),
                (i / sides, rings[r + 1][0]),
            ])

    faces.append(tuple(reversed(range(sides))))

    coordinates.append([
        (
            0.5 + 0.48 * math.cos(2 * math.pi * i / sides),
            0.5 + 0.48 * math.sin(2 * math.pi * i / sides),
        )
        for i in reversed(range(sides))
    ])

    last = (len(rings) - 1) * sides

    faces.append(tuple(last + i for i in range(sides)))

    coordinates.append([
        (
            0.5 + 0.48 * math.cos(2 * math.pi * i / sides),
            0.5 + 0.48 * math.sin(2 * math.pi * i / sides),
        )
        for i in range(sides)
    ])

    return vertices, faces, coordinates


def rope_geometry(detail):
    turns = 3
    steps = (36, 24, 12)[detail]
    sides = (6, 5, 4)[detail]

    vertices = []
    faces = []
    coordinates = []

    radius = 0.14
    thickness = 0.013

    for j in range(steps + 1):
        t = j / steps
        angle = t * turns * 2 * math.pi

        outward = Vector((
            math.cos(angle),
            math.sin(angle),
            0
        ))

        center = outward * radius
        center.z = 0.12 * t

        for i in range(sides):
            a = 2 * math.pi * i / sides

            point = (
                center
                + outward * math.cos(a) * thickness
                + Vector((0, 0, math.sin(a) * thickness))
            )

            vertices.append(tuple(point))

    for j in range(steps):
        for i in range(sides):
            a = j * sides + i
            b = j * sides + (i + 1) % sides

            faces.append((a, b, b + sides, a + sides))

            coordinates.append([
                (i / sides, j / steps),
                ((i + 1) / sides, j / steps),
                ((i + 1) / sides, (j + 1) / steps),
                (i / sides, (j + 1) / steps),
            ])

    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(steps * sides + i for i in range(sides)))

    coordinates.extend([
        [(0.5, 0.5)] * sides,
        [(0.5, 0.5)] * sides,
    ])

    return vertices, faces, coordinates


def make_mesh(name, parts, material):
    vertices = []
    faces = []
    uvs = []

    for pv, pf, pu in parts:
        offset = len(vertices)

        vertices.extend(pv)
        faces.extend([
            tuple(index + offset for index in face)
            for face in pf
        ])
        uvs.extend(pu)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()

    if mesh.validate():
        raise RuntimeError("Unexpected invalid geometry: " + name)

    layer = mesh.uv_layers.new(name="UVMap")

    for polygon, coords in zip(mesh.polygons, uvs):
        polygon.use_smooth = len(polygon.vertices) == 4

        for index, coordinate in zip(
            polygon.loop_indices, coords
        ):
            layer.data[index].uv = coordinate

    mesh.materials.append(material)

    obj = bpy.data.objects.new(name, mesh)
    mesh.calc_loop_triangles()

    return obj


def make_material(root, name, color):
    size = 512

    image = bpy.data.images.new(
        "TEX_" + name,
        width=size,
        height=size,
        alpha=False
    )

    rng = random.Random(42)

    fibers = [
        rng.uniform(0.88, 1.12)
        for _ in range(size)
    ]

    pixels = array("f")

    for y in range(size):
        t = y / (size - 1)

        distance = min(abs(t - n) for n in NODES)

        node = 1.0 - 0.28 * math.exp(
            -(distance / 0.008) ** 2
        )

        for x in range(size):
            variation = (
                fibers[x]
                * node
                * (1 + 0.035 * math.sin(t * 47 + x * 0.13))
            )

            pixels.extend([
                max(0.0, min(1.0, c * variation))
                for c in color
            ])

            pixels.append(1.0)

    image.pixels.foreach_set(pixels)
    image.update()

    texture = root / ("TEX_" + name + ".png")

    image.filepath_raw = str(texture)
    image.file_format = "PNG"
    image.save()
    image.pack()

    mat = bpy.data.materials.new("MAT_" + name)
    mat.diffuse_color = (*color, 1.0)

    nodes = mat.node_tree

    if nodes is None:
        raise RuntimeError("Material node tree unavailable")

    shader = nodes.nodes.get("Principled BSDF")

    if shader is None:
        raise RuntimeError("Principled shader unavailable")

    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = 0.75

    texture_node = nodes.nodes.new("ShaderNodeTexImage")
    texture_node.image = image

    nodes.links.new(
        texture_node.outputs["Color"],
        shader.inputs["Base Color"]
    )

    return mat


def create_kit(root):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1

    green = make_material(
        root, "Bamboo_Green", (0.19, 0.32, 0.065)
    )

    gold = make_material(
        root, "Bamboo_Golden", (0.53, 0.31, 0.11)
    )

    weathered = make_material(
        root, "Bamboo_Weathered", (0.30, 0.24, 0.15)
    )

    rope = bpy.data.materials.new("MAT_Natural_Rope")
    rope.diffuse_color = (0.25, 0.16, 0.08, 1)

    shader = rope.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (
        0.25, 0.16, 0.08, 1
    )
    shader.inputs["Roughness"].default_value = 0.95

    records = []
    objects = []

    layout = {
        "Straight": (-2.5, 0, 0),
        "Curved": (-1.25, 0, 0),
        "Column": (0, 0, 0),
        "Railing": (1.15, 0, 0),
        "CrossBrace": (2.6, 0, 0),
        "RopeJoint": (1.15, 0, 1.8),
    }

    for lod in range(3):
        collection = bpy.data.collections.new(
            "Bamboo_Kit_LOD" + str(lod)
        )

        scene.collection.children.link(collection)

        sides = (12, 8, 6)[lod]

        for family in BUDGETS:

            def pole(a, b, radius, curve=0, thin=False):
                return bamboo_geometry(
                    a, b, radius,
                    min(sides, 7) if thin else sides,
                    lod, curve
                )

            if family == "Straight":
                parts = [pole((0,0,0), (0,0,3), 0.06)]
                mat = green

            elif family == "Curved":
                parts = [
                    pole((0,0,0), (0,0,3), 0.07, 0.5)
                ]
                mat = gold

            elif family == "Column":
                parts = [
                    pole((0,0,0), (0,0,3), 0.14)
                ]
                mat = gold

            elif family == "Railing":
                parts = [
                    pole((0,0,0), (0,0,1.4), 0.035, thin=True)
                ]
                mat = weathered

            elif family == "CrossBrace":
                parts = [
                    pole((-0.65,0,0), (-0.65,0,1.6), 0.06),
                    pole((0.65,0,0), (0.65,0,1.6), 0.06),
                    pole((-0.65,0,0), (0.65,0,1.6), 0.045),
                    pole((0.65,0,0), (-0.65,0,1.6), 0.045),
                ]
                mat = gold

            else:
                parts = [rope_geometry(lod)]
                mat = rope

            name = f"ARC_Bamboo_{family}_LOD{lod}"

            obj = make_mesh(name, parts, mat)
            collection.objects.link(obj)

            triangles = len(obj.data.loop_triangles)

            if triangles > BUDGETS[family]:
                raise RuntimeError(
                    f"{name}: {triangles} exceeds budget"
                )

            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj

            fbx = root / (name + ".fbx")

            bpy.ops.export_scene.fbx(
                filepath=str(fbx),
                use_selection=True,
                object_types={"MESH"},
                axis_forward="-Z",
                axis_up="Y",
                add_leaf_bones=False,
                path_mode="COPY",
                embed_textures=True
            )

            before = set(bpy.data.objects.keys())

            bpy.ops.import_scene.fbx(filepath=str(fbx))

            imported = [
                o for o in bpy.data.objects
                if o.name not in before and o.type == "MESH"
            ]

            if len(imported) != 1:
                raise RuntimeError("Unexpected FBX mesh count")

            imported[0].data.calc_loop_triangles()

            if len(imported[0].data.loop_triangles) != triangles:
                raise RuntimeError("FBX triangle mismatch")

            bpy.data.objects.remove(
                imported[0], do_unlink=True
            )

            obj.location = layout[family]

            records.append({
                "name": name,
                "family": family,
                "lod": lod,
                "triangles": triangles,
                "budget": BUDGETS[family],
                "fbx_roundtrip": "PASS",
                "material": mat.name,
            })

            objects.append((obj, lod))

            print("PASS:", name, triangles, "triangles")

    for family in BUDGETS:
        counts = [
            r["triangles"] for r in records
            if r["family"] == family
        ]

        assert counts[0] > counts[1] > counts[2]

    for obj, lod in objects:
        obj.hide_render = lod != 0
        obj.hide_set(lod != 0)

    bpy.ops.object.camera_add(location=(5, -14, 5))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 7.8
    camera.rotation_euler = (
        Vector((0,0,1.5)) - camera.location
    ).to_track_quat("-Z", "Y").to_euler()

    scene.camera = camera

    for position, energy in [
        ((-4,-5,6), 1500),
        ((4,-2,4), 800),
    ]:
        bpy.ops.object.light_add(
            type="AREA", location=position
        )

        light = bpy.context.object
        light.data.energy = energy
        light.data.size = 5

        light.rotation_euler = (
            Vector((0,0,1.5)) - light.location
        ).to_track_quat("-Z", "Y").to_euler()

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True

    # The rope connection is small; enlarge it for the preview only.
    rope_preview = next(
        obj for obj, lod in objects
        if lod == 0 and "RopeJoint" in obj.name
    )

    scene.render.filepath = str(root / "Bamboo_Kit_Preview.png")

    bpy.ops.wm.save_as_mainfile(
        filepath=str(root / "Bamboo_Construction_Kit.blend")
    )

    rope_preview.scale = (2.5, 2.5, 2.5)

    bpy.ops.render.render(write_still=True)

    report = {
        "status": "PASS",
        "blender_version": bpy.app.version_string,
        "asset_families": len(BUDGETS),
        "mesh_variants": len(records),
        "assets": records,
        "files": {
            p.name: {
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(
                    p.read_bytes()
                ).hexdigest()
            }
            for p in sorted(root.iterdir())
            if p.is_file()
        }
    }

    (root / "kit_manifest.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print("\n===== CONSTRUCTION KIT SUMMARY =====")

    for family in BUDGETS:
        counts = [
            r["triangles"] for r in records
            if r["family"] == family
        ]

        print(
            family,
            "LOD0:", counts[0],
            "LOD1:", counts[1],
            "LOD2:", counts[2]
        )

    print("PASS: All 18 FBX roundtrip tests")
    print("PASS: All LOD triangle reductions")
    print("OUTPUT:", root)
    print("PREVIEW:", root / "Bamboo_Kit_Preview.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)

    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1:]
    )

    root = Path(args.output)

    if not root.is_dir() or any(root.iterdir()):
        raise RuntimeError("Output directory must be empty")

    create_kit(root)
