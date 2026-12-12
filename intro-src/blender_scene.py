# Musichi — intro de lancement (3 s, 30 i/s, 1080x1080)
# 0.0-0.6 s : trois lumières (violet, rose, turquoise) tournent et convergent
# 0.63 s    : éclair + onde (1er coup « ta »)
# 0.7-1.6 s : les lettres de « Musichi » montent une à une, un égaliseur s'allume
# 1.87 s    : le point rose tombe et rebondit (2e coup « dum »)
# 1.9-3.0 s : les lumières deviennent l'aura de l'app, le logo respire
import bpy, math, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE, FONT = argv[0], argv[1], argv[2]
FR = [int(x) for x in argv[3].split(',')] if len(argv) > 3 else []

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]

BG = srgb('#07060a'); C1 = srgb('#5b3df5'); C2 = srgb('#ff4f8b'); C3 = srgb('#13c2c2'); AC = srgb('#ff7aa8')

# ---------- rendu
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except Exception: pass
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = 90
sc.render.resolution_x = sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100 if MODE == 'full' else 50
try: sc.eevee.taa_render_samples = 48
except Exception: pass
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes.get('Background'); bgn.inputs[0].default_value = BG; bgn.inputs[1].default_value = 1

def key(obj, path, frames_vals, interp='BEZIER', idx=-1):
    for f, v in frames_vals:
        if idx >= 0:
            getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f)
        else:
            setattr(obj, path, v); obj.keyframe_insert(path, frame=f)
    ad = obj.animation_data if hasattr(obj, 'animation_data') else None
    try:
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = interp
    except Exception: pass

def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m, e

def halo_mat(name, col, strength):
    # disque lumineux doux (faux « bloom ») : émission × dégradé sphérique, transparent
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (0, 0, 0)
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
    nt.links.new(gr.outputs['Fac'], pw.inputs[0]); nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    for a, v in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND'), ('use_transparency_overlap', True)):
        try: setattr(m, a, v)
        except Exception: pass
    return m, e

# ---------- caméra
bpy.ops.object.camera_add(location=(0, -12, 0.15), rotation=(math.radians(90), 0, 0))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 50
key(cam, 'location', [(1, Vector((0.35, -13.5, 0.4))), (90, Vector((0, -11.2, 0.12)))])

# ---------- texte « Musichi » découpé en lettres
fnt = bpy.data.fonts.load(FONT)
cu = bpy.data.curves.new('word', 'FONT'); cu.body = 'Musichi'; cu.font = fnt
cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.55; cu.extrude = 0.07; cu.bevel_depth = 0.012; cu.bevel_resolution = 3
cu.space_character = 0.98
word = bpy.data.objects.new('word', cu); sc.collection.objects.link(word)
word.rotation_euler = (math.radians(90), 0, 0); word.location = (-0.22, 0, 0.12)
bpy.context.view_layer.objects.active = word; word.select_set(True)
bpy.ops.object.convert(target='MESH')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in sc.objects if o.type == 'MESH']
mt = bpy.data.materials.new('lettre'); mt.use_nodes = True
bs = mt.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value = srgb('#f6f3f8'); bs.inputs['Roughness'].default_value = 0.32
try:
    bs.inputs['Emission Color'].default_value = srgb('#ffffff'); es = bs.inputs['Emission Strength']
except Exception:
    es = None
for p in parts:
    bpy.context.view_layer.objects.active = p
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    p.data.materials.clear(); p.data.materials.append(mt)
xs = sorted(p.location.x for p in parts); x0, x1 = xs[0], xs[-1]
right_edge = max((p.location.x + p.dimensions.x / 2) for p in parts)
for p in parts:
    t = (p.location.x - x0) / max(1e-6, x1 - x0)
    f0 = int(20 + t * 22)  # décalage gauche → droite
    home = p.location.copy()
    p.location = home + Vector((0, 0.6, -1.25)); p.rotation_euler = (math.radians(-55), 0, 0); p.scale = (0.6, 0.6, 0.6)
    p.keyframe_insert('location', frame=f0); p.keyframe_insert('rotation_euler', frame=f0); p.keyframe_insert('scale', frame=f0)
    p.location = home + Vector((0, -0.12, 0.09)); p.rotation_euler = (math.radians(6), 0, 0); p.scale = (1.04, 1.04, 1.04)
    for a in ('location', 'rotation_euler', 'scale'): p.keyframe_insert(a, frame=f0 + 9)
    p.location = home; p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
    for a in ('location', 'rotation_euler', 'scale'): p.keyframe_insert(a, frame=f0 + 16)
    # invisible avant son entrée
    p.hide_render = True; p.keyframe_insert('hide_render', frame=1); p.keyframe_insert('hide_render', frame=f0 - 1)
    p.hide_render = False; p.keyframe_insert('hide_render', frame=f0)
