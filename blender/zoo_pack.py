"""Create the Minik Hayvanat Bahçesi low-poly animal pack in Blender.
Run: blender --background --python blender/zoo_pack.py
"""
import bpy
import json
import math
import os
import shutil
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
DATA_PATH = os.path.join(ROOT_DIR, "web", "src", "animals.json")
OUT_DIR = os.path.join(ROOT_DIR, "web", "public", "models", "animals")
GODOT_OUT_DIR = os.path.join(ROOT_DIR, "godot", "assets", "models", "zoo")
GODOT_DATA_DIR = os.path.join(ROOT_DIR, "godot", "data")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PREVIEW_DIR = os.path.join(HERE, "output")
BLEND_PATH = os.path.join(HERE, "output", "minik_hayvanat_bahcesi.blend")
PREVIEW_PATH = os.path.join(PREVIEW_DIR, "hayvanlar_onizleme.png")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(GODOT_OUT_DIR, exist_ok=True)
os.makedirs(GODOT_DATA_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Each creature is built from individually named, reusable low-poly meshes.
PROFILES = {
    "lion":       dict(kind="lion", body=(0.61,0.73,0.58), body_z=1.00, head=(0.36,0.36,0.38), head_pos=(0,-0.64,1.49), leg=0.55, ears="round", tail="tuft", colors=("#d9923b","#f0c875","#aa572f","#3d2b27")),
    "elephant":   dict(kind="elephant", body=(0.78,0.86,0.72), body_z=1.10, head=(0.50,0.46,0.48), head_pos=(0,-0.68,1.46), leg=0.59, ears="elephant", tail="thin", colors=("#9da4a5","#d8d1c5","#777f82","#3b3d3e")),
    "giraffe":    dict(kind="giraffe", body=(0.53,0.73,0.56), body_z=1.13, head=(0.29,0.34,0.30), head_pos=(0,-0.59,2.42), leg=0.72, neck=True, ears="round", tail="tuft", colors=("#edb84f","#f7dfa0","#b96b31","#52382a")),
    "zebra":      dict(kind="zebra", body=(0.56,0.78,0.54), body_z=1.00, head=(0.30,0.38,0.33), head_pos=(0,-0.67,1.48), leg=0.61, ears="point", tail="tuft", colors=("#f2eee2","#ffffff","#272b30","#272b30")),
    "rhino":      dict(kind="rhino", body=(0.70,0.82,0.68), body_z=1.06, head=(0.41,0.50,0.40), head_pos=(0,-0.75,1.40), leg=0.52, ears="round", tail="thin", colors=("#8d9894","#c2c4b8","#68736d","#343b38")),
    "tiger":      dict(kind="tiger", body=(0.59,0.78,0.57), body_z=1.00, head=(0.34,0.38,0.34), head_pos=(0,-0.67,1.48), leg=0.55, ears="round", tail="ring", colors=("#ed8b31","#f6ddad","#282423","#322722")),
    "monkey":     dict(kind="monkey", body=(0.45,0.55,0.54), body_z=0.98, head=(0.34,0.35,0.36), head_pos=(0,-0.52,1.55), leg=0.52, arms=True, ears="round", tail="curl", colors=("#98603d","#e7bc8d","#6d432d","#372a24")),
    "panda":      dict(kind="panda", body=(0.65,0.70,0.63), body_z=1.00, head=(0.40,0.40,0.39), head_pos=(0,-0.58,1.55), leg=0.52, ears="round", tail="short", colors=("#eee8dc","#ffffff","#25292c","#202326")),
    "gorilla":    dict(kind="gorilla", body=(0.72,0.78,0.68), body_z=1.04, head=(0.38,0.39,0.38), head_pos=(0,-0.61,1.49), leg=0.52, arms=True, ears="round", tail="none", colors=("#4c4947","#8c8276","#332f30","#242226")),
    "parrot":     dict(kind="parrot", body=(0.42,0.50,0.52), body_z=1.12, head=(0.31,0.31,0.32), head_pos=(0,-0.39,1.73), leg=0.39, legs=2, ears="none", tail="feathers", colors=("#24a678","#e9d766","#ed5a50","#263b35")),
    "polar_bear": dict(kind="polar_bear", body=(0.70,0.85,0.65), body_z=1.06, head=(0.38,0.42,0.37), head_pos=(0,-0.72,1.49), leg=0.56, ears="round", tail="short", colors=("#f0eee6","#ffffff","#d5d4cd","#353638")),
    "penguin":    dict(kind="penguin", body=(0.50,0.53,0.78), body_z=1.08, head=(0.40,0.38,0.35), head_pos=(0,-0.34,1.77), leg=0.30, legs=2, ears="none", tail="short", colors=("#313a45","#f5f1e6","#f0a53e","#262a31")),
    "arctic_fox": dict(kind="arctic_fox", body=(0.50,0.74,0.48), body_z=0.91, head=(0.31,0.36,0.30), head_pos=(0,-0.66,1.35), leg=0.46, ears="point", tail="bushy", colors=("#eee9df","#ffffff","#b9b6ae","#343638")),
    "seal":       dict(kind="seal", body=(0.56,0.92,0.43), body_z=0.63, head=(0.39,0.40,0.37), head_pos=(0,-0.72,0.96), leg=0.22, legs=2, ears="none", tail="flippers", colors=("#808f9b","#dce4e4","#637481","#30383d")),
    "reindeer":   dict(kind="reindeer", body=(0.55,0.77,0.55), body_z=1.02, head=(0.31,0.39,0.33), head_pos=(0,-0.66,1.60), leg=0.67, neck=True, ears="point", tail="short", colors=("#9a684a","#ddc49b","#f2eee4","#49372e")),
    "hippo":      dict(kind="hippo", body=(0.78,0.86,0.64), body_z=0.99, head=(0.48,0.52,0.42), head_pos=(0,-0.70,1.38), leg=0.43, ears="round", tail="short", colors=("#8c777d","#d5b6b0","#6d5861","#39343a")),
    "crocodile":  dict(kind="crocodile", body=(0.48,1.10,0.35), body_z=0.61, head=(0.40,0.66,0.25), head_pos=(0,-0.88,0.72), leg=0.24, ears="none", tail="long", colors=("#638b54","#abc176","#446e43","#303c32")),
    "flamingo":   dict(kind="flamingo", body=(0.40,0.56,0.52), body_z=1.19, head=(0.22,0.26,0.24), head_pos=(0,-0.46,2.16), leg=0.91, neck=True, legs=2, ears="none", tail="short", colors=("#ec8fb0","#ffd5df","#f1b5c4","#613542")),
    "otter":      dict(kind="otter", body=(0.46,0.82,0.42), body_z=0.77, head=(0.34,0.39,0.31), head_pos=(0,-0.67,1.06), leg=0.28, ears="round", tail="long", colors=("#8b654b","#d8bb98","#6e4d3c","#342c28")),
    "turtle":     dict(kind="turtle", body=(0.57,0.68,0.32), body_z=0.72, head=(0.28,0.34,0.28), head_pos=(0,-0.70,0.83), leg=0.24, ears="none", tail="short", colors=("#6c9b58","#a8c978","#b47a45","#344533")),
    "wolf":       dict(kind="wolf", body=(0.57,0.79,0.54), body_z=1.02, head=(0.32,0.43,0.32), head_pos=(0,-0.68,1.54), leg=0.62, ears="point", tail="bushy", colors=("#8b9296","#d8d4c9","#646e73","#303438")),
    "deer":       dict(kind="deer", body=(0.51,0.72,0.52), body_z=1.01, head=(0.28,0.36,0.31), head_pos=(0,-0.66,1.63), leg=0.70, neck=True, ears="point", tail="short", colors=("#b97a45","#ead8b8","#9b6036","#49342b")),
    "fox":        dict(kind="fox", body=(0.48,0.70,0.46), body_z=0.91, head=(0.30,0.37,0.29), head_pos=(0,-0.64,1.36), leg=0.48, ears="point", tail="bushy", colors=("#d87836","#f3e6cf","#bd522b","#382c28")),
    "brown_bear": dict(kind="brown_bear", body=(0.70,0.78,0.66), body_z=1.04, head=(0.39,0.42,0.39), head_pos=(0,-0.65,1.49), leg=0.52, ears="round", tail="short", colors=("#8d5c3d","#d2ad84","#69442f","#342923")),
    "owl":        dict(kind="owl", body=(0.52,0.49,0.67), body_z=1.13, head=(0.43,0.39,0.42), head_pos=(0,-0.31,1.70), leg=0.28, legs=2, ears="tuft", tail="short", colors=("#9a7659","#e5d6bb","#d7a849","#342a26")),
    "horse":      dict(kind="horse", body=(0.59,0.84,0.57), body_z=1.08, head=(0.30,0.40,0.34), head_pos=(0,-0.67,1.88), leg=0.73, neck=True, ears="point", tail="long", colors=("#aa7048","#e6ccb0","#6b4433","#332721")),
    "cow":         dict(kind="cow", body=(0.70,0.84,0.61), body_z=1.07, head=(0.36,0.40,0.35), head_pos=(0,-0.68,1.56), leg=0.59, ears="round", tail="tuft", colors=("#f1eee6","#ffffff","#31353b","#302c2a")),
    "sheep":       dict(kind="sheep", body=(0.64,0.76,0.61), body_z=1.02, head=(0.29,0.36,0.33), head_pos=(0,-0.63,1.47), leg=0.48, ears="round", tail="short", colors=("#eee8d9","#ffffff","#b6a79a","#453c38")),
    "goat":        dict(kind="goat", body=(0.51,0.71,0.49), body_z=0.98, head=(0.29,0.37,0.32), head_pos=(0,-0.65,1.55), leg=0.62, ears="point", tail="short", colors=("#d8c5a4","#f2e5cf","#946f4c","#44362c")),
    "rabbit":      dict(kind="rabbit", body=(0.43,0.55,0.47), body_z=0.72, head=(0.31,0.34,0.31), head_pos=(0,-0.48,1.15), leg=0.34, ears="long", tail="round", colors=("#e2d0bb","#fff7ed","#c99b81","#433a37")),
}


def srgb_to_linear(v):
    v = v / 255.0
    return v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def color(hex_value):
    h = hex_value.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i+2], 16)) for i in (0,2,4)) + (1.0,)


