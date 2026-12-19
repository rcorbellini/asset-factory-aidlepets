"""Monta o plano de layout.py no Blender e renderiza os passes. Roda no Python de runtime/blender (bpy).

Uso: runtime/blender/bin/python blender_scene.py plan.json PASTA

Grava color.png (luz de cima à esquerda, cores de base), depth_raw.png e index_raw.png em 16 bits e objects.json
com o índice e o pé de cada objeto em pixels do render. Nada aqui é a arte final: é a geometria que a etapa 3
pinta por cima.
"""

import json
import math
import random
import sys
from pathlib import Path

# isort: off
import bpy  # O bpy precisa vir antes: é ele que registra bmesh e mathutils.
import bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

# isort: on

UNIT = 10.0  # pixels da guia por unidade do Blender
INDEX_SCALE = 1000.0  # o índice vai dividido por isto no PNG de 16 bits


def rgb(hex_color):
    h = hex_color.lstrip("#")
    srgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    # O Principled espera cor linear; a saída volta para sRGB na gestão de cor Standard.
    return [
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb
    ] + [1.0]


def material(name, color, rough=0.85):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgb(color)
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def ground_point(plan, x_px, y_px):
    """Um ponto da guia no chão. A câmera inclinada encurta o eixo vertical, então o y cresce por 1/cos."""
    w, h = plan["grid"]
    tilt = math.radians(plan["tilt"])
    return Vector(((x_px - w / 2) / UNIT, (h / 2 - y_px) / UNIT / math.cos(tilt), 0.0))


def mesh_object(name, bm, mat, index):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    obj.pass_index = index
    bpy.context.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = False
    return obj


def jitter(bm, rng, amount):
    for v in bm.verts:
        v.co += Vector(
            (
                rng.uniform(-amount, amount),
                rng.uniform(-amount, amount),
                rng.uniform(-amount, amount),
            )
        )


def cone(bm, radius, depth, z, segments=10):
    geom = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=segments, radius1=radius, radius2=0.0, depth=depth
    )
    bmesh.ops.translate(bm, verts=geom["verts"], vec=(0, 0, z + depth / 2))


def build(kind, size, rng, palette, index, name, at, turn):
    s = size
    parts = []
    if kind == "pine":
        trunk = bmesh.new()
        geom = bmesh.ops.create_cone(
            trunk,
            cap_ends=True,
            segments=8,
            radius1=0.2 * s,
            radius2=0.16 * s,
            depth=0.7 * s,
        )
        bmesh.ops.translate(trunk, verts=geom["verts"], vec=(0, 0, 0.35 * s))
        parts.append(
            mesh_object(
                name + "-trunk", trunk, material("trunk", palette["trunk"]), index
            )
        )
        crown = bmesh.new()
        for r, d, z in ((1.25, 1.3, 0.5), (0.95, 1.2, 1.25), (0.62, 1.1, 1.95)):
            cone(crown, r * s, d * s, z * s)
        jitter(crown, rng, 0.05 * s)
        parts.append(mesh_object(name, crown, material("pine", palette["pine"]), index))
    elif kind in ("rock", "bush", "cliff"):
        bm = bmesh.new()
        if kind == "cliff":
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(1.7 * s, 1.3 * s, 1.5 * s), verts=bm.verts)
            bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
        else:
            bmesh.ops.create_icosphere(
                bm, subdivisions=2, radius=(0.7 if kind == "rock" else 0.65) * s
            )
            bmesh.ops.scale(
                bm, vec=(1.2, 1.0, 0.65 if kind == "rock" else 0.75), verts=bm.verts
            )
        jitter(bm, rng, 0.12 * s)
        lift = min(v.co.z for v in bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -lift))
        parts.append(mesh_object(name, bm, material(kind, palette[kind]), index))
    elif kind == "crystal":
        bm = bmesh.new()
        for k in range(3):
            geom = bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                segments=4,
                radius1=0.22 * s,
                radius2=0.0,
                depth=1.3 * s * (1 - 0.2 * k),
            )
            bmesh.ops.rotate(
                bm,
                verts=geom["verts"],
                cent=(0, 0, 0),
                matrix=Matrix.Rotation(math.radians(-25 + 25 * k), 3, "Y"),
            )
            bmesh.ops.translate(
                bm, verts=geom["verts"], vec=(0.25 * s * (k - 1), 0, 0.55 * s)
            )
        parts.append(
            mesh_object(name, bm, material("crystal", palette["crystal"], 0.2), index)
        )
    for part in parts:
        part.location = at
        part.rotation_euler.z = math.radians(turn)
    return parts


