# 大気 / 影: 太陽の向きで陰影をつける
# ERFA の考え方に沿い、太陽の方位角と高度角から光の向きを決める。
# 使い方: Blender の Scripting で実行するか、--python で渡す。
# set_sun(azimuth_deg=..., elevation_deg=...) で向きを変えられる。

import bpy
import math
from mathutils import Vector


def set_sun(azimuth_deg=-38.0, elevation_deg=52.0, energy=4.5, angle_deg=2.0, name="sun"):
    """方位角と高度角から太陽光を作る。影は Cycles / Eevee のどちらでも落ちる。

    azimuth_deg: 太陽の方位。0 で正面（-Y 側）から、負で左寄り。
    elevation_deg: 太陽の高さ。大きいほど影は短くなる。
    angle_deg: 太陽の見かけの大きさ。大きいほど影の縁が柔らかくなる。
    """
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    data.angle = math.radians(angle_deg)
    sun = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(sun)
    az = math.radians(azimuth_deg)
    el = math.radians(elevation_deg)
    # 太陽の位置する方向（光はこの向きから原点へ向かう）
    direction = Vector((
        math.sin(az) * math.cos(el),
        -math.cos(az) * math.cos(el),
        math.sin(el),
    ))
    sun.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    return sun


if __name__ == "__main__":
    set_sun()
