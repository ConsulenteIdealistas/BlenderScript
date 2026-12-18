# SPDX-License-Identifier: MIT
# Copyright (c) 2026 ConsulenteIdealistas
"""Reusable gradient-light effects for Blender PR images (ConsulenteIdealistas).

Shapes: radial disc (circle), sphere glow, fan/cone (e.g. warm air from an AC).
All share one grammar: smooth colour gradient + alpha fading, emission mixed
with transparency, no hard edges and no stream lines.

Usage inside a Blender script:
    import sys; sys.path.append('/path/to/BlenderScript')  # folder containing this file
    from gradient_effects import radial_disc, sphere_glow, fan_cone
    radial_disc('cold_corner', (-1.6, 1.34, 0.075), 1.22,
                [(0.0,(0.05,0.25,0.95)), (0.62,(0.35,0.70,1.0)), (1.0,(0.75,0.92,1.0))])
    fan_cone('warm_air', (2.25,1.98,1.80), (1.45,0.15,0.55), radius=0.95, depth=2.35,
             stops=[(0.0,(1.0,0.55,0.08)), (1.0,(0.95,0.12,0.05))])
Colour stops are (position 0..1, (r,g,b)); position 0 is the centre/apex side
for discs and spheres, and the far end for fans (generated Z).
"""
import bpy
from mathutils import Vector

