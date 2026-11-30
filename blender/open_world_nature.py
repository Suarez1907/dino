"""Open world nature asset generator for Blender 4.2 (headless).

Generates six low-poly, PBR-shaded nature assets for open world scenes plus a
single preview render of all of them.

Usage:
    blender -b -P blender/open_world_nature.py

Outputs (directory taken from CODER_OUTPUT_DIR, default "coder-out"):
    tree_pine.glb, tree_acacia.glb, rock_boulder.glb,
    rock_cliff.glb, bush_fern.glb, grass_tuft.glb, preview.png
"""

import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

OUTPUT_DIR = os.environ.get("CODER_OUTPUT_DIR", "coder-out")
PREVIEW_RESOLUTION = (1280, 720)


# --------------------------------------------------------------------------- #
# generic scene helpers
# --------------------------------------------------------------------------- #
def reset_scene():
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    except Exception:
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)

    scene = bpy.context.scene
    world = bpy.data.worlds.new("NatureWorld")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background is not None:
        background.inputs[0].default_value = (0.42, 0.52, 0.66, 1.0)
        background.inputs[1].default_value = 0.6
    scene.world = world
    scene.render.resolution_x = PREVIEW_RESOLUTION[0]
    scene.render.resolution_y = PREVIEW_RESOLUTION[1]
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    return scene


def set_socket(node, name, value):
    socket = node.inputs.get(name)
    if socket is None:
        return
    try:
        socket.default_value = value
    except Exception:
        pass


# --------------------------------------------------------------------------- #
# PBR materials
# --------------------------------------------------------------------------- #
def make_material(name, base_color, roughness=0.8, metallic=0.0,
                  bump_scale=24.0, bump_strength=0.25, bump_distance=0.05):
    color = tuple(base_color)
    if len(color) == 3:
        color = color + (1.0,)

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False

    node_tree = mat.node_tree
    for node in list(node_tree.nodes):
        node_tree.nodes.remove(node)

    output = node_tree.nodes.new("ShaderNodeOutputMaterial")
    output.location = (340, 0)
    bsdf = node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    node_tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    set_socket(bsdf, "Base Color", color)
    set_socket(bsdf, "Roughness", roughness)
    set_socket(bsdf, "Metallic", metallic)
    set_socket(bsdf, "IOR", 1.45)

    if bump_strength > 0.0:
        noise = node_tree.nodes.new("ShaderNodeTexNoise")
        noise.location = (-900, -220)
        set_socket(noise, "Scale", bump_scale)
        set_socket(noise, "Detail", 6.0)
        set_socket(noise, "Roughness", 0.6)

        ramp = node_tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-680, -220)
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[1].position = 0.65
        node_tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

        bump = node_tree.nodes.new("ShaderNodeBump")
        bump.location = (-380, -220)
        set_socket(bump, "Strength", bump_strength)
        set_socket(bump, "Distance", bump_distance)
        node_tree.links.new(ramp.outputs["Color"], bump.inputs["Height"])
        node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def shifted(color, rng, amount=0.08):
    return tuple(max(0.0, min(1.0, c * (1.0 + rng.uniform(-amount, amount))))
                 for c in color)


# --------------------------------------------------------------------------- #
# low level geometry generators (local space, base on z = 0)
# --------------------------------------------------------------------------- #
def cone_geom(r1, r2, height, segments=8):
    r1 = max(float(r1), 1e-3)
    r2 = max(float(r2), 1e-3)
    verts = []
    faces = []
    for i in range(segments):
        a = math.tau * i / segments
        verts.append((r1 * math.cos(a), r1 * math.sin(a), 0.0))
    for i in range(segments):
        a = math.tau * i / segments
        verts.append((r2 * math.cos(a), r2 * math.sin(a), height))
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, segments + j, segments + i))
    faces.append(tuple(range(segments - 1, -1, -1)))
    faces.append(tuple(range(segments, segments * 2)))
    return verts, faces


