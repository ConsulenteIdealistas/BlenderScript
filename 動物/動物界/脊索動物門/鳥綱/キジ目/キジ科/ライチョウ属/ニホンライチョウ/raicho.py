# 動物 / 鳥綱 / キジ目 / キジ科 / ライチョウ属: ニホンライチョウ
#
# プリミティブの組み合わせで作るライチョウ（実物寄り版）。
# 前方は -Y 側（大気/影/sun_shadow.py と同じ約束）。
#
# 使い方: Blender の Scripting で実行するか、--python で渡す。
# create_ptarmigan(plumage="summer") で夏羽（繁殖期のオス）、"winter" で冬羽。
#
# 実物の要点（夏羽オス）:
#   頭〜胸は栗色、背は灰褐色の斑、腹と翼は白、尾は黒で先端が白く縁どられる。
#   目の上に赤い肉冠（櫛状）、くちばしは短く黒い、脚は羽毛に覆われて白い。
# 冬羽: 尾と目・くちばし以外は全身白、肉冠は小さい。
# 体は水平に近く、頭は小さめ、首は短い。
#
# 設計方針（2026-12-26、写真2枚と照合して決定）:
#   完全再現は狙わない。似せようとして破綻させるより、特徴だけを
#   捉えて抽象化し、「これなら自分でも作れる」水準の単純さに保つ。
#   質感は羽毛の細部ではなく、光沢（sheen）と陰影で持たせる。
#   捉える特徴は次の4つだけ:
#     1. 丸く底重いシルエット。頭は体と融け、首の境目はない
#     2. 顔の黒い帯（目を通る過眼線）と小さな黒いくちばし
#     3. 赤い肉冠は一点の差し色
#     4. 羽色は大づかみな面で: 夏=栗色の頭+斑の背+白い腹、
#        換羽中=白地に黒い大斑、冬=白一色

import bpy
import math


