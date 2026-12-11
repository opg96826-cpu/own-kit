# Blender stage, part 1: render setup, toon materials, ink outlines, geometry helpers.
# The 3D world is built from simple shapes in three.js Y-up coordinates (under ROOT) so the camera plan from the browser
# drops straight in. Characters stay 2D cards; everything else is real 3D.
# Run (after build.py):  blender -b -P scene.py -- --data data --out frames --frames 0-449 [--engine EEVEE|CYCLES|WORKBENCH] [--scale 1.0] [--samples 16] [--resume]
#              demo:     blender -b -P scene.py -- --demo --out demo        (no browser export needed: renders 3 stills of the example set)
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
DATA = os.path.abspath(arg('--data', 'out')); OUT = os.path.abspath(arg('--out', 'frames'))
ENGINE = arg('--engine', 'EEVEE'); SCALE = float(arg('--scale', '1')); SAMPLES = int(arg('--samples', '16'))
spec = arg('--frames', '0-449'); FR = []
for part in spec.split(','):
    if '-' in part: a, b = map(int, part.split('-')); FR += list(range(a, b + 1))
    else: FR.append(int(part))
RESUME = '--resume' in argv
INKX = float(arg('--ink', '2.6'))
os.makedirs(OUT, exist_ok=True)
DEMO = '--demo' in argv
FRAMES = [] if DEMO else json.load(open(os.path.join(DATA, 'frames.json')))
ASPECT = arg('--aspect', '9:16')   # 9:16 Shorts or 16:9 longform

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = (int(1080 * SCALE), int(1920 * SCALE)) if ASPECT == '9:16' else (int(1920 * SCALE), int(1080 * SCALE))
S.render.fps = 30
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0.45
if ENGINE == 'WORKBENCH':   # fast motion proxy for the QA gate only
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'TEXTURE'
    S.display.render_aa = 'OFF'
elif ENGINE == 'CYCLES':
    S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'CUDA'; pref.get_devices()
        for d in pref.devices: d.use = True
        S.cycles.device = 'GPU' if any(d.type != 'CPU' for d in pref.devices) else 'CPU'
    except Exception: S.cycles.device = 'CPU'
else:
    S.render.engine = 'BLENDER_EEVEE'
    ee = S.eevee
    for k, v in [('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', True), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_gtao', True)]:
        try: setattr(ee, k, v)
        except Exception: pass
    try: ee.ray_tracing_options.resolution_scale = '2'
    except Exception: pass

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)   # sRGB -> linear

# ---------------- world light ----------------
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True
bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = hexc('#c9b8b0'); bg.inputs[1].default_value = 0.5

# ---------------- materials ----------------
MATS = {}
def mat_toon(col, rough=0.62, spec=0.18, emit=None, emit_s=0.0):
    key = ('t', col, rough, spec, emit, emit_s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = emit_s
    MATS[key] = m; return m
def mat_emit(col, s=3.0):
    key = ('e', col, s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('e_' + col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0]); MATS[key] = m; return m
IMGS = {}
def img(path):
    if path not in IMGS: IMGS[path] = bpy.data.images.load(path, check_existing=True)
    return IMGS[path]
def mat_tex(name, rep=(1, 1), alpha=False, unlit=False, rough=0.62):
    key = ('x', name, rep, alpha, unlit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('x_' + name); m.use_nodes = True; nt = m.node_tree
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p): return mat_toon('#d9a32e' if name == 'coin' else '#8fbf6a' if name == 'bill' else '#e9e1d2')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p)
    if rep != (1, 1):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if unlit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.12
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    MATS[key] = m; return m
def mat_fade(col, emit=False):
    m = bpy.data.materials.new('f_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = 0.8
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = 1.2
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
def set_alpha(m, a): m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = max(0.0, min(1.0, a))
# ink outline (inverted hull): dark where the hull faces away from us, invisible where it faces us
INK = bpy.data.materials.new('ink'); INK.use_nodes = True; nt = INK.node_tree; nt.nodes.clear()
_o = nt.nodes.new('ShaderNodeOutputMaterial'); _e = nt.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value = hexc('#1c1410'); _e.inputs[1].default_value = 1.0
_t = nt.nodes.new('ShaderNodeBsdfTransparent'); _g = nt.nodes.new('ShaderNodeNewGeometry'); _mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(_g.outputs['Backfacing'], _mx.inputs[0]); nt.links.new(_e.outputs[0], _mx.inputs[1]); nt.links.new(_t.outputs[0], _mx.inputs[2]); nt.links.new(_mx.outputs[0], _o.inputs[0])
try: INK.surface_render_method = 'DITHERED'
except Exception: pass
INK.use_backface_culling = False
try: INK.use_backface_culling_shadow = True
except Exception: pass

# ---------------- geometry (built in three.js Y-up coordinates under a root rotated +90 deg on X) ----------------
ROOT = bpy.data.objects.new('ROOT', None); S.collection.objects.link(ROOT); ROOT.rotation_euler = (math.pi / 2, 0, 0)
def grp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); S.collection.objects.link(e); e.parent = parent or ROOT; e.rotation_mode = 'ZYX'; e.location = loc; e.rotation_euler = rot; return e
def bm_rotx(bm, ang): bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'))
def g_box(w, h, d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); return bm
def g_cyl(rt, rb, h, seg=20, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=rb, radius2=rt, depth=h, calc_uvs=True); bm_rotx(bm, -math.pi / 2); return bm
def g_sphere(r, u=16, v=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, calc_uvs=True); return bm
def g_plane(w, h):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    return bm
def g_circle(r, seg=48):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); c = bm.verts.new((0, 0, 0)); ring = [bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)) for a in [i / seg * 2 * math.pi for i in range(seg)]]
    for i in range(seg):
        f = bm.faces.new([c, ring[i], ring[(i + 1) % seg]])
        for l in f.loops: x, y, _ = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm
def g_ring(ri, ro, seg=32):
    bm = bmesh.new(); A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg): bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
    return bm
def g_torus(R, r, tseg=32, rseg=8, arc=2 * math.pi):
    bm = bmesh.new(); closed = arc >= 2 * math.pi - 1e-6; n = tseg if closed else tseg + 1; rows = []
    for i in range(n):
        a = i / tseg * arc; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi; row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg): bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
    return bm
def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h); bm_rotx(bm, -math.pi / 2); return bm
def g_octa(r):
    bm = bmesh.new(); P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]; v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]: bm.faces.new([v[a], v[b], v[c]])
    return bm
def g_tube(pts, r, seg=8):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(j / seg * 6.283) + n2 * math.sin(j / seg * 6.283)) * r) for j in range(seg)])
    for i in range(len(rings) - 1):
        for j in range(seg): bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
    return bm
MESHES = {}
def obj(name, bm, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, ink=0.012, share=None, smooth=False, shadow=True):
    if share and share in MESHES: me = MESHES[share]
    else:
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if smooth:
            for p in me.polygons: p.use_smooth = True
        for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
        if ink: me.materials.append(INK)
        if share: MESHES[share] = me
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent or ROOT; o.rotation_mode = 'ZYX'; o.location = loc; o.rotation_euler = rot
    if ink:
        md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = ink * INKX; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
        md.material_offset = len(me.materials) - 1
    if not shadow:
        try: o.visible_shadow = False
        except Exception: pass
    return o