if es is not None:
    for f, v in ((1, 0.0), (52, 0.0), (58, 0.9), (70, 0.18), (90, 0.25)):
        es.default_value = v; es.keyframe_insert('default_value', frame=f)

# ---------- le point rose (2e coup, image 56)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, segments=48, ring_count=24, location=(right_edge + 0.05, -0.05, -0.44))
dot = bpy.context.object; bpy.ops.object.shade_smooth()
dm, de = emis('point', AC, 6.0); dot.data.materials.append(dm)
home = dot.location.copy()
dot.location = home + Vector((0, 0, 3.6)); dot.keyframe_insert('location', frame=44)
dot.location = home; dot.keyframe_insert('location', frame=56)
dot.location = home + Vector((0, 0, 0.32)); dot.keyframe_insert('location', frame=61)
dot.location = home; dot.keyframe_insert('location', frame=66)
for f, s in ((55, (1, 1, 1)), (56, (1.35, 1.35, 0.62)), (59, (0.92, 0.92, 1.12)), (66, (1.12, 1.12, 0.9)), (70, (1, 1, 1))):
    dot.scale = s; dot.keyframe_insert('scale', frame=f)
dot.hide_render = True; dot.keyframe_insert('hide_render', frame=1); dot.keyframe_insert('hide_render', frame=43)
dot.hide_render = False; dot.keyframe_insert('hide_render', frame=44)
for f, v in ((44, 6.0), (56, 22.0), (64, 7.0), (90, 8.0)):
    de.inputs[1].default_value = v; de.inputs[1].keyframe_insert('default_value', frame=f)

def billboard(name, mat, size, parent=None, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=(math.radians(90), 0, 0))
    b = bpy.context.object; b.name = name; b.data.materials.append(mat)
    if parent: b.parent = parent; b.location = (0, 0.05, 0); b.rotation_euler = (0, 0, 0) if False else (math.radians(90), 0, 0)
    return b

hm, he = halo_mat('halo_point', AC, 3.0); hp = billboard('halo_point', hm, 1.6, loc=(0, 0, 0))
hp.parent = dot; hp.location = (0, 0.25, 0)
for f, v in ((44, 0.0), (55, 0.4), (56, 5.0), (68, 1.2), (90, 1.4)):
    he.inputs[1].default_value = v; he.inputs[1].keyframe_insert('default_value', frame=f)

# ---------- trois lumières (orbes) : spirale → convergence → aura
orbs = []
for i, (col, ang) in enumerate(((C1, 0.0), (C2, 2.094), (C3, 4.189))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, segments=32, ring_count=16)
    o = bpy.context.object; bpy.ops.object.shade_smooth(); m, e = emis(f'orbe{i}', col, 14.0); o.data.materials.append(m)
    hmat, hem = halo_mat(f'halo{i}', col, 4.0)
    bpy.ops.mesh.primitive_plane_add(size=2.6, rotation=(math.radians(90), 0, 0)); h = bpy.context.object
    h.data.materials.append(hmat); h.parent = o; h.location = (0, 0.3, 0)
    ld = bpy.data.lights.new(f'l{i}', 'POINT'); ld.color = col[:3]; ld.energy = 600; ld.shadow_soft_size = 0.4
    lo = bpy.data.objects.new(f'l{i}', ld); sc.collection.objects.link(lo); lo.parent = o
    # spirale (images 1-19)
    for f in range(1, 20, 2):
        t = (f - 1) / 18.0; r = 5.2 * (1 - t) ** 1.6 + 0.05; a = ang + t * 4.2
        o.location = (r * math.cos(a), 1.2 - 0.4 * t, r * math.sin(a) * 0.75); o.keyframe_insert('location', frame=f)
    # après l'éclair : partent derrière le texte et deviennent l'aura
    aura = [(-3.4, 4.5, 2.2), (3.6, 4.5, 0.9), (-1.0, 4.5, -2.9)][i]
    o.location = aura; o.keyframe_insert('location', frame=40)
    o.location = (aura[0] * 1.06, 4.5, aura[2] * 1.06); o.keyframe_insert('location', frame=90)
    for f, s in ((1, 1.0), (19, 0.6), (21, 1.0), (40, 5.0), (90, 5.6)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    for f, v in ((1, 10.0), (18, 18.0), (22, 6.0), (40, 0.6), (90, 0.5)):
        e.inputs[1].default_value = v; e.inputs[1].keyframe_insert('default_value', frame=f)
    for f, v in ((1, 3.0), (18, 6.0), (24, 1.4), (40, 0.55), (90, 0.5)):
        hem.inputs[1].default_value = v; hem.inputs[1].keyframe_insert('default_value', frame=f)
    for f, v in ((1, 250), (18, 900), (24, 400), (40, 180), (90, 160)):
        ld.energy = v; ld.keyframe_insert('energy', frame=f)
    orbs.append(o)

# ---------- éclair + onde (1er coup, image 19)
fm, fe = halo_mat('flash', srgb('#ffffff'), 0.0)
bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0, 1.0, 0.1), rotation=(math.radians(90), 0, 0)); fl = bpy.context.object; fl.data.materials.append(fm)
for f, v in ((17, 0.0), (19, 9.0), (23, 2.0), (30, 0.0)):
    fe.inputs[1].default_value = v; fe.inputs[1].keyframe_insert('default_value', frame=f)