def ribbon(points, width, z):
    """A faixa da água seguindo a linha do riacho, com a mesma largura em toda a volta."""
    bm = bmesh.new()
    left, right = [], []
    for i, p in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        d = (b - a).normalized()
        n = Vector((-d.y, d.x, 0))
        left.append(bm.verts.new(p + n * width / 2 + Vector((0, 0, z))))
        right.append(bm.verts.new(p - n * width / 2 + Vector((0, 0, z))))
    for i in range(len(points) - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    return bm


def main(plan_path, folder):
    plan = json.loads(Path(plan_path).read_text())
    folder = Path(folder).resolve()
    rng = random.Random(plan["seed"])
    palette = plan["palette"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    w, h = plan["render"]
    # A resolução vem antes de tudo: o pé de cada objeto é projetado com o formato da imagem final.
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    tilt = math.radians(plan["tilt"])
    width = plan["grid"][0] / UNIT
    length = plan["grid"][1] / UNIT / math.cos(tilt) + 12

    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=60, y_segments=90, size=1.0)
    bmesh.ops.scale(ground, vec=(width / 2 + 3, length / 2 + 3, 1), verts=ground.verts)
    jitter_rng = random.Random(plan["seed"] + 1)
    for v in ground.verts:
        v.co.z += jitter_rng.uniform(-0.04, 0.04)
    mesh_object("ground", ground, material("ground", palette["ground"], 0.95), 1)

    info = {"ground_index": 1, "water_index": None, "objects": []}
    if plan["stream"]:
        points = [ground_point(plan, x, y) for x, y in plan["stream"]]
        mesh_object(
            "water",
            ribbon(points, plan["stream_width"] / UNIT, 0.09),
            material("water", palette["water"], 0.1),
            2,
        )
        info["water_index"] = 2

    cam_data = bpy.data.cameras.new("camera")
    cam_data.type = "ORTHO"
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.ortho_scale = width
    cam = bpy.data.objects.new("camera", cam_data)
    distance = 60.0
    cam.location = (0, -distance * math.sin(tilt), distance * math.cos(tilt))
    cam.rotation_euler = (tilt, 0, 0)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    bpy.context.view_layer.update()  # sem isto a matriz da câmera ainda é a identidade na projeção dos pés

    for k, obj in enumerate(plan["objects"], 3):
        at = ground_point(plan, *obj["at"])
        build(obj["kind"], obj["size"], rng, palette, k, obj["name"], at, obj["turn"])
        u, v, _ = world_to_camera_view(scene, cam, at)
        info["objects"].append(
            {
                "name": obj["name"],
                "kind": obj["kind"],
                "border": obj["border"],
                "index": k,
                "foot": [round(u * w), round((1 - v) * h)],
            }
        )

    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = 3.5
    sun_data.angle = math.radians(8)
    sun = bpy.data.objects.new("sun", sun_data)
    # Luz de cima à esquerda da tela: vem do lado -x e do fundo da cena, inclinada.
    sun.rotation_euler = (math.radians(40), math.radians(-35), math.radians(-20))
    bpy.context.collection.objects.link(sun)
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (
        0.55,
        0.62,
        0.72,
        1,
    )
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.filter_width = 0.01  # sem mistura de pixels: máscaras e índice nítidos
    scene.view_settings.view_transform = "Standard"
    view = scene.view_layers[0]
    view.use_pass_z = True
    view.use_pass_object_index = True

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    layers = tree.nodes.new("CompositorNodeRLayers")
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(layers.outputs["Image"], composite.inputs["Image"])
    out = tree.nodes.new("CompositorNodeOutputFile")
    out.base_path = str(folder)
    out.format.file_format = "PNG"
    out.format.color_mode = "BW"
    out.format.color_depth = "16"
    out.file_slots.clear()
    out.file_slots.new("depth_raw")
    out.file_slots.new("index_raw")
    normalize = tree.nodes.new("CompositorNodeNormalize")
    invert = tree.nodes.new("CompositorNodeMath")
    invert.operation = "SUBTRACT"
    invert.inputs[0].default_value = 1.0
    tree.links.new(layers.outputs["Depth"], normalize.inputs[0])
    tree.links.new(normalize.outputs[0], invert.inputs[1])
    tree.links.new(invert.outputs[0], out.inputs["depth_raw"])
    divide = tree.nodes.new("CompositorNodeMath")
    divide.operation = "DIVIDE"
    divide.inputs[1].default_value = INDEX_SCALE
    tree.links.new(layers.outputs["IndexOB"], divide.inputs[0])
    tree.links.new(divide.outputs[0], out.inputs["index_raw"])

    scene.render.filepath = str(folder / "color.png")
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    bpy.ops.render.render(write_still=True)
    for stem in ("depth_raw", "index_raw"):
        produced = sorted(folder.glob(stem + "*.png"))
        produced[-1].rename(folder / f"{stem}.png")
    info["index_scale"] = INDEX_SCALE
    (folder / "objects.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    main(*sys.argv[-2:])