def mesh_from(bm, name='tmp'): return bm
R = random.Random(11).random
P2 = math.pi / 2


# Own-kit part a2: PBR materials from Poly Haven textures, HDRI world, GLB import.
# Joined after a_lib.py (arg(), hexc(), MATS, grp(), obj(), g_* builders available).
# Assets dir: --assets <dir> on the Blender command line, else own-kit/assets next to this file.
import glob as _glob

def _assets_dir():
    d = arg('--assets', '')
    if d:
        return os.path.abspath(d)
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() and __file__ else ''
    for cand in (os.path.join(here, 'assets'),
                 '/home/hatch/workspace/ricks-clips-style/own-kit/assets'):
        if os.path.isdir(cand):
            return cand
    return '/home/hatch/workspace/ricks-clips-style/own-kit/assets'
ASSETS = _assets_dir()

def _find_tex(slug, kind):
    """Find a Poly Haven texture file: kind in ('diff','nor','rough','disp','ao').
    Layouts: textures/{slug}/{slug}_{kind}_2k.jpg (per-slug dir) or flat
    textures/{slug}_{kind}_2k.jpg."""
    cands = [
        os.path.join(ASSETS, 'textures', slug, slug + '_' + kind + '_2k.jpg'),
        os.path.join(ASSETS, 'textures', slug, slug + '_' + kind + '_2k.exr'),
        os.path.join(ASSETS, 'textures', slug + '_' + kind + '_2k.jpg'),
        os.path.join(ASSETS, 'textures', slug + '_' + kind + '_2k.exr'),
        os.path.join(ASSETS, 'textures', slug + '_' + kind + '_1k.jpg'),
        os.path.join(ASSETS, 'textures', slug + '_' + kind + '_1k.exr'),
    ]
    for p in cands:
        if os.path.exists(p):
            return p
    d = os.path.join(ASSETS, 'textures', slug)
    for p in [os.path.join(d, f'*{kind}*'), os.path.join(ASSETS, 'textures', f'{slug}*{kind}*')]:
        hits = sorted(_glob.glob(p))
        if hits:
            return hits[0]
    return None