MATERIALS = {}
def mat(hex_value, name=None, roughness=0.78, metallic=0.0):
    key = (hex_value, name, roughness, metallic)
    if key not in MATERIALS:
        material = bpy.data.materials.new(name or f"Zoo_{hex_value.lstrip('#')}")
        material.diffuse_color = color(hex_value)
        material.use_nodes = True
        bsdf = material.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = color(hex_value)
            bsdf.inputs["Roughness"].default_value = roughness
            bsdf.inputs["Metallic"].default_value = metallic
        MATERIALS[key] = material
    return MATERIALS[key]


def world_loc(root, local):
    return (root.location.x + local[0], root.location.y + local[1], root.location.z + local[2])


def attach(root, obj, local_name, material):
    obj.name = f"{root.name}__{local_name}"
    obj.data.materials.clear()
    obj.data.materials.append(material)
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    for polygon in getattr(obj.data, "polygons", []):
        polygon.use_smooth = True
    return obj


def ellipsoid(root, name, loc, scale, material, segments=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=world_loc(root, loc))
    obj = bpy.context.object
    obj.scale = scale
    return attach(root, obj, name, material)


def cone(root, name, loc, radius, depth, material, rotation=(0,0,0), vertices=8):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=0.0, depth=depth, location=world_loc(root, loc), rotation=rotation)
    return attach(root, bpy.context.object, name, material)


