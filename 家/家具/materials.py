# SPDX-License-Identifier: MIT
# Copyright (c) 2026 ConsulenteIdealistas
"""Room / furniture materials for illustration-style Blender renders.

Procedural materials only (no image textures): wood grain, fabric, wall,
rug, glass, lamp shade, leaves, metal, ceramic. Colours are linear-ish
values tuned for a soft diorama look with the Standard view transform.

Usage:
    import sys; sys.path.append('/path/to/BlenderScript/家/家具')
    from materials import room_palette, wood_material
    pal = room_palette()
    floor = pal['oak'][0]; table = pal['walnut']; sofa = pal['sofa']
"""
import bpy

def simple_material(name, color, rough=0.8, metal=0.0, alpha=1.0,
                    emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    if emit:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1:
        m.surface_render_method = 'BLENDED'
    return m

def wood_material(name, base, dark, scale=6.0, rough=0.62):
    """Procedural wood grain: wave bands distorted, ramped base/dark, bumped."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = rough
    tex = nt.nodes.new('ShaderNodeTexCoord')
    mapping = nt.nodes.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value = (1.0, scale, 1.0)
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value = 4.0
    wave.inputs['Distortion'].default_value = 6.0
    wave.inputs['Detail'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 2.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*base, 1)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.18
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(tex.outputs['Object'], mapping.inputs['Vector'])
    nt.links.new(mapping.outputs['Vector'], wave.inputs['Vector'])
    nt.links.new(wave.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(wave.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return m

# Wood species presets (base, dark) — grain direction via object coordinates
OAK = [((0.70,0.50,0.32),(0.50,0.33,0.19)), ((0.73,0.53,0.35),(0.53,0.36,0.21)),
       ((0.67,0.47,0.29),(0.47,0.30,0.17)), ((0.71,0.51,0.33),(0.51,0.34,0.20))]
WALNUT = ((0.42,0.28,0.18),(0.24,0.15,0.09))
PINE = ((0.82,0.66,0.44),(0.62,0.47,0.29))
HINOKI = ((0.85,0.72,0.54),(0.68,0.54,0.38))

def room_palette():
    """The full palette of the diorama room, as a dict of materials."""
    return {
        'wall': simple_material('wall', (0.93,0.90,0.85), 0.95),
        'wall_side': simple_material('wall_side', (0.88,0.86,0.82), 0.95),
        'oak': [wood_material(f'oak{i}', b, d, scale=5.0+i)
                for i, (b, d) in enumerate(OAK)],   # cycle per floor plank
        'walnut': wood_material('walnut', *WALNUT, scale=7.0, rough=0.55),
        'sofa': simple_material('sofa', (0.52,0.23,0.15), 0.95),
        'sofa_light': simple_material('sofa_light', (0.60,0.30,0.20), 0.95),
        'cushion': simple_material('cushion', (0.92,0.78,0.58), 0.95),
        'rug': simple_material('rug', (0.82,0.74,0.64), 1.0),
        'white': simple_material('white', (0.97,0.97,0.96), 0.6),
        'glass': simple_material('glass', (0.55,0.78,0.92), 0.15, alpha=0.55),
        'leaf': simple_material('leaf', (0.16,0.38,0.20), 0.9),
        'leaf_light': simple_material('leaf_light', (0.22,0.48,0.26), 0.9),
        'black_metal': simple_material('black_metal', (0.12,0.12,0.13), 0.5, metal=0.3),
        'lamp_shade': simple_material('lamp_shade', (1.0,0.85,0.60), 0.8,
                                      emit=(1.0,0.72,0.38), emit_strength=1.6),
        'chair_teal': simple_material('chair_teal', (0.25,0.45,0.50), 0.95),
        'chair_tan': simple_material('chair_tan', (0.72,0.52,0.30), 0.95),
        'book_blue': simple_material('book_blue', (0.25,0.45,0.62), 0.8),
    }