def mat_pbr(slug, uv_scale=1.0, metallic=0.0, rough_mul=1.0, tint=None):
    """Principled PBR material from Poly Haven texture maps (albedo + normal + roughness).
    Falls back to a flat toon colour if the texture is missing (never crashes the build)."""
    key = ('pbr', slug, uv_scale, metallic, rough_mul, tint)
    if key in MATS:
        return MATS[key]
    diff = _find_tex(slug, 'diff')
    if not diff:
        m = mat_toon(tint or '#8a7a68', 0.8)
        MATS[key] = m
        return m
    m = bpy.data.materials.new('pbr_' + slug)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(diff, check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    if uv_scale != 1.0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs['UV'], mp.inputs[0])
        nt.links.new(mp.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    if tint:
        b.inputs['Base Color'].default_value = hexc(tint)
    b.inputs['Metallic'].default_value = metallic
    nor = _find_tex(slug, 'nor')
    if nor:
        ntex = nt.nodes.new('ShaderNodeTexImage')
        ntex.image = bpy.data.images.load(nor, check_existing=True)
        ntex.image.colorspace_settings.name = 'Non-Color'
        if uv_scale != 1.0:
            nt.links.new(mp.outputs[0], ntex.inputs[0])
        else:
            tc2 = nt.nodes.new('ShaderNodeTexCoord')
            nt.links.new(tc2.outputs['UV'], ntex.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(ntex.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    rgh = _find_tex(slug, 'rough')
    if rgh:
        rtex = nt.nodes.new('ShaderNodeTexImage')
        rtex.image = bpy.data.images.load(rgh, check_existing=True)
        rtex.image.colorspace_settings.name = 'Non-Color'
        if uv_scale != 1.0:
            nt.links.new(mp.outputs[0], rtex.inputs[0])
        else:
            tc3 = nt.nodes.new('ShaderNodeTexCoord')
            nt.links.new(tc3.outputs['UV'], rtex.inputs[0])
        rm = nt.nodes.new('ShaderNodeMath')
        rm.operation = 'MULTIPLY'
        rm.inputs[1].default_value = rough_mul
        nt.links.new(rtex.outputs['Color'], rm.inputs[0])
        nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.75 * rough_mul
    MATS[key] = m
    return m

def set_hdri(path, strength=1.0, rotation_z=0.0):
    """Replace the world background with an HDRI (equirectangular)."""
    if not path or not os.path.exists(path):
        return False
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'Linear Rec.709'
    nt = W.node_tree
    bg = nt.nodes['Background']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.texture_mapping = 'EQUIRECT'
    if rotation_z:
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0, 0, rotation_z)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(tc.outputs['Generated'], mp.inputs[0])
        nt.links.new(mp.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return True

def import_glb(slug, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, name=None):
    """Import a Poly Haven model (.glb or .gltf + .bin) under parent.
    Returns the top object (or None)."""
    md = os.path.join(ASSETS, 'models', slug)
    p = None
    for cand in [os.path.join(md, slug + '.glb'),
                 os.path.join(md, slug + '_2k.gltf'),
                 os.path.join(md, slug + '.gltf')]:
        if os.path.exists(cand):
            p = cand
            break
    if p is None:
        hits = sorted(_glob.glob(os.path.join(md, '*.glb'))) + sorted(_glob.glob(os.path.join(md, '*.gltf')))
        p = hits[0] if hits else None
    if not p or not os.path.exists(p):
        print('WARN glb missing:', slug)
        return None
    before = set(S.collection.objects)
    try:
        bpy.ops.import_scene.gltf(filepath=p)
    except Exception as e:
        print('WARN glb import failed:', slug, e)
        return None
    new = [o for o in S.collection.objects if o not in before]
    if not new:
        return None
    top = None
    for o in new:
        if o.parent is None:
            top = o
            break
    top = top or new[0]
    top.parent = parent
    top.location = loc
    top.rotation_euler = rot
    top.scale = (scale, scale, scale)
    if name:
        top.name = name
    return top

# Blender stage, part 2: reusable props (rooms, lamps, desks, shelves, books, rounded boxes, a cartoon car).
DARKW = mat_toon('#2a1d16')
def sign_mat(name, lines, bg, fg, w=1024, h=320, border='#f0c75a'):
    # signs are generated by the exporter (tex/<name>.png); fall back to a solid colour
    p = os.path.join(DATA, 'tex', name + '.png')
    return mat_tex(name, unlit=True) if os.path.exists(p) else mat_toon(bg)
def room(parent, w, d, h, wallmat, floormat, ceilcol='#3a2a2a', ink_trim='#e0b04a'):
    obj('fl', g_plane(w, d), floormat, (0, 0, 0), (-P2, 0, 0), parent, ink=0)
    obj('wb', g_plane(w, h), wallmat, (0, h / 2, -d / 2), (0, 0, 0), parent, ink=0)
    obj('wl', g_plane(d, h), wallmat, (-w / 2, h / 2, 0), (0, P2, 0), parent, ink=0)
    obj('wr', g_plane(d, h), wallmat, (w / 2, h / 2, 0), (0, -P2, 0), parent, ink=0)
    obj('NOCEIL', g_plane(w, d), mat_toon(ceilcol), (0, h, 0), (P2, 0, 0), parent, ink=0)
    obj('bb', g_box(w, 0.18, 0.06), mat_toon(ink_trim), (0, 0.09, -d / 2 + 0.03), parent=parent, ink=0.006)
def lamp(parent, x, y, z, energy=80, col=(1.0, 0.88, 0.7), r=0.3):
    L = bpy.data.lights.new('pl', 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    lo = bpy.data.objects.new('pl', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = (x, y, z); return lo
def desk(parent, x, z, col='#8a5a34', w=1.0, d=0.6, h=0.72):
    g = grp('desk', (x, 0, z), parent=parent); obj('top', g_box(w, 0.05, d), mat_toon(col), (0, h, 0), parent=g, ink=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_box(0.05, h, 0.05), mat_toon('#4a3020'), (sx * (w / 2 - 0.05), h / 2, sz * (d / 2 - 0.05)), parent=g, ink=0.004)
    return g
def books(parent, x, y, z, n=8, w=0.9):
    cols = ['#b8282b', '#2a4f9c', '#2fa35a', '#e0b04a', '#8a3fd1', '#c98a3a', '#1f6f73']
    for i in range(n): hgt = 0.22 + (i * 37 % 9) / 60; obj('bk', g_box(w / n * 0.9, hgt, 0.18), mat_toon(cols[i % len(cols)]), (x - w / 2 + (i + 0.5) * w / n, y + hgt / 2, z), parent=parent, ink=0.004)
def shelf(parent, x, z, ry=0.0, rows=4, w=1.4):
    g = grp('shelf', (x, 0, z), (0, ry, 0), parent); obj('frame', g_box(w, 2.2, 0.32), mat_toon('#5a3420'), (0, 1.1, -0.04), parent=g, ink=0.01)
    for r in range(rows): obj('board', g_box(w - 0.08, 0.04, 0.3), mat_toon('#8a5a34'), (0, 0.3 + r * 0.5, 0.0), parent=g, ink=0); books(g, 0, 0.32 + r * 0.5, 0.02, 7 + r, w - 0.2)
    return g

# ---- rounded / tapered boxes for the car and props ----
def g_rbox(w, h, d, r=0.05, seg=3, top_x=1.0, top_z=1.0, top_dz=0.0):
    bm = g_box(w, h, d)
    for v in bm.verts:
        if v.co.y > 0: v.co.x *= top_x; v.co.z = v.co.z * top_z + top_dz
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return bm
def tire(parent, loc, R_=0.34, white=True):
    w = grp('wheel', loc, parent=parent)
    obj('tyre', g_torus(R_ - 0.1, 0.11, 28, 10), mat_toon('#1a1418', 0.8), (0, 0, 0), (0, P2, 0), w, ink=0.008, smooth=True)
    if white: obj('ww', g_torus(R_ - 0.13, 0.035, 28, 6), mat_toon('#f6f3ee'), (0.075, 0, 0), (0, P2, 0), w, ink=0)
    obj('hub', g_cyl(R_ - 0.17, R_ - 0.17, 0.16, 20), mat_toon('#e8edf2', 0.15, 0.95), (0, 0, 0), (0, 0, P2), w, ink=0.004)
    obj('hubs', g_box(0.18, 0.04, 0.03), mat_toon('#d8282f'), (0.085, 0, 0), parent=w, ink=0)   # makes the spin visible
    return w
def make_car(parent, body='#3fc1c9', roof='#f6efe0', loc=(0, 0, 0), ry=0.0):
    car = grp('car', loc, (0, ry, 0), parent)
    B_ = mat_toon(body, 0.28, 0.55); RF = mat_toon(roof, 0.3, 0.4); CH = mat_toon('#eef3f8', 0.12, 0.95); GL = mat_toon('#9fd6f5', 0.08, 0.6, '#9fd6f5', 0.25)
    obj('body', g_rbox(1.9, 0.55, 4.7, 0.16, 4), B_, (0, 0.6, 0), parent=car, ink=0.016)
    obj('belt', g_rbox(1.94, 0.06, 4.5, 0.02, 2), CH, (0, 0.74, 0), parent=car, ink=0)
    obj('cabin', g_rbox(1.66, 0.5, 2.2, 0.08, 3, 0.9, 0.72), GL, (0, 1.1, -0.25), parent=car, ink=0.012)
    obj('roof', g_rbox(1.56, 0.08, 1.72, 0.04, 2), RF, (0, 1.37, -0.25), parent=car, ink=0.01)
    for sx in (-1, 1):
        obj('pillar', g_box(0.06, 0.48, 0.1), RF, (sx * 0.74, 1.1, -0.27), (0.0, 0, 0), car, ink=0.004)
        obj('fin', g_rbox(0.16, 0.34, 1.2, 0.05, 2, 0.6, 0.6, -0.25), B_, (sx * 0.84, 0.92, -1.75), parent=car, ink=0.008)
        obj('tail', g_sphere(0.07, 10, 8), mat_emit('#ff3a3a', 4), (sx * 0.84, 0.95, -2.37), parent=car, ink=0.003)
        obj('hlr', g_torus(0.11, 0.025, 20, 6), CH, (sx * 0.66, 0.7, 2.36), parent=car, ink=0)
        obj('hl', g_sphere(0.1, 12, 10), mat_emit('#fff6c8', 3), (sx * 0.66, 0.7, 2.33), parent=car, ink=0.003)
        obj('stripe', g_box(0.02, 0.1, 2.6), CH, (sx * 0.96, 0.55, 0.2), parent=car, ink=0)
    for z in (2.42, -2.42): obj('bump', g_rbox(2.0, 0.16, 0.16, 0.06, 3), CH, (0, 0.4, z), parent=car, ink=0.006)
    obj('grille', g_box(1.1, 0.22, 0.04), mat_toon('#2a2a30'), (0, 0.58, 2.36), parent=car, ink=0.004)
    for i in range(5): obj('gbar', g_box(1.08, 0.025, 0.03), CH, (0, 0.5 + i * 0.04, 2.38), parent=car, ink=0)
    obj('orn', g_cone(0.04, 0.16, 8), CH, (0, 0.92, 2.15), (P2 * 0.9, 0, 0), car, ink=0.002)
    obj('ant', g_cyl(0.006, 0.006, 0.8, 4), CH, (0.8, 1.2, 1.2), (0.25, 0, 0), car, ink=0)
    wheels = [tire(car, (sx * 0.86, 0.34, z)) for sx in (-1, 1) for z in (1.45, -1.45)]
    return car, wheels


# Blender stage, part 3: 3D FX pool (coins, bills, smoke puffs, sweat drops, shock rings, sparks, a fly). Hidden until a shot uses them.
FXG = grp('FXG')
COINM = [mat_toon('#d9a32e', 0.3, 0.6), mat_tex('coin', rough=0.3)]
COINS = []
for i in range(64):
    o = obj('coin', g_cyl(0.065, 0.065, 0.014, 22), COINM, parent=FXG, ink=0.004, share='coin')
    COINS.append({'o': o, 'r': [R() for _ in range(5)]})
# put the $ texture on the coin caps only (faces whose normal points along the axis)
me = MESHES['coin']
for p in me.polygons: p.material_index = 1 if abs(p.normal.y) > 0.9 else 0
BILLS = [{'o': obj('bill', g_plane(0.2, 0.094), mat_tex('bill'), parent=FXG, ink=0, share='bill'), 'r': [R() for _ in range(4)]} for i in range(12)]
PUFFS = []
for i in range(26):
    m = mat_fade('#f1eadf'); o = obj('puff', g_sphere(1.0, 14, 10), m, parent=FXG, ink=0.0, smooth=True, shadow=False); PUFFS.append({'o': o, 'm': m, 'r': [R(), R(), R()]})
SMOKE, SLAMP, CRASHP = PUFFS[:6], PUFFS[6:14], PUFFS[14:26]
SW = mat_toon('#8fd4ff', 0.15, 0.7)
SWEAT = []
for i in range(2):
    g = grp('drop', parent=FXG); obj('dr', g_sphere(0.03, 12, 10), SW, parent=g, ink=0.004, smooth=True); obj('dc', g_cone(0.029, 0.06, 12), SW, (0, 0.04, 0), parent=g, ink=0.004); SWEAT.append(g)
RINGS = []
for i in range(4):
    m = mat_fade('#7af0ff', emit=True); RINGS.append({'o': obj('ring', g_torus(1.0, 0.06, 40, 8, math.pi * 0.9), m, parent=FXG, ink=0, shadow=False), 'm': m})
TAG = grp('TAG', parent=FXG)
obj('tagp', g_plane(0.3, 0.13), mat_tex('tag', alpha=True, unlit=True), (-0.15, 0, 0), parent=TAG, ink=0)
obj('tags', g_cyl(0.003, 0.003, 0.12, 4), DARKW, (0.02, 0.05, 0), (0, 0, 1.0), TAG, ink=0)
BANG = grp('BANG', parent=FXG); BM = mat_toon('#ffd84a', 0.4)
obj('bang1', g_cyl(0.07, 0.035, 0.32, 14), BM, (0, 0.2, 0), parent=BANG, ink=0.01); obj('bang2', g_sphere(0.05, 12, 10), BM, (0, -0.04, 0), parent=BANG, ink=0.01, smooth=True)
AMB = [{'o': obj('spark', g_octa(1.0), mat_emit('#fff6c8', 5), parent=FXG, ink=0, share='spark', shadow=False), 'p': ((R() - 0.5) * 5, 1.6 + R() * 3, -4 + R() * 5), 'k': R() * 6} for i in range(14)]
FLY = grp('FLY', parent=FXG); obj('flyb', g_sphere(0.018, 10, 8), mat_toon('#1a1418'), parent=FLY, ink=0.003)
WM = mat_fade('#e8f4ff'); set_alpha(WM, 0.8)
WINGS = [obj('wing', g_plane(0.03, 0.018), WM, (s * 0.016, 0.01, 0), parent=FLY, ink=0, shadow=False) for s in (-1, 1)]

# ---------------- key light ----------------
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun)
sun.data.energy = 2.2; sun.data.color = (1.0, 0.95, 0.88); sun.data.angle = math.radians(12); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); S.collection.objects.link(fill)
fill.data.energy = 350; fill.data.size = 6; fill.data.color = (0.85, 0.9, 1.0); fill.location = (0, -9, 4); fill.rotation_euler = (math.radians(70), 0, 0)

# Materials
IRON = mat_pbr('rusty_painted_metal', uv_scale=2.0, metallic=0.75, rough_mul=0.9)
STONE = mat_pbr('stone_tiles', uv_scale=3.0, metallic=0.0, rough_mul=1.0)

# Beam helper
def beam(p1, p2, t, mat, parent, name='beam'):
    p1, p2 = Vector(p1), Vector(p2)
    v = p2 - p1
    L = v.length
    if L < 1e-5:
        return None
    d = v.normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    mid = (p1 + p2) * 0.5
    bm = g_box(t, L, t)
    return obj(name, bm, [mat], loc=mid, rot=q.to_euler('ZYX'), parent=parent, ink=0)

# Tower profile
def leg_hw(u):
    return 3.03 + (1.45 - 3.03) * (u * u * (3.0 - 2.0 * u))

# Legs builder
def build_legs(parent):
    signs = [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)]
    for sx, sz in signs:
        levels = []
        for i in range(5):
            u = i / 4.0
            hw = leg_hw(u)
            cx = sx * hw
            cy = u * 2.77
            cz = sz * hw
            s = 0.75 - 0.35 * u
            hs = s * 0.5
            levels.append([
                Vector((cx - hs, cy, cz - hs)),
                Vector((cx + hs, cy, cz - hs)),
                Vector((cx + hs, cy, cz + hs)),
                Vector((cx - hs, cy, cz + hs))
            ])
        for lvl in range(5):
            for k in range(4):
                beam(levels[lvl][k], levels[lvl][(k + 1) % 4], 0.07, IRON, parent, 'leg_ring')
        for seg in range(4):
            l0 = levels[seg]
            l1 = levels[seg + 1]
            for k in range(4):
                beam(l0[k], l1[k], 0.09, IRON, parent, 'leg_post')
                kn = (k + 1) % 4
                if seg % 2 == 0:
                    beam(l0[k], l1[kn], 0.07, IRON, parent, 'leg_brace')
                else:
                    beam(l0[kn], l1[k], 0.07, IRON, parent, 'leg_brace')

# Arches builder
def build_arches(parent):
    hw = leg_hw(0.0)
    base_corners = [
        Vector((hw, 0.0, hw)),
        Vector((-hw, 0.0, hw)),
        Vector((-hw, 0.0, -hw)),
        Vector((hw, 0.0, -hw))
    ]
    up = Vector((0.0, 1.35, 0.0))
    for i in range(4):
        pa = base_corners[i]
        pb = base_corners[(i + 1) % 4]
        mid = (pa + pb) * 0.5
        span = (pb - pa) * 0.5
        pts = []
        for j in range(9):
            theta = math.pi * j / 8.0
            pt = mid - span * math.cos(theta) + up * math.sin(theta)
            pts.append(pt)
        bm = g_tube(pts, 0.28, 12)
        obj('arch', bm, [IRON], parent=parent)

# Footings builder
def build_footings(parent):
    hw = leg_hw(0.0)
    signs = [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)]
    for sx, sz in signs:
        bm = g_box(1.0, 0.35, 1.0)
        loc = Vector((sx * hw, 0.17, sz * hw))
        obj('footing', bm, [STONE], loc=loc, parent=parent)
TOWER_GROUP = None
FLAG = None

DECK = mat_toon('#4a382a', 0.85)
RED = mat_toon('#d9433a', 0.6)
KIOSK = mat_toon('#7a5a3a', 0.8)

def platform(parent, y, hw):
    w = 2*hw + 0.3
    slab = obj('slab', g_box(w, 0.22, w), [DECK], loc=(0, y - 0.11, 0), parent=parent, ink=0)
    hw_off = hw + 0.15
    c = [(hw_off, y, hw_off), (-hw_off, y, hw_off), (-hw_off, y, -hw_off), (hw_off, y, -hw_off)]
    for i in range(4):
        beam(c[i], c[(i+1)%4], 0.08, IRON, parent, 'edge')
    ct = [(hw_off, y+0.55, hw_off), (-hw_off, y+0.55, hw_off), (-hw_off, y+0.55, -hw_off), (hw_off, y+0.55, -hw_off)]
    for i in range(4):
        beam(ct[i], ct[(i+1)%4], 0.04, IRON, parent, 'top_rail')
    for i in range(4):
        beam(c[i], (c[i][0], y+0.55, c[i][2]), 0.04, IRON, parent, 'post_c')
    m = [(0, y, hw_off), (0, y, -hw_off), (-hw_off, y, 0), (hw_off, y, 0)]
    for i in range(4):
        beam(m[i], (m[i][0], y+0.55, m[i][2]), 0.04, IRON, parent, 'post_m')

def build_platforms(parent):
    platform(parent, 2.77, 1.45)
    platform(parent, 5.58, 0.85)
    platform(parent, 13.38, 0.45)
    k1 = obj('kiosk1', g_box(0.5, 0.4, 0.5), [KIOSK], loc=(0.8, 2.97, 0.8), parent=parent, ink=0)
    k2 = obj('kiosk2', g_box(0.5, 0.4, 0.5), [KIOSK], loc=(-0.8, 2.97, -0.8), parent=parent, ink=0)

def build_mid(parent):
    p1_c = [(1.45, 2.77, 1.45), (1.45, 2.77, -1.45), (-1.45, 2.77, 1.45), (-1.45, 2.77, -1.45)]
    p2_c = [(0.85, 5.58, 0.85), (0.85, 5.58, -0.85), (-0.85, 5.58, 0.85), (-0.85, 5.58, -0.85)]
    for i in range(4):
        beam(p1_c[i], p2_c[i], 0.12, IRON, parent, 'mid_post')
    levels = []
    for u in [0, 0.5, 1]:
        h = 2.77 + (5.58 - 2.77) * u
        hw = 1.45 - (1.45 - 0.85) * u
        levels.append((h, hw))
        beam((hw, h, -hw), (hw, h, hw), 0.08, IRON, parent, 'ring_xp')
        beam((-hw, h, -hw), (-hw, h, hw), 0.08, IRON, parent, 'ring_xn')
        beam((-hw, h, hw), (hw, h, hw), 0.08, IRON, parent, 'ring_zp')
        beam((-hw, h, -hw), (hw, h, -hw), 0.08, IRON, parent, 'ring_zn')
    for seg in range(2):
        h0, hw0 = levels[seg]
        h1, hw1 = levels[seg + 1]
        c0 = [(hw0, h0, hw0), (-hw0, h0, hw0), (-hw0, h0, -hw0), (hw0, h0, -hw0)]
        c1 = [(hw1, h1, hw1), (-hw1, h1, hw1), (-hw1, h1, -hw1), (hw1, h1, -hw1)]
        for j in range(4):
            if seg % 2 == 0:
                beam(c0[j], c1[(j + 1) % 4], 0.07, IRON, parent, 'mdiag')
            else:
                beam(c0[(j + 1) % 4], c1[j], 0.07, IRON, parent, 'mdiag')

def build_upper(parent):
    p2_c = [(0.85, 5.58, 0.85), (0.85, 5.58, -0.85), (-0.85, 5.58, 0.85), (-0.85, 5.58, -0.85)]
    p3_c = [(0.30, 13.38, 0.30), (0.30, 13.38, -0.30), (-0.30, 13.38, 0.30), (-0.30, 13.38, -0.30)]
    for i in range(4):
        beam(p2_c[i], p3_c[i], 0.10, IRON, parent, 'upper_post')
    levels = []
    for i in range(6):
        u = i / 5.0
        h = 5.58 + (13.38 - 5.58) * u
        hw = 0.85 - (0.85 - 0.30) * u
        levels.append((h, hw))
        beam((hw, h, -hw), (hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, -hw), (-hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, hw), (hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, -hw), (hw, h, -hw), 0.07, IRON, parent, 'ring')
    for seg in range(5):
        h0, hw0 = levels[seg]
        h1, hw1 = levels[seg + 1]
        c0 = [(hw0, h0, hw0), (-hw0, h0, hw0), (-hw0, h0, -hw0), (hw0, h0, -hw0)]
        c1 = [(hw1, h1, hw1), (-hw1, h1, hw1), (-hw1, h1, -hw1), (hw1, h1, -hw1)]
        for j in range(4):
            if seg % 2 == 0:
                beam(c0[j], c1[(j + 1) % 4], 0.06, IRON, parent, 'udiag')
            else:
                beam(c0[(j + 1) % 4], c1[j], 0.06, IRON, parent, 'udiag')

def build_spire(parent):
    global FLAG
    sp_corners = [(0.30, 13.38, 0.30), (0.30, 13.38, -0.30), (-0.30, 13.38, 0.30), (-0.30, 13.38, -0.30)]
    sp_top = (0, 14.6, 0)
    for c in sp_corners:
        beam(c, sp_top, 0.08, IRON, parent, 'spire_beam')
    obj('antenna', g_cyl(0.02, 0.05, 1.4, 8), [IRON], loc=(0, 15.3, 0), parent=parent, ink=0)
    obj('tip', g_sphere(0.06), [IRON], loc=(0, 16.0, 0), parent=parent, ink=0)
    obj('flagpole', g_cyl(0.02, 0.02, 1.0, 6), [IRON], loc=(0.18, 15.1, 0), parent=parent, ink=0)
    FLAG = obj('flag', g_plane(0.9, 0.55), [RED], loc=(0.63, 15.35, 0), parent=parent, ink=0)

def build_tower(parent):
    global TOWER_GROUP, FLAG
    TOWER = grp('tower', (0,0,0), parent=parent)
    TOWER_GROUP = TOWER
    build_footings(TOWER)
    build_legs(TOWER)
    build_arches(TOWER)
    build_platforms(TOWER)
    build_mid(TOWER)
    build_upper(TOWER)
    build_spire(TOWER)
    return TOWER

# Set Plaza Setup
SETS = {}
SET_X = {}
SET_LOOK = {}
SET_X['plaza'] = 0
ST = grp('set_plaza', (0, 0, 0))
SETS['plaza'] = ST
SET_LOOK['plaza'] = ('#c9b8b0', 0.5, 2.2, (1.0, 0.94, 0.85))

# Image Material Helper
def mat_img(path, emit=0.25):
    m = bpy.data.materials.new(name='mat_img')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage')
    if os.path.exists(path):
        tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = emit
    return m

# Ground Elements
obj('plaza_ground', g_plane(80, 80), mat_pbr('cobblestone_01', uv_scale=24.0), (0, 0, 0), (-P2, 0, 0), ST, ink=0)
obj('dirt', g_plane(14, 10), mat_pbr('park_dirt', uv_scale=6.0), (0.5, 0.02, 3.5), (-P2, 0, 0), ST, ink=0)
obj('grass_1', g_plane(20, 12), mat_pbr('grass_ground', uv_scale=6.0), (-16, 0.01, 6), (-P2, 0, 0), ST, ink=0)
obj('grass_2', g_plane(20, 12), mat_pbr('grass_ground', uv_scale=6.0), (16, 0.01, -2), (-P2, 0, 0), ST, ink=0)
obj('pavement', g_plane(30, 3), mat_pbr('stone_tiles', uv_scale=8.0), (0, 0.015, -8.5), (-P2, 0, 0), ST, ink=0)

# Building Helper
PLASTER = ['white_plaster_rough_01', 'yellow_plaster', 'grey_plaster', 'brick_wall_02', 'yellow_plaster', 'white_plaster_rough_01']

def building(parent, x, z, w, h, rot_y, plaster, has_balcony=False):
    bg = grp('bldg', (x, 0, z), rot=(0, rot_y, 0), parent=parent)
    obj('facade_wall', g_box(w, h, 3.0), mat_pbr(plaster, uv_scale=2.0), (0, h / 2, 0), parent=bg, ink=0)
    obj('facade_base', g_box(w, 1.2, 0.15), mat_pbr('stone_tiles', uv_scale=2.0), (0, 0.6, 1.55), parent=bg, ink=0)
    obj('door', g_box(0.9, 1.8, 0.1), mat_toon('#5a3420', 0.7), (-w / 4, 0.9, 1.53), parent=bg, ink=0)
    for floor in [1, 2]:
        y = 1.9 + floor * 1.9
        if y < h - 0.8:
            for wx in (-w / 4, w / 4):
                obj('win_frame', g_box(0.8, 1.0, 0.1), mat_toon('#3a2e26', 0.7), (wx, y, 1.52), parent=bg, ink=0)
                obj('win_glass', g_box(0.6, 0.8, 0.05), mat_toon('#ffe9a8', 0.3, 0.3, '#ffe9a8', 0.5), (wx, y, 1.56), parent=bg, ink=0)
                obj('win_shut_l', g_box(0.25, 0.9, 0.04), mat_toon('#2e4a3a', 0.8), (wx - 0.55, y, 1.53), parent=bg, ink=0)
                obj('win_shut_r', g_box(0.25, 0.9, 0.04), mat_toon('#2e4a3a', 0.8), (wx + 0.55, y, 1.53), parent=bg, ink=0)
    obj('roof', g_box(w + 0.4, 0.25, 3.4), mat_pbr('clay_roof_tiles', uv_scale=2.0), (0, h + 0.35, 0), (0.5, 0, 0), parent=bg, ink=0)
    obj('chim1', g_box(0.35, 0.9, 0.35), mat_pbr('brick_wall_02', uv_scale=1.0), (-1.0, h + 0.9, -0.5), parent=bg, ink=0)
    obj('chim2', g_box(0.35, 0.9, 0.35), mat_pbr('brick_wall_02', uv_scale=1.0), (1.0, h + 0.9, 0.5), parent=bg, ink=0)
    if has_balcony:
        obj('balc', g_box(1.6, 0.12, 0.6), mat_toon('#3a2e26', 0.8), (w / 4, 2.9, 1.7), parent=bg, ink=0)
        obj('balc_post1', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4 - 0.7, 3.3, 1.95), parent=bg, ink=0)
        obj('balc_post2', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4, 3.3, 1.95), parent=bg, ink=0)
        obj('balc_post3', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4 + 0.7, 3.3, 1.95), parent=bg, ink=0)
    return bg