for f, s in ((17, 0.4), (19, 1.0), (30, 3.2)):
    fl.scale = (s, s, s); fl.keyframe_insert('scale', frame=f)
rm, re_ = emis('onde', AC, 0.0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.012, location=(0, 0.9, 0.1), rotation=(math.radians(90), 0, 0))
ring = bpy.context.object; ring.data.materials.append(rm)
for f, s in ((19, 0.2), (36, 4.2)):
    ring.scale = (s, s, s); ring.keyframe_insert('scale', frame=f)
for f, v in ((18, 0.0), (19, 14.0), (36, 0.0)):
    re_.inputs[1].default_value = v; re_.inputs[1].keyframe_insert('default_value', frame=f)

# ---------- égaliseur sous le mot (rappel de l'icône)
bm, be = emis('barres', srgb('#f6f3f8'), 0.0)
N = 23; random.seed(4)
for i in range(N):
    x = (i - (N - 1) / 2) * 0.2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0.1, -1.05)); b = bpy.context.object
    b.scale = (0.06, 0.06, 0.02); b.data.materials.append(bm)
    bev = b.modifiers.new('b', 'BEVEL'); bev.width = 0.025; bev.segments = 4
    d = abs(i - (N - 1) / 2) / ((N - 1) / 2)
    f0 = 19 + int(d * 8)
    b.keyframe_insert('scale', frame=f0)
    for k, f in enumerate(range(f0 + 3, 78, 4)):
        h = (0.05 + 0.5 * random.random() * (1 - d * 0.6)) * (1 - max(0, (f - 56) / 22))
        b.scale = (0.06, 0.06, max(0.02, h)); b.keyframe_insert('scale', frame=f)
    b.scale = (0.06, 0.06, 0.02); b.keyframe_insert('scale', frame=82)
for f, v in ((18, 0.0), (21, 2.2), (56, 1.4), (80, 0.0)):
    be.inputs[1].default_value = v; be.inputs[1].keyframe_insert('default_value', frame=f)

# ---------- lumière de face douce pour lire les lettres
kd = bpy.data.lights.new('key', 'AREA'); kd.energy = 0; kd.size = 6; ko = bpy.data.objects.new('key', kd)
ko.location = (0, -5, 2.5); ko.rotation_euler = (math.radians(62), 0, 0); sc.collection.objects.link(ko)
for f, v in ((1, 0), (24, 0), (40, 260), (90, 300)):
    kd.energy = v; kd.keyframe_insert('energy', frame=f)

# ---------- bloom par le compositeur si disponible (sinon les halos suffisent)
glare = 'non'
try:
    tree = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
    try:
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = tree.nodes.new('NodeGroupOutput')
    except Exception:
        out = tree.nodes.new('CompositorNodeComposite')
    rl = tree.nodes.new('CompositorNodeRLayers'); g = tree.nodes.new('CompositorNodeGlare')
    for a, v in (('glare_type', 'BLOOM'), ('quality', 'HIGH'), ('threshold', 0.8), ('size', 8), ('mix', 0.0)):
        try: setattr(g, a, v)
        except Exception: pass
    for n, v in (('Threshold', 0.8), ('Strength', 0.9), ('Size', 0.75), ('Type', 'Bloom'), ('Quality', 'High')):
        try: g.inputs[n].default_value = v
        except Exception: pass
    tree.links.new(rl.outputs['Image'], g.inputs[0]); tree.links.new(g.outputs[0], out.inputs[0])
    try: sc.compositing_node_group = tree
    except Exception:
        sc.use_nodes = True; sc.node_tree.nodes.clear()
        raise
    glare = 'oui'
except Exception as ex:
    glare = 'non: ' + str(ex)[:80]
print('GLARE', glare)

# ---------- sortie
if MODE == 'full':
    sc.render.filepath = OUT
    isf = sc.render.image_settings
    try: isf.media_type = 'VIDEO'
    except Exception: pass
    isf.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
    sc.render.ffmpeg.audio_codec = 'NONE'
    bpy.ops.render.render(animation=True)
else:
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    for f in FR:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'f{f:03d}.jpg'); bpy.ops.render.render(write_still=True)
print('DONE')