def cylinder(root, name, loc, radius, depth, material, rotation=(0,0,0), vertices=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=world_loc(root, loc), rotation=rotation)
    return attach(root, bpy.context.object, name, material)


def cube(root, name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=world_loc(root, loc))
    obj = bpy.context.object
    obj.scale = scale
    if bevel:
        bevel_mod = obj.modifiers.new("Soft toy edges", "BEVEL")
        bevel_mod.width = bevel
        bevel_mod.segments = 2
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=bevel_mod.name)
    return attach(root, obj, name, material)


def segment(root, name, start, end, radius, material, radius2=None):
    a = Vector(start); b = Vector(end); delta = b - a
    middle = (a + b) * 0.5
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=radius, radius2=radius2 if radius2 is not None else radius*0.78, depth=delta.length, location=world_loc(root, middle))
    obj = bpy.context.object
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return attach(root, obj, name, material)


def add_eye_pair(root, name, head_pos, head_scale, dark_mat):
    eye_white = mat("#fffdf5", "Eye warm white", 0.35)
    pupil_mat = mat("#202328", "Eye pupil", 0.26)
    for side in (-1, 1):
        x = side * head_scale[0] * 0.58
        eye_loc = (head_pos[0]+x, head_pos[1]-head_scale[1]*0.65, head_pos[2]+head_scale[2]*0.1)
        ellipsoid(root, f"{name}_eye_{side}", eye_loc, (head_scale[0]*0.20,0.07,head_scale[2]*0.23), eye_white, 12, 8)
        ellipsoid(root, f"{name}_pupil_{side}", (eye_loc[0],eye_loc[1]-0.063,eye_loc[2]), (head_scale[0]*0.095,0.045,head_scale[2]*0.12), pupil_mat, 10, 6)
        ellipsoid(root, f"{name}_glint_{side}", (eye_loc[0]-0.025,eye_loc[1]-0.103,eye_loc[2]+0.035), (0.022,0.018,0.022), eye_white, 8, 6)


def add_ears(root, kind, head_pos, head_scale, accent):
    if kind in ("none", None): return
    for side in (-1,1):
        x = side * head_scale[0] * 0.72
        if kind == "elephant":
            ellipsoid(root, f"ear_{side}", (x,head_pos[1]+0.04,head_pos[2]+0.04), (0.30,0.11,0.36), accent, 14, 8)
        elif kind == "long":
            ear=ellipsoid(root, f"ear_{side}", (x,head_pos[1]+0.01,head_pos[2]+0.31), (0.105,0.10,0.40), accent, 14, 8)
            ear.rotation_euler[1] = side * -0.13
            ellipsoid(root, f"ear_inner_{side}", (x,head_pos[1]-0.075,head_pos[2]+0.32), (0.052,0.025,0.28), mat("#d98c91","Inner ear"), 12, 8)
        elif kind in ("point","tuft"):
            cone(root, f"ear_{side}", (x,head_pos[1]+0.02,head_pos[2]+0.22), 0.16 if kind=="point" else 0.11, 0.44 if kind=="point" else 0.30, accent, rotation=(0,0,side*0.12), vertices=7)
        else:
            ellipsoid(root, f"ear_{side}", (x,head_pos[1]+0.01,head_pos[2]+0.23), (0.15,0.13,0.16), accent, 12, 8)


def add_antlers(root, head_pos, side_color, count=3, height=0.72):
    antler = mat("#d6bd91", "Warm antler")
    for side in (-1,1):
        base=(head_pos[0]+side*0.16,head_pos[1]+0.06,head_pos[2]+0.24)
        tip=(base[0]+side*0.17,base[1]+0.02,base[2]+height)
        segment(root,f"antler_stem_{side}",base,tip,0.055,antler,0.035)
        for branch in range(count):
            z=base[2]+height*(0.28+branch*0.2)
            start=(base[0]+side*0.11,base[1],z)
            end=(start[0]+side*(0.22-branch*0.025),start[1],z+height*0.24)
            segment(root,f"antler_branch_{side}_{branch}",start,end,0.036,antler,0.018)