# Row Facades
b_xs = [-11, -7, -3, 1.5, 6, 10.5]
b_ws = [4.2, 3.8, 4.0, 4.4, 3.9, 4.1]
b_hs = [5.2, 6.4, 4.8, 7.0, 5.6, 6.1]
for i in range(6):
    balc = (i == 1 or i == 4)
    building(ST, b_xs[i], -13, b_ws[i], b_hs[i], 0, PLASTER[i % 6], balc)

# Side Facades
building(ST, -14, -2, 4.2, 5.5, P2, PLASTER[2])
building(ST, 14, -2, 4.2, 5.5, -P2, PLASTER[3])

# Signs
SIGN_DIR = os.path.join(ASSETS, 'signs')
sign15 = obj('sign15', g_plane(3.2, 0.8), mat_img(os.path.join(SIGN_DIR, 'sign_15cm.png'), 0.35), (0, 3.2, -4.35), (0, 0, 0), ST, ink=0)
sign1889 = obj('sign1889', g_plane(1.4, 0.7), mat_img(os.path.join(SIGN_DIR, 'sign_1889.png'), 0.3), (3.9, 1.0, -2.0), (0, -0.3, 0), ST, ink=0)
obj('sign1889_leg1', g_cyl(0.03, 0.03, 0.8, 6), mat_toon('#2c2a33', 0.6), (3.4, 0.4, -2.0), parent=ST, ink=0)
obj('sign1889_leg2', g_cyl(0.03, 0.03, 0.8, 6), mat_toon('#2c2a33', 0.6), (4.4, 0.4, -2.0), parent=ST, ink=0)
obj('paris_post', g_cyl(0.04, 0.04, 2.2, 8), mat_toon('#2c2a33', 0.6), (4.6, 1.1, 1.0), parent=ST, ink=0)
signparis = obj('signparis', g_plane(1.1, 0.55), mat_img(os.path.join(SIGN_DIR, 'sign_paris.png'), 0.3), (4.6, 2.3, 1.0), (0, 0, 0), ST, ink=0)