def _material(name, color, roughness=0.9, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if sheen:
        # 羽毛の柔らかい光沢。細部ではなく光で質感を持たせる
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.55
        bsdf.inputs["Sheen Tint"].default_value = (1.0, 1.0, 1.0, 1.0)
    return mat


def _noise_material(name, stops, scale=9.0, detail=5.0):
    """ノイズ → カラーランプの斑模様マテリアル。stops は (位置, RGB) の列。"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Sheen Weight"].default_value = 0.5
    bsdf.inputs["Sheen Roughness"].default_value = 0.55
    bsdf.inputs["Sheen Tint"].default_value = (1.0, 1.0, 1.0, 1.0)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.85

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = stops[0][0]
    ramp.color_ramp.elements[0].color = (*stops[0][1], 1.0)
    ramp.color_ramp.elements[1].position = stops[-1][0]
    ramp.color_ramp.elements[1].color = (*stops[-1][1], 1.0)
    for pos, rgb in stops[1:-1]:
        el = ramp.color_ramp.elements.new(pos)
        el.color = (*rgb, 1.0)

    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def _sphere(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.5, segments=48, ring_count=32, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rot
    _smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def _cone(name, loc, rotation, radius1, radius2, depth, mat):
    bpy.ops.mesh.primitive_cone_add(
        radius1=radius1, radius2=radius2, depth=depth,
        location=loc, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    _smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def _cylinder(name, loc, radius, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    _smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def create_ptarmigan(plumage="summer", name="raicho"):
    """ライチョウを1羽作る。plumage は "summer"（繁殖期オス）/ "winter"。"""
    winter = (plumage == "winter")

    white_mat = _material(f"{name}_white", (0.95, 0.95, 0.94), sheen=0.6)
    black_mat = _material(f"{name}_black", (0.02, 0.02, 0.02), roughness=0.5)
    comb_mat = _material(f"{name}_comb", (0.72, 0.07, 0.04), roughness=0.5)

    if winter:
        body_mat = back_mat = head_mat = white_mat
        wing_mat = white_mat
    elif plumage == "molting":
        # 換羽中: 白地に黒い大斑（面で捉えるのでノイズは大きく、境界は鋭く）
        patch_mat = _noise_material(f"{name}_patch", [
            (0.42, (0.93, 0.93, 0.92)),
            (0.52, (0.05, 0.05, 0.05)),
        ], scale=3.0, detail=2.0)
        body_mat = back_mat = head_mat = patch_mat
        wing_mat = patch_mat
    else:
        # 背: 灰褐色の細かい斑 / 頭〜胸: 栗色（繁殖期オスの特徴）
        back_mat = _noise_material(f"{name}_back", [
            (0.2, (0.16, 0.12, 0.09)),
            (0.5, (0.38, 0.30, 0.22)),
            (0.8, (0.62, 0.55, 0.44)),
        ], scale=11.0)
        head_mat = _noise_material(f"{name}_chestnut", [
            (0.2, (0.15, 0.065, 0.028)),
            (0.65, (0.30, 0.13, 0.05)),
            (0.95, (0.43, 0.22, 0.10)),
        ], scale=6.0)
        body_mat = back_mat
        wing_mat = white_mat

    parts = []

    # 体（丸く底重い）・腹は白。頭は体に融け、首の境目は作らない
    parts.append(_sphere(f"{name}_body", (0, 0.10, 0.54),
                         (0.84, 1.28, 0.78), body_mat, rot=(-0.06, 0, 0)))
    parts.append(_sphere(f"{name}_belly", (0, -0.10, 0.40),
                         (0.62, 0.84, 0.52), white_mat))
    parts.append(_sphere(f"{name}_head", (0, -0.60, 0.82),
                         (0.35, 0.39, 0.33), head_mat))

    # くちばし（短く、わずかに下向き）
    parts.append(_cone(f"{name}_beak", (0, -0.845, 0.79),
                       (math.pi / 2 + 0.28, 0, 0), 0.024, 0.0, 0.09,
                       black_mat))

    # 顔の特徴は「目の周りの黒（過眼線）＋小さな目」。
    # 帯を突き出すと破綻するので、頭の表面に沿う左右2枚のパッチで作る
    for side, sx in (("L", -1), ("R", 1)):
        parts.append(_sphere(f"{name}_lore_{side}",
                             (sx * 0.118, -0.775, 0.862),
                             (0.062, 0.032, 0.028), black_mat,
                             rot=(0, sx * 0.5, 0)))
        parts.append(_sphere(f"{name}_eye_{side}",
                             (sx * 0.140, -0.775, 0.868),
                             (0.025, 0.025, 0.025), black_mat))
        if winter:
            continue  # 冬羽の写真個体に肉冠は見えないので付けない
        n_bumps = 2
        for i in range(n_bumps):
            t = i / (n_bumps - 1)            # 0: 前 → 1: 後ろ
            size = 0.042
            parts.append(_sphere(
                f"{name}_comb_{side}_{i}",
                (sx * 0.108, -0.795 + 0.05 * t, 0.912 + 0.008 * math.sin(t * math.pi)),
                (size * 0.55, size, size * 0.8), comb_mat))

    # 翼（折りたたみ、白。体側に沿わせて後ろへ流す。
    # 夏羽は翼の上部に背と同色の雨覆がかかる）
    for side, sx in (("L", -1), ("R", 1)):
        parts.append(_sphere(f"{name}_wing_{side}",
                             (sx * 0.40, 0.14, 0.58),
                             (0.13, 0.95, 0.40), wing_mat,
                             rot=(-0.35, sx * 0.06, 0)))
        if not winter:
            parts.append(_sphere(f"{name}_covert_{side}",
                                 (sx * 0.405, 0.10, 0.76),
                                 (0.135, 0.80, 0.20), back_mat,
                                 rot=(-0.35, sx * 0.06, 0)))

    # 尾（黒、先端は白い縁）。白帯を黒の後ろに少しだけ覗かせる
    parts.append(_sphere(f"{name}_tail_tip", (0, 0.755, 0.735),
                         (0.345, 0.13, 0.10), white_mat, rot=(0.38, 0, 0)))
    parts.append(_sphere(f"{name}_tail", (0, 0.66, 0.70),
                         (0.35, 0.64, 0.095), black_mat, rot=(0.38, 0, 0)))

    # 羽毛に覆われた脚と足（趾は前3本＋後ろ1本、白い羽毛）
    for side, sx in (("L", -1), ("R", 1)):
        parts.append(_cylinder(f"{name}_leg_{side}",
                               (sx * 0.15, -0.02, 0.13),
                               0.038, 0.22, white_mat))
        for j, ang in enumerate((-0.5, 0.0, 0.5)):
            parts.append(_sphere(
                f"{name}_toe_{side}_{j}",
                (sx * 0.15 + 0.085 * math.sin(ang),
                 -0.02 - 0.10 * math.cos(ang), 0.022),
                (0.030, 0.105, 0.022), white_mat, rot=(0, 0, ang)))
        parts.append(_sphere(f"{name}_toe_{side}_back",
                             (sx * 0.15, 0.075, 0.022),
                             (0.026, 0.07, 0.02), white_mat))

    return parts


if __name__ == "__main__":
    create_ptarmigan("summer")