def sphere_geom(radius, rings=6, segs=8):
    verts = [(0.0, 0.0, radius)]
    faces = []
    for ri in range(1, rings):
        phi = math.pi * ri / rings
        z = radius * math.cos(phi)
        rr = radius * math.sin(phi)
        for si in range(segs):
            a = math.tau * si / segs
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
    verts.append((0.0, 0.0, -radius))
    bottom = len(verts) - 1

    for si in range(segs):
        faces.append((0, 1 + si, 1 + (si + 1) % segs))

    for ri in range(rings - 2):
        a0 = 1 + ri * segs
        b0 = 1 + (ri + 1) * segs
        for si in range(segs):
            sj = (si + 1) % segs
            faces.append((a0 + si, b0 + si, b0 + sj, a0 + sj))

    last = 1 + (rings - 2) * segs
    for si in range(segs):
        faces.append((bottom, last + (si + 1) % segs, last + si))
    return verts, faces


def blade_geom(length, width, curve, segments=4):
    verts = []
    faces = []
    for i in range(segments + 1):
        t = i / float(segments)
        w = width * max(0.0, 1.0 - t) ** 0.85 + 0.004
        x = curve * (t ** 1.6)
        z = length * t
        half = w * 0.5
        verts.append((-half + x, 0.0, z))
        verts.append((half + x, 0.0, z))
    for i in range(segments):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    return verts, faces


# --------------------------------------------------------------------------- #
# mesh builder
# --------------------------------------------------------------------------- #
class Builder(object):
    def __init__(self):
        self.verts = []
        self.faces = []
        self.mats = []

    def add(self, verts, faces, matrix=None, mat=0, jitter=0.0, rng=None):
        base = len(self.verts)
        mtx = matrix if matrix is not None else Matrix.Identity(4)
        for co in verts:
            pos = mtx @ Vector((co[0], co[1], co[2]))
            if jitter > 0.0 and rng is not None:
                pos.x += rng.uniform(-jitter, jitter)
                pos.y += rng.uniform(-jitter, jitter)
                pos.z += rng.uniform(-jitter, jitter)
            self.verts.append((pos.x, pos.y, pos.z))
        for face in faces:
            self.faces.append(tuple(base + i for i in face))
            self.mats.append(mat)


def build_object(name, builder, materials, smooth=True):
    if not builder.faces:
        raise RuntimeError("Builder for %s produced no geometry" % name)

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(builder.verts, [], [list(f) for f in builder.faces])

    for mat in materials:
        mesh.materials.append(mat)

    slot_count = max(1, len(materials))
    for index, poly in enumerate(mesh.polygons):
        if index < len(builder.mats):
            poly.material_index = max(0, min(builder.mats[index], slot_count - 1))
        poly.use_smooth = smooth

    mesh.validate(verbose=False, clean_customdata=False)

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    ground_object(obj)
    return obj


def ground_object(obj):
    mesh = obj.data
    if not mesh.vertices:
        return
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    cz = min(zs)
    for v in mesh.vertices:
        v.co.x -= cx
        v.co.y -= cy
        v.co.z -= cz
    mesh.update()
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)


def count_triangles(obj):
    return sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)


