import bpy, bmesh, math, random
from mathutils import Vector
D = math.radians
random.seed(7)

# ---------- clean slate
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.node_groups):
    for b in list(coll):
        if b.users == 0: coll.remove(b)
sc = bpy.context.scene

def link(ob): sc.collection.objects.link(ob); return ob

def lathe(name, prof, steps=160):
    """prof: list of (r, z) from axis to axis; closed by spinning."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0, z)) for r, z in prof]
    edges = [bm.edges.new((verts[i], verts[i+1])) for i in range(len(verts)-1)]
    bmesh.ops.spin(bm, geom=verts+edges, axis=(0, 0, 1), cent=(0, 0, 0), angle=D(360), steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    return ob

def arc(cx, cz, r, a0, a1, n):
    return [(cx + r*math.cos(D(a0 + (a1-a0)*i/n)), cz + r*math.sin(D(a0 + (a1-a0)*i/n))) for i in range(n+1)]

def lerp_pts(p0, p1, n):
    return [(p0[0]+(p1[0]-p0[0])*i/n, p0[1]+(p1[1]-p0[1])*i/n) for i in range(1, n)]

# ---------- tumbler (metres): Ø ~8.4cm, h 9.3cm, heavy base
outer_bot = [(0, 0)] + lerp_pts((0, 0), (0.0375, 0), 6) + arc(0.0375, 0.0025, 0.0025, -90, 0, 6)[0:]
outer_wall = lerp_pts((0.040, 0.0025), (0.0422, 0.0915), 30)
rim = arc(0.04095, 0.0915, 0.00125, 0, 180, 10)
inner_wall = lerp_pts((0.0397, 0.0915), (0.0379, 0.0175), 30)
inner_bot = arc(0.0349, 0.0175, 0.003, 0, -90, 6) + lerp_pts((0.0349, 0.0145), (0, 0.0145), 6) + [(0, 0.0145)]
glass_prof = outer_bot + [(0.040, 0.0025)] + outer_wall + [(0.0422, 0.0915)] + rim + [(0.0397, 0.0915)] + inner_wall + [(0.0379, 0.0175)] + inner_bot
tumbler = lathe("Tumbler", glass_prof)

# inner wall radius at height z
def r_in(z): return 0.0379 + (0.0397-0.0379)*(z-0.0175)/(0.0915-0.0175)
LIQ = 0.052
ov = 0.0003  # overlap into glass so the interface reads as glass->liquid
liq_prof = [(0, 0.0142)] + lerp_pts((0, 0.0142), (0.0349, 0.0142), 5) + arc(0.0349, 0.0175, 0.0033, -90, 0, 5)[1:] \
    + [(r_in(z)+ov, z) for z in [0.0175 + (LIQ-0.0175)*i/14 for i in range(1, 14)]] \
    + [(r_in(LIQ)+ov, LIQ+0.0012), (r_in(LIQ)-0.002, LIQ+0.0003), (r_in(LIQ)-0.006, LIQ)] \
    + lerp_pts((r_in(LIQ)-0.006, LIQ), (0, LIQ), 6) + [(0, LIQ)]
liquid = lathe("Whiskey", liq_prof)

# ice sphere resting on the glass floor, slightly off-centre
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.0265, location=(0.004, -0.003, 0.0145+0.0265+0.0004))
ice = bpy.context.object; ice.name = "IceSphere"; bpy.ops.object.shade_smooth()
# carve the sphere out of the liquid
cut = ice.copy(); cut.data = ice.data.copy(); link(cut); cut.name = "IceCutter"; cut.scale = (0.995,)*3
cut.hide_render = True; cut.hide_viewport = True
bm_ = liquid.modifiers.new("IceCut", 'BOOLEAN'); bm_.operation = 'DIFFERENCE'; bm_.object = cut; bm_.solver = 'EXACT'

# decanter in background (out of focus)
dec_prof = [(0, 0)] + lerp_pts((0, 0), (0.07, 0), 5) + arc(0.07, 0.01, 0.01, -90, 0, 5) \
    + [(0.082, 0.05), (0.083, 0.11), (0.078, 0.15), (0.06, 0.18), (0.035, 0.20), (0.022, 0.215), (0.02, 0.25), (0.024, 0.258), (0.02, 0.262),
       (0.017, 0.258), (0.016, 0.215), (0.03, 0.198), (0.055, 0.177), (0.073, 0.148), (0.077, 0.11), (0.076, 0.05), (0.066, 0.018), (0, 0.016)]
decanter = lathe("Decanter", dec_prof, 96)
decanter.location = (-0.20, 0.36, 0)
dec_liq = lathe("DecanterWhiskey", [(0, 0.017), (0.066, 0.019), (0.0765, 0.05), (0.0768, 0.10), (0, 0.10)], 96)
dec_liq.location = decanter.location
stopper = lathe("Stopper", [(0, 0.255), (0.015, 0.255), (0.015, 0.27), (0.03, 0.29), (0.032, 0.31), (0.02, 0.335), (0, 0.338)], 64)
stopper.location = decanter.location

# marble slab
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.15, -0.02))
slab = bpy.context.object; slab.name = "MarbleSlab"; slab.scale = (1.6, 1.0, 0.04)
bev = slab.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.004; bev.segments = 4
bpy.ops.object.transform_apply(scale=True)

# ---------- materials
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]

m_glass, nt, b = mat("CrystalGlass")
b.inputs['Base Color'].default_value = (1, 1, 1, 1)
b.inputs['Transmission Weight'].default_value = 1.0
b.inputs['Roughness'].default_value = 0.0
b.inputs['IOR'].default_value = 1.52
tumbler.data.materials.append(m_glass); decanter.data.materials.append(m_glass); stopper.data.materials.append(m_glass)

m_wh, nt, b = mat("Whiskey")
b.inputs['Base Color'].default_value = (1, 1, 1, 1)
b.inputs['Transmission Weight'].default_value = 1.0
b.inputs['Roughness'].default_value = 0.0
b.inputs['IOR'].default_value = 1.36
va = nt.nodes.new("ShaderNodeVolumeAbsorption")
va.inputs['Color'].default_value = (0.93, 0.75, 0.29, 1); va.inputs['Density'].default_value = 60
nt.links.new(va.outputs[0], nt.nodes["Material Output"].inputs['Volume'])
liquid.data.materials.append(m_wh); dec_liq.data.materials.append(m_wh)

m_ice, nt, b = mat("Ice")
b.inputs['Transmission Weight'].default_value = 1.0
b.inputs['Roughness'].default_value = 0.04
b.inputs['IOR'].default_value = 1.31
n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = 180; n.inputs['Detail'].default_value = 6
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs['Strength'].default_value = 0.06
nt.links.new(n.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs[0], b.inputs['Normal'])
vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs['Density'].default_value = 0.6; vs.inputs['Anisotropy'].default_value = 0.6
nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs['Volume'])
ice.data.materials.append(m_ice)

m_mar, nt, b = mat("NeroMarquina")
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs['Scale'].default_value = (3, 3, 3); mp.inputs['Rotation'].default_value = (0, 0, D(28))
nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
warp = nt.nodes.new("ShaderNodeTexNoise"); warp.inputs['Scale'].default_value = 2.2; warp.inputs['Detail'].default_value = 12; warp.inputs['Roughness'].default_value = 0.62
nt.links.new(mp.outputs[0], warp.inputs['Vector'])
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'VECTOR'; mix.inputs['Factor'].default_value = 0.55
nt.links.new(mp.outputs[0], mix.inputs[4]); nt.links.new(warp.outputs['Color'], mix.inputs[5])
wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs['Scale'].default_value = 2.8; wave.inputs['Distortion'].default_value = 5.5
wave.inputs['Detail'].default_value = 10; wave.inputs['Detail Roughness'].default_value = 0.7
nt.links.new(mix.outputs[1], wave.inputs['Vector'])
vein = nt.nodes.new("ShaderNodeValToRGB")
vein.color_ramp.elements[0].position = 0.955; vein.color_ramp.elements[0].color = (0.010, 0.010, 0.011, 1)
vein.color_ramp.elements[1].position = 0.995; vein.color_ramp.elements[1].color = (0.24, 0.23, 0.215, 1)
vein.color_ramp.interpolation = 'EASE'
nt.links.new(wave.outputs['Fac'], vein.inputs[0])
fine = nt.nodes.new("ShaderNodeTexNoise"); fine.inputs['Scale'].default_value = 60; fine.inputs['Detail'].default_value = 8
nt.links.new(mp.outputs[0], fine.inputs['Vector'])
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = 'RGBA'; mixc.blend_type = 'MULTIPLY'; mixc.inputs['Factor'].default_value = 0.35
nt.links.new(vein.outputs[0], mixc.inputs[6]); nt.links.new(fine.outputs['Color'], mixc.inputs[7])
nt.links.new(mixc.outputs[2], b.inputs['Base Color'])
rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs['To Min'].default_value = 0.08; rr.inputs['To Max'].default_value = 0.22
nt.links.new(fine.outputs['Fac'], rr.inputs[0]); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
b.inputs['Coat Weight'].default_value = 0.4; b.inputs['Coat Roughness'].default_value = 0.03
slab.data.materials.append(m_mar)


# ---------- condensation droplets (geometry nodes on the tumbler's outer wall)
m_wat, nt, b = mat("Water")
b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.0; b.inputs['IOR'].default_value = 1.33
cond = link(bpy.data.objects.new("Condensation", bpy.data.meshes.new("Condensation")))
gm = cond.modifiers.new("Droplets", 'NODES')
g = bpy.data.node_groups.new("Condensation", 'GeometryNodeTree'); gm.node_group = g
g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = g.nodes; Lk = g.links.new
out = N.new("NodeGroupOutput")
oi_ = N.new("GeometryNodeObjectInfo"); oi_.inputs['Object'].default_value = tumbler; oi_.transform_space = 'RELATIVE'
pos = N.new("GeometryNodeInputPosition"); sep = N.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sep.inputs[0])
cmb = N.new("ShaderNodeCombineXYZ"); Lk(sep.outputs[0], cmb.inputs[0]); Lk(sep.outputs[1], cmb.inputs[1])
ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; Lk(cmb.outputs[0], ln.inputs[0])
c1 = N.new("FunctionNodeCompare"); c1.data_type = 'FLOAT'; c1.operation = 'GREATER_THAN'; Lk(ln.outputs['Value'], c1.inputs[0]); c1.inputs[1].default_value = 0.0401
c2 = N.new("FunctionNodeCompare"); c2.data_type = 'FLOAT'; c2.operation = 'LESS_THAN'; Lk(sep.outputs[2], c2.inputs[0]); c2.inputs[1].default_value = 0.056
c3 = N.new("FunctionNodeCompare"); c3.data_type = 'FLOAT'; c3.operation = 'GREATER_THAN'; Lk(sep.outputs[2], c3.inputs[0]); c3.inputs[1].default_value = 0.005
a1 = N.new("FunctionNodeBooleanMath"); a1.operation = 'AND'; Lk(c1.outputs[0], a1.inputs[0]); Lk(c2.outputs[0], a1.inputs[1])
a2 = N.new("FunctionNodeBooleanMath"); a2.operation = 'AND'; Lk(a1.outputs[0], a2.inputs[0]); Lk(c3.outputs[0], a2.inputs[1])
nz = N.new("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 3
c4 = N.new("FunctionNodeCompare"); c4.data_type = 'FLOAT'; c4.operation = 'GREATER_THAN'; Lk(nz.outputs['Fac'], c4.inputs[0]); c4.inputs[1].default_value = 0.47
a3 = N.new("FunctionNodeBooleanMath"); a3.operation = 'AND'; Lk(a2.outputs[0], a3.inputs[0]); Lk(c4.outputs[0], a3.inputs[1])
dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.inputs['Density'].default_value = 90000; dist.inputs['Seed'].default_value = 3
Lk(oi_.outputs['Geometry'], dist.inputs['Mesh']); Lk(a3.outputs[0], dist.inputs['Selection'])
ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs['Radius'].default_value = 0.001; ico.inputs['Subdivisions'].default_value = 3
rv = N.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT'
[i for i in rv.inputs if i.name == 'Min' and i.type == 'VALUE'][0].default_value = 0.25
[i for i in rv.inputs if i.name == 'Max' and i.type == 'VALUE'][0].default_value = 1.15
rvo = [o for o in rv.outputs if o.type == 'VALUE'][0]
pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; Lk(rvo, pw.inputs[0]); pw.inputs[1].default_value = 2.2
half = N.new("ShaderNodeMath"); half.operation = 'MULTIPLY'; Lk(pw.outputs[0], half.inputs[0]); half.inputs[1].default_value = 0.42
sc3 = N.new("ShaderNodeCombineXYZ"); Lk(pw.outputs[0], sc3.inputs[0]); Lk(pw.outputs[0], sc3.inputs[1]); Lk(half.outputs[0], sc3.inputs[2])
inst = N.new("GeometryNodeInstanceOnPoints")
Lk(dist.outputs['Points'], inst.inputs['Points']); Lk(ico.outputs['Mesh'], inst.inputs['Instance'])
Lk(dist.outputs['Rotation'], inst.inputs['Rotation']); Lk(sc3.outputs[0], inst.inputs['Scale'])
smat = N.new("GeometryNodeSetMaterial"); smat.inputs['Material'].default_value = m_wat
ssm = N.new("GeometryNodeSetShadeSmooth")
real = N.new("GeometryNodeRealizeInstances")
Lk(inst.outputs[0], real.inputs[0]); Lk(real.outputs[0], ssm.inputs[0]); Lk(ssm.outputs[0], smat.inputs[0]); Lk(smat.outputs[0], out.inputs[0])
cond.data.materials.append(m_wat)

# ---------- backdrop + bokeh lights
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3.2, 0.6), rotation=(D(90), 0, 0))
back = bpy.context.object; back.name = "Backdrop"; back.scale = (8, 3, 1)
m_bk, nt, b = mat("Backdrop"); b.inputs['Base Color'].default_value = (0.012, 0.009, 0.007, 1); b.inputs['Roughness'].default_value = 0.9
back.data.materials.append(m_bk)
m_bo = bpy.data.materials.new("BokehGlow"); m_bo.use_nodes = True; nt = m_bo.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission"); oi = nt.nodes.new("ShaderNodeObjectInfo"); cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (1.0, 0.32, 0.05, 1); cr.color_ramp.elements[1].color = (1.0, 0.6, 0.2, 1)
nt.links.new(oi.outputs['Random'], cr.inputs[0]); nt.links.new(cr.outputs[0], em.inputs['Color'])
em.inputs['Strength'].default_value = 7
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs['Surface'])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.012, location=(0, 0, 0))
proto = bpy.context.object; proto.data.materials.append(m_bo); proto.name = "Bokeh_0"
for i in range(34):
    o = proto.copy(); link(o); o.name = f"Bokeh_{i+1}"
    o.location = (random.uniform(-1.9, 1.6), random.uniform(2.4, 3.1), random.uniform(0.0, 0.9))
    o.scale = (random.uniform(0.35, 0.9),)*3
    o.visible_shadow = False; o.visible_glossy = True
proto.visible_shadow = False; proto.location = (0.9, 2.2, 0.3)

# ---------- camera
cd = bpy.data.cameras.new("Camera"); cam = link(bpy.data.objects.new("Camera", cd)); sc.camera = cam
cd.lens = 85; cd.sensor_width = 36
cam.location = (0.20, -0.78, 0.14)
aim = link(bpy.data.objects.new("CamAim", None)); aim.location = (-0.045, 0.05, 0.06)
tr = cam.constraints.new('TRACK_TO'); tr.target = aim
cd.dof.use_dof = True; cd.dof.focus_object = ice; cd.dof.aperture_fstop = 2.8; cd.dof.aperture_blades = 7; cd.dof.aperture_rotation = D(12)

# ---------- lights
def area(name, loc, rot, size, energy, color, shape='RECTANGLE', sy=None):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.color = color; L.shape = shape; L.size = size
    if sy: L.size_y = sy
    o = link(bpy.data.objects.new(name, L)); o.location = loc; o.rotation_euler = rot; return o
key = area("KeyBackRim", (0.35, 0.55, 0.32), (0, 0, 0), 0.5, 55, (1.0, 0.86, 0.7), sy=0.9)
t = key.constraints.new('TRACK_TO'); t.target = tumbler
strip = area("StripLeft", (-0.38, -0.05, 0.22), (0, 0, 0), 0.06, 14, (0.9, 0.95, 1.0), sy=0.7)
t = strip.constraints.new('TRACK_TO'); t.target = tumbler
fill = area("FillFront", (0.15, -0.9, 0.35), (0, 0, 0), 1.2, 6, (1.0, 0.95, 0.9))
t = fill.constraints.new('TRACK_TO'); t.target = tumbler
# glowing card behind glass -> lights the whiskey from behind
card = area("GlowCard", (-0.05, 0.20, 0.030), (0, 0, 0), 0.07, 2.2, (1.0, 0.72, 0.42), sy=0.022)
tc_ = card.constraints.new('TRACK_TO'); tc_.target = cam
card.visible_glossy = False
card.visible_camera = False

# black flags for crisp glass edge lines
m_flag, nt, b = mat("Flag"); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 1
for nm, x in (("FlagL", -0.16), ("FlagR", 0.15)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 0.08, 0.1), rotation=(D(90), 0, D(90)))
    f = bpy.context.object; f.name = nm; f.scale = (0.25, 0.3, 1); f.data.materials.append(m_flag); f.visible_camera = False
# world: very dark warm
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.01, 0.008, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# ---------- render
sc.render.engine = 'CYCLES'
cy = sc.cycles
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    cy.device = 'GPU'
except Exception as e: print("GPU setup:", e)
cy.samples = 256; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01
cy.use_denoising = True
cy.max_bounces = 24; cy.transmission_bounces = 24; cy.glossy_bounces = 12; cy.volume_bounces = 4; cy.transparent_max_bounces = 24
cy.caustics_reflective = True; cy.caustics_refractive = True; cy.blur_glossy = 1.0
cy.sample_clamp_indirect = 8
sc.render.resolution_x = 1920; sc.render.resolution_y = 1080
sc.view_settings.view_transform = 'AgX'
looks = [i.identifier for i in sc.view_settings.bl_rna.properties['look'].enum_items]
sc.view_settings.look = next((l for l in looks if 'Medium High' in l), 'None')
sc.render.film_transparent = False

# show camera view in the user's viewport
for area_ in bpy.context.screen.areas:
    if area_.type == 'VIEW_3D':
        area_.spaces[0].region_3d.view_perspective = 'CAMERA'
        area_.spaces[0].shading.type = 'MATERIAL'
print("built:", len(bpy.data.objects), "objects")