def add_tail(root, kind, body_z, body_len, accent, dark):
    if kind in ("none",None): return
    base=(0,body_len*0.65,body_z-0.05)
    if kind in ("long","thin","ring"):
        count=5 if kind=="ring" else 3
        last=base
        for i in range(count):
            nextp=(0,base[1]+0.22*(i+1),base[2]-0.035*(i+1))
            segment(root,f"tail_segment_{i}",last,nextp,0.095 if kind!="thin" else 0.05,accent if kind!="ring" or i%2==0 else dark)
            last=nextp
        if kind=="long": ellipsoid(root,"tail_tip",last,(0.14,0.17,0.12),dark,10,6)
    elif kind=="bushy":
        segment(root,"tail_stem",base,(0,base[1]+0.44,base[2]+0.10),0.12,accent)
        ellipsoid(root,"tail_fluff",(0,base[1]+0.65,base[2]+0.16),(0.25,0.34,0.27),accent,14,8)
        ellipsoid(root,"tail_white_tip",(0,base[1]+0.88,base[2]+0.18),(0.18,0.20,0.18),mat("#fff5e8","Tail cream"),12,8)
    elif kind=="tuft":
        segment(root,"tail_stem",base,(0,base[1]+0.38,base[2]-0.06),0.08,accent)
        ellipsoid(root,"tail_tuft",(0,base[1]+0.44,base[2]-0.07),(0.15,0.18,0.20),dark,10,7)
    elif kind=="feathers":
        for i,c in enumerate(("#f0c945","#ed5a50","#2e9b67")):
            ellipsoid(root,f"tail_feather_{i}",(0.0,base[1]+0.35+i*0.03,base[2]-0.18-i*0.04),(0.08,0.35,0.10),mat(c),12,7)
    elif kind=="flippers":
        for side in (-1,1):
            ellipsoid(root,f"rear_flipper_{side}",(side*0.20,base[1]+0.18,base[2]-0.15),(0.16,0.28,0.07),dark,12,7)
    elif kind=="round":
        ellipsoid(root,"tail_round",(0,base[1]+0.15,base[2]),(0.16,0.18,0.16),accent,12,8)
    elif kind=="short":
        ellipsoid(root,"tail_short",(0,base[1]+0.18,base[2]),(0.11,0.17,0.11),accent,10,7)
    elif kind=="curl":
        for i in range(5):
            angle=math.pi*1.3+i*math.pi*0.36
            p=(math.cos(angle)*0.22,base[1]+0.22+i*0.07,base[2]+math.sin(angle)*0.22)
            ellipsoid(root,f"tail_curl_{i}",p,(0.075,0.13,0.075),accent,10,6)