# --------------------------------------------------------------------------- #
# assets
# --------------------------------------------------------------------------- #
def build_tree_pine(rng):
    builder = Builder()
    bark = make_material("pine_bark", shifted((0.19, 0.12, 0.07), rng),
                         roughness=0.93, bump_scale=30.0, bump_strength=0.55)
    needles_a = make_material("pine_needles_a", (0.06, 0.20, 0.09),
                              roughness=0.85, bump_scale=60.0, bump_strength=0.5)
    needles_b = make_material("pine_needles_b", (0.10, 0.28, 0.13),
                              roughness=0.82, bump_scale=60.0, bump_strength=0.5)

    trunk_h = 2.50
    verts, faces = cone_geom(0.20, 0.07, trunk_h, 8)
    builder.add(verts, faces, None, mat=0, jitter=0.008, rng=rng)

    for i in range(4):
        angle = math.tau * i / 4.0 + 0.4
        direction = Vector((math.cos(angle), math.sin(angle), 0.18)).normalized()
        quat = direction.to_track_quat('Z', 'Y')
        verts, faces = cone_geom(0.09, 0.03, 0.55, 5)
        builder.add(verts, faces, quat.to_matrix().to_4x4(), mat=0)

    tiers = 5
    for i in range(tiers):
        t = i / float(tiers - 1)
        z = 1.05 + t * 2.15
        radius = (1.15 * (1.0 - t) + 0.16) * rng.uniform(0.95, 1.05)
        height = 1.20 * (1.0 - 0.45 * t)
        angle = rng.uniform(0.0, math.tau)
        mat = 1 if i % 2 == 0 else 2
        verts, faces = cone_geom(radius, radius * 0.10, height, 9)
        mtx = (Matrix.Translation(Vector((rng.uniform(-0.05, 0.05),
                                          rng.uniform(-0.05, 0.05), z)))
               @ Matrix.Rotation(angle, 4, 'Z'))
        builder.add(verts, faces, mtx, mat=mat, jitter=0.05, rng=rng)

    verts, faces = cone_geom(0.22, 0.02, 0.55, 7)
    builder.add(verts, faces, Matrix.Translation(Vector((0.0, 0.0, 3.55))),
                mat=2, jitter=0.02, rng=rng)

    return build_object("tree_pine", builder, [bark, needles_a, needles_b], smooth=True)


def build_tree_acacia(rng):
    builder = Builder()
    bark = make_material("acacia_bark", shifted((0.27, 0.19, 0.12), rng),
                         roughness=0.9, bump_scale=26.0, bump_strength=0.5)
    leaf_a = make_material("acacia_leaf_a", (0.17, 0.33, 0.10),
                           roughness=0.72, bump_scale=70.0, bump_strength=0.45)
    leaf_b = make_material("acacia_leaf_b", (0.22, 0.41, 0.14),
                           roughness=0.68, bump_scale=70.0, bump_strength=0.45)
    leaf_c = make_material("acacia_leaf_c", (0.13, 0.28, 0.09),
                           roughness=0.75, bump_scale=70.0, bump_strength=0.45)

    pos = Vector((0.0, 0.0, 0.0))
    direction = Vector((0.10, 0.05, 1.0)).normalized()
    trunk_segments = [(1.15, 0.26, 0.19), (0.85, 0.19, 0.15),
                      (0.75, 0.15, 0.11), (0.55, 0.11, 0.08)]
    for height, r1, r2 in trunk_segments:
        quat = direction.to_track_quat('Z', 'Y')
        mtx = Matrix.Translation(pos) @ quat.to_matrix().to_4x4()
        verts, faces = cone_geom(r1, r2, height, 8)
        builder.add(verts, faces, mtx, mat=0, jitter=0.012, rng=rng)
        pos = pos + direction * height
        direction = (direction + Vector((rng.uniform(-0.22, 0.22),
                                         rng.uniform(-0.22, 0.22), 0.28))).normalized()

    top = pos
    branch_dirs = [Vector((1.0, 0.2, 0.45)), Vector((-0.9, 0.5, 0.4)),
                   Vector((0.2, -1.0, 0.35))]
    canopy_centers = []
    for branch_dir in branch_dirs:
        branch_dir = branch_dir.normalized()
        length = rng.uniform(0.9, 1.2)
        quat = branch_dir.to_track_quat('Z', 'Y')
        mtx = Matrix.Translation(top + Vector((0.0, 0.0, -0.15))) @ quat.to_matrix().to_4x4()
        verts, faces = cone_geom(0.09, 0.05, length, 6)
        builder.add(verts, faces, mtx, mat=0)
        canopy_centers.append(top + branch_dir * length + Vector((0.0, 0.0, 0.12)))
    canopy_centers.append(top + Vector((0.0, 0.0, 0.45)))

    leaf_slots = [1, 2, 3]
    for index, center in enumerate(canopy_centers):
        verts, faces = sphere_geom(1.0, rings=5, segs=8)
        sx = rng.uniform(1.05, 1.35)
        sy = rng.uniform(1.05, 1.35)
        sz = rng.uniform(0.30, 0.42)
        mtx = Matrix.Translation(center) @ Matrix.Diagonal(Vector((sx, sy, sz, 1.0)))
        builder.add(verts, faces, mtx, mat=leaf_slots[index % 3],
                    jitter=0.035, rng=rng)

    return build_object("tree_acacia", builder,
                        [bark, leaf_a, leaf_b, leaf_c], smooth=True)