# Thermometer
THERMO = grp('thermo', (-1.7, 0, 1.6), parent=ST)
obj('thermo_body', g_box(0.4, 2.2, 0.18), mat_toon('#f2ede4', 0.5), (0, 1.1, 0), parent=THERMO, ink=0)
THERMO_FILL_G = grp('thermo_fill_g', (0, 0.15, 0.1), parent=THERMO)
obj('thermo_fill', g_box(0.16, 1.7, 0.06), mat_toon('#d9433a', 0.4), (0, 0.85, 0), parent=THERMO_FILL_G, ink=0)
obj('thermo_bulb', g_sphere(0.16), mat_toon('#d9433a', 0.4), (0, 0.12, 0.1), parent=THERMO, ink=0, smooth=True)
for k in range(6):
    obj('thermo_tick', g_box(0.1, 0.03, 0.02), mat_toon('#2c2a33', 0.6), (0.12, 0.4 + k * 0.28, 0.1), parent=THERMO, ink=0)

# Globals
BIRDS = []
CLOUDS = []

# Tower Placement
TP = grp('tower_pos', (0, 0, -6), parent=ST)
build_tower(TP)
# Props
PROPS = [
    ('Barrel_01', (-4.5, 0, -1), (0, 0, 0), 1.0),
    ('Barrel_02', (-4.9, 0, -0.2), (0, 0.7, 0), 1.0),
    ('wine_barrel_01', (4.8, 0, -1.5), (0, 0.4, 0), 1.0),
    ('barrel_03', (5.3, 0, -0.6), (0, 0, 0), 1.0),
    ('wooden_crate_01', (-5.5, 0, 1.5), (0, 0.3, 0), 1.0),
    ('wooden_crate_02', (-5.5, 0.55, 1.5), (0, 0.9, 0), 0.9),
    ('old_military_crate', (5.8, 0, 1.2), (0, 0.2, 0), 1.0),
    ('wooden_crate_01', (3.5, 0, -3.5), (0, 0.5, 0), 1.0),
    ('street_lamp_01', (-6, 0, -3), (0, 0, 0), 1.0),
    ('street_lamp_01', (6, 0, -3), (0, 0, 0), 1.0),
    ('street_lamp_02', (-6, 0, -4), (0, 0, 0), 1.0),
    ('street_lamp_02', (6, 0, -4), (0, 0, 0), 1.0),
    ('painted_wooden_bench', (-3.5, 0, 5.5), (0, 0.4, 0), 1.0),
    ('painted_wooden_bench', (3.8, 0, 5.2), (0, -0.3, 0), 1.0),
    ('painted_wooden_bench', (-7, 0, -6), (0, 1.2, 0), 1.0),
    ('shrub_01', (-7.5, 0, -8), (0, 0, 0), 1.0),
    ('shrub_02', (7.5, 0, -8.5), (0, 0, 0), 1.0),
    ('shrub_02', (-8.5, 0, 5.0), (0, 0, 0), 1.0),
    ('rock_07', (-8, 0, 4), (0, 0, 0), 1.0),
    ('boulder_01', (8.5, 0, 5), (0, 0, 0), 1.0),
    ('hand_truck', (-3.2, 0, -2.5), (0, 0.8, 0), 1.0),
    ('wooden_ladder', (2.6, 0, -3.4), (0.35, 0, 0.15), 1.0),
    ('metal_toolbox', (-2.8, 0, -1.8), (0, 0, 0), 1.0),
    ('vintage_suitcase', (3.2, 0, 0.5), (0, 0.6, 0), 1.0),
    ('wicker_basket_01', (-1.5, 0, 5.8), (0, 0, 0), 1.0),
    ('planter_box_01', (2.8, 0, 5.6), (0, 0, 0), 1.0),
    ('planter_box_01', (-4.2, 0, 5.9), (0, 0.3, 0), 1.0),
    ('potted_plant_02', (5.5, 0, 4.8), (0, 0, 0), 1.0),
    ('potted_plant_02', (-5.8, 0, 4.6), (0, 0, 0), 1.0),
    ('old_tyre', (6.5, 0, -2.8), (0, 0, 0), 1.0),
    ('wooden_bucket_01', (1.8, 0, 1.2), (0, 0, 0), 1.0),
    ('concrete_road_barrier', (-8.5, 0, 6.5), (0, 0, 0), 1.0),
    ('concrete_road_barrier', (8.5, 0, 6.5), (0, 0, 0), 1.0),
    ('grass_medium_01', (-6, 0, 7.5), (0, 0, 0), 1.0),
    ('grass_medium_01', (6.5, 0, 7.0), (0, 0, 0), 1.0),
    ('grass_medium_01', (-10, 0, -3), (0, 0, 0), 1.0),
    ('measuring_tape_01', (-5.5, 1.12, 1.5), (0, 0, 0), 0.5),
]
for slug, loc, rot, sc in PROPS:
    import_glb(slug, ST, loc=loc, rot=rot, scale=sc)