def build_animal(root, animal, profile):
    kind=profile["kind"]
    body_mat, belly_mat, accent_mat, dark_mat = [mat(c, f"{animal['id']} palette {i}") for i,c in enumerate(profile["colors"])]
    body_scale=profile["body"]; body_z=profile["body_z"]
    head_scale=profile["head"]; head_pos=profile["head_pos"]
    leg=profile["leg"]
    belly_light=belly_mat
    ellipsoid(root,"body",(0,0,body_z),body_scale,body_mat,18,12)
    ellipsoid(root,"soft_belly",(0,-body_scale[1]*0.40,body_z-body_scale[2]*0.42),(body_scale[0]*0.72,0.16,body_scale[2]*0.46),belly_light,16,10)
    if profile.get("neck"):
        neck_mid=(0,head_pos[1]*0.55, (body_z+head_pos[2])*0.53)
        neck_len=max(0.32,head_pos[2]-body_z+0.16)
        ellipsoid(root,"neck",neck_mid,(max(0.17,head_scale[0]*0.66),0.23,neck_len*0.57),body_mat,16,10)
        if kind in ("giraffe","horse"):
            ellipsoid(root,"neck_front",(0,neck_mid[1]-0.20,neck_mid[2]),(head_scale[0]*0.62,0.06,neck_len*0.43),belly_mat,12,8)
    ellipsoid(root,"head",head_pos,head_scale,body_mat,18,12)
    muzzle_scale=(head_scale[0]*0.70,head_scale[1]*0.62,head_scale[2]*0.45)
    muzzle_loc=(head_pos[0],head_pos[1]-head_scale[1]*0.72,head_pos[2]-head_scale[2]*0.22)
    if kind=="elephant":
        muzzle_scale=(0.23,0.25,0.18)
    elif kind in ("wolf","fox","arctic_fox","crocodile","horse","deer","reindeer"):
        muzzle_scale=(head_scale[0]*0.54,head_scale[1]*0.76,head_scale[2]*0.36)
    elif kind in ("hippo","cow","panda","bear","brown_bear","polar_bear"):
        muzzle_scale=(head_scale[0]*0.76,head_scale[1]*0.66,head_scale[2]*0.48)
    if kind not in ("parrot","penguin","owl","flamingo"):
        ellipsoid(root,"muzzle",muzzle_loc,muzzle_scale,belly_mat,14,9)
        ellipsoid(root,"nose",(muzzle_loc[0],muzzle_loc[1]-muzzle_scale[1]*0.88,muzzle_loc[2]+0.01),(0.085,0.055,0.06),dark_mat,10,7)
    add_eye_pair(root,"head",head_pos,head_scale,dark_mat)
    add_ears(root,profile.get("ears"),head_pos,head_scale,accent_mat)
    # Legs, with bird and seal silhouettes using two flippers/feet.
    leg_count=profile.get("legs",4)
    if leg_count==2:
        for side in (-1,1):
            x=side*0.19
            if kind in ("seal","otter"):
                ellipsoid(root,f"flipper_{side}",(x,0.42,body_z-0.27),(0.20,0.30,0.075),accent_mat,12,7)
            else:
                ellipsoid(root,f"leg_{side}",(x,0.02,leg*0.45),(0.105,0.13,leg*0.55),accent_mat,12,8)
                ellipsoid(root,f"foot_{side}",(x,-0.10,0.10),(0.16,0.22,0.10),accent_mat,12,7)
    else:
        for side in (-1,1):
            for front in (-1,1):
                x=side*body_scale[0]*0.62
                y=front*body_scale[1]*0.56
                leg_height=leg*(1.04 if kind in ("giraffe","horse","deer","reindeer","flamingo") else 1.0)
                legmat=accent_mat if kind in ("crocodile",) else body_mat
                ellipsoid(root,f"leg_{side}_{front}",(x,y,leg_height*0.48),(0.14 if leg_height<0.8 else 0.12,0.15,leg_height*0.55),legmat,12,8)
                footmat=dark_mat if kind in ("horse","deer","reindeer","cow","goat") else accent_mat
                ellipsoid(root,f"foot_{side}_{front}",(x,y-0.035,0.105),(0.15,0.20,0.105),footmat,10,7)
    add_tail(root,profile.get("tail"),body_z,body_scale[1],accent_mat,dark_mat)

    # Signature silhouettes and markings keep the 30 toy animals distinct.
    if kind=="lion":
        ellipsoid(root,"mane",(0,head_pos[1]+0.13,head_pos[2]-0.02),(head_scale[0]*1.55,0.31,head_scale[2]*1.45),accent_mat,18,10)
        ellipsoid(root,"mane_face",(0,head_pos[1]-0.18,head_pos[2]-0.03),(head_scale[0]*0.75,0.22,head_scale[2]*0.78),body_mat,16,10)
    if kind=="elephant":
        for side in (-1,1):
            ellipsoid(root,f"big_ear_{side}",(side*0.55,-0.45,1.49),(0.34,0.13,0.42),accent_mat,14,9)
            cone(root,f"tusk_{side}",(side*0.22,-1.10,1.15),0.105,0.48,belly_mat,rotation=(math.pi*0.82,0,side*0.1),vertices=9)
        # Trunk bends down gently in three rounded segments.
        ellipsoid(root,"trunk_upper",(0,-1.03,1.24),(0.19,0.21,0.43),body_mat,14,9)
        ellipsoid(root,"trunk_tip",(0,-1.12,0.91),(0.16,0.18,0.28),body_mat,14,9)
    if kind=="giraffe":
        for i in range(9):
            side=-1 if i%2==0 else 1
            y=-0.35+(i%3)*0.36
            z=0.90+(i//3)*0.22
            ellipsoid(root,f"giraffe_spot_{i}",(side*body_scale[0]*0.77,y,z),(0.12,0.15,0.12),accent_mat,8,6)
        for side in (-1,1):
            segment(root,f"ossicone_{side}",(side*0.13,head_pos[1],head_pos[2]+0.19),(side*0.18,head_pos[1],head_pos[2]+0.43),0.055,body_mat,0.045)
            ellipsoid(root,f"ossicone_tip_{side}",(side*0.18,head_pos[1],head_pos[2]+0.45),(0.09,0.08,0.08),dark_mat,10,7)
    if kind=="zebra":
        for i in range(7):
            y=-0.45+i*0.15
            for side in (-1,1):
                stripe=ellipsoid(root,f"stripe_{i}_{side}",(side*0.48,y,1.08),(0.035,0.045,0.40),dark_mat,8,6)
                stripe.rotation_euler[1]=side*0.32
    if kind=="rhino":
        cone(root,"nose_horn",(0,-1.00,1.55),0.17,0.46,belly_mat,rotation=(math.pi*0.82,0,0),vertices=8)
        cone(root,"small_horn",(0,-0.84,1.61),0.09,0.25,accent_mat,rotation=(math.pi*0.82,0,0),vertices=8)
    if kind=="tiger":
        for i in range(8):
            y=-0.48+i*0.13
            for side in (-1,1):
                stripe=ellipsoid(root,f"tiger_stripe_{i}_{side}",(side*0.49,y,1.10),(0.035,0.05,0.32),dark_mat,8,6)
                stripe.rotation_euler[1]=side*0.38
    if kind=="monkey":
        for side in (-1,1):
            ellipsoid(root,f"ear_inner_{side}",(side*0.32,-0.60,1.53),(0.10,0.06,0.12),belly_mat,10,7)
            ellipsoid(root,f"arm_{side}",(side*0.42,-0.30,0.86),(0.13,0.26,0.48),body_mat,12,8)
    if kind=="panda":
        for side in (-1,1):
            patch=ellipsoid(root,f"eye_patch_{side}",(side*0.15,head_pos[1]-0.30,head_pos[2]+0.03),(0.12,0.055,0.17),dark_mat,12,8)
            patch.rotation_euler[1]=side*0.20
    if kind=="gorilla":
        ellipsoid(root,"chest_patch",(0,-0.64,1.06),(0.43,0.12,0.42),belly_mat,14,9)
        for side in (-1,1): ellipsoid(root,f"long_arm_{side}",(side*0.55,-0.10,0.77),(0.19,0.24,0.58),body_mat,12,8)
    if kind in ("parrot","penguin","owl","flamingo"):
        for side in (-1,1):
            wing_color=accent_mat if kind in ("parrot","flamingo") else dark_mat
            wing=ellipsoid(root,f"wing_{side}",(side*body_scale[0]*0.82,-0.04,body_z),(0.19,0.20,body_scale[2]*0.60),wing_color,12,8)
            wing.rotation_euler[1]=side*0.22
    if kind=="parrot":
        cone(root,"curved_beak",(0,-0.75,1.68),0.18,0.34,accent_mat,rotation=(math.pi*0.80,0,0),vertices=7)
    if kind=="penguin":
        ellipsoid(root,"white_bib",(0,-0.39,1.06),(0.33,0.10,0.55),belly_mat,14,9)
        cone(root,"beak",(0,-0.72,1.69),0.11,0.23,accent_mat,rotation=(math.pi*0.5,0,0),vertices=7)
    if kind=="polar_bear":
        for side in (-1,1): ellipsoid(root,f"ear_inner_{side}",(side*0.28,-0.54,1.72),(0.07,0.06,0.07),accent_mat,10,7)
    if kind=="reindeer":
        add_antlers(root,head_pos,accent_mat,count=2,height=0.55)
    if kind=="hippo":
        ellipsoid(root,"wide_snout",(0,-0.98,1.25),(0.42,0.26,0.25),belly_mat,14,9)
        for side in (-1,1): ellipsoid(root,f"nostril_{side}",(side*0.18,-1.20,1.38),(0.05,0.025,0.04),dark_mat,8,6)
    if kind=="crocodile":
        ellipsoid(root,"long_jaw",(0,-1.16,0.66),(0.35,0.49,0.13),belly_mat,14,8)
        for i in range(7):
            y=-0.65+i*0.20
            cone(root,f"back_scute_{i}",(0,y,0.99),0.095,0.20,accent_mat,vertices=5)
        for side in (-1,1):
            for i in range(4): ellipsoid(root,f"side_scute_{side}_{i}",(side*0.38,-0.4+i*0.22,0.82),(0.06,0.08,0.08),dark_mat,8,6)
    if kind=="flamingo":
        # Signature S-shaped neck and long legs.
        ellipsoid(root,"s_neck_top",(0,-0.49,1.72),(0.12,0.17,0.42),body_mat,12,8)
        ellipsoid(root,"s_neck_curve",(0,-0.39,1.98),(0.12,0.16,0.30),body_mat,12,8)
        segment(root,"flamingo_beak",(0,-0.64,2.12),(0,-0.90,2.06),0.075,dark_mat,0.035)
        for side in (-1,1):
            ellipsoid(root,f"long_leg_{side}",(side*0.16,0.02,0.54),(0.055,0.06,0.54),accent_mat,10,7)
            ellipsoid(root,f"flamingo_foot_{side}",(side*0.16,-0.10,0.07),(0.10,0.19,0.06),accent_mat,10,6)
    if kind=="otter":
        ellipsoid(root,"whisker_pad_l",(-0.13,-0.90,1.05),(0.13,0.08,0.08),belly_mat,10,7)
        ellipsoid(root,"whisker_pad_r",(0.13,-0.90,1.05),(0.13,0.08,0.08),belly_mat,10,7)
        for side in (-1,1): ellipsoid(root,f"paw_{side}",(side*0.38,-0.25,0.51),(0.12,0.16,0.10),accent_mat,10,7)
    if kind=="turtle":
        shell=ellipsoid(root,"shell",(0,0.10,1.00),(0.63,0.67,0.39),accent_mat,16,10)
        for i in range(6):
            x=-0.35+(i%3)*0.35; y=-0.12+(i//3)*0.35
            ellipsoid(root,f"shell_scute_{i}",(x,y,1.33),(0.17,0.18,0.035),mat("#d6a15d","Shell golden marking"),8,6)
    if kind in ("deer","wolf","fox","arctic_fox"):
        if kind=="deer": add_antlers(root,head_pos,accent_mat,count=2,height=0.60)
        if kind in ("fox","arctic_fox"):
            for side in (-1,1):
                cone(root,f"fox_ear_{side}",(side*0.17,head_pos[1]+0.06,head_pos[2]+0.24),0.12,0.34,body_mat,rotation=(0,0,side*0.10),vertices=7)
    if kind=="owl":
        for side in (-1,1):
            ellipsoid(root,f"owl_eye_ring_{side}",(side*0.15,head_pos[1]-0.32,head_pos[2]+0.02),(0.16,0.065,0.19),belly_mat,12,8)
            ellipsoid(root,f"owl_eye_{side}",(side*0.15,head_pos[1]-0.39,head_pos[2]+0.02),(0.095,0.045,0.11),mat("#c58b35","Owl amber eye"),10,7)
        cone(root,"owl_beak",(0,-0.67,1.68),0.10,0.20,accent_mat,rotation=(math.pi*0.5,0,0),vertices=6)
    if kind=="horse":
        for i in range(6):
            ellipsoid(root,f"mane_lock_{i}",(0,-0.62+i*0.08,1.77-i*0.04),(0.14,0.10,0.17),dark_mat,10,7)
    if kind=="cow":
        for i,(x,y,z) in enumerate(((-0.40,-0.25,1.30),(0.39,0.12,1.25),(-0.32,0.36,1.25))):
            ellipsoid(root,f"cow_patch_{i}",(x,y,z),(0.16,0.13,0.15),accent_mat,9,6)
        for side in (-1,1): cone(root,f"cow_horn_{side}",(side*0.20,-0.55,1.85),0.08,0.27,belly_mat,rotation=(0,0,side*-0.55),vertices=7)
        ellipsoid(root,"udder",(0,0.20,0.58),(0.22,0.20,0.16),mat("#d88f8f","Udder pink"),12,8)
    if kind=="sheep":
        for i in range(12):
            angle=(i/12)*math.tau
            ellipsoid(root,f"wool_{i}",(math.cos(angle)*0.45,math.sin(angle)*0.62,1.04+(i%3)*0.18),(0.20,0.20,0.20),belly_mat,10,7)
        ellipsoid(root,"wool_cap",(0,-0.42,1.62),(0.22,0.20,0.14),belly_mat,10,7)
    if kind=="goat":
        add_antlers(root,head_pos,accent_mat,count=1,height=0.38)
        ellipsoid(root,"goat_beard",(0,head_pos[1]-0.04,head_pos[2]-0.26),(0.12,0.14,0.20),dark_mat,10,7)
    if kind=="rabbit":
        for side in (-1,1): ellipsoid(root,f"rabbit_back_foot_{side}",(side*0.28,0.30,0.12),(0.22,0.32,0.12),belly_mat,12,8)
    if kind=="zebra":
        for side in (-1,1):
            ellipsoid(root,f"muzzle_mark_{side}",(side*0.10,-0.91,1.39),(0.065,0.035,0.05),dark_mat,8,6)


def create_child(root):
    skin=mat("#e7b18c","Child warm skin")
    hair=mat("#49322b","Child dark curls")
    shirt=mat("#f27657","Child coral jacket")
    shorts=mat("#3e89a0","Child teal shorts")
    boot=mat("#52463d","Child boots")
    trim=mat("#f3cc66","Child bag golden trim")
    eye=mat("#25262c","Child eyes",0.28)
    # Friendly chibi child, front faces local -Y.
    ellipsoid(root,"body_hoodie",(0,0,0.98),(0.35,0.27,0.45),shirt,16,10)
    ellipsoid(root,"shorts",(0,0.03,0.62),(0.34,0.27,0.20),shorts,14,9)
    ellipsoid(root,"head",(0,-0.03,1.66),(0.37,0.32,0.39),skin,18,12)
    ellipsoid(root,"hair_cap",(0,0.02,1.93),(0.39,0.32,0.20),hair,16,10)
    for i,(x,y,z) in enumerate(((-0.27,-0.06,1.83),(-0.13,-0.22,1.98),(0.03,-0.22,2.00),(0.20,-0.14,1.95),(0.30,-0.02,1.84))):
        ellipsoid(root,f"curl_{i}",(x,y,z),(0.13,0.12,0.13),hair,10,7)
    for side in (-1,1):
        ellipsoid(root,f"eye_{side}",(side*0.13,-0.325,1.70),(0.043,0.035,0.055),eye,10,7)
        ellipsoid(root,f"cheek_{side}",(side*0.22,-0.30,1.58),(0.065,0.03,0.04),mat("#ed8f82","Child rosy cheek"),10,7)
        arm=ellipsoid(root,f"arm_{side}",(side*0.45,-0.01,1.07),(0.13,0.16,0.35),shirt,12,8)
        arm.rotation_euler[1]=side*-0.32
        ellipsoid(root,f"hand_{side}",(side*0.53,-0.13,0.85),(0.13,0.12,0.12),skin,10,7)
        ellipsoid(root,f"leg_{side}",(side*0.16,0.03,0.35),(0.13,0.15,0.26),shorts,12,8)
        ellipsoid(root,f"boot_{side}",(side*0.16,-0.08,0.12),(0.18,0.23,0.13),boot,12,8)
    # Little explorer backpack.
    cube(root,"backpack",(0,0.27,1.00),(0.34,0.17,0.38),trim,0.09)
    cube(root,"backpack_front",(0,-0.005,1.00),(0.25,0.06,0.22),mat("#d99748","Backpack pocket"),0.05)


def stage_tile(name, center, zone_index):
    colors=("#d7c897","#b9c98c","#c5d8df","#91c5b2","#a6bc91","#e2c78d")
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    tile=bpy.context.object
    tile.name=f"Display platform {name}"
    tile.scale=(2.55,2.65,0.18)
    tile.data.materials.append(mat(colors[zone_index],f"Habitat swatch {zone_index}"))
    bevel=tile.modifiers.new("Rounded platform edges","BEVEL"); bevel.width=0.12; bevel.segments=3
    bpy.context.view_layer.objects.active=tile; bpy.ops.object.modifier_apply(modifier=bevel.name)
    for p in tile.data.polygons: p.use_smooth=True
    return tile


def label_text(text, loc, size, material):
    curve=bpy.data.curves.new(f"Label {text}",type="FONT")
    curve.body=text; curve.size=size; curve.align_x="CENTER"; curve.align_y="CENTER"
    if os.path.isfile(FONT_PATH): curve.font=bpy.data.fonts.load(FONT_PATH,check_existing=True)
    obj=bpy.data.objects.new(f"Label {text}",curve)
    bpy.context.collection.objects.link(obj); obj.location=loc; obj.rotation_euler[0]=math.radians(90)
    curve.materials.append(material)
    return obj


def scene_setup():
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1800; scene.render.resolution_y=1100; scene.render.resolution_percentage=85
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=PREVIEW_PATH
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode="RGBA"
    scene.view_settings.view_transform="Standard"
    scene.world.color=(0.38,0.46,0.48)
    world=scene.world
    if world and world.use_nodes:
        bg=world.node_tree.nodes.get("Background")
        if bg: bg.inputs["Color"].default_value=(0.63,0.75,0.76,1); bg.inputs["Strength"].default_value=0.42
    bpy.ops.object.light_add(type="AREA", location=(0,-8,17))
    key=bpy.context.object; key.name="Big softbox"; key.data.energy=1350; key.data.shape="DISK"; key.data.size=12
    key.rotation_euler=(Vector((0,0,0))-key.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.light_add(type="AREA", location=(10,8,12))
    fill=bpy.context.object; fill.name="Warm fill"; fill.data.energy=550; fill.data.color=(1.0,0.82,0.62); fill.data.size=10
    fill.rotation_euler=(Vector((0,0,0))-fill.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(0,-28,18))
    camera=bpy.context.object; camera.name="Zoo asset overview camera"
    camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type="ORTHO"; camera.data.ortho_scale=21.5
    scene.camera=camera
    scene.render.image_settings.color_depth="8"
    scene.render.resolution_percentage=85
    scene.render.filepath=PREVIEW_PATH
    scene.camera.data.lens=42
    # Clean, warm studio floor for the contact preview.
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.30))
    floor=bpy.context.object; floor.name="Preview studio floor"; floor.data.materials.append(mat("#e9e4d7","Studio warm ivory"))
    floor.hide_select=True
    return scene


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        animals=json.load(f)
    assert len(animals)==30, f"Expected 30 animals, found {len(animals)}"
    assert set(a["id"] for a in animals)==set(PROFILES), "Every catalog animal needs one Blender profile"
    # Start from an empty scene.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.materials: bpy.data.materials.remove(block)
    MATERIALS.clear()
    animal_by_zone={}
    for animal in animals: animal_by_zone.setdefault(animal["zone"],[]).append(animal)
    zone_order=list(animal_by_zone)
    zone_names={"savannah":"SAVANA","jungle":"YAĞMUR ORMANI","polar":"KUTUP","wetlands":"SULAK ALAN","forest":"ORMAN","farm":"ÇİFTLİK"}
    roots=[]
    for col,zone in enumerate(zone_order):
        items=animal_by_zone[zone]
        for row,animal in enumerate(items):
            x=(col-2.5)*2.85
            y=(2-row)*3.08
            center=(x,y,-0.14)
            stage_tile(animal["id"],center,col)
            root=bpy.data.objects.new(f"Animal__{animal['id']}",None)
            bpy.context.collection.objects.link(root)
            root.location=(x,y,0)
            root.empty_display_type="SPHERE"; root.empty_display_size=0.16
            build_animal(root,animal,PROFILES[animal["id"]])
            roots.append((root,animal["id"],(x,y,0)))
            label_text(animal["name"],(x,y-1.42,0.36),0.21,mat("#293138","Label ink"))
        label_text(zone_names.get(zone,zone.upper()),((col-2.5)*2.85,7.65,2.20),0.34,mat("#355d4c","Habitat label"))
    child_root=bpy.data.objects.new("Character__minik_bakici",None)
    bpy.context.collection.objects.link(child_root)
    child_root.location=(9.45,-1.2,0)
    child_root.empty_display_type="CIRCLE"; child_root.empty_display_size=0.24
    create_child(child_root)

    scene=scene_setup()
    # Export each root independently at its own origin so the web app can load just one species.
    def export_root(root, filename):
        original=root.location.copy()
        root.location=(0,0,0)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        root.select_set(True)
        for child in root.children: child.select_set(True)
        bpy.context.view_layer.objects.active=root
        path=os.path.join(OUT_DIR,filename)
        bpy.ops.export_scene.gltf(filepath=path,export_format="GLB",use_selection=True,export_apply=True,export_animations=False,export_materials="EXPORT",export_yup=True,export_extras=True,export_cameras=False,export_lights=False)
        root.location=original
        bpy.context.view_layer.update()
        return path

    exported=[]
    for root,animal_id,original in roots:
        out=export_root(root,f"{animal_id}.glb")
        exported.append(out)
    export_root(child_root,"child.glb")
    bpy.ops.object.select_all(action="DESELECT")
    # Render the Blender asset board for a compact visual overview.
    scene.render.filepath=PREVIEW_PATH
    bpy.ops.render.render(write_still=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    manifest={"animals":[{"id":a["id"],"name":a["name"],"model":f"{a['id']}.glb"} for a in animals],"character":"child.glb","count":len(animals),"style":"stylized low-poly toy models made procedurally in Blender"}
    with open(os.path.join(OUT_DIR,"manifest.json"),"w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
    for filename in os.listdir(OUT_DIR):
        if filename.endswith(".glb"):
            shutil.copy2(os.path.join(OUT_DIR,filename),os.path.join(GODOT_OUT_DIR,filename))
    shutil.copy2(DATA_PATH,os.path.join(GODOT_DATA_DIR,"animals.json"))
    print(f"ZOO_PACK_OK: {len(exported)} animals + child, Blender {bpy.app.version_string}")
    print(f"BLEND: {BLEND_PATH}")
    print(f"PREVIEW: {PREVIEW_PATH}")
    print(f"GODOT_MODELS: {GODOT_OUT_DIR}")

if __name__=="__main__":
    main()