def _gradient_material(name, stops, alpha_stops, strength, fresnel=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    mix = nt.nodes.new('ShaderNodeMixShader')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    emit = nt.nodes.new('ShaderNodeEmission'); emit.inputs['Strength'].default_value = strength
    tex = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = stops[0][0]
    ramp.color_ramp.elements[0].color = (*stops[0][1], 1)
    ramp.color_ramp.elements[1].position = stops[-1][0]
    ramp.color_ramp.elements[1].color = (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = ramp.color_ramp.elements.new(pos); e.color = (*col, 1)
    aramp = nt.nodes.new('ShaderNodeValToRGB')
    aramp.color_ramp.elements[0].position = alpha_stops[0][0]
    a0 = alpha_stops[0][1]; aramp.color_ramp.elements[0].color = (a0, a0, a0, 1)
    aramp.color_ramp.elements[1].position = alpha_stops[-1][0]
    a1 = alpha_stops[-1][1]; aramp.color_ramp.elements[1].color = (a1, a1, a1, 1)
    for pos, a in alpha_stops[1:-1]:
        e = aramp.color_ramp.elements.new(pos); e.color = (a, a, a, 1)
    nt.links.new(tex.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(ramp.outputs['Color'], emit.inputs['Color'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(emit.outputs['Emission'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    return m, nt, sep, ramp, aramp, mix

def _radial_factor(nt, sep, power=1.0):
    """Distance from generated-coords centre (0.5,0.5), scaled to 0..1 at edge."""
    def mathnode(op, b=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        if b is not None: n.inputs[1].default_value = b
        return n
    dx = mathnode('SUBTRACT', 0.5); dy = mathnode('SUBTRACT', 0.5)
    dx2 = mathnode('MULTIPLY'); dy2 = mathnode('MULTIPLY')
    add = mathnode('ADD'); sqrt = mathnode('SQRT'); scale = mathnode('MULTIPLY', 2.0)
    nt.links.new(sep.outputs['X'], dx.inputs[0]); nt.links.new(sep.outputs['Y'], dy.inputs[0])
    for src, dst in [(dx, dx2), (dy, dy2)]:
        nt.links.new(src.outputs['Value'], dst.inputs[0])
        nt.links.new(src.outputs['Value'], dst.inputs[1])
    nt.links.new(dx2.outputs['Value'], add.inputs[0])
    nt.links.new(dy2.outputs['Value'], add.inputs[1])
    nt.links.new(add.outputs['Value'], sqrt.inputs[0])
    nt.links.new(sqrt.outputs['Value'], scale.inputs[0])
    if power != 1.0:
        pw = mathnode('POWER', power)
        nt.links.new(scale.outputs['Value'], pw.inputs[0])
        return pw.outputs['Value']
    return scale.outputs['Value']

def radial_disc(name, location, radius, stops, strength=3.0,
                alpha_stops=((0.0, 0.95), (1.0, 0.0)), ellipse=(1.0, 1.0),
                rotation_z=0.0, power=1.0):
    """Flat circle/ellipse of light: centre colour -> edge colour, fading out.
    ellipse=(sx, sy) stretches it; rotation_z orients the long axis;
    power>1 keeps the centre colour longer then falls off fast,
    power<1 spreads the gradient wider and softer."""
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=radius,
                                      fill_type='NGON', location=location)
    o = bpy.context.object; o.name = name
    o.scale = (ellipse[0], ellipse[1], 1.0); o.rotation_euler.z = rotation_z
    m, nt, sep, ramp, aramp, mix = _gradient_material(name, stops, alpha_stops, strength)
    f = _radial_factor(nt, sep, power)
    nt.links.new(f, ramp.inputs['Fac']); nt.links.new(f, aramp.inputs['Fac'])
    nt.links.new(aramp.outputs['Color'], mix.inputs['Fac'])
    o.data.materials.append(m); o.visible_shadow = False
    return o

def sphere_glow(name, location, scale, stops, strength=1.0,
                alpha_stops=((0.0, 0.85), (1.0, 0.85))):
    """Soft glowing sphere; fresnel fades the silhouette edge."""
    bpy.ops.mesh.primitive_uv_sphere_add(location=location)
    o = bpy.context.object; o.name = name; o.scale = scale
    m, nt, sep, ramp, aramp, mix = _gradient_material(name, stops, alpha_stops, strength)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    fres = nt.nodes.new('ShaderNodeFresnel'); fres.inputs['IOR'].default_value = 1.12
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = alpha_stops[0][1]
    nt.links.new(fres.outputs['Fac'], inv.inputs[1])
    nt.links.new(inv.outputs['Value'], mul.inputs[0])
    nt.links.new(mul.outputs['Value'], mix.inputs['Fac'])
    o.data.materials.append(m); o.visible_shadow = False
    bpy.ops.object.shade_smooth()
    return o

def fan_cone(name, start, end, radius, depth, stops, strength=1.3, squash=0.55,
             width=1.35, apex_radius=0.10):
    """Fan/cone of light from start toward end (e.g. warm air from an AC).
    Generated Z: 0 at the wide far end, 1 at the apex near the source.
    Layer 2-3 cones with smaller radius/depth and higher strength for depth."""
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=radius,
                                    radius2=apex_radius, depth=depth)
    o = bpy.context.object; o.name = name
    start, end = Vector(start), Vector(end)
    direction = (end - start).normalized()
    o.location = start + direction * (depth / 2)
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(direction).to_euler()
    o.scale = (width, squash, 1.0)
    m, nt, sep, ramp, aramp, mix = _gradient_material(
        name, stops, ((0.0, 0.0), (0.85, 0.55)), strength)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(sep.outputs['Z'], aramp.inputs['Fac'])
    fres = nt.nodes.new('ShaderNodeFresnel'); fres.inputs['IOR'].default_value = 1.15
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(fres.outputs['Fac'], inv.inputs[1])
    nt.links.new(aramp.outputs['Color'], mul.inputs[0])
    nt.links.new(inv.outputs['Value'], mul.inputs[1])
    nt.links.new(mul.outputs['Value'], mix.inputs['Fac'])
    o.data.materials.append(m); o.visible_shadow = False
    bpy.ops.object.shade_smooth()
    return o

# Colour presets: swap stops to re-theme the same shape
#   cold  deep blue -> blue -> pale blue      warm  orange -> red
#   heat  yellow -> orange -> red (hotter)    cool  teal -> blue (airflow)
#   dawn  pink -> orange (morning light)      mono  white -> grey (neutral glow)
HEAT_STOPS = [(0.0, (1.0, 0.85, 0.25)), (0.55, (1.0, 0.45, 0.08)), (1.0, (0.90, 0.10, 0.05))]
COOL_STOPS = [(0.0, (0.10, 0.75, 0.85)), (1.0, (0.10, 0.35, 0.95))]
DAWN_STOPS = [(0.0, (1.0, 0.65, 0.55)), (1.0, (1.0, 0.45, 0.15))]

# Presets matching the approved X image style
COLD_STOPS = [(0.0, (0.05, 0.25, 0.95)), (0.62, (0.35, 0.70, 1.0)), (1.0, (0.75, 0.92, 1.0))]
WARM_STOPS = [(0.0, (1.0, 0.55, 0.08)), (1.0, (0.95, 0.12, 0.05))]