# Procedural trees (Poly Haven photogrammetry trees are 7M polys each — unusable;
# these read the same at plaza distance for ~2k tris)
def build_tree(parent, x, z, h=4.5, seed=0):
    rnd = random.Random(seed)
    g = grp('tree', (x, 0, z), parent=parent)
    trunk_h = h * 0.45
    obj('trunk', g_cyl(0.10, 0.16, trunk_h, 8), mat_toon('#6a4428', 0.9), (0, trunk_h / 2, 0), parent=g, ink=0)
    leaf = mat_pbr('grass_ground', uv_scale=2.0)
    for i in range(4):
        r = h * (0.28 - i * 0.02)
        a = rnd.uniform(0, 6.28)
        rr = rnd.uniform(0, h * 0.12)
        cx, cy, cz = math.cos(a) * rr, trunk_h + h * 0.18 + i * h * 0.10, math.sin(a) * rr
        obj('leaf', g_sphere(r, 12, 8), leaf, (cx, cy, cz), parent=g, ink=0, smooth=True)
    return g

build_tree(ST, -9, -6, 5.0, 1)
build_tree(ST, 9.5, -7, 5.5, 2)
build_tree(ST, -11, 2, 4.2, 3)
build_tree(ST, 11, 3, 4.6, 4)
build_tree(ST, -12, -9, 5.8, 5)