def build_rock_boulder(rng):
    builder = Builder()
    stone_a = make_material("boulder_stone_a", shifted((0.35, 0.34, 0.32), rng, 0.06),
                            roughness=0.88, bump_scale=14.0, bump_strength=0.6)
    stone_b = make_material("boulder_stone_b", (0.28, 0.27, 0.26),
                            roughness=0.92, bump_scale=18.0, bump_strength=0.6)
    moss = make_material("boulder_moss", (0.16, 0.24, 0.10),
                         roughness=0.85, bump_scale=40.0, bump_strength=0.5)

    def deformed_sphere(rings, segs, squash, phase):
        verts, faces = sphere_geom(1.0, rings=rings, segs=segs)
        out = []
        for x, y, z in verts:
            n = (1.0
                 + 0.20 * math.sin(2.3 * x + phase)
                 + 0.14 * math.cos(3.1 * y - phase)
                 + 0.10 * math.sin(4.7 * z + 1.7))
            px = x * n * 1.10
            py = y * n * 1.00
            pz = z * n * squash
            out.append((px, py, max(pz, -squash * 0.55)))
        return out, faces

    verts, faces = deformed_sphere(6, 9, 0.82, 0.0)
    builder.add(verts, faces, Matrix.Translation(Vector((0.0, 0.0, 0.0))),
                mat=0, jitter=0.02, rng=rng)

    extras = [((-1.25, 0.35, 0.0), 0.42, 1), ((1.15, -0.45, 0.0), 0.34, 2)]
    for index, (loc, scale, mat) in enumerate(extras):
        verts, faces = deformed_sphere(4, 7, 0.75, 1.2 + index)
        mtx = Matrix.Translation(Vector(loc)) @ Matrix.Diagonal(Vector((scale, scale, scale, 1.0)))
        builder.add(verts, faces, mtx, mat=mat, jitter=0.02, rng=rng)

    return build_object("rock_boulder", builder, [stone_a, stone_b, moss], smooth=False)


def build_rock_cliff(rng):
    builder = Builder()
    stone_a = make_material("cliff_stone_a", shifted((0.36, 0.35, 0.33), rng, 0.05),
                            roughness=0.90, bump_scale=10.0, bump_strength=0.65)
    stone_b = make_material("cliff_stone_b", (0.30, 0.29, 0.28),
                            roughness=0.93, bump_scale=13.0, bump_strength=0.6)
    stone_c = make_material("cliff_stone_c", (0.24, 0.24, 0.23),
                            roughness=0.95, bump_scale=16.0, bump_strength=0.6)

    z = 0.0
    layers = 6
    for i in range(layers):
        t = i / float(layers - 1)
        height = rng.uniform(0.55, 0.80)
        r1 = (2.05 * (1.0 - 0.45 * t)) * rng.uniform(0.92, 1.06)
        r2 = r1 * rng.uniform(0.80, 0.96)
        angle = rng.uniform(0.0, math.tau)
        offset = (rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22))
        verts, faces = cone_geom(r1, r2, height, 7)
        mtx = (Matrix.Translation(Vector((offset[0], offset[1], z)))
               @ Matrix.Rotation(angle, 4, 'Z'))
        builder.add(verts, faces, mtx, mat=i % 3, jitter=0.07, rng=rng)
        z += height * 0.95

    base_rocks = [((-2.0, 0.6, 0.0), 0.60), ((1.9, -0.7, 0.0), 0.50)]
    for loc, scale in base_rocks:
        verts, faces = sphere_geom(1.0, rings=4, segs=6)
        deformed = [(x * scale * 1.1, y * scale, max(zv * scale * 0.75, -scale * 0.35))
                    for (x, y, zv) in verts]
        builder.add(deformed, faces, Matrix.Translation(Vector(loc)),
                    mat=1, jitter=0.03, rng=rng)

    return build_object("rock_cliff", builder, [stone_a, stone_b, stone_c], smooth=False)