# Birds
BIRD_MAT = mat_toon('#2c2a33', 0.7)
for i in range(5):
    g = grp('bird', (-16, 9 + i * 0.7, -14 - i * 1.5), parent=ST)
    wl = obj('wing_l', g_plane(0.35, 0.12), BIRD_MAT, (-0.18, 0, 0), (0, 0, 0.4), parent=g, ink=0, shadow=False)
    wr = obj('wing_r', g_plane(0.35, 0.12), BIRD_MAT, (0.18, 0, 0), (0, 0, -0.4), parent=g, ink=0, shadow=False)
    BIRDS.append({'g': g, 'wl': wl, 'wr': wr, 'ph': i * 1.3, 'y': 9 + i * 0.7, 'z': -14 - i * 1.5, 'sp': 0.045 + i * 0.006})

# Clouds
CLOUD_MAT = mat_toon('#ffffff', 0.95)
for i in range(4):
    g = grp('cloud', (-14 + i * 7, 13 + (i % 3), -24), parent=ST)
    obj('puff1', g_sphere(1.0, 12, 8), CLOUD_MAT, (0, 0, 0), parent=g, ink=0, smooth=True, shadow=False)
    obj('puff2', g_sphere(0.7, 12, 8), CLOUD_MAT, (0.9, 0.15, 0), parent=g, ink=0, smooth=True, shadow=False)
    obj('puff3', g_sphere(0.55, 12, 8), CLOUD_MAT, (-0.85, 0.1, 0), parent=g, ink=0, smooth=True, shadow=False)
    CLOUDS.append({'g': g, 'x0': -14 + i * 7, 'y': 13 + (i % 3), 'z': -24, 'sp': 0.008 + i * 0.002})

# HDRI and Lighting
import glob as _glob2

def _hdri_path(slug):
    hits = sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*2k.hdr'))) or sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*1k.hdr'))) or sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*.hdr')))
    return hits[0] if hits else None

HDRI_NODES = {}
for key, slug in [('day', 'kloppenheim_06_puresky'), ('sunset', 'belfast_sunset_puresky')]:
    p = _hdri_path(slug)
    if p:
        img = bpy.data.images.load(p, check_existing=True)
        img.colorspace_settings.name = 'Linear Rec.709'
        t = W.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = img
        HDRI_NODES[key] = t
# One mapping node shared by both HDRIs so the sky can be rotated per shot
MAP_NODE = W.node_tree.nodes.new('ShaderNodeMapping')
MAP_NODE.inputs['Rotation'].default_value = (0, 0, 0)
TC_NODE = W.node_tree.nodes.new('ShaderNodeTexCoord')
W.node_tree.links.new(TC_NODE.outputs['Generated'], MAP_NODE.inputs['Vector'])
for _t in HDRI_NODES.values():
    W.node_tree.links.new(MAP_NODE.outputs['Vector'], _t.inputs['Vector'])