def build_bush_fern(rng):
    builder = Builder()
    core = make_material("fern_core", (0.14, 0.10, 0.06),
                         roughness=0.9, bump_scale=30.0, bump_strength=0.5)
    leaf_a = make_material("fern_leaf_a", (0.10, 0.28, 0.09),
                           roughness=0.72, bump_scale=55.0, bump_strength=0.4)
    leaf_b = make_material("fern_leaf_b", (0.15, 0.36, 0.12),
                           roughness=0.68, bump_scale=55.0, bump_strength=0.4)
    leaf_c = make_material("fern_leaf_c", (0.07, 0.21, 0.07),
                           roughness=0.76, bump_scale=55.0, bump_strength=0.4)

    verts, faces = sphere_geom(0.20, rings=4, segs=6)
    core_verts = [(x, y, max(z * 1.4 + 0.18, 0.0)) for (x, y, z) in verts]
    builder.add(core_verts, faces, None, mat=0)

    fronds = 14
    for i in range(fronds):
        angle = math.tau * i / fronds + rng.uniform(-0.12, 0.12)
        tilt = rng.uniform(0.75, 1.25)
        length = rng.uniform(0.85, 1.30)
        width = rng.uniform(0.13, 0.20)
        curve = rng.uniform(0.22, 0.45)
        verts, faces = blade_geom(length, width, curve, segments=5)
        mtx = (Matrix.Translation(Vector((0.0, 0.0, 0.12)))
               @ Matrix.Rotation(angle, 4, 'Z')
               @ Matrix.Rotation(tilt, 4, 'Y'))
        builder.add(verts, faces, mtx, mat=1 + (i % 3), jitter=0.006, rng=rng)

    return build_object("bush_fern", builder,
                        [core, leaf_a, leaf_b, leaf_c], smooth=True)


def build_grass_tuft(rng):
    builder = Builder()
    grass_a = make_material("grass_blade_a", (0.18, 0.33, 0.14),
                            roughness=0.70, bump_scale=50.0, bump_strength=0.35)
    grass_b = make_material("grass_blade_b", (0.24, 0.42, 0.18),
                            roughness=0.66, bump_scale=50.0, bump_strength=0.35)
    grass_c = make_material("grass_blade_c", (0.14, 0.27, 0.11),
                            roughness=0.74, bump_scale=50.0, bump_strength=0.35)

    blades = 26
    for i in range(blades):
        angle = rng.uniform(0.0, math.tau)
        radius = rng.uniform(0.0, 0.13)
        base = Vector((math.cos(angle) * radius, math.sin(angle) * radius, 0.0))
        tilt = rng.uniform(0.10, 0.60)
        length = rng.uniform(0.32, 0.72)
        width = rng.uniform(0.045, 0.085)
        curve = rng.uniform(0.12, 0.42)
        verts, faces = blade_geom(length, width, curve, segments=3)
        mtx = (Matrix.Translation(base)
               @ Matrix.Rotation(angle + rng.uniform(-0.4, 0.4), 4, 'Z')
               @ Matrix.Rotation(tilt, 4, 'Y'))
        builder.add(verts, faces, mtx, mat=i % 3, jitter=0.004, rng=rng)

    return build_object("grass_tuft", builder, [grass_a, grass_b, grass_c], smooth=True)


# --------------------------------------------------------------------------- #
# export + preview
# --------------------------------------------------------------------------- #
def select_only(obj):
    try:
        bpy.ops.object.select_all(action='DESELECT')
    except Exception:
        for other in bpy.context.scene.objects:
            other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def export_glb(obj, filepath):
    select_only(obj)
    base = dict(filepath=filepath, export_format='GLB', use_selection=True)
    optional = dict(export_apply=True, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(**base, **optional)
    except TypeError:
        bpy.ops.export_scene.gltf(**base)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    if direction.length < 1e-6:
        return
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def add_ground(size):
    half = size * 0.5
    mesh = bpy.data.meshes.new("ground_mesh")
    mesh.from_pydata([(-half, -half, 0.0), (half, -half, 0.0),
                      (half, half, 0.0), (-half, half, 0.0)], [], [(0, 1, 2, 3)])
    mesh.validate(verbose=False)
    mesh.materials.append(make_material("ground_soil", (0.22, 0.26, 0.16),
                                        roughness=0.95, bump_scale=8.0,
                                        bump_strength=0.4))
    obj = bpy.data.objects.new("ground", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_lights():
    sun_data = bpy.data.lights.new("Sun", type='SUN')
    sun_data.energy = 3.4
    sun_data.angle = math.radians(3.0)
    sun = bpy.data.objects.new("Sun", sun_data)
    bpy.context.scene.collection.objects.link(sun)
    sun.location = (7.0, -9.0, 12.0)
    look_at(sun, (0.0, 0.0, 0.0))

    fills = [((-13.0, -10.0, 8.0), 1400.0, 6.0),
             ((13.0, -8.0, 6.0), 900.0, 5.0),
             ((0.0, 11.0, 9.0), 800.0, 6.0)]
    for index, (loc, power, size) in enumerate(fills):
        data = bpy.data.lights.new("Fill%d" % index, type='AREA')
        data.energy = power
        data.size = size
        obj = bpy.data.objects.new("Fill%d" % index, data)
        bpy.context.scene.collection.objects.link(obj)
        obj.location = loc
        look_at(obj, (0.0, 0.0, 2.0))


def setup_render(scene):
    engine_set = False
    try:
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 32
        try:
            scene.cycles.use_adaptive_sampling = True
        except Exception:
            pass
        try:
            scene.cycles.use_denoising = True
        except Exception:
            pass
        engine_set = True
    except Exception:
        engine_set = False

    if not engine_set:
        for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'):
            try:
                scene.render.engine = engine
                break
            except Exception:
                continue
        try:
            scene.eevee.taa_render_samples = 32
        except Exception:
            pass


def render_preview(objects, filepath):
    scene = bpy.context.scene
    spacing = 3.6
    count = len(objects)
    for index, obj in enumerate(objects):
        obj.location = ((index - (count - 1) * 0.5) * spacing, 0.0, 0.0)

    add_ground(40.0)
    setup_render(scene)
    add_lights()

    camera_data = bpy.data.cameras.new("PreviewCam")
    camera_data.lens = 35.0
    camera = bpy.data.objects.new("PreviewCam", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (0.0, -19.0, 7.5)
    look_at(camera, (0.0, 0.0, 2.0))
    scene.camera = camera

    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)


# --------------------------------------------------------------------------- #
# entry point
# --------------------------------------------------------------------------- #
ASSET_BUILDERS = [
    ("tree_pine", build_tree_pine),
    ("tree_acacia", build_tree_acacia),
    ("rock_boulder", build_rock_boulder),
    ("rock_cliff", build_rock_cliff),
    ("bush_fern", build_bush_fern),
    ("grass_tuft", build_grass_tuft),
]


def main():
    output_dir = os.path.abspath(OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)
    print("[nature] output directory: %s" % output_dir)

    reset_scene()

    objects = []
    for index, (name, builder_fn) in enumerate(ASSET_BUILDERS):
        rng = random.Random(1000 + index * 37)
        obj = builder_fn(rng)
        triangles = count_triangles(obj)
        path = os.path.join(output_dir, name + ".glb")
        export_glb(obj, path)
        print("[nature] %-12s tris=%-5d -> %s" % (name, triangles, path))
        objects.append(obj)

    preview_path = os.path.join(output_dir, "preview.png")
    render_preview(objects, preview_path)
    print("[nature] preview -> %s" % preview_path)
    print("[nature] done: %d assets" % len(objects))


if __name__ == "__main__":
    main()