SHOT_LIGHT = {
    'hook': ('day', (38, -35), 3.0, (1.0, 0.93, 0.82), 1.0, 350, 0),
    'wide': ('day', (38, -35), 3.0, (1.0, 0.93, 0.82), 1.0, 350, 0),
    'heat': ('day', (75, 20), 2.6, (1.0, 0.82, 0.55), 0.9, 250, 0),
    'hero': ('sunset', (82, 5), 2.4, (1.0, 0.70, 0.42), 1.1, 180, 180),
    'cheer': ('sunset', (82, 5), 2.4, (1.0, 0.70, 0.42), 1.1, 180, 180),
}

def apply_shot_light(sid):
    hdri_key, sunrot, sun_e, sun_col, hdri_s, fill_e, hdri_rot = SHOT_LIGHT.get(sid, SHOT_LIGHT['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if hdri_key in HDRI_NODES:
        nt.links.new(HDRI_NODES[hdri_key].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = hdri_s
    hdri_rot = float(os.environ.get('OWNKIT_HDRI_ROT', hdri_rot))
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(hdri_rot))
    sun.rotation_euler = (math.radians(sunrot[0]), 0, math.radians(sunrot[1]))
    sun.data.energy = sun_e
    sun.data.color = sun_col
    fill.data.energy = fill_e

# Animation
def animate_sets(f, setname, grow=0.0):
    if TOWER_GROUP is not None:
        TOWER_GROUP.scale = (1.0, 1.0 + 0.05 * grow, 1.0)
    THERMO_FILL_G.scale = (1.0, 0.15 + 0.85 * grow, 1.0)
    if FLAG is not None:
        FLAG.rotation_euler = (0, 0, math.sin(f * 0.18) * 0.18)
    for b in BIRDS:
        x = -16 + ((f * b['sp'] + b['ph']) % 34)
        b['g'].location = (x, b['y'], b['z'])
        flap = math.sin(f * 0.6 + b['ph']) * 0.5
        b['wl'].rotation_euler = (0, 0, 0.4 + flap)
        b['wr'].rotation_euler = (0, 0, -0.4 - flap)
    for c in CLOUDS:
        c['g'].location = (c['x0'] + f * c['sp'], c['y'], c['z'])

# Raytracing Settings
try:
    S.eevee.use_raytracing = (os.environ.get('OWNKIT_RAY', '0') == '1')
except Exception:
    pass

# Blender stage, part 5: key/fill light, 2D character cards (emission + alpha, billboarded to camera), camera.
# ---------------- character cards ----------------
CM = 2.25
CARD_BM = None
CARDS = []
def card_mat(i):
    m = bpy.data.materials.new(f'card{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'IMG'; t.interpolation = 'Linear'
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = 2 ** -0.45
    nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
def get_card(i):
    while len(CARDS) <= i:
        k = len(CARDS); bm = g_plane(CM * 0.6, CM); bmesh.ops.translate(bm, vec=(0, CM / 2 - CM * 0.025, 0), verts=bm.verts)
        o = obj(f'card{k}', bm, card_mat(k), parent=ROOT, ink=0); CARDS.append(o)
    return CARDS[i]

# ---------------- camera ----------------
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.clip_start = 0.05; camd.clip_end = 400; camd.dof.use_dof = True
def B(p): return Vector((p[0], -p[2], p[1]))


# Blender stage, part 6: the per-frame driver. Reads data/frames.json (exported from your story.js in the browser),
# shows the right set, moves the camera, places the character cards, renders, and mixes dissolves. Resumable.
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v
for o_ in FXG.children_recursive: o_.hide_render = True          # FX start hidden; reveal them in animate_sets
NOCEIL = [o for o in S.objects if o.name.startswith('NOCEIL')]   # ceilings stay open so the camera can look in
CS = 1.3
IMG_CACHE = {}
def apply(f, st):
    setname = st.get('set') or st['sid']
    for k_, g_ in SETS.items(): show(g_, k_ == setname)
    for o_ in NOCEIL: o_.hide_render = True
    apply_shot_light(st['sid'])
    sx = SET_X[setname]; fill.location = (sx, -9, 4); FXG.location = (sx, 0, 0)
    animate_sets(f, setname, st.get('grow', 0.0))
    C = st['cam']; cam.location = B(C['pos']); d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y'); q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])
    D = st.get('dof', {'focus': 6, 'cinf': 0}); camd.dof.focus_distance = D['focus']; camd.dof.aperture_fstop = 2.2 if D.get('cinf', 0) > 5 else 4.5
    used = set()
    for i, a in enumerate(st['actors']):
        o = get_card(i); show(o, True); o.location = (a['x'], a['y'], a['z']); o.scale = (a['s'] * CS,) * 3
        o.rotation_euler = (0, math.atan2(C['pos'][0] - a['x'], C['pos'][2] - a['z']), 0)
        path = os.path.join(DATA, 'cards', f"c{a['id']}.webp")
        if path not in IMG_CACHE: IMG_CACHE[path] = bpy.data.images.load(path, check_existing=True)
        o.active_material.node_tree.nodes['IMG'].image = IMG_CACHE[path]; used.add(path)
    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)
    return used
if DEMO:   # no browser export: a slow orbit over each example set, 3 stills each
    FRAMES = []
    for k, (name, x0) in enumerate(SET_X.items()):
        for j, u in enumerate((0.0, 0.5, 1.0)):
            a = math.radians(-25 + 50 * u)
            FRAMES.append({'f': k * 3 + j, 'sid': name, 'set': name, 'actors': [], 'dof': {'focus': 7, 'cinf': 0},
                           'cam': {'pos': [x0 + 7 * math.sin(a), 2.0, 7 * math.cos(a) - 1], 'look': [x0, 1.4, -3], 'fov': 50, 'roll': 0}})
    FR = [fr['f'] for fr in FRAMES]
import time
BYF = {fr['f']: fr for fr in FRAMES}
def render_to(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
def mix(pa, pb, w, outp):
    import numpy as np
    A = bpy.data.images.load(pa); Bi = bpy.data.images.load(pb); n = A.size[0] * A.size[1] * 4
    a = np.empty(n, np.float32); b = np.empty(n, np.float32); A.pixels.foreach_get(a); Bi.pixels.foreach_get(b)
    A.pixels.foreach_set(a * (1 - w) + b * w); A.save_render(outp, scene=S)
    bpy.data.images.remove(A); bpy.data.images.remove(Bi)
t0 = time.time(); n = 0
for f in FR:
    outp = os.path.join(OUT, f'f{f:04d}.jpg')
    if RESUME and os.path.exists(outp): continue
    fr = BYF[f]; S.frame_set(f)
    used = apply(f, fr)
    if 'blend' in fr:     # moving dissolve between shots: render both states and mix
        ta, tb = os.path.join(OUT, '_a.jpg'), os.path.join(OUT, '_b.jpg')
        render_to(ta); used |= apply(f, fr['blend']); render_to(tb); mix(ta, tb, fr['blend']['w'], outp)
    else: render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used: bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0: print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
