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
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg):
        f = bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
        for l in f.loops:
            x, y, _ = l.vert.co; l[uv].uv = (0.5 + x / (2 * ro), 0.5 + y / (2 * ro))
    return bm
def g_torus(R, r, tseg=32, rseg=8, arc=2 * math.pi):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); closed = arc >= 2 * math.pi - 1e-6; n = tseg if closed else tseg + 1; rows = []
    vmap = {}
    for i in range(n):
        a = i / tseg * arc; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi; v = bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            row.append(v); vmap[v] = (i / tseg, j / rseg)
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg):
            f = bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
            for l in f.loops: l[uv].uv = vmap[l.vert]
    return bm
def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h, calc_uvs=True); bm_rotx(bm, -math.pi / 2); return bm
def g_octa(r):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]; v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]:
        f = bm.faces.new([v[a], v[b], v[c]])
        for l in f.loops:
            x, y, z = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm
def g_tube(pts, r, seg=8):
    # UVs: u wraps the circumference, v runs along the tube in WORLD units
    # (texture repeats every ~1 unit, so PBR rust/stone reads at real scale).
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rings = []; vmap = {}
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + (Vector(pts[i]) - Vector(pts[i - 1])).length)
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        ring = []
        for j in range(seg):
            v = bm.verts.new(p + (n1 * math.cos(j / seg * 6.283) + n2 * math.sin(j / seg * 6.283)) * r)
            ring.append(v); vmap[v] = (j / seg, cum[i])
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(seg):
            f = bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
            for l in f.loops: l[uv].uv = vmap[l.vert]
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
    d = arg('--assets', '') or os.environ.get('OWNKIT_ASSETS', '')
    if d:
        return os.path.abspath(d)
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() and __file__ else ''
    for cand in (os.path.join(here, 'assets'),
                 os.path.join(here, '..', '..', 'assets')):
        cand = os.path.normpath(cand)
        if os.path.isdir(cand):
            return cand
    return os.path.normpath(os.path.join(here, '..', '..', 'assets'))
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
    # Ambient occlusion: real cavity darkening, multiplied into the albedo
    # (kills the flat washed-out look on plaster / stone / dirt).
    ao = _find_tex(slug, 'ao')
    if ao:
        atex = nt.nodes.new('ShaderNodeTexImage')
        atex.image = bpy.data.images.load(ao, check_existing=True)
        atex.image.colorspace_settings.name = 'Non-Color'
        if uv_scale != 1.0:
            nt.links.new(mp.outputs[0], atex.inputs[0])
        else:
            tc4 = nt.nodes.new('ShaderNodeTexCoord')
            nt.links.new(tc4.outputs['UV'], atex.inputs[0])
        amx = nt.nodes.new('ShaderNodeMixRGB')
        amx.blend_type = 'MULTIPLY'; amx.inputs[0].default_value = 0.85
        # re-route: albedo -> AO multiply -> BSDF base colour
        for ln in list(b.inputs['Base Color'].links):
            nt.links.remove(ln)
        amx.inputs[1].default_value = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(tex.outputs['Color'], amx.inputs[1])
        nt.links.new(atex.outputs['Color'], amx.inputs[2])
        nt.links.new(amx.outputs[0], b.inputs['Base Color'])
        if tint:
            # tint was baked into Base Color default; re-apply as multiply instead
            tm = nt.nodes.new('ShaderNodeMixRGB')
            tm.blend_type = 'MULTIPLY'; tm.inputs[0].default_value = 1.0
            tm.inputs[2].default_value = hexc(tint)
            nt.links.new(amx.outputs[0], tm.inputs[1])
            nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    # Displacement as bump: real surface relief on iron / bark / cobble / dirt.
    disp = _find_tex(slug, 'disp')
    if disp:
        dtex = nt.nodes.new('ShaderNodeTexImage')
        dtex.image = bpy.data.images.load(disp, check_existing=True)
        dtex.image.colorspace_settings.name = 'Non-Color'
        if uv_scale != 1.0:
            nt.links.new(mp.outputs[0], dtex.inputs[0])
        else:
            tc5 = nt.nodes.new('ShaderNodeTexCoord')
            nt.links.new(tc5.outputs['UV'], dtex.inputs[0])
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.35
        try: bp.inputs['Distance'].default_value = 0.03
        except Exception: pass
        nt.links.new(dtex.outputs['Color'], bp.inputs['Height'])
        if nor:
            nt.links.new(nm.outputs['Normal'], bp.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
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

# Own-kit part e2: DENSITY + REALISM rebuild (Dec 11, user order: "ultra realistic 3D World",
# "hundreds of props in one scene", "studio level lighting").
# Runs after d_paris (ST, PROPS, BIRDS, CLOUDS, apply_shot_light exist) and before f_drive
# (the render loop). Layers on top of the v1 scene: instanced prop clusters, facade
# dressing, ground scatter, better trees/clouds, tower detail, and a studio lighting rig
# (key / fill / rim + visible sun disc + lamp lights) with per-shot exposure.
# Rule throughout: density serves realism. Nothing flat/cartoonish on a big surface.
import json as _json

DR = random.Random(20261211)
def R2(a, b): return DR.uniform(a, b)
def RC(seq): return seq[DR.randrange(len(seq))]

COUNTS = {}
def bump(cat, n=1):
    COUNTS[cat] = COUNTS.get(cat, 0) + n

ACTOR_SPOTS = [(0.8, 2.5), (-0.5, 3.3), (2.0, 3.1), (0.1, 4.1)]
def near_actor(x, z, r=1.1):
    return any((x - ax) ** 2 + (z - az) ** 2 < r * r for ax, az in ACTOR_SPOTS)
def in_tower(x, z):
    return abs(x) < 3.6 and -9.5 < z < -2.5

# ---- PBR material with a colour tint (texture x tint, real grain + real colour) ----
def mat_pbr_tint(slug, tint, uv_scale=1.0, metallic=0.0, rough_mul=1.0):
    key = ('pbrt', slug, tint, uv_scale, metallic, rough_mul)
    if key in MATS: return MATS[key]
    diff = _find_tex(slug, 'diff')
    if not diff:
        m = mat_toon(tint, 0.85); MATS[key] = m; return m
    m = bpy.data.materials.new('pbt_' + slug + '_' + tint.strip('#'))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(diff, check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    mx = nt.nodes.new('ShaderNodeMixRGB')
    mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    mx.inputs[2].default_value = hexc(tint)
    mp = None
    if uv_scale != 1.0:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs['Color'], mx.inputs[1])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metallic
    nor = _find_tex(slug, 'nor')
    if nor:
        ntex = nt.nodes.new('ShaderNodeTexImage')
        ntex.image = bpy.data.images.load(nor, check_existing=True)
        ntex.image.colorspace_settings.name = 'Non-Color'
        if mp is not None: nt.links.new(mp.outputs[0], ntex.inputs[0])
        else:
            tc2 = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc2.outputs['UV'], ntex.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(ntex.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    rgh = _find_tex(slug, 'rough')
    if rgh:
        rtex = nt.nodes.new('ShaderNodeTexImage')
        rtex.image = bpy.data.images.load(rgh, check_existing=True)
        rtex.image.colorspace_settings.name = 'Non-Color'
        if mp is not None: nt.links.new(mp.outputs[0], rtex.inputs[0])
        else:
            tc3 = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc3.outputs['UV'], rtex.inputs[0])
        rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul
        nt.links.new(rtex.outputs['Color'], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.75 * rough_mul
    MATS[key] = m; return m

# ---- model instancing: import each glTF once, then linked duplicates (shared mesh data) ----
CACHE = grp('model_cache', (0, -60, 0))
MODEL_CACHE = {}
def get_model(slug):
    if slug in MODEL_CACHE: return MODEL_CACHE[slug]
    top = import_glb(slug, CACHE, loc=(0, 0, 0))
    MODEL_CACHE[slug] = top
    return top
def dup_tree(top, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    if top is None: return None
    def _copy(o, new_parent):
        c = o.copy()
        S.collection.objects.link(c)
        c.parent = new_parent
        c.hide_render = False
        for ch in o.children: _copy(ch, c)
        return c
    nt = _copy(top, parent)
    nt.location = loc; nt.rotation_euler = rot; nt.scale = (scale, scale, scale)
    return nt
def place(slug, parent, loc, rot=(0, 0, 0), scale=1.0, cat='props'):
    top = get_model(slug)
    if top is None:
        print('WARN density: model missing', slug); return None
    o = dup_tree(top, parent, loc, rot, scale)
    bump(cat)
    return o

# ---- ground scatter: shared meshes, hundreds of small real objects ----
STONE_M = mat_pbr('stone_tiles', uv_scale=1.0)
BRICK_M = mat_pbr('brick_wall_02', uv_scale=1.0)
LEAF_MATS = [mat_toon(c, 0.9) for c in ('#b5762a', '#8a5a22', '#a83a22', '#c9a13a')]
TUFT_MATS = [mat_pbr_tint('grass_ground', '#5d7a35', uv_scale=2.0),
             mat_pbr_tint('grass_ground', '#7a8a3a', uv_scale=2.0),
             mat_pbr_tint('grass_ground', '#4a6a2e', uv_scale=2.0)]
FLOWER_MATS = [mat_toon(c, 0.7) for c in ('#d9433a', '#e0b04a', '#c98ad1', '#f2ede4', '#e07a9a')]

def pebble(x, z, s=None):
    s = s or R2(0.5, 1.4)
    bm = g_sphere(0.09, 8, 6)
    bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
    o = obj('pebble', bm, STONE_M, (x, 0.03, z), (0, R2(0, 6.28), 0), parent=ST, ink=0, share='pebble')
    o.scale = (s, s, s)
    bump('scatter_pebble')

def leaf(x, z):
    mi = DR.randrange(len(LEAF_MATS))
    o = obj('leaf', g_plane(0.09, 0.06), LEAF_MATS[mi], (x, 0.025, z), (-P2, 0, R2(0, 6.28)), parent=ST, ink=0, share='leaf%d' % mi)
    o.scale = (R2(0.7, 1.5), R2(0.7, 1.5), 1.0)
    bump('scatter_leaf')

def tuft(x, z, s=None):
    s = s or R2(0.7, 1.3)
    g = grp('tuft', (x, 0, z), parent=ST)
    for _ in range(3):
        a = R2(0, 6.28); rr = R2(0, 0.06)
        obj('blade', g_cone(0.035, 0.28, 6), RC(TUFT_MATS), (math.cos(a) * rr, 0.14, math.sin(a) * rr), (R2(-0.25, 0.25), 0, R2(-0.25, 0.25)), parent=g, ink=0, share='tuftblade')
    g.scale = (s, s, s)
    bump('scatter_tuft')

def brick(x, z, s=None):
    s = s or R2(0.8, 1.3)
    o = obj('brick', g_box(0.22, 0.1, 0.11), BRICK_M, (x, 0.05, z), (0, R2(0, 6.28), 0), parent=ST, ink=0, share='brick')
    o.scale = (s, s, s)
    bump('scatter_brick')

def scatter_zone(x0, z0, x1, z1, n_peb=0, n_leaf=0, n_tuft=0, n_brick=0):
    for _ in range(n_peb):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): pebble(x, z)
    for _ in range(n_leaf):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): leaf(x, z)
    for _ in range(n_tuft):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): tuft(x, z)
    for _ in range(n_brick):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): brick(x, z)

# dirt plaza (the big empty patch in the rejected frames) — heaviest scatter
scatter_zone(-6, -1, 7, 8, n_peb=70, n_leaf=40, n_tuft=15, n_brick=15)
# grass verges
scatter_zone(-14, 0, -6, 8, n_peb=10, n_leaf=20, n_tuft=25)
scatter_zone(6, -6, 14, 4, n_peb=10, n_leaf=20, n_tuft=25)
# cobble in front of the facades + pavement strip
scatter_zone(-13, -11, 13, -7, n_peb=30, n_leaf=10, n_brick=12)
# centre walkway (light — actors stand here)
scatter_zone(-4, -2, 4, 8, n_peb=20, n_leaf=15)
# model shrubs / rocks / grass clumps on the verges
for _ in range(6):
    place(RC(('shrub_02', 'shrub_02', 'shrub_01')), ST, (R2(-14, -6) if DR.random() < 0.5 else R2(6, 14), 0, R2(-5, 7)), (0, R2(0, 6.28), 0), R2(0.8, 1.3), 'scatter_shrub')
for _ in range(8):
    place('rock_07', ST, (R2(-13, 13), 0, R2(-10, 7)), (0, R2(0, 6.28), 0), R2(0.3, 0.8), 'scatter_rock')
for _ in range(12):
    place('grass_medium_01', ST, (R2(-14, -6) if DR.random() < 0.5 else R2(6, 14), 0, R2(-5, 7)), (0, R2(0, 6.28), 0), R2(0.7, 1.2), 'scatter_grass')
# wheel ruts leading to the tower (two dark strips in the dirt)
for dz in (-0.55, 0.55):
    obj('rut', g_box(9.0, 0.012, 0.35), mat_toon('#6a5138', 0.95), (0.5, 0.035, 3.5 + dz), parent=ST, ink=0, share='rut')
    bump('scatter_rut')

# ---- prop clusters: construction zone, market row, street, foreground ----
def crate_stack(x, z, n=3):
    for i in range(n):
        slug = RC(('wooden_crate_01', 'wooden_crate_02', 'old_military_crate'))
        place(slug, ST, (x + R2(-0.15, 0.15), i * 0.55, z + R2(-0.15, 0.15)), (0, R2(0, 6.28), 0), R2(0.85, 1.05), 'cluster_crates')

def barrel_group(x, z, n=3):
    for _ in range(n):
        slug = RC(('Barrel_01', 'Barrel_02', 'barrel_03', 'wine_barrel_01'))
        place(slug, ST, (x + R2(-0.5, 0.5), 0, z + R2(-0.5, 0.5)), (0, R2(0, 6.28), 0), R2(0.9, 1.1), 'cluster_barrels')

def sack(x, z, ry=0.0):
    o = obj('sack', g_rbox(0.55, 0.28, 0.35, 0.08, 2), mat_pbr('grey_plaster', uv_scale=1.0), (x, 0.14, z), (0, ry, 0), parent=ST, ink=0, share='sack')
    bump('cluster_sacks')

def scaffold(x, z, w=2.4, h=3.2, ry=0.0):
    g = grp('scaffold', (x, 0, z), (0, ry, 0), parent=ST)
    pole_m = mat_pbr('metal_plate', uv_scale=1.0)
    plank_m = mat_pbr('brown_planks_03', uv_scale=1.0)
    for sx in (-w / 2, w / 2):
        for sz in (-0.45, 0.45):
            obj('pole', g_cyl(0.045, 0.045, h, 8), pole_m, (sx, h / 2, sz), parent=g, ink=0, share='scaff_pole')
    for lvl in (1.1, 2.2, 3.1):
        obj('plank', g_box(w + 0.2, 0.05, 0.55), plank_m, (0, lvl, 0), parent=g, ink=0, share='scaff_plank')
        beam((-w / 2, lvl - 0.55, -0.45), (w / 2, lvl, 0.45), 0.03, pole_m, g, 'scaff_brace')
        beam((-w / 2, lvl, 0.45), (w / 2, lvl - 0.55, -0.45), 0.03, pole_m, g, 'scaff_brace')
    bump('cluster_scaffold', 12)

def stall(x, z, ry=0.0):
    g = grp('stall', (x, 0, z), (0, ry, 0), parent=ST)
    post_m = mat_pbr('brown_planks_03', uv_scale=1.0)
    for sx in (-1.1, 1.1):
        for sz in (-0.5, 0.5):
            obj('post', g_box(0.08, 2.2, 0.08), post_m, (sx, 1.1, sz), parent=g, ink=0, share='stall_post')
    obj('counter', g_box(2.4, 0.85, 0.7), post_m, (0, 0.43, 0.1), parent=g, ink=0, share='stall_counter')
    obj('awn', g_plane(2.6, 1.1), mat_toon('#a83a2c', 0.9), (0, 2.35, -0.15), (-0.5, 0, 0), parent=g, ink=0, share='stall_awn')
    obj('valance', g_box(2.6, 0.18, 0.03), mat_toon('#8e2f24', 0.9), (0, 1.95, 0.38), parent=g, ink=0, share='stall_valance')
    # goods on the counter: baskets of fruit + bread + flowers
    for bx in (-0.7, 0.0, 0.7):
        place('wicker_basket_01', g, (bx, 0.86, 0.1), (0, R2(0, 6.28), 0), 0.8, 'cluster_market')
        for _ in range(5):
            fx = bx + R2(-0.14, 0.14); fz = 0.1 + R2(-0.12, 0.12)
            obj('fruit', g_sphere(0.055, 8, 6), RC(FLOWER_MATS), (fx, 1.02, fz), parent=g, ink=0, share='fruit')
            bump('cluster_market')
    for lx in (-0.35, 0.35):
        o = obj('loaf', g_sphere(0.16, 10, 8), mat_pbr_tint('brown_planks_03', '#c98a4a', uv_scale=1.0), (lx, 0.93, -0.15), parent=g, ink=0, share='loaf')
        o.scale = (1.4, 0.6, 0.8)
        bump('cluster_market')
    bump('cluster_stall', 8)

# construction zone around the tower base (fits the build story)
scaffold(4.4, -8.2, 2.4, 3.2, 0.0)
scaffold(-4.4, -8.4, 2.4, 2.6, 0.3)
scaffold(4.6, -3.6, 2.0, 2.4, 1.57)
for sx, sz in ((3.8, -9.5), (-3.6, -9.3), (5.2, -5.0)):
    for i in range(5):
        obj('timber', g_box(1.8, 0.09, 0.22), mat_pbr('brown_planks_03', uv_scale=1.0), (sx + R2(-0.1, 0.1), 0.06 + i * 0.1, sz + R2(-0.1, 0.1)), (0, R2(-0.1, 0.1), 0), parent=ST, ink=0, share='timber')
    bump('cluster_timber', 5)
for sx, sz in ((-4.0, -8.5), (3.4, -9.6), (-5.0, -4.0)):
    sack(sx, sz, R2(0, 6.28)); sack(sx + 0.4, sz + 0.2, R2(0, 6.28))
place('wooden_ladder', ST, (2.4, 0, -3.4), (0.3, 0, 0.2), 1.0, 'cluster_construction')
place('hand_truck', ST, (-3.2, 0, -2.5), (0, 0.8, 0), 1.0, 'cluster_construction')
place('metal_toolbox', ST, (-2.8, 0, -1.8), (0, 0, 0), 1.0, 'cluster_construction')
place('measuring_tape_01', ST, (-5.5, 1.12, 1.5), (0, 0, 0), 0.5, 'cluster_construction')
crate_stack(5.6, -2.2, 3); crate_stack(-5.8, -2.0, 2); barrel_group(4.9, -1.2, 3)
# rope coils (torus) by the tower legs
for rx, rz in ((3.2, -3.0), (-3.4, -3.2)):
    obj('rope', g_torus(0.28, 0.07, 24, 8), mat_pbr('brown_planks_03', uv_scale=1.0), (rx, 0.08, rz), (0, 0, 0), parent=ST, ink=0, share='rope')
    bump('cluster_construction')

# market row along the facade base
for mx in (-8.0, 0.0, 8.0):
    stall(mx, -10.2, 0.0)
    crate_stack(mx - 2.2, -10.4, 2); crate_stack(mx + 2.2, -10.3, 3)
    sack(mx - 1.6, -9.6, R2(0, 6.28)); sack(mx + 1.7, -9.7, R2(0, 6.28))
    place('planter_box_01', ST, (mx - 2.8, 0, -9.8), (0, R2(0, 6.28), 0), 1.0, 'cluster_market')

# street clutter
place('street_lamp_01', ST, (-9, 0, 2), (0, 0, 0), 1.0, 'cluster_street')
place('street_lamp_01', ST, (9, 0, 2), (0, 0, 0), 1.0, 'cluster_street')
place('hand_truck', ST, (7.5, 0, -5.5), (0, 2.2, 0), 1.0, 'cluster_street')
place('wooden_ladder', ST, (-12.2, 0, -11.0), (0.15, 0, 0.1), 1.0, 'cluster_street')
place('wooden_ladder', ST, (12.2, 0, -11.0), (-0.15, 0, -0.1), 1.0, 'cluster_street')
place('vintage_suitcase', ST, (3.2, 0, 0.5), (0, 0.6, 0), 1.0, 'cluster_street')
place('vintage_suitcase', ST, (-2.2, 0, 6.2), (0, 2.4, 0), 1.0, 'cluster_street')
place('metal_toolbox', ST, (6.8, 0, 1.5), (0, 1.1, 0), 1.0, 'cluster_street')
for tx in (-6.5, 6.5):
    for i in range(3):
        place('old_tyre', ST, (tx, i * 0.18, -2.8), (0, R2(0, 6.28), 0), 1.0, 'cluster_street')
place('concrete_road_barrier', ST, (-10, 0, 7), (0, 0.4, 0), 1.0, 'cluster_street')
place('concrete_road_barrier', ST, (10, 0, 7), (0, -0.4, 0), 1.0, 'cluster_street')
place('wooden_bucket_01', ST, (1.8, 0, 1.2), (0, 0, 0), 1.0, 'cluster_street')
place('wooden_bucket_01', ST, (-1.9, 0, 5.9), (0, 0, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (5.5, 0, 4.8), (0, 0, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (-5.8, 0, 4.6), (0, 0, 0), 1.0, 'cluster_street')
barrel_group(-7.2, 3.5, 2); barrel_group(7.4, -6.0, 2)
crate_stack(-8.8, -5.5, 3); crate_stack(8.6, 3.2, 2)
# books dropped in a pile beside a bench (small colour detail)
books(ST, -3.5, 0.05, 6.4, 6, 0.7)

# foreground framing (bottom of the close-up frames was empty dirt)
crate_stack(-7.0, 6.5, 3); barrel_group(-6.2, 7.2, 2); sack(-7.8, 7.0, 0.5)
crate_stack(7.0, 6.8, 2); barrel_group(6.2, 7.4, 2); sack(7.8, 7.1, 1.2)
place('planter_box_01', ST, (-5.4, 0, 7.6), (0, 0.5, 0), 1.0, 'cluster_foreground')
place('planter_box_01', ST, (5.4, 0, 7.8), (0, -0.4, 0), 1.0, 'cluster_foreground')
for fx in (-3.5, -2.2, 3.0, 4.2):
    tuft(fx, 7.6, R2(0.9, 1.4))
    pebble(fx + R2(-0.4, 0.4), 7.9, R2(0.8, 1.5))

# ---- facade dressing: the flat boxes get depth ----
B_XS = [-11, -7, -3, 1.5, 6, 10.5]
B_WS = [4.2, 3.8, 4.0, 4.4, 3.9, 4.1]
B_HS = [5.2, 6.4, 4.8, 7.0, 5.6, 6.1]
FRONT_Z = -11.5
LEAF_GREEN = mat_pbr_tint('grass_ground', '#4a6a2e', uv_scale=2.0)
LEAF_GREEN2 = mat_pbr_tint('grass_ground', '#6a7a35', uv_scale=2.0)
POSTER_MATS = [mat_toon(c, 0.85) for c in ('#e8dcc0', '#a83a2c', '#2a4f9c', '#c9a13a')]

def dress_facade(i):
    x, w, h = B_XS[i], B_WS[i], B_HS[i]
    obj('cornice', g_box(w + 0.15, 0.14, 0.12), mat_pbr('stone_tiles', uv_scale=1.0), (x, h - 0.08, FRONT_Z + 0.02), parent=ST, ink=0, share='cornice')
    obj('plinth', g_box(w, 0.5, 0.1), mat_pbr('stone_tiles', uv_scale=1.0), (x, 0.25, FRONT_Z + 0.03), parent=ST, ink=0, share='plinth')
    obj('pipe', g_cyl(0.05, 0.05, h, 8), mat_toon('#3a3a40', 0.7), (x - w / 2 + 0.18, h / 2, FRONT_Z + 0.06), parent=ST, ink=0, share='pipe')
    obj('pipe2', g_cyl(0.05, 0.05, h, 8), mat_toon('#3a3a40', 0.7), (x + w / 2 - 0.18, h / 2, FRONT_Z + 0.06), parent=ST, ink=0, share='pipe')
    obj('step', g_box(1.3, 0.12, 0.55), mat_pbr('stone_tiles', uv_scale=1.0), (x - w / 4, 0.06, FRONT_Z + 0.35), parent=ST, ink=0, share='step')
    if i in (0, 2, 4):
        obj('wallamp', g_box(0.12, 0.2, 0.1), mat_emit('#ffc46a', 2.0), (x - w / 4 + 0.75, 2.2, FRONT_Z + 0.06), parent=ST, ink=0, share='wallamp')
    py = R2(1.5, 2.3); px = x + R2(-w / 3, w / 3)
    obj('poster_frame', g_box(0.56, 0.76, 0.02), mat_toon('#2c2a33', 0.7), (px, py, FRONT_Z + 0.04), parent=ST, ink=0, share='poster_frame')
    obj('poster', g_plane(0.5, 0.7), RC(POSTER_MATS), (px, py, FRONT_Z + 0.055), parent=ST, ink=0, share='poster')
    for floor in (1, 2):
        y = 1.9 + floor * 1.9
        if y >= h - 0.8: continue
        for wx in (-w / 4, w / 4):
            ax = x + wx
            obj('fbox', g_box(0.95, 0.2, 0.24), mat_pbr('brown_planks_03', uv_scale=1.0), (ax, y - 0.56, FRONT_Z + 0.14), parent=ST, ink=0, share='fbox')
            for k in range(5):
                fx = ax - 0.36 + k * 0.18
                obj('flower', g_sphere(0.07, 8, 6), RC(FLOWER_MATS), (fx, y - 0.42, FRONT_Z + 0.14), parent=ST, ink=0, share='flower')
            bump('facade_flowers', 6)
    bump('facade_dress', 6)
    if i in (1, 4):
        ax = x - w / 4
        obj('fawn', g_plane(1.3, 0.9), mat_toon('#2a4f6e', 0.9), (ax, 3.3, FRONT_Z + 0.35), (-0.6, 0, 0), parent=ST, ink=0, share='fawn')
        bump('facade_awning')
    if i in (1, 3):
        obj('dormer', g_box(0.9, 0.9, 0.9), mat_pbr(PLASTER[i % 6], uv_scale=1.0), (x + 0.6, h + 0.55, -13.2), parent=ST, ink=0, share='dormer')
        obj('dormer_roof', g_box(1.1, 0.12, 1.1), mat_pbr('clay_roof_tiles', uv_scale=1.0), (x + 0.6, h + 1.05, -13.2), (0.4, 0, 0), parent=ST, ink=0, share='dormer_roof')
        bump('facade_dormer', 2)
    for cx, cz in ((x - 1.0, -13.5), (x + 1.0, -12.5)):
        obj('chimpot', g_cyl(0.09, 0.11, 0.28, 8), mat_pbr('brick_wall_02', uv_scale=1.0), (cx, h + 1.45, cz), parent=ST, ink=0, share='chimpot')
    bump('facade_chimney', 2)
    if i == 2:
        obj('bay', g_box(1.5, 2.4, 0.45), mat_pbr(PLASTER[2], uv_scale=1.0), (x, 1.2, FRONT_Z + 0.2), parent=ST, ink=0, share='bay')
        obj('bay_roof', g_box(1.7, 0.1, 0.6), mat_pbr('clay_roof_tiles', uv_scale=1.0), (x, 2.45, FRONT_Z + 0.2), parent=ST, ink=0, share='bay_roof')
        bump('facade_bay', 2)

for i in range(6):
    dress_facade(i)

# side facades (fronts face +/-X; windows at z=-3.05/-0.95, y=3.8)
for sx, fx in ((-1, -12.5), (1, 12.5)):
    off = 0.14 if sx < 0 else -0.14
    for wz in (-3.05, -0.95):
        obj('fbox_s', g_box(0.24, 0.2, 0.95), mat_pbr('brown_planks_03', uv_scale=1.0), (fx + off, 3.24, wz), parent=ST, ink=0, share='fbox_s')
        for k in range(5):
            fz = wz - 0.36 + k * 0.18
            obj('flower_s', g_sphere(0.07, 8, 6), RC(FLOWER_MATS), (fx + off, 3.38, fz), parent=ST, ink=0, share='flower_s')
        bump('facade_flowers', 6)
    obj('pipe_s', g_cyl(0.05, 0.05, 5.5, 8), mat_toon('#3a3a40', 0.7), (fx + off * 0.4, 2.75, -4.0), parent=ST, ink=0, share='pipe_s')
    obj('plinth_s', g_box(0.1, 0.5, 4.2), mat_pbr('stone_tiles', uv_scale=1.0), (fx + off * 0.2, 0.25, -2), parent=ST, ink=0, share='plinth_s')
    obj('cornice_s', g_box(0.12, 0.14, 4.35), mat_pbr('stone_tiles', uv_scale=1.0), (fx + off * 0.15, 5.42, -2), parent=ST, ink=0, share='cornice_s')
    bump('facade_side', 3)

# construction rigging cables: facade chimneys -> tower platforms
def rigging(x1, y1, z1, x2, y2, z2):
    pts = []
    for j in range(6):
        u = j / 5.0
        pts.append((x1 + (x2 - x1) * u, y1 + (y2 - y1) * u - 0.5 * math.sin(math.pi * u), z1 + (z2 - z1) * u))
    obj('rig', g_tube(pts, 0.025, 6), mat_toon('#1c1a18', 0.8), parent=ST, ink=0, share='rig')
    bump('facade_rig')
rigging(-11, 5.0, -11.4, -2.5, 6.5, -6.8)
rigging(10.5, 5.8, -11.4, 2.5, 7.5, -6.8)

# ---- trees: de-lollipop the canopies (irregular blobs + wood trunks) ----
def enhance_tree(g):
    for ch in list(g.children):
        if ch.name.startswith('leaf'):
            ch.scale = (R2(0.7, 1.15), R2(0.7, 1.15), R2(0.7, 1.15))
            ch.location = (ch.location.x + R2(-0.2, 0.2), ch.location.y + R2(-0.15, 0.15), ch.location.z + R2(-0.2, 0.2))
        elif ch.name.startswith('trunk'):
            if ch.data and ch.data.materials: ch.data.materials[0] = mat_pbr('brown_planks_03', uv_scale=1.0)
    for _ in range(4):
        a = R2(0, 6.28); rr = R2(0.3, 1.1)
        s = R2(0.5, 1.0)
        bm = g_sphere(s, 12, 8)
        bmesh.ops.scale(bm, vec=(1.0, 0.7, 1.0), verts=bm.verts)
        obj('leaf2', bm, RC((LEAF_GREEN, LEAF_GREEN2)), (math.cos(a) * rr, R2(3.2, 4.6), math.sin(a) * rr), parent=g, ink=0, share='leaf2', smooth=True)
    bump('tree_enhance', 4)

for _o in list(S.objects):
    if _o.name.startswith('tree'):
        enhance_tree(_o)
for _tx, _tz, _th, _sd in ((-13.5, 5.5, 4.6, 11), (13.5, 6.0, 4.4, 12)):
    _nt = build_tree(ST, _tx, _tz, _th, _sd)
    enhance_tree(_nt)

# ---- clouds: flatten + more of them; birds: 4 more ----
for c in CLOUDS:
    for ch in c['g'].children:
        ch.scale = (1.0, 0.5, 1.0)
for i in range(4):
    g = grp('cloud', (-18 + i * 9, 12 + (i % 3), -26 - (i % 2) * 3), parent=ST)
    for dx, s in ((0, 1.2), (1.1, 0.85), (-1.0, 0.7), (0.4, 0.6)):
        bm = g_sphere(s, 12, 8)
        bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
        obj('puff', bm, CLOUD_MAT, (dx, 0.1, 0), parent=g, ink=0, smooth=True, shadow=False, share='cloudpuff')
    CLOUDS.append({'g': g, 'x0': -18 + i * 9, 'y': 12 + (i % 3), 'z': -26 - (i % 2) * 3, 'sp': 0.006 + i * 0.002})
    bump('clouds', 4)
for i in range(4):
    g = grp('bird', (-14 + i * 3, 10 + i * 0.6, -16 - i * 2), parent=ST)
    wl = obj('wing_l', g_plane(0.35, 0.12), BIRD_MAT, (-0.18, 0, 0), (0, 0, 0.4), parent=g, ink=0, shadow=False)
    wr = obj('wing_r', g_plane(0.35, 0.12), BIRD_MAT, (0.18, 0, 0), (0, 0, -0.4), parent=g, ink=0, shadow=False)
    BIRDS.append({'g': g, 'wl': wl, 'wr': wr, 'ph': 5 + i * 1.1, 'y': 10 + i * 0.6, 'z': -16 - i * 2, 'sp': 0.05 + i * 0.005})
    bump('birds')

# ---- tower detail: rivets, deck planks, kiosk glass, arch braces ----
try:
    IRON.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.55
except Exception:
    pass
def rivet(x, y, z):
    obj('rivet', g_sphere(0.055, 8, 6), IRON, (x, y, z), parent=TOWER_GROUP, ink=0, share='rivet', smooth=True)
    bump('tower_rivets')
for u in (0.0, 0.25, 0.5, 0.75, 1.0):
    hw = leg_hw(u); y = u * 2.77
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, y, sz * hw)
for h, hw in ((2.77, 1.45), (4.17, 1.15), (5.58, 0.85)):
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, h, sz * hw)
for i in range(6):
    u = i / 5.0; h = 5.58 + (13.38 - 5.58) * u; hw = 0.85 - (0.85 - 0.30) * u
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, h, sz * hw)
for pz in (-1.2, -0.6, 0.0, 0.6, 1.2):
    obj('deckplank', g_box(2.9, 0.03, 0.5), mat_pbr('brown_planks_03', uv_scale=1.0), (0, 2.79, pz), parent=TOWER_GROUP, ink=0, share='deckplank')
    bump('tower_deck', 1)
for kx, kz in ((0.8, 0.8), (-0.8, -0.8)):
    obj('kiosk_win', g_box(0.3, 0.2, 0.03), mat_toon('#2e3a44', 0.15, 0.6), (kx, 3.05, kz + 0.26), parent=TOWER_GROUP, ink=0, share='kiosk_win')
    bump('tower_kiosk', 1)
_hw0 = leg_hw(0.0)
for _i in range(4):
    _pa = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))][_i]
    _pb = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))][(_i + 1) % 4]
    _mid = (_pa + _pb) * 0.5
    beam((_pa.x, 0.9, _pa.z), (_pb.x, 0.9, _pb.z), 0.06, IRON, TOWER_GROUP, 'arch_lintel')
    beam((_pa.x, 0.9, _pa.z), (_mid.x, 1.35, _mid.z), 0.05, IRON, TOWER_GROUP, 'arch_diag')
    beam((_pb.x, 0.9, _pb.z), (_mid.x, 1.35, _mid.z), 0.05, IRON, TOWER_GROUP, 'arch_diag')
    bump('tower_arch', 3)

# ---- studio lighting rig: key / fill / rim + visible sun + lamp lights ----
# Glass: day = dark reflective blue-grey (real glass, not glowing yellow);
# evening = warm lit windows. Shutters/doors: real wood PBR, not flat green slabs.
def _glass_mat(name, base, metallic, rough, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(base)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = hexc(emit)
        b.inputs['Emission Strength'].default_value = emit_s
    return m
DAYGLASS = _glass_mat('dayglass', '#3a4753', 0.5, 0.12)
NIGHTGLASS = _glass_mat('nightglass', '#6a5232', 0.1, 0.4, '#ffc46a', 1.4)
WIN_GLASS_OBJS = [o for o in S.objects if o.name.startswith('win_glass')]
for _o in WIN_GLASS_OBJS:
    if _o.data and _o.data.materials: _o.data.materials[0] = DAYGLASS
WOOD_M = mat_pbr('brown_planks_03', uv_scale=1.0)
for _o in S.objects:
    if _o.name.startswith('win_shut') or _o.name.startswith('door'):
        if _o.data and _o.data.materials: _o.data.materials[0] = WOOD_M

# visible sun disc + halo (hero / cheer only — toggled per shot)
def _halo_mat():
    m = bpy.data.materials.new('sun_halo'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (-0.5, -0.5, 0.0)
    mp.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
    nt.links.new(gr.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], b.inputs['Alpha'])
    b.inputs['Emission Color'].default_value = hexc('#ff9a3c')
    b.inputs['Emission Strength'].default_value = 1.6
    b.inputs['Base Color'].default_value = hexc('#ff9a3c')
    b.inputs['Roughness'].default_value = 1.0
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
SUN_DISC_G = grp('sun_disc', (-6, 4.5, -60), parent=ST)
obj('disc_core', g_circle(1.7, 48), mat_emit('#ffb347', 6.0), (0, 0, 0), parent=SUN_DISC_G, ink=0, shadow=False)
obj('disc_halo', g_circle(6.0, 48), _halo_mat(), (0, 0, 0), parent=SUN_DISC_G, ink=0, shadow=False)
SUN_DISC_G.hide_render = True

# lamp point lights (evening only — warm pools of light, no shadows for cost)
LAMP_LIGHTS = []
for _lx, _lz in ((-6, -3), (6, -3), (-6, -4), (6, -4)):
    _ld = bpy.data.lights.new('lamp_pt', 'POINT')
    _ld.energy = 30; _ld.color = (1.0, 0.78, 0.5); _ld.shadow_soft_size = 0.4
    try: _ld.use_shadow = False
    except Exception: pass
    try: _ld.cutoff_distance = 8.0
    except Exception: pass
    _lo = bpy.data.objects.new('lamp_pt', _ld); S.collection.objects.link(_lo)
    _lo.parent = ST; _lo.location = (_lx, 2.4, _lz)
    LAMP_LIGHTS.append(_lo)

# rim / back light (separates subjects from background — studio standard)
rim = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'SUN'))
S.collection.objects.link(rim)
rim.data.energy = 1.2; rim.data.color = (0.72, 0.83, 1.0); rim.data.angle = 0.35
try: rim.data.use_shadow = False
except Exception: pass

# Per-shot studio rig. Targets (REF measured, COMPARE.md): overall warmth +0.094,
# sat 0.455, val 0.601, blue 0.428; A +0.038 / B +0.128 / C +0.108.
# The REF secret: warm key + COOL fill/sky in the same frame (temperature contrast),
# not one uniform warm grade. Val was low (0.545) and blue missing (0.339) — the dim
# cool fill + lower HDRI + higher exposure fix both.
SHOT_RIG = {
    'hook': dict(hdri='day', hstr=0.55, hrot=0,
                 sun=(52, 0, -40), sene=4.2, scol=(1.0, 0.96, 0.88), sang=0.06,
                 rim=(35, 0, 140), rene=1.3, rcol=(0.72, 0.83, 1.0),
                 fene=70, fcol=(0.80, 0.87, 1.0), expo=0.62, disc=False, lamps=False),
    'wide': dict(hdri='day', hstr=0.55, hrot=0,
                 sun=(52, 0, -40), sene=4.2, scol=(1.0, 0.96, 0.88), sang=0.06,
                 rim=(35, 0, 140), rene=1.3, rcol=(0.72, 0.83, 1.0),
                 fene=85, fcol=(0.80, 0.87, 1.0), expo=0.62, disc=False, lamps=False),
    'heat': dict(hdri='day', hstr=0.45, hrot=0,
                 sun=(26, 0, 35), sene=3.4, scol=(1.0, 0.78, 0.45), sang=0.12,
                 rim=(30, 0, 150), rene=1.1, rcol=(1.0, 0.80, 0.55),
                 fene=55, fcol=(0.78, 0.85, 1.0), expo=0.55, disc=False, lamps=False),
    'hero': dict(hdri='sunset', hstr=0.9, hrot=180,
                 sun=(68, 0, -12), sene=2.8, scol=(1.0, 0.62, 0.30), sang=0.25,
                 rim=(55, 0, 160), rene=1.8, rcol=(1.0, 0.68, 0.38),
                 fene=45, fcol=(0.62, 0.70, 1.0), expo=0.50, disc=True, lamps=True),
    'cheer': dict(hdri='sunset', hstr=0.9, hrot=180,
                  sun=(68, 0, -12), sene=3.0, scol=(1.0, 0.65, 0.34), sang=0.25,
                  rim=(55, 0, 160), rene=1.8, rcol=(1.0, 0.68, 0.38),
                  fene=55, fcol=(0.65, 0.72, 1.0), expo=0.55, disc=True, lamps=True),
}

def apply_shot_light(sid):
    R = SHOT_RIG.get(sid, SHOT_RIG['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if R['hdri'] in HDRI_NODES:
        nt.links.new(HDRI_NODES[R['hdri']].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = R['hstr']
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(R['hrot']))
    sun.rotation_euler = (math.radians(R['sun'][0]), 0, math.radians(R['sun'][1]))
    sun.data.energy = R['sene']; sun.data.color = R['scol']; sun.data.angle = R['sang']
    rim.rotation_euler = (math.radians(R['rim'][0]), 0, math.radians(R['rim'][1]))
    rim.data.energy = R['rene']; rim.data.color = R['rcol']
    fill.data.energy = R['fene']; fill.data.color = R['fcol']
    try: fill.data.size = 8.0
    except Exception: pass
    S.view_settings.exposure = R['expo']
    SUN_DISC_G.hide_render = not R['disc']
    for _ll in LAMP_LIGHTS: _ll.hide_render = not R['lamps']
    _gm = NIGHTGLASS if sid in ('hero', 'cheer') else DAYGLASS
    for _o in WIN_GLASS_OBJS:
        if _o.data and _o.data.materials: _o.data.materials[0] = _gm

# ---- counts ----
try:
    _notes = os.path.join(os.path.dirname(ASSETS), 'notes')
    os.makedirs(_notes, exist_ok=True)
    with open(os.path.join(_notes, 'density_counts.json'), 'w') as _f:
        _json.dump({'counts': COUNTS, 'total': sum(COUNTS.values())}, _f, indent=1)
except Exception as _e:
    print('WARN density counts write failed:', _e)
print('DENSITY total objects added:', sum(COUNTS.values()))
for _k in sorted(COUNTS): print('DENSITY ', _k, COUNTS[_k])

# Own-kit part e3: REALISM v2 (Dec 11) — high-poly trees, weathered iron, physical light, real sky.
# Runs after e2_density (ST, TOWER_GROUP, IRON, CLOUDS, BIRDS, SHOT_RIG, SUN_DISC_G,
# apply_shot_light, get_model/dup_tree, LAMP_LIGHTS, NIGHTGLASS/DAYGLASS exist) and
# before e_cards_cam / f_drive (the render loop).
# User bars (Dec 11 16:15-16:26 IST):
#  - best models only, HIGH POLY (detail in geometry; counts reported, never silently swapped)
#  - ultra-realistic PBR everywhere + ultra-realistic sky (real HDRI clouds, visible sun)
#  - 100% physical lighting: real sun intensity + colour temperature per time of day,
#    inverse-square falloff, real shadows, true GI bounce (irradiance volume, baked),
#    correct exposure, HDRI as a real light source. NO fake glow cards, NO flat ambient wash.
#  - perfect shading (soft graded shadows, clean highlight rolloff, rich mid-tones) +
#    ultra-premium feel ("does this look like a premium studio production, or a render?")
import math as _m

# ---- HDRI picks (VERIFIED Dec 11 by local Cycles sky-test from the real cameras) ----
# DAY = kloppenheim_06_puresky: deep blue + real scattered clouds, clean at hrot=0
#   (wide test render: blue sky, real cumulus, no streaks under AgX).
# SUNSET = kiara_8_sunset: strongest low golden sun (el 7.7 deg, peak/mean 4.6),
#   deep blue upper sky + golden horizon = warm/cool temperature contrast.
#   the_sky_is_on_fire REJECTED (pink/lavender clouds = repeats the old flat look);
#   belfast REJECTED (weak sun peak/mean 1.5 = flat lavender-grey).
#   Sky-test: hrot=0 puts kiara's sun IN the hero frame (upper right, real size);
#   hrot=180 looks at desert hills (wrong azimuth).
DAY_HDRI = 'kloppenheim_06_puresky'
SUNSET_HDRI = 'kiara_8_sunset'
SUNSET_ROT = 0

R3 = random.Random(20261211)

def _delete_hierarchy(o):
    for ch in list(o.children):
        _delete_hierarchy(ch)
    try:
        bpy.data.objects.remove(o, do_unlink=True)
    except Exception:
        pass

# ================= A. REMOVE FAKES: blob clouds + fake sun disc =================
# Cartoon sphere-clouds and the emission sun-disc/halo are banned by the physics order:
# the sky is the real HDRI now (clouds + sun come from it, lit by it).
for _c in list(CLOUDS):
    try:
        _delete_hierarchy(_c['g'])
    except Exception:
        pass
CLOUDS.clear()
try:
    _delete_hierarchy(SUN_DISC_G)
    print('e3: fake sun disc/halo removed (HDRI sun is the real sun now)')
except Exception as _e:
    print('e3: sun disc already gone:', _e)
print('e3: blob clouds removed (HDRI sky carries real clouds now)')

# ================= B. OLD TREES OUT (olive-blob spheres) =================
_old = [o for o in list(S.objects) if o.name.startswith('tree') and o.type == 'EMPTY' and o.parent == ST]
for _t in _old:
    _delete_hierarchy(_t)
print('e3: removed', len(_old), 'old procedural trees')

# ================= C. HERO TREES — FOUND high-poly Poly Haven CC0 =================
# Poly counts (from api.polyhaven.com/info, verified Dec 11):
#   island_tree_02: 1,762,064 polys, 8.5 m — coastal tree, dense wind-sculpted canopy
#   searsia_burchellii: 1,427,042 polys, 8.4 m — broadleaf shrub-tree
#   fir_sapling: 433,021 polys, 2.7 m — small conifer accent
# Imported ONCE each (shared mesh data), instanced via linked duplicates.
# No decimation: full poly kept (see final report for the counts).
HERO_TREES = [
    ('island_tree_02', (-9, -6), 1.00, 0.4),
    ('island_tree_02', (11, 3), 0.90, 2.1),
    ('island_tree_02', (-12, -9), 1.05, 4.0),
    ('searsia_burchellii', (9.5, -7), 1.00, 1.2),
    ('searsia_burchellii', (-13.5, 5.5), 0.95, 3.3),
    ('fir_sapling', (-11, 2), 1.6, 0.0),
    ('fir_sapling', (13.5, 6.0), 1.4, 0.8),
]
TREE_POLY = {'island_tree_02': 1762064, 'searsia_burchellii': 1427042, 'fir_sapling': 433021}
_hero_tris = 0
for _slug, (_x, _z), _sc, _rot in HERO_TREES:
    _top = get_model(_slug)
    if _top is None:
        print('e3 WARN: hero tree missing:', _slug)
        continue
    _o = dup_tree(_top, ST, loc=(_x, 0, _z), rot=(0, _rot, 0), scale=_sc)
    if _o is not None:
        _hero_tris += TREE_POLY.get(_slug, 0)
        print('e3: hero tree', _slug, 'at', (_x, _z), 'scale', _sc, '->',
              f"{TREE_POLY.get(_slug, 0):,} polys")
print(f'e3: hero trees total in render: {_hero_tris:,} tris (mesh data shared: '
      f'{sum(TREE_POLY.values()):,} unique)')

# ================= D. BUILT PLANE TREES (Paris plane tree — no good free model exists) ==
# Closest free models are coastal/conifer species; a Paris plane tree (Platanus) is
# BUILT: real bark_platanus PBR (the actual Paris plane-tree bark) on a tapered,
# bevelled trunk + modelled branches, canopy of REAL leaf-sheet cards
# (island_tree_01 leaves diffuse + alpha cutout + normal) + leaf-textured puffs.
def _leaf_mat():
    key = 'leaf_real'
    if key in MATS:
        return MATS[key]
    diff = _find_tex('island_tree_01_leaves', 'diff')
    m = bpy.data.materials.new('leaf_real'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], t.inputs[0])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        nor = _find_tex('island_tree_01_leaves', 'nor')
        if nor:
            ntex = nt.nodes.new('ShaderNodeTexImage'); ntex.image = bpy.data.images.load(nor, check_existing=True)
            ntex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(tc.outputs['UV'], ntex.inputs[0])
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(ntex.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        alp = _find_tex('island_tree_01_leaves', 'alpha')
        if alp:
            atex = nt.nodes.new('ShaderNodeTexImage'); atex.image = bpy.data.images.load(alp, check_existing=True)
            atex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(tc.outputs['UV'], atex.inputs[0])
            nt.links.new(atex.outputs['Color'], b.inputs['Alpha'])
    else:
        b.inputs['Base Color'].default_value = hexc('#4a7a2e')
    b.inputs['Roughness'].default_value = 0.85
    try:
        b.inputs['Subsurface Weight'].default_value = 0.25
        b.inputs['Subsurface Color'].default_value = hexc('#7fae4a')
    except Exception:
        pass
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    m.use_backface_culling = False
    MATS[key] = m
    return m

LEAF_M = _leaf_mat()
BARK_M = mat_pbr('bark_platanus', uv_scale=1.5)
LEAF_PUFF_M = mat_pbr('island_tree_01_leaves', uv_scale=1.0)

def build_plane_tree(parent, x, z, h=7.0, seed=0):
    """BUILT Paris plane tree: bevelled trunk + modelled branches + leaf-card canopy.
    ~3.5k tris (trunk 400 + branches 800 + cards 100 + puffs 2.2k)."""
    rnd = random.Random(7100 + seed)
    g = grp('plane_tree', (x, 0, z), parent=parent)
    trunk_h = h * 0.42
    obj('trunk', g_cyl(0.13, 0.24, trunk_h, 12), BARK_M, (0, trunk_h / 2, 0), parent=g, ink=0)
    # branches: tapered cylinders, quaternion-aimed outward/up
    for i in range(7):
        a = i / 7 * 6.283 + rnd.uniform(-0.35, 0.35)
        lean = rnd.uniform(0.45, 0.95)
        blen = rnd.uniform(1.1, 2.0)
        d = Vector((math.sin(lean) * math.cos(a), math.cos(lean), math.sin(lean) * math.sin(a)))
        o = obj('branch', g_cyl(0.025, 0.085, blen, 8), BARK_M,
                (d.x * blen / 2, trunk_h + d.y * blen / 2 - 0.15, d.z * blen / 2), parent=g, ink=0)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
    # canopy: real leaf-sheet cards (alpha cutout) in an ellipsoid cloud
    cx, cy, cz = 0, trunk_h + h * 0.26, 0
    for i in range(26):
        th = rnd.uniform(0, 6.283); ph = rnd.uniform(0, 3.1416)
        rr = rnd.uniform(0.55, 1.0)
        px = cx + math.sin(ph) * math.cos(th) * 1.7 * rr
        py = cy + math.cos(ph) * 1.05 * rr
        pz = cz + math.sin(ph) * math.sin(th) * 1.7 * rr
        s = rnd.uniform(0.45, 0.8)
        o = obj('leafcard', g_plane(0.55, 0.42), LEAF_M, (px, py, pz),
                (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)),
                parent=g, ink=0, shadow=True)
        o.scale = (s, s, s)
    # leaf-textured puffs for volume behind the cards
    for i in range(7):
        th = rnd.uniform(0, 6.283); ph = rnd.uniform(0.4, 2.7)
        rr = rnd.uniform(0.3, 0.85)
        px = cx + math.sin(ph) * math.cos(th) * 1.4 * rr
        py = cy + math.cos(ph) * 0.9 * rr
        pz = cz + math.sin(ph) * math.sin(th) * 1.4 * rr
        obj('leafpuff', g_sphere(rnd.uniform(0.45, 0.75), 10, 8), LEAF_PUFF_M,
            (px, py, pz), parent=g, ink=0, smooth=True)
    return g

for _bx, _bz, _bh, _bs in ((-16, -12, 7.5, 1), (16, -10, 7.0, 2), (2, -16, 8.0, 3)):
    build_plane_tree(ST, _bx, _bz, _bh, _bs)
print('e3: 3 BUILT plane trees placed (far background, bark_platanus + real leaf cards)')

# ================= E. TOWER IRON — procedural weathered rust =================
# Rebuild IRON in place (all tower objects share it): rusty_painted_metal base,
# rust_coarse_01 patches driven by noise, vertical weather streaks, bare-metal
# edge wear from pointiness, real roughness + normal + displacement bump.
def _rebuild_iron():
    m = IRON; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    def _img(slug, kind, cs):
        p = _find_tex(slug, kind)
        if not p:
            return None
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p, check_existing=True)
        t.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs[0], t.inputs[0])
        return t
    d1 = _img('rusty_painted_metal', 'diff', 'sRGB')
    d2 = _img('rust_coarse_01', 'diff', 'sRGB')
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 2.5; nse.inputs['Detail'].default_value = 2.5
    nse.inputs['Roughness'].default_value = 0.7
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'
    if d1 and d2:
        nt.links.new(d1.outputs['Color'], mx.inputs[1])
        nt.links.new(d2.outputs['Color'], mx.inputs[2])
        nt.links.new(nse.outputs['Fac'], mx.inputs[0])
        base = mx.outputs[0]
    elif d1:
        base = d1.outputs['Color']
    else:
        base = None
    # vertical weather streaks: noise stretched along V, dark rust, 35% mix
    mp2 = nt.nodes.new('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (1.5, 9.0, 1.5)
    nt.links.new(tc.outputs['UV'], mp2.inputs[0])
    nse2 = nt.nodes.new('ShaderNodeTexNoise')
    nse2.inputs['Scale'].default_value = 3.0; nse2.inputs['Detail'].default_value = 2.0
    nt.links.new(mp2.outputs[0], nse2.inputs['Vector'])
    ramp2 = nt.nodes.new('ShaderNodeValToRGB')
    ramp2.color_ramp.elements[0].position = 0.45; ramp2.color_ramp.elements[0].color = (0.16, 0.07, 0.04, 1)
    ramp2.color_ramp.elements[1].position = 0.75; ramp2.color_ramp.elements[1].color = (0.55, 0.28, 0.16, 1)
    nt.links.new(nse2.outputs['Fac'], ramp2.inputs[0])
    mx2 = nt.nodes.new('ShaderNodeMixRGB'); mx2.blend_type = 'MIX'; mx2.inputs[0].default_value = 0.35
    if base is not None:
        nt.links.new(base, mx2.inputs[1])
    nt.links.new(ramp2.outputs['Color'], mx2.inputs[2])
    # edge wear: pointiness -> bare metal on sharp edges
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    ramp3 = nt.nodes.new('ShaderNodeValToRGB')
    ramp3.color_ramp.elements[0].position = 0.25; ramp3.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp3.color_ramp.elements[1].position = 0.6; ramp3.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(geo.outputs['Pointiness'], ramp3.inputs[0])
    mx3 = nt.nodes.new('ShaderNodeMixRGB'); mx3.blend_type = 'MIX'
    nt.links.new(mx2.outputs[0], mx3.inputs[1])
    mx3.inputs[2].default_value = (0.52, 0.48, 0.44, 1.0)  # worn bare iron
    nt.links.new(ramp3.outputs['Color'], mx3.inputs[0])
    nt.links.new(mx3.outputs[0], b.inputs['Base Color'])
    # metallic: 0.55 base, 0.9 on worn edges (Math nodes: 0.55 + wear * 0.35)
    _mm = nt.nodes.new('ShaderNodeMath'); _mm.operation = 'MULTIPLY'
    _mm.inputs[1].default_value = 0.35
    nt.links.new(ramp3.outputs['Color'], _mm.inputs[0])
    _ma = nt.nodes.new('ShaderNodeMath'); _ma.operation = 'ADD'
    _ma.inputs[1].default_value = 0.55
    nt.links.new(_mm.outputs[0], _ma.inputs[0])
    nt.links.new(_ma.outputs[0], b.inputs['Metallic'])
    # roughness from the rust map
    r1 = _img('rusty_painted_metal', 'rough', 'Non-Color')
    if r1:
        rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = 0.9
        nt.links.new(r1.outputs['Color'], rm.inputs[0])
        nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.8
    # normal + displacement bump
    n1 = _img('rusty_painted_metal', 'nor', 'Non-Color')
    nm = None
    if n1:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(n1.outputs['Color'], nm.inputs['Color'])
    dp = _img('rust_coarse_01', 'disp', 'Non-Color')
    if dp:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.4
        try: bp.inputs['Distance'].default_value = 0.03
        except Exception: pass
        nt.links.new(dp.outputs['Color'], bp.inputs['Height'])
        if nm is not None:
            nt.links.new(nm.outputs['Normal'], bp.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    elif nm is not None:
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
    print('e3: IRON rebuilt — weathered rust (2 rust maps + streaks + edge wear + bump)')

_rebuild_iron()

# ================= F. FACADES — aged plaster + base grime =================
def _add_grime(mat, strength=0.7):
    """Multiply a vertical grime gradient (dark at the base) into Base Color."""
    if mat is None or not mat.use_nodes:
        return
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.5, 0.48, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.4; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = strength
    nt.links.new(src, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])

for _slug in ('white_plaster_rough_01', 'yellow_plaster', 'grey_plaster'):
    _add_grime(mat_pbr(_slug, uv_scale=2.0), 0.7)
_aged = mat_pbr('worn_mossy_plasterwall', uv_scale=2.0)
_add_grime(_aged, 0.6)
_walls = [o for o in S.objects if o.name.startswith('facade_wall')]
for _i, _w in enumerate(_walls):
    if _i in (1, 4) and _w.data and _w.data.materials:
        _w.data.materials[0] = _aged
print('e3: facades — 2 of', len(_walls), 'walls swapped to aged mossy plaster + grime on all')

# ================= G. GROUND — dirt is real dirt + leaf litter =================
def _mix_ground(base_slug, mix_slug):
    """Noise-mix of two full PBR sets (diff/nor/rough each mixed by the same noise)."""
    m = bpy.data.materials.new('ground_' + base_slug + '_' + mix_slug)
    m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (6.0, 6.0, 6.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 1.6; nse.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    for kind, inp, cs in (('diff', 'Base Color', 'sRGB'), ('nor', 'Normal', 'Non-Color'),
                          ('rough', 'Roughness', 'Non-Color')):
        p1 = _find_tex(base_slug, kind); p2 = _find_tex(mix_slug, kind)
        if not p1 and not p2:
            continue
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'
        nt.links.new(nse.outputs['Fac'], mx.inputs[0])
        for j, p in ((1, p1), (2, p2)):
            if p:
                t = nt.nodes.new('ShaderNodeTexImage')
                t.image = bpy.data.images.load(p, check_existing=True)
                t.image.colorspace_settings.name = cs
                nt.links.new(mp.outputs[0], t.inputs[0])
                nt.links.new(t.outputs['Color'], mx.inputs[j])
        if kind == 'nor':
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(mx.outputs[0], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        elif kind == 'rough':
            rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'
            rm.inputs[1].default_value = 1.0
            nt.links.new(mx.outputs[0], rm.inputs[0])
            nt.links.new(rm.outputs[0], b.inputs['Roughness'])
        else:
            nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return m

_dirt_m = _mix_ground('park_dirt', 'brown_mud_leaves_01')
for _o in S.objects:
    if _o.name == 'dirt' and _o.data and _o.data.materials:
        _o.data.materials[0] = _dirt_m
print('e3: dirt ground = park_dirt x brown_mud_leaves_01 noise-mix (no flat tan expanses)')
# extra leaf litter on the dirt patch (real leaf cards, autumn tints)
for _i in range(60):
    _x = R3.uniform(-6, 7); _z = R3.uniform(-1, 8)
    if near_actor(_x, _z, 1.2):
        continue
    _mi = R3.randrange(len(LEAF_MATS))
    o = obj('leaflit', g_plane(0.09, 0.06), LEAF_MATS[_mi], (_x, 0.03, _z),
            (-P2, 0, R3.uniform(0, 6.28)), parent=ST, ink=0, share='leaflit%d' % _mi)

# ================= H. PHYSICAL LIGHTING (100% real-life physics) =================
# AgX: filmic highlight rolloff — no clipped whites, no crushed blacks (premium shades).
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'None'
# EEVEE: soft shadow pool up for smoother shadow gradients
try:
    S.eevee.shadow_pool_size = 2048
except Exception:
    pass
try:
    S.eevee.use_shadow_jitter = True
except Exception:
    pass

def _add_hdri(key, slug):
    p = _hdri_path(slug)
    if not p:
        print('e3 WARN: hdri missing', slug)
        return
    img = bpy.data.images.load(p, check_existing=True)
    img.colorspace_settings.name = 'Linear Rec.709'
    t = W.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = img
    W.node_tree.links.new(MAP_NODE.outputs['Vector'], t.inputs['Vector'])
    HDRI_NODES[key] = t
    print('e3: HDRI', key, '=', slug)

_add_hdri('day', DAY_HDRI)
_add_hdri('sunset', SUNSET_HDRI)

# Physical rig. Sun energy is irradiance (W/m^2): bright day ~4-5, low golden sun ~2.5.
# Colour = blackbody temperature: day 6500K, afternoon 4500K, golden hour 3200K.
# Sun angle: real sun is 0.53 deg (0.009 rad); we use 0.05-0.12 rad — hazy-sky soft
# shadows, still a real sun disc, not a point. Fill = SKY BOUNCE only (large soft
# area light, 6-12 W — the light the sky itself throws back), never a flat wash.
# Rim = sky/edge light. Point lamps: Blender physical inverse-square falloff (default).
PHYS_RIG = {
    'hook': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(55, -35, 4.5, (1.0, 0.96, 0.90), 0.05),
                 rim=(35, 140, 1.5, (0.75, 0.85, 1.0)),
                 fene=12, fcol=(0.85, 0.90, 1.0), expo=0.0, lamps=False),
    'wide': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(55, -35, 4.5, (1.0, 0.96, 0.90), 0.05),
                 rim=(35, 140, 1.5, (0.75, 0.85, 1.0)),
                 fene=12, fcol=(0.85, 0.90, 1.0), expo=0.0, lamps=False),
    'heat': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(35, 25, 3.8, (1.0, 0.85, 0.62), 0.08),
                 rim=(30, 150, 1.2, (1.0, 0.82, 0.60)),
                 fene=10, fcol=(0.80, 0.86, 1.0), expo=0.0, lamps=False),
    'hero': dict(hdri='sunset', hstr=1.0, hrot=SUNSET_ROT,
                 sun=(8, -10, 2.6, (1.0, 0.62, 0.30), 0.12),
                 rim=(15, 160, 1.8, (1.0, 0.68, 0.38)),
                 fene=6, fcol=(0.65, 0.72, 1.0), expo=0.1, lamps=True),
    'cheer': dict(hdri='sunset', hstr=1.0, hrot=SUNSET_ROT,
                  sun=(8, -10, 2.6, (1.0, 0.62, 0.30), 0.12),
                  rim=(15, 160, 1.8, (1.0, 0.68, 0.38)),
                  fene=6, fcol=(0.65, 0.72, 1.0), expo=0.1, lamps=True),
}

def apply_shot_light(sid):
    """OVERRIDES e2's studio rig: 100% physical light, no fake cards, no flat wash."""
    R = PHYS_RIG.get(sid, PHYS_RIG['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if R['hdri'] in HDRI_NODES:
        nt.links.new(HDRI_NODES[R['hdri']].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = R['hstr']  # HDRI as a REAL light source (1.0)
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(R['hrot']))
    sun.rotation_euler = (math.radians(R['sun'][0]), 0, math.radians(R['sun'][1]))
    sun.data.energy = R['sun'][2]; sun.data.color = R['sun'][3]; sun.data.angle = R['sun'][4]
    rim.rotation_euler = (math.radians(R['rim'][0]), 0, math.radians(R['rim'][1]))
    rim.data.energy = R['rim'][2]; rim.data.color = R['rim'][3]
    fill.data.energy = R['fene']; fill.data.color = R['fcol']
    try:
        fill.data.size = 8.0  # big soft source = soft graded shadows
    except Exception:
        pass
    S.view_settings.exposure = R['expo']
    for _ll in LAMP_LIGHTS:
        _ll.hide_render = not R['lamps']
    _gm = NIGHTGLASS if sid in ('hero', 'cheer') else DAYGLASS
    for _o in WIN_GLASS_OBJS:
        if _o.data and _o.data.materials:
            _o.data.materials[0] = _gm

# ================= I. TRUE GI BOUNCE — irradiance volume, baked for this job's shot ====
# One job = one frame = one shot in the 15-frame batch, so bake with that shot's
# light. (For multi-frame full runs the first frame's shot is used; bounce error
# across a shot change is small and the HDRI ambient still carries the scene.)
# GATED: the bake hard-crashes headless Blender where EEVEE has no GPU
# (VM: no Vulkan/libEGL -> SIGABRT inside lightprobe_cache_bake, prints lost).
# Default OFF — HDRI image-based lighting is the real bounce source. Enable on a
# GPU runner only via OWKKT_GI_BAKE=1, one test frame first.
GI_BAKED = False
if os.environ.get('OWKKT_GI_BAKE', '0') != '1':
    print('e3: GI bake OFF (OWKKT_GI_BAKE!=1) — HDRI IBL carries the bounce')
else:
    try:
        _probe = bpy.data.lightprobes.new('plaza_probe', 'VOLUME')  # irradiance volume
        _po = bpy.data.objects.new('plaza_probe', _probe)
        S.collection.objects.link(_po)
        _po.location = (0, 5, -3)
        _po.scale = (16, 6, 16)
        _probe.resolution_x = 8
        _probe.resolution_y = 4
        _probe.resolution_z = 8
        _first_sid = 'hook'
        try:
            _ff = FR[0] if FR else 0
            _first_sid = next(f['sid'] for f in FRAMES if f['f'] == _ff)
        except Exception:
            pass
        apply_shot_light(_first_sid)
        bpy.ops.object.lightprobe_cache_bake()
        GI_BAKED = True
        print('e3: GI irradiance volume BAKED for shot', _first_sid, '(true bounce light)')
    except Exception as _e:
        print('e3: GI bake skipped (HDRI ambient carries bounce instead):', _e)

# ================= J. SCENE TOTALS =================
_tot_tris = 0
_tot_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot_tris += len(_o.data.polygons)
            _tot_objs += 1
        except Exception:
            pass
print(f'e3 DONE: mesh objects={_tot_objs} total tris={_tot_tris:,} '
      f'(hero trees {_hero_tris:,}) GI_baked={GI_BAKED} view_transform=AgX')

# Own-kit part e4: V4 FIX ROUND (Dec 11, user order: "Do as the list and check
# first colour and lighting dude it's also important").
# Runs after e3_realism (IRON, PHYS_RIG, apply_shot_light, LEAF_M, plane trees,
# HDRI_NODES, MAP_NODE all exist) and before e_cards_cam / f_drive.
#
# V3 VERDICT (GitHub run 48770794534, 15 frames viewed, REF-only ~6.0/10):
#  1. tower WHITE (regression)  2. sunset has NO sunset  3. trees fake/black puffs
#  4. facades flat  5. ground flat tan in wides  6. day clouds streak vertically
#
# ROOT CAUSES FOUND THIS ROUND (verified locally, not guessed):
#  R1. WORLD HDRI USES THE WRONG NODE. d_paris/e3 build the sky with
#      ShaderNodeTexImage (FLAT mapping) instead of ShaderNodeTexEnvironment
#      (equirect). In Blender 5.3 `tex.texture_mapping='EQUIRECT'` is read-only,
#      so the flat node can never be equirect. The flat-mapped sky smears the
#      HDRI: the sun lands in the wrong place (or below the horizon), the zenith
#      stretches into vertical cloud streaks, and the sky reads as a flat blue
#      gradient. FIX: rebuild the world HDRI nodes as TexEnvironment.
#  R2. e3's hero/cheer SUN LAMP IS NEARLY OVERHEAD. e3 wrote sun=(8,-10,...)
#      meaning (elevation 8, azimuth -10) but apply_shot_light feeds [0] straight
#      into rotation_euler.x = tilt-from-vertical. Verified in Blender:
#      rot (8,-10) -> light comes FROM azimuth 260, elevation 82 deg. A golden-
#      hour sun at 82 deg elevation is physically wrong: no long shadows, no
#      raking warm light, flat top-down "daylight" on the sunset shots.
#      FIX: rotation (82, 0, 190) -> light FROM azimuth 100, elevation 8 deg,
#      matching the kiara HDRI sun (see R3). Rim likewise corrected.
#  R3. KIARA SUN POSITION, MEASURED (local Cycles sky sweep from the REAL hero
#      camera, cube-free scene, TexEnvironment): sun disc lum 431,299, elev 3.6
#      deg, brightest at HDRI u=0.616. Sweep over rotations: the disc crosses the
#      hero frame between rot 180 (left edge) and rot 225 (x=69%); rot 200 -> x=13,
#      rot 210 -> x=29, rot 220 -> x=56. rot 218 puts the disc at frame centre,
#      shining THROUGH the tower lattice (the only low-elevation opening: the
#      facades block everything below ~17 deg elevation). The warm horizon glow
#      extends well above the disc, so the upper sky reads golden near the sun.
#      (All other sunset HDRIs probed: venice sun lum 2,639, belfast 27,
#      the_sky_is_on_fire 16 = no usable disc; autumn_field sun is at 29 deg
#      but it is a blue day sky, not sunset. Kiara stays.)
#  R4. IRON: pointiness edge-wear mixes toward light-grey bare iron and thin
#      lattice beams are almost all edge -> wear dominates -> white tower.
#      FIX: wear REMOVED, metallic 0.35 flat, saturation boosted + rust-red mix.
#  R5. LEAFPUFF spheres use LEAF_PUFF_M (a leaf texture on a sphere with no
#      leaf-sheet UVs) -> render near-black. FIX: puffs DELETED, canopy rebuilt
#      from bigger real leaf cards; leaf materials saturation/value boosted.
#  R6. "LIGHT IT UP" add-on: UNFETCHABLE from this VM (Blender's own installer
#      gets HTTP 403 from extensions.blender.org, same as curl). Not used; the
#      HDRI sweep + corrected physical rig is the sunset path. (It only builds
#      light rigs anyway -- it does not manage world/environment lighting, so it
#      could never have put a visible sun in the sky.)
import math as _m

# ================= A. WORLD HDRI: TexImage (flat) -> TexEnvironment (equirect) ====
_n_fixed = 0
for _n in list(W.node_tree.nodes):
    if _n.bl_idname == 'ShaderNodeTexImage' and _n.image and \
            _n.image.filepath.lower().endswith('.hdr'):
        _env = W.node_tree.nodes.new('ShaderNodeTexEnvironment')
        _env.image = _n.image
        try:
            _env.location = _n.location
        except Exception:
            pass
        for _ln in list(_n.outputs['Color'].links):
            W.node_tree.links.new(_env.outputs['Color'], _ln.to_socket)
        for _ln in list(_n.inputs['Vector'].links):
            W.node_tree.links.new(_ln.from_socket, _env.inputs['Vector'])
        for _k, _v in list(HDRI_NODES.items()):
            # NOTE: RNA wrappers are fresh Python objects per access, so `is`
            # NEVER matches -- compare by node name (unique in the tree).
            if _v.name == _n.name:
                HDRI_NODES[_k] = _env
        W.node_tree.nodes.remove(_n)
        _n_fixed += 1
# Re-derive the dict from the new env nodes (belt & braces: image names are unique).
for _env_node in [n for n in list(W.node_tree.nodes)
                  if n.bl_idname == 'ShaderNodeTexEnvironment' and n.image]:
    _inm = _env_node.image.name
    if 'kloppenheim' in _inm:
        HDRI_NODES['day'] = _env_node
    elif 'kiara' in _inm:
        HDRI_NODES['sunset'] = _env_node
print(f'e4: world HDRI nodes rebuilt as TexEnvironment: {_n_fixed} '
      f'(flat-mapping bug fixed -- sun/sky now sample the true equirect)')

# ================= B. SUNSET: rotation sweep result + low physical sun ============
# rot 218: kiara sun disc at hero-frame centre, through the tower lattice.
PHYS_RIG['hero']['hrot'] = 218
PHYS_RIG['cheer']['hrot'] = 218
# Blender sun rotation: (tilt-from-vertical, 0, azimuth_from + 90).
# Verified: (82, 0, 190) -> light FROM azimuth 100 deg, elevation 8 deg
# = the kiara HDRI sun's real position. Rim from the same side, higher.
_HERO_SUN_ROT = (_m.radians(82), 0, _m.radians(190))
_HERO_RIM_ROT = (_m.radians(65), 0, _m.radians(190))

_orig_apply_shot_light = apply_shot_light

def apply_shot_light(sid):
    """e3's physical rig, with the hero/cheer sun corrected (R2)."""
    _orig_apply_shot_light(sid)
    if sid in ('hero', 'cheer'):
        sun.rotation_euler = _HERO_SUN_ROT
        rim.rotation_euler = _HERO_RIM_ROT
        fill.data.energy = 10.0  # lift the backlit (shadow) side so the tower stays readable
print('e4: sunset hrot=218 (sun through tower lattice); hero/cheer sun = low '
      '8-deg golden sun from azimuth 100, matching the HDRI sun')

# ================= C. IRON: rust-red, no pointiness wear, low metallic ============
def _rebuild_iron_v4():
    m = IRON; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])

    def _img(slug, kind, cs):
        p = _find_tex(slug, kind)
        if not p:
            return None
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p, check_existing=True)
        t.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs[0], t.inputs[0])
        return t

    d1 = _img('rusty_painted_metal', 'diff', 'sRGB')
    d2 = _img('rust_coarse_01', 'diff', 'sRGB')
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 2.5; nse.inputs['Detail'].default_value = 2.5
    nse.inputs['Roughness'].default_value = 0.7
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'
    if d1 and d2:
        nt.links.new(d1.outputs['Color'], mx.inputs[1])
        nt.links.new(d2.outputs['Color'], mx.inputs[2])
        nt.links.new(nse.outputs['Fac'], mx.inputs[0])
        base = mx.outputs[0]
    elif d1:
        base = d1.outputs['Color']
    else:
        base = None
    # vertical weather streaks (kept from v3 -- they were fine)
    mp2 = nt.nodes.new('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (1.5, 9.0, 1.5)
    nt.links.new(tc.outputs['UV'], mp2.inputs[0])
    nse2 = nt.nodes.new('ShaderNodeTexNoise')
    nse2.inputs['Scale'].default_value = 3.0; nse2.inputs['Detail'].default_value = 2.0
    nt.links.new(mp2.outputs[0], nse2.inputs['Vector'])
    ramp2 = nt.nodes.new('ShaderNodeValToRGB')
    ramp2.color_ramp.elements[0].position = 0.45; ramp2.color_ramp.elements[0].color = (0.16, 0.07, 0.04, 1)
    ramp2.color_ramp.elements[1].position = 0.75; ramp2.color_ramp.elements[1].color = (0.55, 0.28, 0.16, 1)
    nt.links.new(nse2.outputs['Fac'], ramp2.inputs[0])
    mx2 = nt.nodes.new('ShaderNodeMixRGB'); mx2.blend_type = 'MIX'; mx2.inputs[0].default_value = 0.35
    if base is not None:
        nt.links.new(base, mx2.inputs[1])
    nt.links.new(ramp2.outputs['Color'], mx2.inputs[2])
    # RUST-RED GUARANTEE (replaces the pointiness wear that whitened the tower):
    # boost saturation, then mix 28% toward a strong rust red-orange.
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = 1.45
    hs.inputs['Value'].default_value = 1.05
    nt.links.new(mx2.outputs[0], hs.inputs['Color'])
    mxr = nt.nodes.new('ShaderNodeMixRGB'); mxr.blend_type = 'MIX'
    mxr.inputs[0].default_value = 0.28
    mxr.inputs[2].default_value = (0.45, 0.15, 0.06, 1.0)  # rust red-orange
    nt.links.new(hs.outputs['Color'], mxr.inputs[1])
    nt.links.new(mxr.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.35  # flat: no more 0.55-0.9 wash-out
    r1 = _img('rusty_painted_metal', 'rough', 'Non-Color')
    if r1:
        rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'
        rm.inputs[1].default_value = 0.95
        nt.links.new(r1.outputs['Color'], rm.inputs[0])
        nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.85
    n1 = _img('rusty_painted_metal', 'nor', 'Non-Color')
    nm = None
    if n1:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(n1.outputs['Color'], nm.inputs['Color'])
    dp = _img('rust_coarse_01', 'disp', 'Non-Color')
    if dp:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.4
        try: bp.inputs['Distance'].default_value = 0.03
        except Exception: pass
        nt.links.new(dp.outputs['Color'], bp.inputs['Height'])
        if nm is not None:
            nt.links.new(nm.outputs['Normal'], bp.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    elif nm is not None:
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
    print('e4: IRON rebuilt v4 -- pointiness wear REMOVED, metallic 0.35 flat, '
          'saturation 1.45 + 28% rust-red mix (red-orange rust, like v2)')

_rebuild_iron_v4()

# ================= D. TREES: kill black puffs, brighten leaves, denser cards ======
def _boost_leaf_saturation(mat, sat=1.5, val=1.3):
    """Insert a Hue/Saturation node between the diffuse texture and Base Color."""
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    if src.node.bl_idname != 'ShaderNodeTexImage':
        return False
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    hs.inputs['Value'].default_value = val
    nt.links.new(src, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    return True

# D1. delete the near-black leafpuff spheres (R5)
_puffs = [o for o in list(S.objects) if o.name.startswith('leafpuff')]
for _p in _puffs:
    try:
        bpy.data.objects.remove(_p, do_unlink=True)
    except Exception:
        pass
print('e4: deleted', len(_puffs), 'near-black leafpuff spheres')

# D2. brighten the built trees' real leaf material + hero glTF leaf materials
_n_leaf = 0
if _boost_leaf_saturation(LEAF_M, 1.5, 1.35):
    _n_leaf += 1
    try:
        LEAF_M.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7
    except Exception:
        pass
for _mat in list(bpy.data.materials):
    if 'leaf' in _mat.name.lower() or 'leaves' in _mat.name.lower():
        if _boost_leaf_saturation(_mat, 1.5, 1.3):
            _n_leaf += 1
print('e4: leaf saturation/value boosted on', _n_leaf, 'leaf materials (greener, brighter)')

# D3. denser canopies on the 3 built plane trees: 18 BIGGER real leaf cards each
R4 = random.Random(20261211)
_card_n = 0
for _g in [o for o in list(S.objects) if o.name.startswith('plane_tree') and o.type == 'EMPTY']:
    _cx, _cy, _cz = 0, 5.0, 0
    for _i in range(18):
        _th = R4.uniform(0, 6.283); _ph = R4.uniform(0, 3.1416)
        _rr = R4.uniform(0.55, 1.0)
        _px = _cx + math.sin(_ph) * math.cos(_th) * 1.7 * _rr
        _py = _cy + math.cos(_ph) * 1.05 * _rr
        _pz = _cz + math.sin(_ph) * math.sin(_th) * 1.7 * _rr
        _s = R4.uniform(0.9, 1.3)
        _o = obj('leafcard2', g_plane(0.55, 0.42), LEAF_M, (_px, _py, _pz),
                 (R4.uniform(0, 6.28), R4.uniform(0, 6.28), R4.uniform(0, 6.28)),
                 parent=_g, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        _card_n += 1
print('e4: +', _card_n, 'large leaf cards on built plane trees (denser canopies)')

# ================= E. FACADES: mullions, flower colour, plaster blotch ============
# E1. modelled window mullions (vertical + horizontal bars on every win_glass)
_MULL_M = mat_toon('#2e2a24', 0.7)
_mull_n = 0
for _w in [o for o in list(S.objects) if o.name.startswith('win_glass')]:
    _lx, _ly, _lz = _w.location
    obj('win_mull_v', g_box(0.05, 0.8, 0.03), _MULL_M,
        (_lx, _ly, _lz + 0.035), parent=_w.parent, ink=0)
    obj('win_mull_h', g_box(0.6, 0.05, 0.03), _MULL_M,
        (_lx, _ly, _lz + 0.035), parent=_w.parent, ink=0)
    _mull_n += 1
print('e4: window mullions added on', _mull_n, 'windows (modelled frames, not flat glass)')

# E2. flowers read as rows of white balls: the white material is the culprit
# (materials live on the SHARED mesh, so recolour the material itself) + bigger.
try:
    _wm = FLOWER_MATS[3]
    _wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc('#e86a9a')
    print('e4: white flower material recoloured to pink (no more white-ball rows)')
except Exception as _e:
    print('e4 WARN flower recolour failed:', _e)
_fl_n = 0
for _o in [o for o in list(S.objects) if o.name.startswith('flower')]:
    _o.scale = (1.25, 1.25, 1.25)
    _fl_n += 1
print('e4: enlarged', _fl_n, 'flower spheres x1.25')

# E3. plaster variation visible AT FRAME DISTANCE: large-scale blotch noise
# multiplied into Base Color (on top of e3's base grime gradient).
def _add_blotch(mat, strength=0.5):
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (3.0, 3.0, 3.0)
    nt.links.new(tc.outputs['Generated'], mp.inputs[0])
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 2.5; nse.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.8, 0.78, 0.75, 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (1.12, 1.1, 1.06, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = strength
    nt.links.new(src, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return True

_blotch_n = 0
for _slug in ('white_plaster_rough_01', 'yellow_plaster', 'grey_plaster', 'worn_mossy_plasterwall'):
    if _add_blotch(mat_pbr(_slug, uv_scale=2.0), 0.5):
        _blotch_n += 1
print('e4: plaster blotch variation added on', _blotch_n, 'plaster materials')

# ================= F. GROUND: cobble the wide-shot foreground =====================
# The brown wheel-rut strips read as flat bands: delete them; the foreground
# (z 4..10, bottom of wide/hero frames) becomes real cobblestone instead of dirt.
_ruts = [o for o in list(S.objects) if o.name.startswith('rut')]
for _r in _ruts:
    try:
        bpy.data.objects.remove(_r, do_unlink=True)
    except Exception:
        pass
print('e4: deleted', len(_ruts), 'flat wheel-rut strips')
obj('cobble_fg', g_plane(16, 6), mat_pbr('cobblestone_01', uv_scale=10.0),
    (0.5, 0.05, 7.0), (-P2, 0, 0), parent=ST, ink=0)
print('e4: foreground cobblestone plaza added (16x6m, z 4..10, in front of actors)')

print('e4 DONE: HDRI=TexEnvironment, sunset hrot=218 + low 8-deg sun, iron rust-red, '
      'trees brightened/denser, facades mullions+blotch, ground cobbled foreground')

# Own-kit part e5: V5 FIX ROUND (Dec 11, user order: "Can you push it to 9?").
# Runs after e4_realism (PHYS_RIG, apply_shot_light v4, LEAF_M, plane trees,
# IRON v4, HDRI_NODES, MAP_NODE, mullions, cobble_fg exist) and before
# e_cards_cam / f_drive.
#
# V4 VERDICT (GitHub run 48822662223, 15 frames viewed, REF-only ~6.6/10):
#  character 7, world 5, lighting 7, colour 6, camera 7, captions 8, pacing 6.
#  Measured colour (v4 15 frames): sat 0.208 vs REF 0.455 (HALF), val 0.529 vs
#  0.601, warmth +0.048 vs +0.094; hero sat 0.179 / warmth +0.013 (pale grey
#  sunset); cheer val 0.422 (dark). Saturation is the biggest colour gap.
#
# V5 FIXES (each maps to a v4 gap):
#  1. SUN DISC: ray geometry measured — kiara sun elev 3.6 deg; from the hero
#     camera (y 2.79) the ray hits the tower at ~4.27 m, i.e. ON the mid ring
#     beam (4.17 m), so the disc is split/occluded by the ring at rot 218.
#     FIX: lift hero/cheer cameras +0.7 m (pos AND look, view dir unchanged) so
#     the ray clears the ring into open lattice (~4.97 m), AND sweep hrot on
#     GitHub (OWKKT_HROT env; 210/214/218/222) until the disc sits in a lattice
#     gap. Facades block the disc at every other azimuth (ray crosses the
#     facade row at 4.71 m < facade tops 4.8-7 m), so the tower gap is the only
#     opening — rot 200 (x=13%) is behind facades, not tried.
#     PROOF RESULT (runs 48830161297-48830199313): the disc MOVES with hrot as
#     predicted (glow left at 210, centre 218, right gold strip at 222) but NO
#     crisp disc appears at any rotation — only diffuse glow. The 3.6-deg sun
#     is always half-clipped by a facade roof or lattice member; the v4 Cycles
#     sweep measured the disc in an EMPTY sky and never checked occlusion.
#     FIX 2: tilt the HDRI itself (OWKKT_TILT env, MAP_NODE rotation.x) to lift
#     the sun's apparent elevation clear of the roofs (~+12 deg puts it ~15
#     deg up, well above the 4.8-7 m facades). Rotating an HDRI to place the sun
#     is standard practice; the sun stays a real HDRI sun, and the sun lamp is
#     re-aimed to match once the winning tilt sign is proven on a real frame.
#     The horizon tilt this causes is invisible: the horizon is occluded by
#     facades/tower in every hero/cheer frame.
#     PROOF RESULT 2 (runs 48832531791/48832539184): tilt +12 pushes the sun
#     BELOW the horizon (dull grey sky, no glow); tilt -12 LIFTS it — rich
#     golden sky, bright glow behind the upper tower. PROOF RESULT 3 (runs
#     48834058154/48834066638): hrot 210 + tilt -12 puts a CRISP bright
#     sun disc in open sky at upper-left (x~15%, y~28%); hrot 225 + tilt -12
#     also works (upper-right). WINNER BAKED IN BELOW: hrot 210, tilt -12,
#     sun lamp re-aimed to elevation 20 deg to match the visible sun.
#  2. CHEER EXPOSURE: fill 10 -> 26 hero / 32 cheer, cheer exposure 0.1 -> 0.45,
#     sun 2.6 -> 3.0, HDRI strength 1.1 hero / 1.2 cheer, lamp lights 30 -> 60 W
#     with cutoff 12 m. Characters are emissive cards: fill cannot blow them out.
#  3. ARCHES: the 0.28-radius smooth tube is deleted and rebuilt as a real
#     in-plane lattice truss per side: two 0.08 chords (on the curve + 0.35
#     toward the arch interior), cross struts at every sample point, alternating
#     X diagonals, rivet spheres on the outer chord. (v5.1 fix: the first
#     rebuild offset the rails along the FACE NORMAL, so they overlapped from
#     the front camera and still read as one fat band — the separation must be
#     IN the arch plane to read face-on.)
#  4. FACADES: modelled sills under all 18 windows, string courses at floor
#     lines, louvre bars on shutters, fold bars + scalloped valance on awnings,
#     and a SECOND stronger plaster blotch pass (bigger blotches, wider ramp
#     0.62->1.28) + brick facade included.
#  5. GROUND: cobblestone extended into the mid-field (z -1..4, joining the e4
#     foreground plaza), +73 scatter (no damp patches — v5.3 deleted them after
#     two failed renders: mirror-white, then near-black sinkholes in daylight).
#     (leaves/pebbles/tufts/bricks) placed ABOVE the new cobble level.
#  6. TREES: +20 bigger leaf cards per built plane tree (outer ellipsoid) +
#     crossed-card canopy clusters (volume without the black-sphere bug), and a
#     generic saturation boost on grass/leaf-tint materials (the grey-silver
#     bush is grass_ground-based: LEAF_GREEN / leaf2 blobs).
#  7. DENSITY: +~120 belonging props — crate stacks, barrel groups, sacks,
#     planters, benches, a hand cart, firewood stacks, 2 laundry lines with
#     coloured cloth (very Paris, adds colour the scene lacks).
#  8. COLOUR: saturation is the gap (0.208 vs 0.455). Generic Hue/Sat boost on
#     plaster/dirt/cobble/stone/brick/roof/grass/bark PBR materials + a
#     per-shot sky saturation node on the HDRI (day 1.2, sunset 1.35) rewired
#     in apply_shot_light (the wrapper re-links env->Background every frame,
#     so the HS node must be re-inserted there, not at build time).
#  IRON IS NOT TOUCHED (v4 rust red-orange is proven; no regression risk).
import math as _m5

R5 = random.Random(20261211)
E5_COUNTS = {}
def _bump5(cat, n=1):
    E5_COUNTS[cat] = E5_COUNTS.get(cat, 0) + n

# ================= 0. HROT / TILT (GitHub sun sweep WINNER baked in) ===============
# Winner (proven on real GitHub EEVEE frames, runs 48834058154/48834066638):
# hrot 210 + tilt -12 = crisp sun disc in open sky, upper-left. Env overrides
# still work for further sweeps; empty env = baked winner.
_HROT_DEF = 210.0
_TILT_DEF = -12.0
_HROT_ENV = os.environ.get('OWKKT_HROT', '').strip()
if _HROT_ENV:
    try:
        _hv = float(_HROT_ENV)
        PHYS_RIG['hero']['hrot'] = _hv
        PHYS_RIG['cheer']['hrot'] = _hv
        print(f'e5: OWKKT_HROT override: hero/cheer hrot={_hv}')
    except Exception as _e:
        print('e5 WARN bad OWKKT_HROT:', _HROT_ENV, _e)
else:
    PHYS_RIG['hero']['hrot'] = _HROT_DEF
    PHYS_RIG['cheer']['hrot'] = _HROT_DEF
_TILT = _TILT_DEF
try:
    _env_tilt = os.environ.get('OWKKT_TILT', '').strip()
    if _env_tilt:
        _TILT = float(_env_tilt)
except Exception as _e:
    print('e5 WARN bad OWKKT_TILT:', _e)
print(f'e5: sunset hrot={PHYS_RIG["hero"]["hrot"]} tilt={_TILT} (winner baked in)')

# ================= 1+2+8b. SUN / CHEER / SKY-SAT: wrap apply_shot_light ===========
_orig5_apply = apply_shot_light
_SKY_HS = {}

def _sky_sat(sid):
    """Insert a Hue/Saturation node between the HDRI env node and Background.
    apply_shot_light re-links env->Background on every frame, so this must run
    per frame (after orig), not once at build time."""
    try:
        bgn = W.node_tree.nodes['Background']
        links = list(bgn.inputs['Color'].links)
        if not links:
            return
        src_node = links[0].from_node
        if src_node.bl_idname == 'ShaderNodeHueSaturation':
            return  # already rewired this frame
        key = 'sunset' if (getattr(src_node, 'image', None) and 'kiara' in src_node.image.name) else 'day'
        hs = _SKY_HS.get(key)
        if hs is None:
            hs = W.node_tree.nodes.new('ShaderNodeHueSaturation')
            hs.name = 'hs_sky_' + key
            hs.inputs['Saturation'].default_value = 1.35 if key == 'sunset' else 1.2
            hs.inputs['Value'].default_value = 1.0
            _SKY_HS[key] = hs
        W.node_tree.links.remove(links[0])
        W.node_tree.links.new(src_node.outputs['Color'], hs.inputs['Color'])
        W.node_tree.links.new(hs.outputs['Color'], bgn.inputs['Color'])
    except Exception as _e:
        print('e5 WARN sky-sat rewire failed:', _e)

def apply_shot_light(sid):
    """e4's rig + v5 cheer lift + sky saturation (last def wins; f_drive calls this)."""
    _orig5_apply(sid)
    if sid == 'hero':
        fill.data.energy = 26.0
        S.view_settings.exposure = 0.0
        sun.data.energy = 3.0
        W.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.1
    elif sid == 'cheer':
        fill.data.energy = 32.0
        S.view_settings.exposure = 0.45
        sun.data.energy = 3.0
        W.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.2
    if sid in ('hero', 'cheer') and _TILT:
        # lift (or lower, sign proven on GitHub) the HDRI sun's apparent
        # elevation; day shots keep rotation (0,0,hrot). Sun lamp re-aimed to
        # match the visible sun: elevation 8 - _TILT (20 deg at tilt -12),
        # i.e. rotation (82 + _TILT, 0, 190), keeping e4's azimuth 100 deg.
        MAP_NODE.inputs['Rotation'].default_value = (
            math.radians(_TILT), 0, math.radians(PHYS_RIG[sid]['hrot']))
        sun.rotation_euler = (math.radians(82 + _TILT), 0, math.radians(190))
    _sky_sat(sid)

# lamp lights: brighter, longer reach (facade bases in hero/cheer)
for _lo in LAMP_LIGHTS:
    try:
        _lo.data.energy = 60.0
        _lo.data.cutoff_distance = 12.0
    except Exception:
        pass
print('e5: cheer/hero lift set (fill 26/32, cheer expo 0.45, sun 3.0, lamps 60W)')

# ================= 1b. CAMERA LIFT: hero/cheer +0.7 m ==============================
# FRAMES (from data/frames.json) is already loaded; f_drive reads it later.
# Raising pos AND look by the same amount keeps the view direction: the sun ray
# at the tower rises 2.79->3.5 camera height => ~4.27->4.97 m at the tower,
# clearing the 4.17 m mid ring into open lattice.
_LIFT = 0.7
_lift_n = 0
for _fr in FRAMES:
    if _fr.get('sid') in ('hero', 'cheer'):
        _fr['cam']['pos'][1] += _LIFT
        _fr['cam']['look'][1] += _LIFT
        _lift_n += 1
print(f'e5: camera lift +{_LIFT} m applied to {_lift_n} hero/cheer frames')

# ================= 3. ARCHES: smooth tube -> lattice girder =======================
# Delete ONLY the d0 tube arches (named exactly 'arch' / 'arch.001' ...).
# e2's 'arch_lintel' / 'arch_diag' braces are separate objects and STAY.
_arch_old = [o for o in list(S.objects)
             if o.parent == TOWER_GROUP and (o.name == 'arch' or o.name.startswith('arch.'))]
for _o in _arch_old:
    try:
        bpy.data.objects.remove(_o, do_unlink=True)
    except Exception:
        pass
print('e5: deleted', len(_arch_old), 'smooth tube arches')

_hw0 = leg_hw(0.0)
_base = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)),
         Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))]
_up = Vector((0.0, 1.35, 0.0))
_arch_n = 0
for _i in range(4):
    _pa = _base[_i]
    _pb = _base[(_i + 1) % 4]
    _mid = (_pa + _pb) * 0.5
    _span = (_pb - _pa) * 0.5
    _out = Vector((_mid.x, 0, _mid.z))
    _out.normalize()
    _pts = []
    for _j in range(9):
        _th = math.pi * _j / 8.0
        _pts.append(_mid - _span * math.cos(_th) + _up * math.sin(_th))
    _outer = [p + _out * 0.18 for p in _pts]
    _inner = [p - _out * 0.18 for p in _pts]
    # IN-PLANE truss (the fix that matters): the two chords must be separated
    # WITHIN the arch plane (toward the arch interior), not along the face
    # normal (toward the camera) — the old offset overlapped from the front and
    # still read as one fat band. Chord 2 = pts shifted 0.35 along the in-plane
    # normal (down at the apex, toward centre at the springings).
    _chord2 = []
    for _j in range(9):
        _tan = (Vector(_pts[min(_j + 1, 8)]) - Vector(_pts[max(_j - 1, 0)])).normalized()
        _nin = _out.cross(_tan)
        if _nin.length < 1e-6:
            _nin = Vector((0, -1, 0))
        _nin.normalize()
        # _out x tangent points DOWN at the apex for the front arch; if it
        # points up, flip it (interior of the arch is always downward here).
        if _nin.y > 0:
            _nin = -_nin
        _chord2.append(Vector(_pts[_j]) + _nin * 0.35)
    # two chords: outer (on the curve) + inner (0.35 toward the interior)
    obj('arch_rail_o', g_tube(_pts, 0.08, 8), [IRON], parent=TOWER_GROUP, ink=0)
    obj('arch_rail_i', g_tube(_chord2, 0.08, 8), [IRON], parent=TOWER_GROUP, ink=0)
    _arch_n += 2
    for _j in range(9):
        # cross strut between the chords at every sample point (in-plane)
        beam(Vector(_pts[_j]), _chord2[_j], 0.06, IRON, TOWER_GROUP, 'arch_strut')
        _arch_n += 1
        # rivet on the outer face of the outer chord
        obj('arch_rivet', g_sphere(0.04, 8, 6), IRON,
            Vector(_pts[_j]) + _out * 0.09, parent=TOWER_GROUP, ink=0,
            share='archrivet', smooth=True)
        _arch_n += 1
    for _j in range(8):
        # alternating X diagonals between the chords (in-plane, visible face-on)
        if _j % 2 == 0:
            beam(Vector(_pts[_j]), _chord2[_j + 1], 0.05, IRON, TOWER_GROUP, 'arch_x')
        else:
            beam(_chord2[_j], Vector(_pts[_j + 1]), 0.05, IRON, TOWER_GROUP, 'arch_x')
        _arch_n += 1
print('e5: lattice arches rebuilt:', _arch_n, 'objects (2 rails + struts + X + rivets per side)')
_bump5('arch_lattice', _arch_n)

# ================= 8a. SATURATION BOOST on world PBR materials ====================
def _boost_sat_any(mat, sat=1.3, val=1.08):
    """Insert Hue/Saturation between whatever feeds Base Color and the BSDF.
    Skips materials whose Base Color is already fed by a HueSaturation node
    (e4-boosted leaf mats) so boosts never stack blindly. IRON excluded by name."""
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    if src.node.bl_idname == 'ShaderNodeHueSaturation':
        return False
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    hs.inputs['Value'].default_value = val
    nt.links.new(src, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    return True

_SAT_RULES = [
    ('plaster', 1.35, 1.08),
    ('park_dirt', 1.3, 1.05),
    ('brown_mud', 1.3, 1.05),
    ('dry_ground', 1.3, 1.05),
    ('cobblestone', 1.25, 1.05),
    ('stone_tiles', 1.25, 1.05),
    ('brick_wall', 1.3, 1.05),
    ('clay_roof', 1.3, 1.05),
    ('grass_ground', 1.45, 1.1),
    ('bark_', 1.2, 1.05),
    ('brown_planks', 1.25, 1.05),
    ('metal_plate', 1.2, 1.05),
]
_sat_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm:
        continue  # IRON untouched (v4 rust red-orange is proven)
    for _sub, _s, _v in _SAT_RULES:
        if _sub in _nm:
            if _boost_sat_any(_mat, _s, _v):
                _sat_n += 1
            break
# the e3 dirt noise-mix material carries both slugs in its name
for _mat in list(bpy.data.materials):
    if _mat.name.startswith('ground_park_dirt'):
        if _boost_sat_any(_mat, 1.3, 1.05):
            _sat_n += 1
print('e5: saturation boost on', _sat_n, 'world PBR materials (iron untouched)')

# ================= 4. FACADES: sills, courses, louvres, awnings, blotch ==========
_SILL_M = mat_toon('#3a2e26', 0.7)
_sill_n = 0
for _w in [o for o in list(S.objects) if o.name.startswith('win_glass')]:
    _lx, _ly, _lz = _w.location
    obj('win_sill', g_box(0.95, 0.08, 0.14), _SILL_M,
        (_lx, _ly - 0.52, _lz + 0.02), parent=_w.parent, ink=0, share='winsill')
    _sill_n += 1
print('e5: window sills added on', _sill_n, 'windows')

_COURSE_M = mat_pbr('stone_tiles', uv_scale=1.0)
_course_n = 0
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    obj('course', g_box(_w + 0.12, 0.1, 0.12), _COURSE_M,
        (_x, 2.85, FRONT_Z + 0.02), parent=ST, ink=0, share='course')
    _course_n += 1
    if _h >= 6.0:
        obj('course2', g_box(_w + 0.12, 0.1, 0.12), _COURSE_M,
            (_x, 4.75, FRONT_Z + 0.02), parent=ST, ink=0, share='course')
        _course_n += 1
print('e5: string courses added:', _course_n)

_louv_n = 0
for _s in [o for o in list(S.objects) if o.name.startswith('win_shut')]:
    _lx, _ly, _lz = _s.location
    for _dy in (-0.22, 0.22):
        obj('shut_bar', g_box(0.25, 0.03, 0.02), _SILL_M,
            (_lx, _ly + _dy, _lz + 0.03), parent=_s.parent, ink=0, share='shutbar')
        _louv_n += 1
print('e5: shutter louvre bars added:', _louv_n)

# awnings: fold bars across the slope + scalloped valance on the front edge
_fold_n = 0
for _f in [o for o in list(S.objects) if o.name.startswith('fawn')]:
    for _dy in (-0.25, 0.0, 0.25):
        obj('awn_fold', g_cyl(0.025, 0.025, 1.3, 6), mat_toon('#24384a', 0.9),
            (0, _dy, 0.03), (0, 0, P2), parent=_f, ink=0, share='awnfold')
        _fold_n += 1
    for _k in range(7):
        obj('awn_scal', g_sphere(0.055, 8, 6), mat_toon('#1d2f42', 0.9),
            (-0.6 + _k * 0.2, -0.46, 0.02), parent=_f, ink=0,
            share='awnscal', smooth=True)
        _fold_n += 1
print('e5: awning folds + scallops added:', _fold_n)

# SECOND plaster blotch pass: bigger blotches, wider contrast ramp (0.62 -> 1.28).
# e4's _add_blotch is still in scope (same concatenated file); call it again with
# stronger params via a local copy (e4's version hardcodes its ramp).
def _add_blotch2(mat, strength=0.6):
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.4, 1.4, 1.4)  # bigger blotches than e4
    nt.links.new(tc.outputs['Generated'], mp.inputs[0])
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 1.2; nse.inputs['Detail'].default_value = 2.5
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (0.62, 0.60, 0.56, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.28, 1.26, 1.20, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = strength
    nt.links.new(src, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return True

_blotch2_n = 0
for _slug in ('white_plaster_rough_01', 'yellow_plaster', 'grey_plaster',
              'worn_mossy_plasterwall', 'brick_wall_02'):
    if _add_blotch2(mat_pbr(_slug, uv_scale=2.0), 0.6):
        _blotch2_n += 1
print('e5: stronger plaster blotch (2nd pass) on', _blotch2_n, 'materials')
_bump5('facade', _sill_n + _course_n + _louv_n + _fold_n)

# ================= 5. GROUND: cobble the mid-field + scatter ======================
obj('cobble_mid', g_plane(16, 5), mat_pbr('cobblestone_01', uv_scale=10.0),
    (0.5, 0.03, 1.5), (-P2, 0, 0), parent=ST, ink=0)
print('e5: mid-field cobblestone added (16x5m, z -1..4, joins foreground plaza)')
_bump5('ground_cobble', 1)

# Damp patches DELETED (v5.3): two attempts failed on real frames — first as
# mirror-white (roughness 0.12), then as near-black ellipses in daylight
# (f0060/f0090/f0040 read as sinkholes). A flat dark disc cannot read as damp
# without a proper wetness shader; the cobble + scatter carry the ground now.

# scatter ABOVE the new cobble level (e2's leaf/pebble sit at dirt level 0.025)
def _leaf_mid(x, z):
    mi = R5.randrange(len(LEAF_MATS))
    o = obj('leaf', g_plane(0.09, 0.06), LEAF_MATS[mi], (x, 0.045, z),
            (-P2, 0, R5.uniform(0, 6.28)), parent=ST, ink=0, share='leaf%d' % mi)
    o.scale = (R5.uniform(0.7, 1.5), R5.uniform(0.7, 1.5), 1.0)
    _bump5('scatter_leaf')

def _pebble_mid(x, z):
    s = R5.uniform(0.5, 1.4)
    bm = g_sphere(0.09, 8, 6)
    bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
    o = obj('pebble', bm, STONE_M, (x, 0.06, z), (0, R5.uniform(0, 6.28), 0),
            parent=ST, ink=0, share='pebble')
    o.scale = (s, s, s)
    _bump5('scatter_pebble')

for _ in range(40):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not near_actor(_x, _z, 1.2) and not in_tower(_x, _z):
        _leaf_mid(_x, _z)
for _ in range(15):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        _pebble_mid(_x, _z)
for _ in range(10):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        tuft(_x, _z)
        _bump5('scatter_tuft')
for _ in range(8):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        brick(_x, _z)
        _bump5('scatter_brick')
print('e5: mid-field scatter added (40 leaves, 15 pebbles, 10 tufts, 8 bricks)')

# ================= 6. TREES: denser canopies, crossed clusters ====================
_card5_n = 0
for _g in [o for o in list(S.objects) if o.name.startswith('plane_tree') and o.type == 'EMPTY']:
    for _i in range(20):
        _th = R5.uniform(0, 6.283); _ph = R5.uniform(0, 3.1416)
        _rr = R5.uniform(0.75, 1.15)  # outer ellipsoid: fills the sparse edges
        _px = math.sin(_ph) * math.cos(_th) * 1.7 * _rr
        _py = 5.0 + math.cos(_ph) * 1.05 * _rr
        _pz = math.sin(_ph) * math.sin(_th) * 1.7 * _rr
        _s = R5.uniform(1.0, 1.5)  # bigger than e4's 0.9-1.3
        _o = obj('leafcard3', g_plane(0.55, 0.42), LEAF_M, (_px, _py, _pz),
                 (R5.uniform(0, 6.28), R5.uniform(0, 6.28), R5.uniform(0, 6.28)),
                 parent=_g, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        _card5_n += 1
    # crossed-card clusters: real volume, no black-sphere bug (leaf puffs banned)
    for _i in range(4):
        _th = R5.uniform(0, 6.283); _rr = R5.uniform(0.5, 0.9)
        _cx = math.cos(_th) * 1.2 * _rr
        _cy = 5.0 + R5.uniform(-0.6, 0.7)
        _cz = math.sin(_th) * 1.2 * _rr
        _ry = R5.uniform(0, 6.28)
        for _rot in ((_ry, 0, 0), (_ry + P2, 0, 0)):
            _o = obj('leafx', g_plane(0.9, 0.7), LEAF_M, (_cx, _cy, _cz),
                     _rot, parent=_g, ink=0, shadow=True)
            _card5_n += 1
print('e5: +', _card5_n, 'leaf cards / crossed clusters on built plane trees')
_bump5('trees', _card5_n)

# ================= 7. DENSITY: belonging props only ===============================
crate_stack(-9.5, -6.5, 3); crate_stack(9.5, -6.0, 3)
crate_stack(-11.5, 3.0, 2); crate_stack(11.8, 0.5, 2)
barrel_group(-8.0, -5.0, 3); barrel_group(8.2, -7.5, 2)
for _sx, _sz in ((-6.5, -9.4), (6.8, -9.5), (-9.0, -9.7), (9.2, -9.6),
                 (-2.0, -9.8), (2.5, -9.7)):
    sack(_sx, _sz, R5.uniform(0, 6.28))
place('planter_box_01', ST, (-9.8, 0, -9.6), (0, 0.7, 0), 1.0, 'cluster_market')
place('planter_box_01', ST, (9.8, 0, -9.7), (0, 2.2, 0), 1.0, 'cluster_market')
place('planter_box_01', ST, (-12.0, 0, 5.5), (0, 1.1, 0), 1.0, 'cluster_market')
place('potted_plant_02', ST, (-9.5, 0, 6.8), (0, 0.4, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (9.6, 0, 6.9), (0, 1.9, 0), 1.0, 'cluster_street')
place('painted_wooden_bench', ST, (-10.5, 0, -5.5), (0, 1.57, 0), 1.0, 'cluster_street')
place('painted_wooden_bench', ST, (10.5, 0, -5.5), (0, -1.57, 0), 1.0, 'cluster_street')
# hand cart: crate bed + 2 wheels + handles (belongs by the market row)
_cart = grp('cart', (8.5, 0, 4.5), (0, 0.6, 0), parent=ST)
obj('cart_bed', g_box(1.1, 0.12, 0.7), mat_pbr('brown_planks_03', uv_scale=1.0),
    (0, 0.55, 0), parent=_cart, ink=0, share='cartbed')
obj('cart_crate', g_box(0.8, 0.5, 0.55), mat_pbr('brown_planks_03', uv_scale=1.0),
    (0, 0.86, 0), parent=_cart, ink=0, share='cartcrate')
for _sx in (-1, 1):
    obj('cart_wheel', g_torus(0.28, 0.06, 24, 8), mat_toon('#1a1418', 0.8),
        (_sx * 0.55, 0.28, 0.1), (0, P2, 0), parent=_cart, ink=0,
        share='cartwheel', smooth=True)
    beam((0, 0.55, 0.35), (_sx * 0.15, 0.15, 1.15), 0.04,
         mat_pbr('brown_planks_03', uv_scale=1.0), _cart, 'cart_handle')
_bump5('cart', 6)
# firewood stacks (2 x 6 logs)
for _fx, _fz in ((-5.2, -9.0), (5.4, -9.2)):
    for _i in range(6):
        _row, _col = divmod(_i, 3)
        obj('log', g_cyl(0.07, 0.07, 1.1, 8),
            mat_pbr('bark_brown_01', uv_scale=1.0),
            (_fx + (_col - 1) * 0.16, 0.08 + _row * 0.15, _fz),
            (0, 0, P2), parent=ST, ink=0, share='log')
        _bump5('firewood', 1)
# laundry lines between facades (colour the scene lacks) + cloth
_CLOTH = [mat_toon(c, 0.85) for c in ('#e8e4da', '#c96a5a', '#7a9cc6', '#e0b04a', '#8aa86a')]
for _x0, _x1 in ((-10.5, -7.5), (6.5, 10.0)):
    _y0 = 4.6
    beam((_x0, _y0, -11.2), (_x1, _y0, -11.2), 0.02, mat_toon('#1c1a18', 0.8), ST, 'washline')
    _bump5('laundry', 1)
    for _k in range(5):
        _cx = _x0 + (_x1 - _x0) * (_k + 0.5) / 5.0
        obj('cloth', g_plane(0.45, 0.55), _CLOTH[(_k + (0 if _x0 < 0 else 2)) % 5],
            (_cx, _y0 - 0.3, -11.2), (R5.uniform(-0.08, 0.08), 0, R5.uniform(-0.1, 0.1)),
            parent=ST, ink=0)  # NO share: each cloth has its own colour material
        _bump5('laundry', 1)
print('e5: density added (crates/barrels/sacks/planters/benches/cart/firewood/laundry)')

# ================= TOTALS ==========================================================
_tot5_tris = 0
_tot5_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot5_tris += len(_o.data.polygons)
            _tot5_objs += 1
        except Exception:
            pass
print(f'e5 DONE: mesh objects={_tot5_objs} total tris={_tot5_tris:,} '
      f'added={sum(E5_COUNTS.values())} {E5_COUNTS}')
sys.stdout.flush()

# Own-kit part e6: V6 WORLD-FIRST fix round (Dec 12, user: "Yes i want" —
# facades with real depth, greener canopies, Paris horizon not desert hills).
# Runs after e5 (sun winner hrot210/tilt-12, cheer lift, truss arches, sills,
# laundry, sky-sat wrapper) and before e_cards_cam / f_drive.
#
# V5 VERDICT: 7.0/10, world 6 — clean CG diorama. Kiara hills dominate hero/
# cheer sky, facade roofs are flat brown slabs, walls flat at distance,
# foreground tree grey-silver twigs.
#
# V6 FIXES:
#  1. PARIS HORIZON: 3 rows of distant Haussmann blocks (mansard roofs,
#     chimneys, dormers, lit windows, dome + spire silhouettes) behind the
#     facade row, taller on the right where hills peak, lower at the sun
#     azimuth (x~-12 at z=-32) so the proven sun disc is never blocked.
#     PLUS a camera-ray-only horizon haze in the world shader: below ~11.5deg
#     elevation the CAMERA sees a warm gradient instead of kiara's hills;
#     HDRI lighting and the sun disc (elev ~15deg) are untouched.
#  2. FACADE DEPTH: zinc mansard roofs replace flat clay slabs (steep front
#     slope + ridge + dormers + seam strips), deep stone window reveals
#     (jambs/lintel/keystone), projecting balconies with railings on upper
#     floors, deep dentilled cornices, pilasters + quoins, cafe sign bands,
#     curtains. Keeps v5 sills/awnings/laundry/flowers.
#  3. TREES: leaf materials pushed greener (HS sat 1.85 + faint green
#     emission lift), +70 bigger cards per plane tree, 3 new framing plane
#     trees, green card clusters over the grey island/searsia canopies.
#  4. COLOUR: day sky sat 1.2->1.45, sunset 1.35->1.4, world PBR HS +0.12.
#     IRON untouched; sun/exposure/cheer values untouched (no regression).
import math as _m6

R6 = random.Random(20261212)
E6_COUNTS = {}
def _bump6(cat, n=1):
    E6_COUNTS[cat] = E6_COUNTS.get(cat, 0) + n

STONE6 = mat_pbr('stone_tiles', uv_scale=1.0)
DARK6 = mat_toon('#2c2620', 0.75)
SLATE6 = mat_toon('#66707a', 0.85)
SLATE6B = mat_toon('#68727e', 0.85)
TERRA6 = mat_pbr('brick_wall_02', uv_scale=1.0)
CREAM6 = mat_toon('#e8dcc4', 0.9)

# ================= 1a. PARIS SKYLINE (3 rows + dome + spire) =====================
# Hazy silhouette materials: slight self-emission so backlit sunset rows read
# as hazy city, not black cutouts. Near row warmer, far rows bluer/lighter.
def _haze_mat(col, emit_s=0.22):
    return mat_toon(col, 0.92, 0.1, col, emit_s)

_SKY_NEAR = [_haze_mat(c) for c in ('#8d7c68', '#7e7264', '#96836c', '#776e66')]
_SKY_MID = [_haze_mat(c, 0.26) for c in ('#7d7a72', '#6f7680', '#877a6c', '#757b84')]
_SKY_FAR = [_haze_mat(c, 0.3) for c in ('#8b929c', '#7e8894', '#948d84')]
_SKY_ROOF = _haze_mat('#626c76', 0.18)
_SKY_ROOF2 = _haze_mat('#606a76', 0.18)
_WIN_LIT = mat_emit('#ffca7a', 1.6)
_WIN_DARK = mat_toon('#4a5563', 0.6)

def _skyline_block(x, z, w, h, mats, roof_mat, windows=False, seed=0):
    rnd = random.Random(9000 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = rnd.choice(mats)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # mansard: steep front slope + ridge cap
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m6.hypot(mh, 2.2)
    ang = _m6.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_box(w + 0.35, 0.18, 1.6), roof_mat,
        (0, h + mh + 0.05, -0.9), parent=g, ink=0)
    # dormer bumps on the slope
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.55, 0.8, 0.5), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        obj('sky_dormer_win', g_plane(0.34, 0.5), _WIN_DARK,
            (dx, h + mh * 0.38, 1.82), parent=g, ink=0, share='skydormwin')
        obj('sky_dormer_cap', g_box(0.7, 0.1, 0.65), roof_mat,
            (dx, h + mh * 0.38 + 0.45, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump6('skyline_dormer', 2)
    # chimneys with terracotta pots
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.5, 1.1, 0.5), body,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.13, 0.16, 0.4, 8), TERRA6,
            (cx, h + mh + 1.15, -0.9), parent=g, ink=0, share='skypot')
        _bump6('skyline_chimney', 2)
    # window grid on the front face (near row reads as a real city at sunset)
    if windows:
        cols = max(4, int(w / 1.15))
        rows = max(4, int(h / 1.55))
        for r in range(rows):
            wy = 1.3 + r * 1.55
            if wy > h - 0.7:
                break
            for c in range(cols):
                wx = -w / 2 + w * (c + 0.5) / cols
                lit = rnd.random() < 0.3
                obj('sky_win', g_plane(0.42, 0.68),
                    _WIN_LIT if lit else _WIN_DARK,
                    (wx, wy, 2.03), parent=g, ink=0,
                    share='skywin_lit' if lit else 'skywin_dark')
                _bump6('skyline_window')
    _bump6('skyline_block', 3)
    return g

# Row layout: (z, mats, roof, windows, [(x, w, h), ...])
# Sun azimuth guard: blocks near x=-16..-8 stay h<=12.5 (disc elev ~15deg).
_ROWS6 = [
    (-27, _SKY_NEAR, _SKY_ROOF, True, [
        (-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5), (-2, 8, 11.5),
        (6, 8, 11), (14, 8, 12.5), (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, _SKY_MID, _SKY_ROOF2, True, [
        (-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11), (0, 11, 15),
        (11.5, 10, 16.5), (22.5, 11, 15), (34, 11, 17)]),
    (-54, _SKY_FAR, _SKY_ROOF2, False, [
        (-42, 14, 18), (-27, 13, 16), (-13, 13, 15), (2, 14, 20),
        (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed6 = 0
for _z, _mats, _roof, _wins, _blocks in _ROWS6:
    for _x, _w, _h in _blocks:
        _seed6 += 1
        _skyline_block(_x, _z, _w, _h, _mats, _roof, _wins, _seed6)
print('e6: Paris skyline rows built (22 blocks, mansards/dormers/chimneys/windows)')

# Dome silhouette (Sacre-Coeur-like) far right + church spire far left,
# both clear of the sun azimuth.
_dome = grp('skyline_dome', (27, 0, -46), parent=ST)
obj('dome_base', g_box(7, 13, 6), _SKY_FAR[0], (0, 6.5, 0), parent=_dome, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _SKY_FAR[1], (0, 14.6, 0), parent=_dome, ink=0, smooth=True)
_bm = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm, vec=(1.0, 1.45, 1.0), verts=_bm.verts)
obj('dome_top', _bm, _SKY_ROOF2, (0, 16.4, 0), parent=_dome, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _SKY_ROOF2, (0, 21.2, 0), parent=_dome, ink=0)
_bump6('skyline_dome', 4)
_spire = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5), _SKY_MID[1], (0, 7, 0), parent=_spire, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _SKY_ROOF, (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire, ink=0)
_bump6('skyline_spire', 2)
print('e6: dome + spire silhouettes placed')

# ================= 1b. CAMERA-RAY HORIZON HAZE (world shader) ===================
# Below ~11.5deg elevation the camera sees warm haze, not kiara hills.
# Light Path Is Camera Ray keeps HDRI lighting for the scene unchanged;
# the sun disc at ~15deg elevation stays fully in the HDRI band.
_WNT = W.node_tree
_geo6 = _WNT.nodes.new('ShaderNodeNewGeometry')
_sep6 = _WNT.nodes.new('ShaderNodeSeparateXYZ')
_WNT.links.new(_geo6.outputs['Incoming'], _sep6.inputs['Vector'])
_neg6 = _WNT.nodes.new('ShaderNodeMath'); _neg6.operation = 'MULTIPLY'
_neg6.inputs[1].default_value = -1.0
_WNT.links.new(_sep6.outputs['Z'], _neg6.inputs[0])
_map6 = _WNT.nodes.new('ShaderNodeMapRange')
_map6.interpolation_type = 'SMOOTHSTEP'
_map6.inputs['From Min'].default_value = -0.01
_map6.inputs['From Max'].default_value = 0.23
_map6.inputs['To Min'].default_value = 0.0
_map6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_neg6.outputs[0], _map6.inputs['Value'])
_right6 = _WNT.nodes.new('ShaderNodeMapRange')
_right6.interpolation_type = 'SMOOTHSTEP'
_right6.inputs['From Min'].default_value = 0.15
_right6.inputs['From Max'].default_value = -0.1
_right6.inputs['To Min'].default_value = 0.0
_right6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_sep6.outputs['X'], _right6.inputs['Value'])
_thr6 = _WNT.nodes.new('ShaderNodeMath'); _thr6.operation = 'MULTIPLY_ADD'
_thr6.inputs[1].default_value = 0.55
_thr6.inputs[2].default_value = 0.23
_WNT.links.new(_right6.outputs['Result'], _thr6.inputs[0])
_WNT.links.new(_thr6.outputs[0], _map6.inputs['From Max'])
# haze gradient colour by elevation (warm horizon -> pale sky)
_hmap6 = _WNT.nodes.new('ShaderNodeMapRange')
_hmap6.interpolation_type = 'SMOOTHSTEP'
_hmap6.inputs['From Min'].default_value = -0.05
_hmap6.inputs['From Max'].default_value = 0.5
_hmap6.inputs['To Min'].default_value = 0.0
_hmap6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_neg6.outputs[0], _hmap6.inputs['Value'])
_hmix6 = _WNT.nodes.new('ShaderNodeMixRGB')
_hmix6.inputs[1].default_value = hexc('#e9a55c')   # warm horizon
_hmix6.inputs[2].default_value = hexc('#cfdde6')   # pale upper haze
_WNT.links.new(_hmap6.outputs['Result'], _hmix6.inputs[0])
_cammix6 = _WNT.nodes.new('ShaderNodeMixRGB')      # haze -> HDRI by elevation
_WNT.links.new(_map6.outputs['Result'], _cammix6.inputs[0])
_WNT.links.new(_hmix6.outputs[0], _cammix6.inputs[1])
_lp6 = _WNT.nodes.new('ShaderNodeLightPath')
_finalmix6 = _WNT.nodes.new('ShaderNodeMixRGB')    # lighting HDRI vs camera view
_WNT.links.new(_lp6.outputs['Is Camera Ray'], _finalmix6.inputs[0])
_WNT.links.new(_cammix6.outputs[0], _finalmix6.inputs[2])

_orig6_apply = apply_shot_light
def apply_shot_light(sid):
    """e5 rig + horizon haze rewire (sunset shots only; day sky is clean)."""
    _orig6_apply(sid)
    # day colour push (e5 sky-sat nodes are created lazily per shot)
    try:
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.45
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.4
    except Exception:
        pass
    if sid not in ('hero', 'cheer'):
        return
    try:
        bgn = W.node_tree.nodes['Background']
        links = list(bgn.inputs['Color'].links)
        if not links:
            return
        src = links[0].from_socket
        if src.node == _finalmix6:
            return
        # HDRI feeds both the lighting path and the above-haze camera band
        for _inp in (_finalmix6.inputs[1], _cammix6.inputs[2]):
            for _ln in list(_inp.links):
                W.node_tree.links.remove(_ln)
            W.node_tree.links.new(src, _inp)
        W.node_tree.links.remove(links[0])
        W.node_tree.links.new(_finalmix6.outputs[0], bgn.inputs['Color'])
    except Exception as _e:
        print('e6 WARN horizon haze rewire failed:', _e)
print('e6: camera-ray horizon haze armed (sunset only, HDRI lighting untouched)')

# ================= 2a. MANSARD ROOFS replace flat clay slabs ====================
_bldgs6 = [o for o in list(S.objects) if o.name.startswith('bldg') and o.type == 'EMPTY']
_dims6 = [(B_WS[i], B_HS[i]) for i in range(6)] + [(4.2, 5.5), (4.2, 5.5)]
_roof_old = [o for o in list(S.objects) if o.name == 'roof' or o.name.startswith('roof.')]
for _o in _roof_old:
    try:
        bpy.data.objects.remove(_o, do_unlink=True)
    except Exception:
        pass
print('e6: deleted', len(_roof_old), 'flat clay roof slabs')
for _bi, _bg in enumerate(_bldgs6[:8]):
    _w, _h = _dims6[_bi]
    _mh = 1.35 + (_bi % 3) * 0.22          # varied mansard heights 1.35-1.79
    _slate = SLATE6 if _bi % 2 == 0 else SLATE6B
    # steep front slope: (y=h, z=1.55) -> (y=h+mh, z=-0.2)
    _flen = _m6.hypot(_mh, 1.75)
    _fang = _m6.atan2(-1.75, _mh)
    obj('mansard_f', g_box(_w + 0.35, _flen, 0.12), _slate,
        (0, _h + _mh / 2, 0.675), (_fang, 0, 0), parent=_bg, ink=0)
    # back slope: (y=h, z=-1.55) -> ridge (y=h+mh, z=-0.2)
    _blen = _m6.hypot(_mh, 1.35)
    _bang = _m6.atan2(1.35, _mh)
    obj('mansard_b', g_box(_w + 0.35, _blen, 0.12), _slate,
        (0, _h + _mh / 2, -0.875), (_bang, 0, 0), parent=_bg, ink=0)
    obj('ridge', g_box(_w + 0.4, 0.14, 0.55), DARK6,
        (0, _h + _mh + 0.04, -0.2), parent=_bg, ink=0)
    # zinc seam strips across the front slope
    for _si in range(3):
        _u = 0.25 + _si * 0.25
        obj('mansard_seam', g_box(_w + 0.36, 0.045, 0.05), DARK6,
            (0, _h + _mh * _u, 1.55 - 1.75 * _u + 0.07), (_fang, 0, 0),
            parent=_bg, ink=0)
    # dormers with lit/glass windows + caps, projecting from the slope
    for _dx in (-_w / 4, _w / 4):
        obj('dormer6', g_box(0.62, 0.85, 0.55), STONE6,
            (_dx, _h + _mh * 0.42, 1.18), parent=_bg, ink=0)
        obj('dormer6_win', g_plane(0.4, 0.58),
            mat_toon('#d9c9a4', 0.4, 0.3, '#e8cf96', 0.3),
            (_dx, _h + _mh * 0.42, 1.47), parent=_bg, ink=0)
        obj('dormer6_cap', g_box(0.78, 0.09, 0.72), _slate,
            (_dx, _h + _mh * 0.42 + 0.5, 1.18), (0.4, 0, 0), parent=_bg, ink=0)
        _bump6('mansard_dormer', 3)
    _bump6('mansard', 6)
# raise existing chimneys/chimpots to sit on the new ridge
for _o in list(S.objects):
    if _o.name.startswith('chim1') or _o.name.startswith('chim2'):
        _o.location.y += 0.85
    elif _o.name.startswith('chimpot'):
        _o.location.y += 0.55
print('e6: mansard roofs + dormers on', min(8, len(_bldgs6)), 'buildings, chimneys raised')

# ================= 2b. DEEP REVEALS + BALCONIES + CURTAINS =======================
_bal_n = 0
for _wobj in [o for o in list(S.objects) if o.name.startswith('win_glass')]:
    _lx, _ly, _lz = _wobj.location
    _par = _wobj.parent
    # stone jambs + lintel + keystone projecting 0.2 from the wall face
    for _sx in (-1, 1):
        obj('reveal_jamb', g_box(0.13, 1.22, 0.24), STONE6,
            (_lx + _sx * 0.47, _ly, _lz + 0.04), parent=_par, ink=0, share='revjamb')
    obj('reveal_lintel', g_box(1.08, 0.16, 0.26), STONE6,
        (_lx, _ly + 0.62, _lz + 0.04), parent=_par, ink=0, share='revlintel')
    obj('reveal_key', g_box(0.16, 0.26, 0.3), STONE6,
        (_lx, _ly + 0.6, _lz + 0.06), parent=_par, ink=0, share='revkey')
    _bump6('reveal', 4)
    # curtain half-panel on some windows (lived-in, colour variation)
    if R6.random() < 0.55:
        _side = -1 if R6.random() < 0.5 else 1
        obj('curtain', g_plane(0.3, 0.78),
            mat_toon(R6.choice(('#e8dcc4', '#c9d4e0', '#e0c4b8')), 0.92),
            (_lx + _side * 0.15, _ly, _lz + 0.035), parent=_par, ink=0)
        _bump6('curtain')
    # projecting balcony with railing on upper floors
    if _ly > 3.0:
        _by = _ly - 0.62
        obj('balc_slab', g_box(1.45, 0.1, 0.62), STONE6,
            (_lx, _by, _lz + 0.3), parent=_par, ink=0, share='balcslab')
        for _cx in (-0.6, 0.6):  # corbels under slab
            obj('balc_corbel', g_box(0.12, 0.22, 0.4), STONE6,
                (_lx + _cx, _by - 0.15, _lz + 0.18), parent=_par, ink=0, share='balccorb')
        # railing: top rail + balusters + side rails
        obj('balc_rail', g_box(1.45, 0.05, 0.05), DARK6,
            (_lx, _by + 0.52, _lz + 0.58), parent=_par, ink=0, share='balcrail')
        for _k in range(9):
            obj('balc_bal', g_cyl(0.016, 0.016, 0.5, 6), DARK6,
                (_lx - 0.64 + _k * 0.16, _by + 0.27, _lz + 0.58),
                parent=_par, ink=0, share='balcbal')
        for _sx in (-1, 1):
            obj('balc_side', g_box(0.05, 0.05, 0.58), DARK6,
                (_lx + _sx * 0.7, _by + 0.52, _lz + 0.3), parent=_par, ink=0, share='balcside')
        _bal_n += 1
        _bump6('balcony', 15)
print('e6: deep reveals on all windows,', _bal_n, 'projecting balconies with railings')

# ================= 2c. CORNICES / PILASTERS / QUOINS / SIGN BANDS ================
_SIGN6 = [mat_toon(c, 0.8) for c in ('#7a2e2a', '#1f4a44', '#c8b088', '#2c3e5a', '#6a3a4a', '#31543a')]
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    # deep main cornice + dentil row under it (reads at frame distance)
    obj('cornice6', g_box(_w + 0.55, 0.24, 0.6), STONE6,
        (_x, _h - 0.02, FRONT_Z + 0.18), parent=ST, ink=0)
    _nd = int(_w / 0.34)
    for _k in range(_nd):
        obj('dentil', g_box(0.15, 0.14, 0.3), STONE6,
            (_x - _w / 2 + (_k + 0.5) * _w / _nd, _h - 0.22, FRONT_Z + 0.12),
            parent=ST, ink=0, share='dentil')
    _bump6('cornice', 1 + _nd)
    # pilasters at both edges + alternating quoin blocks
    for _sx in (-1, 1):
        obj('pilaster', g_box(0.3, _h, 0.2), STONE6,
            (_x + _sx * (_w / 2 - 0.15), _h / 2, FRONT_Z + 0.06), parent=ST, ink=0)
        for _q in range(int(_h / 0.62)):
            obj('quoin', g_box(0.38, 0.3, 0.26), STONE6,
                (_x + _sx * (_w / 2 - 0.15), 0.35 + _q * 0.62, FRONT_Z + 0.09),
                parent=ST, ink=0, share='quoin')
        _bump6('pilaster', 1 + int(_h / 0.62))
    # cafe sign band above ground floor + shopfront frame depth
    obj('signband', g_box(_w * 0.72, 0.34, 0.12), _SIGN6[_i % 6],
        (_x + _w / 8, 2.58, FRONT_Z + 0.1), parent=ST, ink=0)
    obj('shop_frame', g_box(_w * 0.72 + 0.16, 0.12, 0.2), DARK6,
        (_x + _w / 8, 2.36, FRONT_Z + 0.12), parent=ST, ink=0)
    _bump6('signband', 2)
print('e6: dentilled cornices, pilasters/quoins, cafe sign bands on 6 facades')

# ================= 3. TREES: greener + denser ====================================
# 3a. push every leaf material greener: HS sat 1.85 + faint green emission
_leaf_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'leaf' not in _nm and 'leaves' not in _nm and _mat != LEAF_M:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _node.inputs['Saturation'].default_value = 1.85
            _node.inputs['Value'].default_value = 1.18
    _b = _mat.node_tree.nodes.get('Principled BSDF')
    if _b is not None:
        try:
            _b.inputs['Emission Color'].default_value = hexc('#2e5a1e')
            _b.inputs['Emission Strength'].default_value = 0.25
        except Exception:
            pass
    _leaf_n += 1
print('e6: leaf materials pushed greener:', _leaf_n)
for _mat in (LEAF_GREEN, LEAF_GREEN2):
    try:
        for _node in _mat.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = 1.7
    except Exception:
        pass

# 3b. new framing plane trees (in front of facade row, at frame edges)
build_plane_tree(ST, -8.2, -9.6, 6.8, 21)
build_plane_tree(ST, 8.8, -10.0, 6.4, 22)
build_plane_tree(ST, -12.8, -3.5, 6.2, 23)
for _p in [o for o in list(S.objects) if o.name.startswith('leafpuff')]:
    try:
        bpy.data.objects.remove(_p, do_unlink=True)
    except Exception:
        pass
print('e6: 3 new framing plane trees planted (leafpuff balls deleted)')

# 3c. dense bigger cards on every plane tree (old + new)
_card6_n = 0
for _g in [o for o in list(S.objects) if o.name.startswith('plane_tree') and o.type == 'EMPTY']:
    for _i in range(70):
        _th = R6.uniform(0, 6.283); _ph = R6.uniform(0, 3.1416)
        _rr = R6.uniform(0.45, 1.12)
        _px = _m6.sin(_ph) * _m6.cos(_th) * 2.05 * _rr
        _py = 5.0 + _m6.cos(_ph) * 1.3 * _rr
        _pz = _m6.sin(_ph) * _m6.sin(_th) * 2.05 * _rr
        _s = R6.uniform(1.05, 1.65)
        _o = obj('leafcard6', g_plane(0.75, 0.58), LEAF_M, (_px, _py, _pz),
                 (R6.uniform(0, 6.28), R6.uniform(0, 6.28), R6.uniform(0, 6.28)),
                 parent=_g, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        _card6_n += 1
print('e6: +', _card6_n, 'dense leaf cards on plane trees')
_bump6('trees', _card6_n)

# 3d. green clusters over the grey glTF canopies (island/searsia positions)
def _green_cluster(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R6.uniform(0, 6.283); _ph = R6.uniform(0, 3.1416)
        _rr = R6.uniform(0.55, 1.05)
        _px = cx + _m6.sin(_ph) * _m6.cos(_th) * rx * _rr
        _py = cy + _m6.cos(_ph) * ry * _rr
        _pz = cz + _m6.sin(_ph) * _m6.sin(_th) * rx * _rr
        _s = R6.uniform(1.4, 2.2)
        _o = obj('leafcard6g', g_plane(0.8, 0.62), LEAF_M, (_px, _py, _pz),
                 (R6.uniform(0, 6.28), R6.uniform(0, 6.28), R6.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_gn = 0
_gn += _green_cluster(-9, 2.3, -6, 2.6, 1.6, 95)     # island_tree_02 foreground
_gn += _green_cluster(9.5, 2.6, -7, 2.3, 1.5, 70)    # searsia right
_gn += _green_cluster(11, 2.8, 3, 2.0, 1.3, 35)      # island right-mid
_gn += _green_cluster(-12, 3.4, -9, 2.2, 1.4, 35)    # island far left
print('e6: +', _gn, 'green cards over grey glTF canopies')
_bump6('trees', _gn)

# ================= 4. COLOUR: world PBR saturation +0.12 (iron excluded) ========
_sat6_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm or 'leaf' in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _cur = _node.inputs['Saturation'].default_value
            _node.inputs['Saturation'].default_value = min(1.7, _cur + 0.12)
            _sat6_n += 1
print('e6: saturation +0.12 on', _sat6_n, 'world materials (iron/leaf excluded)')

# ================= TOTALS ==========================================================
_tot6_tris = 0
_tot6_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot6_tris += len(_o.data.polygons)
            _tot6_objs += 1
        except Exception:
            pass
print(f'e6 DONE: mesh objects={_tot6_objs} total tris={_tot6_tris:,} '
      f'added={sum(E6_COUNTS.values())} {E6_COUNTS}')
sys.stdout.flush()

# Own-kit part e7: V7 WARMTH + SKYLINE round (Dec 12, user chose option 2:
# skip Cesium real-Paris tiles, run warmth + skyline instead).
# Runs after e6 (Paris skyline, mansards, balconies, horizon haze) and
# before e_cards_cam / f_drive.
#
# V6 VERDICT: 7.1/10. Measured v6 sat 0.247 / val 0.500 / warmth +0.027 vs
# REF sat 0.450 / val 0.601 / warmth +0.094 (hero warmth -0.002, cheer val
# 0.421). The blue-grey skyline filled the sunset frame and cost warmth.
# Root causes seen in v6 frames: skyline roofs/walls are blue-grey flat
# slabs, facade mansards are saturated BLUE, and the hero/cheer fill light
# is blue (0.65,0.72,1.0) at 26/32 W washing the whole sunset frame cold.
#
# V7 FIXES:
#  1. WARM SKYLINE: old skyline deleted and rebuilt same layout (sun-azimuth
#     guard kept) with warm sandstone walls that catch golden light
#     (warm tint + warm self-emission, stronger on far rows = hazy bounce),
#     warm zinc-brown roofs, warm dark/lit windows.
#  2. SKYLINE TEXTURE/VARIATION: plaster PBR (object coords, ~3 m repeat)
#     + large noise blotch multiply on every wall, window frames, shutters
#     (near row), string courses at floor lines, cornice strip, roof seam
#     strips, varied tints per row. No more flat cutouts.
#  3. GREY BUSH: glTF leaf materials pushed greener/brighter (HS sat 2.0,
#     green emission 0.42) + dense opaque green leaf-card shells over every
#     hero-tree/shrub canopy (front-biased), so twigs stop showing through.
#  v7.1 (proof run 48936009999 viewed): first grade OVERSHOT badly
#  (sat 0.622 / warmth +0.214 vs REF 0.450/+0.094, mustard-orange cast).
#  Dialled back: compositor HS 1.38/1.28 -> 1.16/1.12, warm gains halved,
#  skyline tints desaturated/lightened, emission down, leaf emission down.
#  v7.2 (proof2 run 48937068842 viewed): sat 0.476 close to REF 0.450 but
#  warmth +0.142 still high, skyline walls mustard-flat (texture invisible),
#  centre bush behind actors still twiggy. HS -> 1.10/1.08, wall texture
#  saturation down + bigger/stronger noise blotches, roofs lighter,
#  centre hedge shells added behind the actors.
#  v7.3 (proof3 run 48938047052 viewed): centre hedge = giant fake green
#  wall behind the tower, REMOVED. Grade dialled a touch more (warmth
#  +0.140 vs REF +0.094, sat 0.463 vs 0.450).
#  4. GRADE TOWARD REF: hero/cheer fill recolored warm sunset bounce
#     (energy unchanged), facade slate recolored warm zinc, sky saturation
#     up (day 1.6 / sunset 1.6), exposure up a touch per segment, world PBR
#     saturation +0.15 (iron excluded), and a compositor grade
#     (Hue/Sat + warm Lift/Gamma/Gain) set per shot. Sun disc geometry,
#     hrot 210 / tilt -12, iron, arches, horizon haze: untouched.
import math as _m7

R7 = random.Random(20261212)
E7_COUNTS = {}
def _bump7(cat, n=1):
    E7_COUNTS[cat] = E7_COUNTS.get(cat, 0) + n

# ================= 1+2. WARM TEXTURED SKYLINE (rebuild, same layout) ============
for _g in [o for o in list(S.objects) if o.name.startswith('skyline')]:
    _delete_hierarchy(_g)
print('e7: old blue-grey skyline deleted')

def _wall7(name, tint, slug, emit_s):
    """Warm plaster wall: PBR texture (object coords) x noise blotch x tint,
    warm self-emission so backlit rows read as sun-caught stone, not slabs."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.3, 0.3, 0.3)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _find_tex(slug, 'diff')
    base = None
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs[0], t.inputs[0])
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 1.0
        hs.inputs['Value'].default_value = 1.12
        nt.links.new(t.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    # large-scale blotch variation (reads at skyline distance)
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 0.32
    nse.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.60, 0.56, 0.52, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.28, 1.18, 1.05, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    if base is not None:
        nt.links.new(base, mx.inputs[1])
    else:
        mx.inputs[1].default_value = (1, 1, 1, 1)
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    nt.links.new(mx.outputs[0], tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = emit_s
    return m

_NEAR7 = [_wall7('sky7_near%d' % i, c, s, 0.18) for i, (c, s) in enumerate((
    ('#dcb98f', 'yellow_plaster'), ('#d0ab7e', 'white_plaster_rough_01'),
    ('#e2c096', 'yellow_plaster'), ('#c7a075', 'worn_mossy_plasterwall')))]
_MID7 = [_wall7('sky7_mid%d' % i, c, s, 0.22) for i, (c, s) in enumerate((
    ('#dab98f', 'yellow_plaster'), ('#cfae84', 'white_plaster_rough_01'),
    ('#e0c098', 'yellow_plaster')))]
_FAR7 = [_wall7('sky7_far%d' % i, c, s, 0.28) for i, (c, s) in enumerate((
    ('#e2c49c', 'yellow_plaster'), ('#d8ba92', 'white_plaster_rough_01'),
    ('#e8cba4', 'yellow_plaster')))]
_ROOF7 = _wall7('sky7_roof', '#b8a088', 'metal_plate', 0.10)
_ROOF7B = _wall7('sky7_roofb', '#ac9478', 'metal_plate', 0.10)
_FRAME7 = mat_toon('#e8d2a0', 0.85, 0.1, '#e8c88a', 0.22)
_WINLIT7 = mat_emit('#ffc06a', 2.2)
_WINDARK7 = mat_toon('#5a4636', 0.55, 0.25, '#7a5a3a', 0.12)
_SHUT7 = [mat_toon(c, 0.85) for c in ('#4a6a62', '#8a4a38', '#c8b088', '#5a6a7a')]
_TERRA7 = mat_pbr('brick_wall_02', uv_scale=1.0)

def _sky_block7(x, z, w, h, mats, roof_mat, windows, seed):
    rnd = random.Random(9100 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = rnd.choice(mats)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # cornice strip under the mansard + string courses at floor lines
    obj('sky_cornice', g_box(w + 0.35, 0.22, 0.35), _FRAME7,
        (0, h - 0.05, 1.95), parent=g, ink=0)
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m7.hypot(mh, 2.2)
    ang = _m7.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_box(w + 0.35, 0.18, 1.6), roof_mat,
        (0, h + mh + 0.05, -0.9), parent=g, ink=0)
    for si in range(3):  # zinc seam strips across the slope
        u = 0.25 + si * 0.25
        obj('sky_seam', g_box(w + 0.32, 0.05, 0.06), _WINDARK7,
            (0, h + mh * u, 2.0 - 2.2 * u + 0.09), (ang, 0, 0), parent=g, ink=0)
        _bump7('skyline_seam')
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.55, 0.8, 0.5), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        _dlit = rnd.random() < 0.45
        obj('sky_dormer_win', g_plane(0.34, 0.5),
            _WINLIT7 if _dlit else _WINDARK7,
            (dx, h + mh * 0.38, 1.82), parent=g, ink=0,
            share='sky7dormwin_lit' if _dlit else 'sky7dormwin_dark')
        obj('sky_dormer_cap', g_box(0.7, 0.1, 0.65), roof_mat,
            (dx, h + mh * 0.38 + 0.45, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump7('skyline_dormer', 2)
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.5, 1.1, 0.5), body,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.13, 0.16, 0.4, 8), _TERRA7,
            (cx, h + mh + 1.15, -0.9), parent=g, ink=0, share='sky7pot')
        _bump7('skyline_chimney', 2)
    if windows:
        cols = max(4, int(w / 1.15))
        rows = max(4, int(h / 1.55))
        near = (z > -30)
        for r in range(rows):
            wy = 1.3 + r * 1.55
            if wy > h - 0.7:
                break
            obj('sky_course', g_box(w + 0.12, 0.09, 0.1), _FRAME7,
                (0, wy - 0.62, 2.02), parent=g, ink=0)
            _bump7('skyline_course')
            for c in range(cols):
                wx = -w / 2 + w * (c + 0.5) / cols
                lit = rnd.random() < (0.5 if near else 0.45)
                obj('sky_winframe', g_plane(0.62, 0.92), _FRAME7,
                    (wx, wy, 2.015), parent=g, ink=0, share='sky7winframe')
                obj('sky_win', g_plane(0.48, 0.78),
                    _WINLIT7 if lit else _WINDARK7,
                    (wx, wy, 2.03), parent=g, ink=0,
                    share='sky7win_lit' if lit else 'sky7win_dark')
                _bump7('skyline_window', 2)
                if near and rnd.random() < 0.55:
                    sm = rnd.choice(_SHUT7)
                    for sx in (-1, 1):
                        obj('sky_shutter', g_plane(0.24, 0.78), sm,
                            (wx + sx * 0.46, wy, 2.02), parent=g, ink=0,
                            share='sky7shut_' + sm.name)
                    _bump7('skyline_shutter', 2)
    _bump7('skyline_block', 4)
    return g

_ROWS7 = [
    (-27, _NEAR7, _ROOF7, True, [
        (-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5), (-2, 8, 11.5),
        (6, 8, 11), (14, 8, 12.5), (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, _MID7, _ROOF7B, True, [
        (-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11), (0, 11, 15),
        (11.5, 10, 16.5), (22.5, 11, 15), (34, 11, 17)]),
    (-54, _FAR7, _ROOF7B, False, [
        (-42, 14, 18), (-27, 13, 16), (-13, 13, 15), (2, 14, 20),
        (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed7 = 0
for _z, _mats, _roof, _wins, _blocks in _ROWS7:
    for _x, _w, _h in _blocks:
        _seed7 += 1
        _sky_block7(_x, _z, _w, _h, _mats, _roof, _wins, _seed7)
_dome7 = grp('skyline_dome', (27, 0, -46), parent=ST)
obj('dome_base', g_box(7, 13, 6), _FAR7[0], (0, 6.5, 0), parent=_dome7, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _FAR7[1], (0, 14.6, 0), parent=_dome7, ink=0, smooth=True)
_bm7 = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm7, vec=(1.0, 1.45, 1.0), verts=_bm7.verts)
obj('dome_top', _bm7, _ROOF7B, (0, 16.4, 0), parent=_dome7, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _ROOF7B, (0, 21.2, 0), parent=_dome7, ink=0)
_spire7 = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5), _MID7[1], (0, 7, 0), parent=_spire7, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _ROOF7, (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire7, ink=0)
_bump7('skyline_landmark', 6)
print('e7: warm textured skyline rebuilt (22 blocks + dome/spire, frames/shutters/courses)')

# facade mansard slate: saturated blue -> warm zinc (same materials, in place)
for _mat, _col in ((SLATE6, '#967c64'), (SLATE6B, '#8d7460')):
    try:
        _b = _mat.node_tree.nodes['Principled BSDF']
        _b.inputs['Base Color'].default_value = hexc(_col)
        _b.inputs['Emission Color'].default_value = hexc('#a87f58')
        _b.inputs['Emission Strength'].default_value = 0.10
    except Exception as _e:
        print('e7 WARN slate recolor failed:', _e)
print('e7: facade mansards recolored warm zinc')

# ================= 3. GREY BUSH: greener leaf mats + dense green shells =========
_leaf7_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'leaf' not in _nm and 'leaves' not in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _node.inputs['Saturation'].default_value = 2.0
            _node.inputs['Value'].default_value = 1.22
    _b = _mat.node_tree.nodes.get('Principled BSDF')
    if _b is not None:
        try:
            _b.inputs['Emission Color'].default_value = hexc('#356b20')
            _b.inputs['Emission Strength'].default_value = 0.32
        except Exception:
            pass
    _leaf7_n += 1
print('e7: leaf materials pushed greener/brighter:', _leaf7_n)

def _leaf7_mat():
    """Opaque-ish saturated green leaf card (real leaf texture + alpha)."""
    m = bpy.data.materials.new('leaf7_green'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    diff = _find_tex('island_tree_01_leaves', 'diff')
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 2.1
        hs.inputs['Value'].default_value = 1.22
        nt.links.new(t.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
        alp = _find_tex('island_tree_01_leaves', 'alpha')
        if alp:
            atex = nt.nodes.new('ShaderNodeTexImage')
            atex.image = bpy.data.images.load(alp, check_existing=True)
            atex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(atex.outputs['Color'], b.inputs['Alpha'])
    else:
        b.inputs['Base Color'].default_value = hexc('#4a7a2e')
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Emission Color'].default_value = hexc('#2f6a1e')
    b.inputs['Emission Strength'].default_value = 0.30
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    m.use_backface_culling = False
    return m

LEAF7 = _leaf7_mat()

def _green_shell7(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R7.uniform(0, 6.283); _ph = R7.uniform(0, 3.1416)
        _rr = R7.uniform(0.5, 1.05)
        _px = cx + _m7.sin(_ph) * _m7.cos(_th) * rx * _rr
        _py = cy + _m7.cos(_ph) * ry * _rr
        _pz = cz + _m7.sin(_ph) * _m7.sin(_th) * rx * _rr * 0.8 + 0.45  # front-biased
        _s = R7.uniform(1.3, 2.1)
        _o = obj('leafcard7', g_plane(0.95, 0.72), LEAF7, (_px, _py, _pz),
                 (R7.uniform(0, 6.28), R7.uniform(0, 6.28), R7.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_gn7 = 0
_gn7 += _green_shell7(-9, 2.2, -6, 2.7, 1.7, 170)     # island foreground bush
_gn7 += _green_shell7(9.5, 2.5, -7, 2.4, 1.6, 130)    # searsia right
_gn7 += _green_shell7(-7.5, 1.4, -8, 1.9, 1.1, 90)    # shrub_01 behind actors
_gn7 += _green_shell7(7.5, 1.4, -8.5, 1.9, 1.1, 70)   # shrub_02
_gn7 += _green_shell7(11, 2.6, 3, 2.1, 1.4, 70)       # island right-mid
_gn7 += _green_shell7(-12, 3.2, -9, 2.3, 1.5, 70)     # island far left
_gn7 += _green_shell7(-13.5, 2.6, 5.5, 2.1, 1.4, 50)  # searsia left
print('e7: +', _gn7, 'dense green shell cards over grey canopies')
_bump7('trees', _gn7)

# ================= 4a. WORLD PBR SATURATION +0.15 (iron/leaf excluded) =========
_sat7_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm or 'leaf' in _nm or 'sky7' in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _cur = _node.inputs['Saturation'].default_value
            _node.inputs['Saturation'].default_value = min(1.85, _cur + 0.15)
            _sat7_n += 1
print('e7: saturation +0.15 on', _sat7_n, 'world materials (iron/leaf/skyline excluded)')

# ================= 4b. COMPOSITOR GRADE (Blender 5.3 node group) ================
_GRADE7 = {}
try:
    _ng7 = bpy.data.node_groups.new('grade7', 'CompositorNodeTree')
    _ng7.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    _rl7 = _ng7.nodes.new('CompositorNodeRLayers')
    _hs7 = _ng7.nodes.new('CompositorNodeHueSat')
    _hs7.inputs['Saturation'].default_value = 1.14
    _hs7.inputs['Value'].default_value = 1.03
    _cb7 = _ng7.nodes.new('CompositorNodeColorBalance')
    _cb7.inputs[4].default_value = (1.008, 1.0, 0.99, 1.0)    # Lift warm
    _cb7.inputs[6].default_value = (1.01, 1.0, 0.985, 1.0)    # Gamma warm
    _cb7.inputs[8].default_value = (1.02, 1.0, 0.97, 1.0)    # Gain warm
    _out7 = _ng7.nodes.new('NodeGroupOutput')
    _ng7.links.new(_rl7.outputs['Image'], _hs7.inputs['Image'])
    _ng7.links.new(_hs7.outputs['Image'], _cb7.inputs['Image'])
    _ng7.links.new(_cb7.outputs['Image'], _out7.inputs[0])
    S.compositing_node_group = _ng7
    _GRADE7['hs'] = _hs7
    print('e7: compositor grade armed (HS sat + warm lift/gamma/gain)')
except Exception as _e:
    print('e7 WARN compositor grade failed (rendering ungraded):', _e)

# ================= 4c. WARM FILL + SKY SAT + EXPOSURE per shot ==================
_orig7_apply = apply_shot_light
def apply_shot_light(sid):
    """e6 rig + v7 warmth: warm bounce fill, sky sat, exposure, grade sat."""
    _orig7_apply(sid)
    try:
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.5
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.5
    except Exception:
        pass
    if sid in ('hero', 'cheer'):
        fill.data.color = (1.0, 0.85, 0.68)   # warm sunset bounce, was blue
        sun.data.color = (1.0, 0.58, 0.28)
        S.view_settings.exposure = 0.12 if sid == 'hero' else 0.58
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.06
    else:
        fill.data.color = (1.0, 0.92, 0.80)   # warm daylight bounce, was blue
        S.view_settings.exposure = 0.05
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.08
print('e7: warm fill + sky sat 1.6 + exposure/grade per shot armed')


# ================= 5. GROUND: NO GRASS FLOOR (user feedback Dec 12 ~11:32) ======
# "too much grass on the floor It looks unrealistic" — plaza must read as
# paved Paris cobblestone. Removed: the two 20x12 m grass_ground lawn planes,
# the centre dirt plane (cobble plaza_ground already runs underneath), all
# ~79 cone tufts (237 dark-green spikes scattered on the cobbles), and all
# grass_medium_01 model clumps. Kept: a dozen tiny weed tufts only at the
# facade base / plaza edges, scale 0.45, where weeds between cobbles belong.
_grass_del = 0
for _o in list(S.objects):
    try:
        _n = _o.name.lower()
    except Exception:
        continue  # already deleted with its parent hierarchy
    if _n.startswith(('grass_1', 'grass_2', 'grass_medium')) or _n == 'dirt' or _n.startswith('dirt.'):
        _delete_hierarchy(_o); _grass_del += 1
_tuft_del = 0
for _o in list(S.objects):
    try:
        _is_tuft = _o.name.startswith('tuft')
    except Exception:
        continue
    if _is_tuft:
        _delete_hierarchy(_o); _tuft_del += 1
print('e7: grass floor removed:', _grass_del, 'lawn/dirt/clump objects,',
      _tuft_del, 'tuft groups')
_bump7('grass_removed', _grass_del + _tuft_del)
for _wx in (-11, -8.5, -5, -1.5, 2.5, 5.5, 9, 12):
    tuft(_wx + R7.uniform(-0.4, 0.4), -10.7, 0.45)   # facade-base weeds only
for _wx, _wz in ((-13.5, 2), (-13.5, 6), (13.5, 0), (13.5, 5)):
    tuft(_wx, _wz, 0.45)                             # plaza-edge weeds only
print('e7: 12 tiny edge weeds kept (facade base + plaza edges), plaza is cobble')

# ================= TOTALS ==========================================================
_tot7_tris = 0
_tot7_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot7_tris += len(_o.data.polygons)
            _tot7_objs += 1
        except Exception:
            pass
print(f'e7 DONE: mesh objects={_tot7_objs} total tris={_tot7_tris:,} '
      f'added={sum(E7_COUNTS.values())} {E7_COUNTS}')
sys.stdout.flush()

# Own-kit part e8: V8 WORLD REALISM round (Dec 12, 2026).
# Runs after e7 (warm skyline, green shells, no grass floor) and before
# e_cards_cam / f_drive. V7 verdict 7.3/10: world 7, colour 8.
# Measured v7 sat 0.361 / val 0.521 / warmth +0.115 vs REF 0.450/0.601/+0.094.
#
# V8 FIXES (in order):
#  1. SKYLINE WALLS FLAT TAN up close. Root causes in e7 _wall7: one shared
#     tint per row, texture HS sat 1.0 x dark tint multiply, flat warm
#     emission 0.18-0.28 washing all shading/texture out, windows = flat
#     planes on the wall face, roofs = tinted metal_plate slabs.
#     e8 rebuilds the same 3-row layout with: PER-BUILDING material (varied
#     tint palette incl. cream/rose/ochre/stone), desaturated plaster PBR so
#     texture luminance/grime reads, exposed-brick patches (brick_wall_02
#     mixed by noise mask), vertical grime streaks, strong blotch multiply,
#     AO multiply, normal + displacement bump, emission cut to 0.05/0.08/0.14
#     (near/mid/far haze only). Windows get real depth: dark reveal, stone
#     frame strips, recessed glass, mullion cross, sill, lintel, boxed
#     shutters, balconies (near row). Roofs: textured zinc/clay variants,
#     raised seams, ridge roll, dormer cheeks+caps. Stone base band,
#     quoins, dentilled cornice (near row).
#  2. CENTRE BUSH TWIGGY/GREY: scatter_shrub glTF clumps deleted; the two
#     shrub_01/02 spots behind the actors are buried under built full-green
#     canopies (noise-displaced leaf-textured core blobs + dense LEAF7 card
#     shells, same material as the full left tree) so no twigs show through.
#  3. SUNSET VALUE/SAT: exposure hero 0.12->0.34, cheer 0.58->0.80,
#     day 0.05->0.20; compositor HS sat 1.06/1.08 -> 1.20/1.18, HS value
#     1.03->1.10; warm lift/gamma/gain neutralised (warmth +0.115 trades
#     toward REF +0.094 while value/sat climb toward 0.601/0.450).
#  4. NO REGRESSION: grass floor stays gone, sun disc/hero framing, cheer,
#     iron rust, truss arches, Paris horizon, warm skyline untouched.
import math as _m8

R8 = random.Random(20261212)
E8_COUNTS = {}
def _bump8(cat, n=1):
    E8_COUNTS[cat] = E8_COUNTS.get(cat, 0) + n

# ================= 1. SKYLINE REBUILD: real PBR grime, depth, variation =======
for _g in [o for o in list(S.objects) if o.name.startswith('skyline')]:
    _delete_hierarchy(_g)
print('e8: e7 flat-tan skyline deleted for realism rebuild')

def _tex8(nt, slug, kind, mp_out, srgb=True):
    p = _find_tex(slug, kind)
    if not p:
        return None
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(p, check_existing=True)
    t.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    if mp_out is not None:
        nt.links.new(mp_out, t.inputs[0])
    return t

def _wall8(name, tint, slug, emit_s, seed):
    """Per-building wall: desat plaster PBR x tint, brick patches, grime
    streaks + blotches, AO, normal/displacement bump, low haze emission."""
    rnd = random.Random(seed)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.94
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)   # texture repeat ~2 m
    mp.inputs['Location'].default_value = (rnd.uniform(0, 4), rnd.uniform(0, 4), 0)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, slug, 'diff', mp.outputs[0])
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.9
        hs.inputs['Value'].default_value = 1.22
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    else:
        base = None
    # exposed-brick patches where plaster has fallen away (noise mask)
    brick = _tex8(nt, 'brick_wall_02', 'diff', mp.outputs[0])
    if brick is not None and base is not None:
        bhs = nt.nodes.new('ShaderNodeHueSaturation')
        bhs.inputs['Saturation'].default_value = 0.75
        bhs.inputs['Value'].default_value = 0.92
        nt.links.new(brick.outputs['Color'], bhs.inputs['Color'])
        pn = nt.nodes.new('ShaderNodeTexNoise')
        pn.inputs['Scale'].default_value = 0.55
        pn.inputs['Detail'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], pn.inputs['Vector'])
        pr = nt.nodes.new('ShaderNodeValToRGB')
        pr.color_ramp.elements[0].position = 0.58
        pr.color_ramp.elements[0].color = (0, 0, 0, 1)
        pr.color_ramp.elements[1].position = 0.74
        pr.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1)
        nt.links.new(pn.outputs['Fac'], pr.inputs[0])
        pmx = nt.nodes.new('ShaderNodeMixRGB')
        nt.links.new(pr.outputs['Color'], pmx.inputs[0])
        nt.links.new(base, pmx.inputs[1])
        nt.links.new(bhs.outputs['Color'], pmx.inputs[2])
        base = pmx.outputs[0]
    # large blotch + vertical grime streaks, multiplied in
    for sc, lo, hi in (((0.30, 0.30, 0.30), 0.64, 1.38),      # blotches
                       ((1.7, 0.16, 1.7), 0.74, 1.04)):       # rain streaks
        smp = nt.nodes.new('ShaderNodeMapping')
        smp.inputs['Scale'].default_value = sc
        smp.inputs['Location'].default_value = (rnd.uniform(0, 9), rnd.uniform(0, 9), 0)
        nt.links.new(tc.outputs['Object'], smp.inputs[0])
        nse = nt.nodes.new('ShaderNodeTexNoise')
        nse.inputs['Scale'].default_value = 1.0
        nse.inputs['Detail'].default_value = 2.5
        nt.links.new(smp.outputs[0], nse.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (lo, lo * 0.96, lo * 0.92, 1)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = (hi, hi * 0.98, hi * 0.94, 1)
        nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        if base is not None:
            nt.links.new(base, mx.inputs[1])
        else:
            mx.inputs[1].default_value = (1, 1, 1, 1)
        nt.links.new(ramp.outputs['Color'], mx.inputs[2])
        base = mx.outputs[0]
    # AO cavity darkening from the plaster set
    ao = _tex8(nt, slug, 'ao', mp.outputs[0], srgb=False)
    if ao is not None and base is not None:
        amx = nt.nodes.new('ShaderNodeMixRGB'); amx.blend_type = 'MULTIPLY'
        amx.inputs[0].default_value = 0.8
        nt.links.new(base, amx.inputs[1])
        nt.links.new(ao.outputs['Color'], amx.inputs[2])
        base = amx.outputs[0]
    # per-building tint
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    if base is not None:
        nt.links.new(base, tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    # normal + displacement bump = real surface relief in raking sunset light
    nor = _tex8(nt, slug, 'nor', mp.outputs[0], srgb=False)
    last_n = None
    if nor is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.9
        nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
        last_n = nm.outputs['Normal']
    disp = _tex8(nt, slug, 'disp', mp.outputs[0], srgb=False)
    if disp is not None:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.55
        bp.inputs['Distance'].default_value = 0.05
        nt.links.new(disp.outputs['Color'], bp.inputs['Height'])
        if last_n is not None:
            nt.links.new(last_n, bp.inputs['Normal'])
        last_n = bp.outputs['Normal']
    if last_n is not None:
        nt.links.new(last_n, b.inputs['Normal'])
    rgh = _tex8(nt, slug, 'rough', mp.outputs[0], srgb=False)
    if rgh is not None:
        nt.links.new(rgh.outputs['Color'], b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = emit_s
    return m

def _roof8(name, tint, slug, seed):
    """Textured roof: zinc plate or muted clay tile, contrast kept, low emit."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.82
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.65, 0.65, 0.65)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, slug, 'diff', mp.outputs[0])
    base = None
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.65
        hs.inputs['Value'].default_value = 1.18
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 0.4
    nse.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.65, 0.62, 0.60, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1.25, 1.2, 1.12, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    if base is not None:
        nt.links.new(base, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    nt.links.new(mx.outputs[0], tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    nor = _tex8(nt, slug, 'nor', mp.outputs[0], srgb=False)
    if nor is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.8
        nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    rgh = _tex8(nt, slug, 'rough', mp.outputs[0], srgb=False)
    if rgh is not None:
        nt.links.new(rgh.outputs['Color'], b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = 0.10
    return m

_TINTS8 = ('#e8c88f', '#dda96e', '#e3ac76', '#ecd9ae', '#d29a5e', '#e0bd84',
           '#e2a878', '#e8cc96', '#d8b078', '#eac794')
_SLUGS8 = ('yellow_plaster', 'white_plaster_rough_01', 'worn_mossy_plasterwall',
           'grey_plaster', 'yellow_plaster', 'white_plaster_rough_01')
_ROOFS8 = [_roof8('sky8_roof%d' % i, t, s, 800 + i) for i, (t, s) in enumerate((
    ('#b39a7c', 'metal_plate'), ('#a88a6e', 'metal_plate'),
    ('#b58a6c', 'clay_roof_tiles'), ('#9d8872', 'metal_plate')))]
_STONE8 = mat_pbr('stone_tiles', uv_scale=1.0)
_FRAME8 = mat_toon('#e3d0a4', 0.88, 0.08, '#e8c88a', 0.10)
_REVEAL8 = mat_toon('#33291f', 0.9)
_WINLIT8 = mat_emit('#ffc06a', 2.0)
_WINDARK8 = mat_toon('#4a3a2c', 0.45, 0.3, '#6a4c30', 0.10)
_MULL8 = mat_toon('#3a2f26', 0.8)
_SHUT8 = [mat_toon(c, 0.85) for c in ('#4a6a62', '#8a4a38', '#c8b088', '#5a6a7a', '#6a7a4a')]
_TERRA8 = mat_toon('#b07a56', 0.9, 0.08, '#a06a48', 0.14)
_RAIL8 = mat_toon('#2e2822', 0.7)

def _window8(g, wx, wy, rnd, detail):
    """Window with real depth: reveal, frame strips, recessed glass,
    mullion cross, sill/lintel, boxed shutters, balcony (near row)."""
    lit = rnd.random() < 0.48
    glass = _WINLIT8 if lit else _WINDARK8
    obj('sky8_reveal', g_plane(0.66, 0.96), _REVEAL8, (wx, wy, 2.012),
        parent=g, ink=0, share='sky8reveal')
    obj('sky8_glass', g_plane(0.48, 0.78), glass, (wx, wy, 2.055),
        parent=g, ink=0, share='sky8glass_lit' if lit else 'sky8glass_dark')
    _bump8('skyline_window', 2)
    if detail == 0:
        return
    for sx in (-1, 1):   # stone jambs projecting past the glass
        obj('sky8_jamb', g_box(0.11, 1.0, 0.17), _FRAME8,
            (wx + sx * 0.33, wy, 2.06), parent=g, ink=0, share='sky8jamb')
    obj('sky8_lintel', g_box(0.78, 0.13, 0.19), _FRAME8,
        (wx, wy + 0.53, 2.06), parent=g, ink=0, share='sky8lintel')
    obj('sky8_sill', g_box(0.8, 0.09, 0.24), _FRAME8,
        (wx, wy - 0.52, 2.08), parent=g, ink=0, share='sky8sill')
    obj('sky8_mullv', g_box(0.045, 0.78, 0.03), _MULL8,
        (wx, wy, 2.075), parent=g, ink=0, share='sky8mullv')
    obj('sky8_mullh', g_box(0.48, 0.045, 0.03), _MULL8,
        (wx, wy + 0.08, 2.075), parent=g, ink=0, share='sky8mullh')
    _bump8('skyline_window_detail', 6)
    if detail < 2:
        return
    if rnd.random() < 0.6:   # boxed shutters with slat grooves
        sm = rnd.choice(_SHUT8)
        for sx in (-1, 1):
            obj('sky8_shutter', g_box(0.26, 0.84, 0.05), sm,
                (wx + sx * 0.55, wy, 2.045), parent=g, ink=0,
                share='sky8shut_' + sm.name)
            for k in range(3):
                obj('sky8_slat', g_box(0.22, 0.03, 0.02), _MULL8,
                    (wx + sx * 0.55, wy - 0.24 + k * 0.24, 2.075),
                    parent=g, ink=0, share='sky8slat')
        _bump8('skyline_shutter', 8)
    if wy > 3.2 and rnd.random() < 0.38:   # balcony: slab, rails, posts
        by = wy - 0.62
        obj('sky8_balc', g_box(1.3, 0.09, 0.55), _STONE8,
            (wx, by, 2.3), parent=g, ink=0, share='sky8balc')
        obj('sky8_rail', g_box(1.3, 0.05, 0.05), _RAIL8,
            (wx, by + 0.5, 2.55), parent=g, ink=0, share='sky8rail')
        obj('sky8_rail2', g_box(1.3, 0.035, 0.035), _RAIL8,
            (wx, by + 0.26, 2.55), parent=g, ink=0, share='sky8rail2')
        for px in (-0.6, -0.3, 0.0, 0.3, 0.6):
            obj('sky8_post', g_box(0.035, 0.5, 0.035), _RAIL8,
                (wx + px, by + 0.26, 2.55), parent=g, ink=0, share='sky8post')
        _bump8('skyline_balcony', 8)

def _sky_block8(x, z, w, h, detail, emit_s, seed):
    rnd = random.Random(12000 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = _wall8('sky8_wall%d' % seed, rnd.choice(_TINTS8),
                  rnd.choice(_SLUGS8), emit_s, seed * 7 + 1)
    roof_mat = rnd.choice(_ROOFS8)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # darker stone base band + string courses + dentilled cornice
    obj('sky8_base', g_box(w + 0.1, 1.25, 0.18), _STONE8,
        (0, 0.62, 2.02), parent=g, ink=0)
    obj('sky_cornice', g_box(w + 0.4, 0.26, 0.45), _FRAME8,
        (0, h - 0.02, 1.95), parent=g, ink=0)
    if detail == 2:
        nd = int(w / 0.36)
        for k in range(nd):
            obj('sky8_dentil', g_box(0.16, 0.15, 0.3), _FRAME8,
                (-w / 2 + (k + 0.5) * w / nd, h - 0.24, 2.0),
                parent=g, ink=0, share='sky8dentil')
        _bump8('skyline_dentil', nd)
        for sx in (-1, 1):   # corner quoins
            for q in range(int(h / 0.85)):
                obj('sky8_quoin', g_box(0.42, 0.4, 0.22), _STONE8,
                    (sx * (w / 2 - 0.18), 0.6 + q * 0.85, 2.04),
                    parent=g, ink=0, share='sky8quoin')
            _bump8('skyline_quoin', int(h / 0.85))
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m8.hypot(mh, 2.2)
    ang = _m8.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_cyl(0.14, 0.14, w + 0.35, 10), roof_mat,
        (0, h + mh + 0.08, -0.9), (0, 0, P2), parent=g, ink=0)
    for si in range(4):   # raised zinc seams across the slope
        u = 0.18 + si * 0.22
        obj('sky_seam', g_box(w + 0.32, 0.06, 0.09), _MULL8,
            (0, h + mh * u, 2.0 - 2.2 * u + 0.1), (ang, 0, 0), parent=g, ink=0)
        _bump8('skyline_seam')
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.6, 0.85, 0.55), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        for sx in (-1, 1):   # dormer cheeks
            obj('sky8_cheek', g_box(0.07, 0.8, 0.6), roof_mat,
                (dx + sx * 0.34, h + mh * 0.38, 1.52), parent=g, ink=0,
                share='sky8cheek')
        dlit = rnd.random() < 0.45
        obj('sky_dormer_win', g_plane(0.36, 0.54),
            _WINLIT8 if dlit else _WINDARK8,
            (dx, h + mh * 0.38, 1.84), parent=g, ink=0,
            share='sky8dormwin_lit' if dlit else 'sky8dormwin_dark')
        obj('sky_dormer_cap', g_box(0.78, 0.1, 0.72), roof_mat,
            (dx, h + mh * 0.38 + 0.48, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump8('skyline_dormer', 5)
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.55, 1.15, 0.55), _TERRA8,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky8_chimcap', g_box(0.68, 0.12, 0.68), _STONE8,
            (cx, h + mh + 1.05, -0.9), parent=g, ink=0, share='sky8chimcap')
        obj('sky_pot', g_cyl(0.13, 0.16, 0.42, 8), _TERRA8,
            (cx, h + mh + 1.3, -0.9), parent=g, ink=0, share='sky8pot')
        _bump8('skyline_chimney', 3)
    cols = max(4, int(w / 1.15))
    rows = max(4, int(h / 1.55))
    for r in range(rows):
        wy = 1.85 + r * 1.55
        if wy > h - 0.85:
            break
        if detail > 0:
            obj('sky_course', g_box(w + 0.14, 0.1, 0.14), _FRAME8,
                (0, wy - 0.68, 2.03), parent=g, ink=0)
            _bump8('skyline_course')
        for c in range(cols):
            wx = -w / 2 + w * (c + 0.5) / cols
            _window8(g, wx, wy, rnd, detail)
    _bump8('skyline_block', 5)
    return g

_ROWS8 = [
    (-27, 2, 0.11, [(-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5),
                     (-2, 8, 11.5), (6, 8, 11), (14, 8, 12.5),
                     (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, 1, 0.14, [(-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11),
                     (0, 11, 15), (11.5, 10, 16.5), (22.5, 11, 15),
                     (34, 11, 17)]),
    (-54, 0, 0.19, [(-42, 14, 18), (-27, 13, 16), (-13, 13, 15),
                     (2, 14, 20), (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed8 = 0
for _z, _det, _emit, _blocks in _ROWS8:
    for _x, _w, _h in _blocks:
        _seed8 += 1
        _sky_block8(_x, _z, _w, _h, _det, _emit, _seed8)
_dome8 = grp('skyline_dome', (27, 0, -46), parent=ST)
_dome_wall = _wall8('sky8_domewall', '#e8cc96', 'white_plaster_rough_01', 0.16, 991)
obj('dome_base', g_box(7, 13, 6), _dome_wall, (0, 6.5, 0), parent=_dome8, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _dome_wall, (0, 14.6, 0), parent=_dome8, ink=0, smooth=True)
_bm8 = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm8, vec=(1.0, 1.45, 1.0), verts=_bm8.verts)
obj('dome_top', _bm8, _ROOFS8[1], (0, 16.4, 0), parent=_dome8, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _ROOFS8[1], (0, 21.2, 0), parent=_dome8, ink=0)
_spire8 = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5),
    _wall8('sky8_spirewall', '#e3bc84', 'yellow_plaster', 0.14, 992),
    (0, 7, 0), parent=_spire8, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _ROOFS8[0], (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire8, ink=0)
_bump8('skyline_landmark', 6)
print('e8: skyline rebuilt - per-building PBR grime/brick walls, deep windows, textured roofs')

# ================= 2. CENTRE BUSH: built full-green canopies ====================
_scatter_del = 0
for _o in list(S.objects):
    try:
        _is_sc = _o.name.startswith('scatter_shrub')
    except Exception:
        continue
    if _is_sc:
        _delete_hierarchy(_o); _scatter_del += 1
print('e8: deleted', _scatter_del, 'twiggy scatter_shrub clumps')
_shrub_del = 0
for _o in list(S.objects):
    try:
        _is_sh = _o.name.startswith(('shrub_01', 'shrub_02', 'potted_plant_02'))
    except Exception:
        continue
    if _is_sh:
        _delete_hierarchy(_o); _shrub_del += 1
print('e8: deleted', _shrub_del, 'twiggy shrub_01/02 glTF objects (all copies)')

def _core8_mat():
    m = bpy.data.materials.new('leaf8_core'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.4, 1.4, 1.4)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, 'island_tree_01_leaves', 'diff', mp.outputs[0])
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 2.0
        hs.inputs['Value'].default_value = 0.95
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = hexc('#3d6b24')
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Emission Color'].default_value = hexc('#2f6a1e')
    b.inputs['Emission Strength'].default_value = 0.22
    return m

_CORE8 = _core8_mat()

def _bush8(cx, cz, s=1.0, seed=0):
    """Full green bush: displaced leaf-textured core blobs (no see-through
    twigs) + dense LEAF7 card shell matching the island trees."""
    rnd = random.Random(500 + seed)
    blobs = [(0, 1.25, 0, 1.45), (-1.05, 0.95, 0.25, 1.0), (1.05, 1.0, 0.2, 1.05),
             (-0.55, 1.8, -0.15, 0.95), (0.6, 1.85, 0.1, 0.9), (0, 0.75, 0.55, 1.1)]
    for bx, by, bz, br in blobs:
        bm = g_sphere(br * s, 18, 12)
        for v in bm.verts:
            f = 1.0 + rnd.uniform(-0.16, 0.16)
            v.co.x *= f; v.co.y *= f * 0.88; v.co.z *= f
        obj('bush8_core', bm, _CORE8, (cx + bx * s, by * s, cz + bz * s),
            (0, rnd.uniform(0, 6.28), 0), parent=ST, ink=0, smooth=True)
        _bump8('bush_core')
    n = _green_shell7(cx, 1.45 * s, cz, 2.0 * s, 1.25 * s, int(300 * s))
    n += _green_shell7(cx, 1.0 * s, cz + 0.5 * s, 1.7 * s, 0.9 * s, int(160 * s))
    _bump8('bush_cards', n)
    return n

_bush8(-5.5, -7.5, 1.25, 1)  # centre-left behind actors (was shrub_01)
_bush8(5.5, -8, 1.2, 2)      # centre-right behind actors (was shrub_02)
_bush8(-8.5, 5.0, 0.9, 3)    # foreground-left shrub spot
_bush8(-2.8, -6.5, 0.85, 4)  # centre gap behind actors (cheer twiggy spot)
print('e8: built full-green canopies over shrub spots (core blobs + dense cards)')

# facade row warm lift: plaster walls + mansards read teal-dark in sunset
# shadow; low warm emission keeps texture while restoring sun-caught stone.
_fac_mats = set()
for _o in S.objects:
    if _o.name.startswith('facade_wall') and _o.type == 'MESH':
        for _m in _o.data.materials:
            if _m: _fac_mats.add(_m)
for _m in list(_fac_mats) + [SLATE6, SLATE6B]:
    try:
        _b = _m.node_tree.nodes['Principled BSDF']
        _b.inputs['Emission Color'].default_value = hexc('#c89868')
        _b.inputs['Emission Strength'].default_value = 0.13
    except Exception:
        pass
print('e8: warm emission lift on', len(_fac_mats), 'facade wall mats + mansards')

# ================= 3. GRADE: value + sat up, warmth traded down =================
try:
    for _node in _ng7.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _node.inputs[4].default_value = (0.99, 1.0, 1.015, 1.0)   # Lift slate-shadow (spec #1E283B)
            _node.inputs[6].default_value = (1.002, 1.0, 0.998, 1.0)  # Gamma mid
            _node.inputs[8].default_value = (1.025, 1.0, 0.96, 1.0)   # Gain warm
        if _node.bl_idname == 'CompositorNodeHueSat':
            _node.inputs['Value'].default_value = 1.12
    print('e8: compositor warm grade neutralised, HS value 1.10')
except Exception as _e:
    print('e8 WARN grade rebalance failed:', _e)

_orig8_apply = apply_shot_light
def apply_shot_light(sid):
    """e7 rig + v8 value/sat lift (warmth traded toward REF)."""
    _orig8_apply(sid)
    if sid in ('hero', 'cheer'):
        S.view_settings.exposure = 0.48 if sid == 'hero' else 0.96
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.40
    else:
        S.view_settings.exposure = 0.32
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.36
print('e8: exposure hero 0.34 / cheer 0.80 / day 0.20, HS sat 1.20/1.18 armed')

# ================= 4. SPEC (Gemini Ricks Clips spec, Dec 12): applied now ======
# AgX + Medium High Contrast look (was AgX/None), bloom Fog Glow on emissives
# (threshold 1.2, mix 0.2), sun shadow softness 2.6 deg. Warm/cool split:
# golden sun + warm fill kept (cool fill was v6 cold root cause; zenith sky
# supplies the cool side) - conflict noted in COMPARE. Mist 15-25m: existing
# horizon haze + far-row emission already aerial-fogs the skyline.
for _look in ('Medium High Contrast', 'AgX - Medium High Contrast',
              'Medium Contrast'):
    try:
        S.view_settings.look = _look
        print('e8 spec: AgX look =', _look)
        break
    except Exception:
        continue
try:
    raise RuntimeError('bloom disabled v8.7: FogGlow smears at spec values, proof3/4 viewed')
    _cb_node = None; _out_node = None
    for _node in _ng7.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _cb_node = _node
        if _node.bl_idname == 'NodeGroupOutput':
            _out_node = _node
    _gl = _ng7.nodes.new('CompositorNodeGlare')
    for _attr, _val in (('glare_type', 'FOG_GLOW'), ('threshold', 1.4),
                        ('mix', -0.85), ('size', 7)):
        try:
            setattr(_gl, _attr, _val)
        except Exception:
            pass
    for _inp, _val in (('Threshold', 1.4), ('Mix', -0.85)):
        if _inp in _gl.inputs:
            try:
                _gl.inputs[_inp].default_value = _val
            except Exception:
                pass
    for _ln in list(_out_node.inputs[0].links):
        _ng7.links.remove(_ln)
    _ng7.links.new(_cb_node.outputs['Image'], _gl.inputs[0])
    _ng7.links.new(_gl.outputs[0], _out_node.inputs[0])
    print('e8 spec: Fog Glow bloom thresh1.4 mix-0.85 (Blender mix -1=orig,0=equal; spec 0.15-0.25 frac)')
except Exception as _e:
    print('e8 WARN bloom failed (grade direct):', _e)
    try:
        _ng7.links.new(_cb_node.outputs['Image'], _out_node.inputs[0])
    except Exception:
        pass
try:
    sun.data.angle = 0.045   # 2.6 deg shadow softness (spec day 2-3 deg)
    print('e8 spec: sun angle 2.6 deg')
except Exception as _e:
    print('e8 WARN sun angle failed:', _e)

# ================= TOTALS ==========================================================
_tot8_objs = 0
for _o in S.objects:
    if _o.type == 'MESH':
        _tot8_objs += 1
print(f'e8 DONE: mesh objects={_tot8_objs} added={sum(E8_COUNTS.values())} {E8_COUNTS}')
sys.stdout.flush()

# v9: hero/cheer warmth nudge (v8 measured hero +0.018 / cheer +0.023 vs REF +0.094,
# overall +0.074). Per-sid compositor gain + HS sat, applied in apply_shot_light wrapper
# (called every frame by f_drive). Day shots keep v8 grade exactly (no regression).
# Shot structure/camera/character/captions live in web/story.js + web/toon.js +
# data/captions.ass (8 shots, hard cuts); sid remains light mood only.
_orig9_apply = apply_shot_light
_CB9 = None
try:
    for _node in S.compositing_node_group.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _CB9 = _node
            break
except Exception as _e:
    print('e9 WARN no color balance node:', _e)

def apply_shot_light(sid):
    _orig9_apply(sid)
    try:
        if sid in ('hero', 'cheer'):
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.46
            if _CB9 is not None:
                _CB9.inputs[8].default_value = (1.06, 1.0, 0.93, 1.0)   # Gain warm
                _CB9.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)  # Gamma warm
            fill.data.color = (1.0, 0.80, 0.60)
        else:
            if _CB9 is not None:
                _CB9.inputs[8].default_value = (1.02, 1.0, 0.97, 1.0)
                _CB9.inputs[6].default_value = (1.01, 1.0, 0.985, 1.0)
    except Exception as _e:
        print('e9 WARN warmth nudge failed:', _e)
print('e9: hero/cheer warmth nudge armed (HS sat 1.46, warm gain/gamma, fill 1.0/0.80/0.60)')

# Own-kit part e9z: V10 WORLD/LIGHTING REALISM round (Dec 12, 2026).
# Runs after e9 (warmth nudge) and before e_cards_cam / f_drive.
# V9 verdict 8.1/10: character 8, world 8, lighting 8, colour 8, camera 8,
# captions 9, pacing 8. Measured v9 sat 0.421 / val 0.578 / warmth +0.097
# vs REF 0.450 / 0.601 / +0.094. Hero warmth +0.037, cheer +0.038 (under);
# day segments over (heat +0.177) -> redistribute, do not overshoot overall.
#
# V10 FIXES (in order):
#  1. FACADE ROW FLAT/BLUE AT SUNSET: mansard slate + facade plaster get a
#     deeper warm emission, saturated teal trim/shutter paint is desaturated
#     toward stone blue-grey, and a warm AREA bounce light (sunset shots
#     only) rakes the facade row so it sits in the skyline's golden light.
#  2. HERO/CHEER WARMTH: stronger warm gain/gamma + HS sat 1.50 on sunset
#     shots; day grade cooled a touch (gain 1.015) to hold overall warmth.
#  3. KIARA HILL: e6 camera-ray haze right-side threshold raised
#     (0.23+0.55r -> 0.30+0.90r) and gradient reaches sky colour sooner, so
#     the desert hill silhouette above hero rooftops is fully hazed out.
#     Sun disc (left, low right-factor) untouched.
#  4. DIORAMA READ: contact shadows on sun/fill, EEVEE shadow rays up,
#     world volume mist (sunset 0.0035 / day 0.0012, spec mist 15-25 m)
#     for atmospheric depth, subtle Fog Glow bloom retry (thresh 1.9,
#     mix -0.94; v8 smeared at thresh 1.2-1.4 / mix -0.85).
#  5. COLOUR: HS value 1.12 -> 1.14, exposure hero 0.48 -> 0.52,
#     cheer 0.96 -> 0.98, day 0.32 -> 0.34 (sat/val toward REF).
#  6. NO REGRESSION: 8-shot structure, paved plaza NO grass, sun disc,
#     cheer readable, AgX Medium High Contrast untouched.

# ================= 1. KIARA HILL: stronger right-side horizon haze ==========
try:
    _thr6.inputs[1].default_value = 1.30    # right-side slope (was 0.55)
    _thr6.inputs[2].default_value = 0.44    # base elevation thr (was 0.23)
    _hmap6.inputs['From Max'].default_value = 0.38   # sky colour sooner
    _hmix6.inputs[1].default_value = hexc('#e89a4e')  # warm horizon
    _hmix6.inputs[2].default_value = hexc('#d7e2e8')  # pale upper haze
    print('e10: horizon haze strengthened (thr 0.30+0.90r, hill suppressed)')
except Exception as _e:
    print('e10 WARN haze strengthen failed:', _e)

# Tall far-row blocks on the right occlude the kiara hill physically
# (haze alone left a silhouette above hero rooftops in proof3).
try:
    _sky_block8(24, -56, 20, 22, 1, 0.10, 901)
    _sky_block8(44, -58, 22, 24, 1, 0.10, 902)
    _sky_block8(10, -58, 20, 23, 1, 0.10, 903)
    print('e10: 3 tall far skyline blocks added (hill occlusion)')
except Exception as _e:
    print('e10 WARN hill occlusion blocks failed:', _e)

# ================= 2. FACADE ROW: warm stone, desaturated teal trim =========
try:
    for _mat, _col in ((SLATE6, '#8a6f56'), (SLATE6B, '#7d6450')):
        _b = _mat.node_tree.nodes['Principled BSDF']
        _b.inputs['Base Color'].default_value = hexc(_col)
        _b.inputs['Emission Color'].default_value = hexc('#b98a5a')
        _b.inputs['Emission Strength'].default_value = 0.16
    _fac10 = set()
    for _o in S.objects:
        if _o.name.startswith('facade_wall') and _o.type == 'MESH':
            for _m in _o.data.materials:
                if _m:
                    _fac10.add(_m)
    for _m in _fac10:
        _b = _m.node_tree.nodes['Principled BSDF']
        _b.inputs['Emission Color'].default_value = hexc('#d99a5c')
        _b.inputs['Emission Strength'].default_value = 0.16
    print('e10: facade warm lift (mansards +', len(_fac10), 'wall mats)')
except Exception as _e:
    print('e10 WARN facade warm lift failed:', _e)

# Saturated teal paint (shutters/quoins/pilasters/trim) reads cartoon-flat
# against the warm skyline. Desaturate unlinked teal/cyan base colours on
# facade-row objects 45% toward their own luminance grey.
try:
    import colorsys as _cs10
    _trim_prefix = ('facade', 'bldg', 'shutter', 'balcony', 'cornice',
                    'quoins', 'pilaster', 'window', 'dormer', 'mansard',
                    'roof', 'win_', 'door', 'awning', 'cafe')
    _trim_mats = set()
    for _o in S.objects:
        if _o.type == 'MESH' and _o.name.lower().startswith(_trim_prefix):
            for _m in _o.data.materials:
                if _m and _m.use_nodes:
                    _trim_mats.add(_m)
    _desat10 = 0
    for _m in _trim_mats:
        _b = _m.node_tree.nodes.get('Principled BSDF')
        if _b is None or _b.inputs['Base Color'].links:
            continue
        _r, _g, _bl, _a = _b.inputs['Base Color'].default_value
        _h, _s, _v = _cs10.rgb_to_hsv(_r, _g, _bl)
        if 0.42 < _h < 0.62 and _s > 0.35:      # teal/cyan/blue paint
            _grey = 0.299 * _r + 0.587 * _g + 0.114 * _bl
            _k = 0.45
            _b.inputs['Base Color'].default_value = (
                _r + (_grey - _r) * _k, _g + (_grey - _g) * _k,
                _bl + (_grey - _bl) * _k, _a)
            _desat10 += 1
    print('e10: teal trim desaturated on', _desat10, 'materials')
except Exception as _e:
    print('e10 WARN teal desat failed:', _e)

# Warm bounce AREA light raking the facade row (sunset shots only).
_BOUNCE10 = None
try:
    _ld10 = bpy.data.lights.new('v10_facade_bounce', 'AREA')
    _ld10.energy = 0.0
    _ld10.color = (1.0, 0.62, 0.34)
    _ld10.shape = 'RECTANGLE'
    _ld10.size = 26.0
    _ld10.size_y = 9.0
    _BOUNCE10 = bpy.data.objects.new('v10_facade_bounce', _ld10)
    S.collection.objects.link(_BOUNCE10)
    _BOUNCE10.location = (-16.0, 7.0, 14.0)
    _d10 = Vector((0.0, 3.0, -11.0)) - _BOUNCE10.location
    _BOUNCE10.rotation_mode = 'QUATERNION'
    _BOUNCE10.rotation_quaternion = _d10.to_track_quat('-Z', 'Y')
    print('e10: warm facade bounce light placed (sunset only)')
except Exception as _e:
    print('e10 WARN bounce light failed:', _e)

# ================= 3. DIORAMA: contact shadows + shadow quality =============
try:
    for _lt in (sun, fill):
        _lt.data.use_contact_shadow = True
        _lt.data.contact_shadow_distance = 2.5
        _lt.data.contact_shadow_bias = 0.03
    print('e10: contact shadows on sun/fill')
except Exception as _e:
    print('e10 WARN contact shadows failed:', _e)
try:
    _ee = S.eevee
    if hasattr(_ee, 'shadow_ray_count'):
        _ee.shadow_ray_count = 2
    if hasattr(_ee, 'shadow_step_count'):
        _ee.shadow_step_count = 8
    print('e10: EEVEE shadow rays/step raised')
except Exception as _e:
    print('e10 WARN shadow quality failed:', _e)

# ================= 4. MIST: finite volume box (atmospheric depth) ===========
# NOTE: world volume scatter blackened the sky in proof run 48957027236
# (infinite extent -> sky rays fully absorbed). Finite box around the set
# only; camera inside it. Density per shot via material node.
_MIST10 = None
try:
    _mm10 = bpy.data.materials.new('v10_mist'); _mm10.use_nodes = True
    _mnt10 = _mm10.node_tree
    _mnt10.nodes.remove(_mnt10.nodes['Principled BSDF'])
    _MIST10 = _mnt10.nodes.new('ShaderNodeVolumeScatter')
    _MIST10.inputs['Color'].default_value = hexc('#e8c9a0')
    _MIST10.inputs['Density'].default_value = 0.002
    try:
        _MIST10.inputs['Anisotropy'].default_value = 0.6
    except Exception:
        pass
    _mout10 = _mnt10.nodes['Material Output']
    _mnt10.links.new(_MIST10.outputs[0], _mout10.inputs['Volume'])
    _mist_obj = obj('v10_mist_box', g_box(110, 42, 110), _mm10,
                    (0, 12, -8), parent=ST, ink=0, shadow=False)
    try:
        S.eevee.volumetric_tile_size = '8'
        S.eevee.volumetric_samples = 16
    except Exception:
        pass
    print('e10: finite mist box armed (density per shot)')
except Exception as _e:
    print('e10 WARN mist box failed:', _e)

# ================= 5. BLOOM RETRY: subtle Fog Glow ==========================
try:
    _cb10 = None
    _out10 = None
    for _node in _ng7.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _cb10 = _node
        if _node.bl_idname == 'NodeGroupOutput':
            _out10 = _node
    _gl10 = _ng7.nodes.new('CompositorNodeGlare')
    for _attr, _val in (('glare_type', 'FOG_GLOW'), ('threshold', 1.9),
                        ('mix', -0.94), ('size', 6)):
        try:
            setattr(_gl10, _attr, _val)
        except Exception:
            pass
    for _inp, _val in (('Threshold', 1.9), ('Mix', -0.94)):
        if _inp in _gl10.inputs:
            try:
                _gl10.inputs[_inp].default_value = _val
            except Exception:
                pass
    for _ln in list(_out10.inputs[0].links):
        _ng7.links.remove(_ln)
    _ng7.links.new(_cb10.outputs['Image'], _gl10.inputs[0])
    _ng7.links.new(_gl10.outputs[0], _out10.inputs[0])
    print('e10: subtle Fog Glow bloom thresh1.9 mix-0.94 (v8 smeared at 1.2/-0.85)')
except Exception as _e:
    print('e10 WARN bloom retry failed (grade direct):', _e)

# ================= 6. GRADE: warmth redistribution + sat/val =================
try:
    if 'hs' in _GRADE7:
        _GRADE7['hs'].inputs['Value'].default_value = 1.14
except Exception:
    pass
_CB10 = None
try:
    for _node in S.compositing_node_group.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _CB10 = _node
            break
except Exception as _e:
    print('e10 WARN no color balance node:', _e)

_orig10_apply = apply_shot_light
def apply_shot_light(sid):
    """e9 rig + v10 warmth redistribution, bounce, mist per shot."""
    _orig10_apply(sid)
    try:
        if sid in ('hero', 'cheer'):
            S.view_settings.exposure = 0.50 if sid == 'hero' else 0.96
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.50
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.955, 1.0)
                _CB10.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)
            fill.data.color = (1.0, 0.76, 0.54)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 40.0
            if _MIST10 is not None:
                _MIST10.inputs['Density'].default_value = 0.0005
        else:
            S.view_settings.exposure = 0.34
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.38
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.985, 1.0)
                _CB10.inputs[6].default_value = (1.005, 1.0, 0.995, 1.0)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 0.0
            if _MIST10 is not None:
                _MIST10.inputs['Density'].default_value = 0.0006
    except Exception as _e:
        print('e10 WARN per-shot grade failed:', _e)
print('e10 DONE: facade warm + hill haze + mist + contact shadow + bloom retry')
sys.stdout.flush()

# Own-kit part e9zz: V11 SURFACE RELIEF + COLOUR BALANCE (Dec 12, 2026).
# v10 8.3/10. Measured sat 0.430/val 0.603/warmth +0.130 vs REF
# 0.450/0.601/+0.094. Hero warmth +0.159 over, day never cooled
# (hook +0.147/wide +0.126/heat +0.181), cheer +0.083 close (hold).
# 1. RELIEF: procedural grain/grime/streak shader injection (multiply +
#    bump) on mansard, sky-mansard, facade-wall and skyline-body mats;
#    real vertical standing-seam geometry on near mansards; bevelled
#    edges (edge-wear light catch) on roof/facade/skyline boxes.
# 2. DAY COOLING: day gain/gamma cooled, day HS sat up (sat nudge).
# 3. HERO TRIM: hero-only gain/gamma/fill/bounce down; cheer = v10 exact.
# No new assets. Mist/bloom/AgX/shots untouched (mist doubles render
# time -- full-run cost flagged in COMPARE.md).

def _relief11(mat, kind):
    """Multiply existing base colour by procedural relief + bump."""
    if not mat or not mat.use_nodes or mat.get('v11_relief'):
        return 0
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        return 0
    mat['v11_relief'] = 1
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # --- large blotch + fine grain ---
    mp = nt.nodes.new('ShaderNodeMapping')
    s = 2.2 if kind == 'roof' else 1.4
    mp.inputs['Scale'].default_value = (s, s, s)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 5.0
    nz.inputs['Roughness'].default_value = 0.75
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    lo = 0.62 if kind == 'roof' else 0.72
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (lo, lo * 0.97, lo * 0.94, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.10, 1.08, 1.04, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    # --- seam / streak pattern ---
    mp2 = nt.nodes.new('ShaderNodeMapping')
    if kind == 'roof':
        # zinc/tile courses: brick mortar lines in object space
        mp2.inputs['Scale'].default_value = (1.6, 1.6, 1.6)
        pat = nt.nodes.new('ShaderNodeTexBrick')
        pat.inputs['Color1'].default_value = (1.04, 1.02, 1.0, 1)
        pat.inputs['Color2'].default_value = (0.88, 0.86, 0.84, 1)
        pat.inputs['Mortar'].default_value = (0.45, 0.43, 0.42, 1)
        pat.inputs['Scale'].default_value = 2.0
        pat.inputs['Mortar Size'].default_value = 0.012
        pat.inputs['Brick Width'].default_value = 0.55
        pat.inputs['Row Height'].default_value = 0.32
        pat_out = pat.outputs['Color']
    else:
        # vertical grime streaks: fast in X, slow in Y (Y-up local)
        mp2.inputs['Scale'].default_value = (7.0, 0.45, 7.0)
        pat = nt.nodes.new('ShaderNodeTexNoise')
        pat.inputs['Scale'].default_value = 2.0
        pat.inputs['Detail'].default_value = 4.0
        r2 = nt.nodes.new('ShaderNodeValToRGB')
        r2.color_ramp.elements[0].position = 0.35
        r2.color_ramp.elements[0].color = (0.78, 0.75, 0.72, 1)
        r2.color_ramp.elements[1].position = 0.65
        r2.color_ramp.elements[1].color = (1.03, 1.02, 1.0, 1)
        nt.links.new(pat.outputs['Fac'], r2.inputs['Fac'])
        pat_out = r2.outputs['Color']
    nt.links.new(tc.outputs['Object'], mp2.inputs['Vector'])
    nt.links.new(mp2.outputs['Vector'], pat.inputs['Vector'])
    # --- combine: base * blotch * pattern ---
    mix1 = nt.nodes.new('ShaderNodeMixRGB'); mix1.blend_type = 'MULTIPLY'
    mix1.inputs['Fac'].default_value = 1.0
    bc = b.inputs['Base Color']
    if bc.links:
        src = bc.links[0].from_socket
        nt.links.remove(bc.links[0])
        nt.links.new(src, mix1.inputs['Color1'])
    else:
        mix1.inputs['Color1'].default_value = tuple(bc.default_value)
    nt.links.new(ramp.outputs['Color'], mix1.inputs['Color2'])
    mix2 = nt.nodes.new('ShaderNodeMixRGB'); mix2.blend_type = 'MULTIPLY'
    mix2.inputs['Fac'].default_value = 1.0
    nt.links.new(mix1.outputs['Color'], mix2.inputs['Color1'])
    nt.links.new(pat_out, mix2.inputs['Color2'])
    nt.links.new(mix2.outputs['Color'], bc)
    # --- bump from noise (+pattern on roofs) ---
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.55 if kind == 'roof' else 0.4
    bump.inputs['Distance'].default_value = 0.03
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    if b.inputs['Normal'].links:
        nt.links.new(b.inputs['Normal'].links[0].from_socket,
                     bump.inputs['Normal'])
        nt.links.remove(b.inputs['Normal'].links[0])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # roughness variation kills flat CG specular
    if not b.inputs['Roughness'].links:
        rr = nt.nodes.new('ShaderNodeMapRange')
        rr.inputs['From Min'].default_value = 0.2
        rr.inputs['From Max'].default_value = 0.8
        rr.inputs['To Min'].default_value = 0.55
        rr.inputs['To Max'].default_value = 0.95
        nt.links.new(nz.outputs['Fac'], rr.inputs['Value'])
        nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    return 1

try:
    _roof_mats, _wall_mats = set(), set()
    for _o in S.objects:
        if _o.type != 'MESH':
            continue
        _n = _o.name
        if _n.startswith(('mansard_f', 'mansard_b', 'sky_mansard',
                          'dormer6_cap')):
            _roof_mats.update(m for m in _o.data.materials if m)
        elif _n.startswith(('facade_wall', 'sky_body')):
            _wall_mats.update(m for m in _o.data.materials if m)
    _nr = sum(_relief11(m, 'roof') for m in _roof_mats)
    _nw = sum(_relief11(m, 'wall') for m in _wall_mats)
    print('e11: relief injected roof mats', _nr, 'wall mats', _nw)
except Exception as _e:
    print('e11 WARN relief injection failed:', _e)

# Real vertical standing seams on near mansard front slopes.
try:
    from mathutils import Euler as _Euler11
    _seam_mat = mat_toon('#4a3a2e', 0.7)
    _nseam = 0
    for _o in list(S.objects):
        if not _o.name.startswith('mansard_f') or _o.type != 'MESH':
            continue
        _w, _len = _o.dimensions.x, _o.dimensions.y
        _rot = _Euler11(_o.rotation_euler, 'ZYX').to_matrix()
        _count = max(4, int(_w / 0.55))
        for _i in range(_count + 1):
            _dx = -_w / 2 + _w * _i / _count
            _off = _rot @ Vector((_dx, 0, 0.085))
            obj('mansard_vseam', g_box(0.04, _len * 0.97, 0.045), _seam_mat,
                tuple(Vector(_o.location) + _off),
                tuple(_o.rotation_euler), parent=_o.parent, ink=0)
            _nseam += 1
    print('e11: vertical standing seams added', _nseam)
except Exception as _e:
    print('e11 WARN standing seams failed:', _e)

# Edge wear: small bevels catch light on roof/facade/skyline boxes.
try:
    _nb = 0
    for _o in S.objects:
        if _o.type == 'MESH' and _o.name.startswith(
                ('mansard_f', 'mansard_b', 'facade_wall', 'sky_body',
                 'sky_mansard')):
            _md = _o.modifiers.new('v11_bevel', 'BEVEL')
            _md.width = 0.025
            _md.segments = 2
            _md.limit_method = 'ANGLE'
            _nb += 1
    print('e11: bevel edge-wear on', _nb, 'objects')
except Exception as _e:
    print('e11 WARN bevel failed:', _e)

# ================= GRADE: day cooling + hero trim + sat nudge ============
_orig11_apply = apply_shot_light
def apply_shot_light(sid):
    """v10 rig + v11 colour balance. Cheer held at v10 values."""
    _orig11_apply(sid)
    try:
        if sid == 'hero':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.52
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.97, 1.0, 1.01, 1.0)
                _CB10.inputs[6].default_value = (0.99, 1.0, 1.01, 1.0)
            fill.data.color = (1.0, 0.84, 0.66)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 26.0
        elif sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.50
            # gain/gamma/fill/bounce: v10 values, re-asserted (hold)
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.955, 1.0)
                _CB10.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)
            fill.data.color = (1.0, 0.76, 0.54)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 40.0
        else:  # day shots: cool toward REF, sat nudge
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.43
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.96, 1.0, 1.05, 1.0)
                _CB10.inputs[6].default_value = (0.98, 1.0, 1.02, 1.0)
    except Exception as _e:
        print('e11 WARN per-shot grade failed:', _e)
print('e11 DONE: relief + seams + bevel + day cooling + hero trim')
sys.stdout.flush()

# Own-kit part e9zzz: V12 GEOMETRY DENSITY + DETAIL VARIETY (Dec 12, 2026).
# Runs after e9zz_v11 and before e_cards_cam / f_drive.
# V11 verdict 8.4/10: character 8, world 8, lighting 9, colour 9,
# camera 8, captions 9, pacing 8. Measured warmth +0.113 vs REF +0.094;
# saturation/value essentially exact. The remaining world gap is clean,
# regular diorama geometry rather than grade.
#
# V12 FIXES:
#  1. BREAK REGULARITY: jitter/remove mansard seams, add roof repair
#     patches, extra chimney stacks/antennas/offset dormers, scale/setback
#     skyline groups, add irregular gap-filler skyline blocks + annexes,
#     vary lit/dark window colour and strength, asymmetric shutters,
#     blinds/curtains, shopfronts/awnings/blade signs/posters/lanterns.
#  2. CAMERA-FACING DENSITY: cafe sets, Morris poster column, bicycles,
#     wheelbarrows, sawhorses, tile stacks, market goods, laundry,
#     planters, bollards/chains, signposts, curb/drain/manhole detail and
#     irregular cobble wear. NO grass on the plaza floor.
#  3. KIARA HILL / PALE SKY: stronger azimuth-aware horizon haze, more
#     physical skyline occlusion, and a camera-ray-only sunset gradient
#     with subtle cloud-band variation. A luminance mask protects the
#     bright HDRI sun disc from the gradient.
#  4. WARMTH TRIM: small per-shot gain/gamma/fill/bounce cooling while
#     holding saturation/value and the golden hero/cheer read.
# No new external assets. Mist/bloom/AgX/shots/captions untouched.

import math as _m12

R12 = random.Random(20261212)
E12_COUNTS = {}

def _bump12(cat, n=1):
    E12_COUNTS[cat] = E12_COUNTS.get(cat, 0) + n

def _set_mat12(o, mat):
    """Assign a material per-object (safe with shared mesh data)."""
    if o is None or o.type != 'MESH' or mat is None:
        return False
    if not o.material_slots:
        o.data.materials.append(mat)
    slot = o.material_slots[0]
    try:
        slot.link = 'OBJECT'
    except Exception:
        pass
    slot.material = mat
    return True

def _box12(name, dims, mat, loc, rot=(0, 0, 0), parent=None, share=None):
    o = obj(name, g_box(*dims), mat, loc, rot, parent=parent or ST,
            ink=0, share=share)
    _bump12(name)
    return o

def _plane12(name, dims, mat, loc, rot=(0, 0, 0), parent=None, share=None):
    o = obj(name, g_plane(*dims), mat, loc, rot, parent=parent or ST,
            ink=0, share=share)
    _bump12(name)
    return o

def _cyl12(name, rt, rb, h, mat, loc, rot=(0, 0, 0), parent=None,
           seg=14, share=None):
    o = obj(name, g_cyl(rt, rb, h, seg), mat, loc, rot,
            parent=parent or ST, ink=0, share=share)
    _bump12(name)
    return o

def _sphere12(name, r, mat, loc, parent=None, scale=(1, 1, 1), share=None):
    o = obj(name, g_sphere(r, 12, 8), mat, loc, parent=parent or ST,
            ink=0, share=share, smooth=True)
    o.scale = scale
    _bump12(name)
    return o

def _beam12(p1, p2, t, mat, parent=None, name='v12_beam'):
    o = beam(p1, p2, t, mat, parent or ST, name)
    _bump12(name)
    return o

# Shared materials. Existing PBR sets only; no new downloads.
_STONE12 = mat_pbr('stone_tiles', uv_scale=1.0)
_WOOD12 = mat_pbr('brown_planks_03', uv_scale=1.0)
_DARK12 = mat_toon('#2c2723', 0.78)
_IRON12 = mat_pbr_tint('metal_plate', '#5a514c', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.9)
_TERRA12 = mat_toon('#a96f4e', 0.9, 0.08, '#96603f', 0.10)
_CREAM12 = mat_toon('#ead9b8', 0.88)
_GLASS12 = mat_toon('#33424e', 0.22, 0.45, '#7d94a4', 0.08)
_WARMGLASS12 = mat_toon('#6b4a2c', 0.35, 0.25, '#ffb45e', 0.55)
_POSTER12 = [mat_toon(c, 0.88) for c in
             ('#e8dcc0', '#a83a2c', '#2a4f9c', '#c9a13a',
              '#31543a', '#7a3a5a', '#d97742', '#405a78')]
_AWN12 = [mat_toon(c, 0.92) for c in
          ('#7a2e2a', '#1f4a44', '#c8a24a', '#2c3e5a',
           '#6a3a4a', '#31543a')]
_SIGN12 = [mat_toon(c, 0.82) for c in
           ('#7a2e2a', '#1f4a44', '#c8b088', '#2c3e5a',
            '#6a3a4a', '#31543a')]
_LIT12 = [mat_emit('#ffc06a', 1.55), mat_emit('#ffd58a', 1.15),
          mat_emit('#ff9a4e', 1.9), mat_emit('#ffe3ae', 0.82),
          mat_emit('#f4c7a0', 1.05), mat_emit('#d8e2ea', 0.55)]
_DARKWIN12 = [mat_toon('#3a2e26', 0.42, 0.3, '#5a4030', 0.06),
              mat_toon('#26333d', 0.28, 0.45, '#526a78', 0.05),
              mat_toon('#4a3428', 0.55, 0.2, '#6a4c30', 0.08),
              mat_toon('#20262c', 0.35, 0.35, '#3c4c58', 0.04)]
_ROOFPATCH12 = [
    mat_pbr_tint('metal_plate', '#8a7460', uv_scale=1.0, metallic=0.25),
    mat_pbr_tint('metal_plate', '#6f6258', uv_scale=1.0, metallic=0.25),
    mat_pbr_tint('clay_roof_tiles', '#9a6248', uv_scale=1.0),
    mat_pbr_tint('rusty_metal_02', '#8a5a42', uv_scale=1.0, metallic=0.2),
]

# ================= 1A. BREAK EXISTING REGULARITY ==========================
# Mansard standing seams: remove a deterministic minority, jitter the
# rest in position/length/thickness so the roof grid stops reading CAD.
_seams12 = [o for o in list(S.objects)
            if o.type == 'MESH' and o.name.startswith('mansard_vseam')]
_seam_removed12 = 0
for _i, _o in enumerate(_seams12):
    if _i % 7 == 3:
        bpy.data.objects.remove(_o, do_unlink=True)
        _seam_removed12 += 1
        continue
    _o.location.x += R12.uniform(-0.085, 0.085)
    _o.location.y += R12.uniform(-0.035, 0.035)
    _o.scale = (R12.uniform(0.75, 1.35), R12.uniform(0.76, 1.0),
                R12.uniform(0.8, 1.3))
    _o.rotation_euler.z += R12.uniform(-0.012, 0.012)
print('e12: mansard seams irregularised', len(_seams12) - _seam_removed12,
      'removed', _seam_removed12)

# Horizontal roof seams on near facades + skyline: uneven lengths/offsets.
for _o in list(S.objects):
    if _o.type != 'MESH':
        continue
    if _o.name.startswith(('mansard_seam', 'sky_seam')):
        _o.location.x += R12.uniform(-0.16, 0.16)
        _o.location.y += R12.uniform(-0.025, 0.025)
        _o.scale.x *= R12.uniform(0.88, 1.0)
        _o.rotation_euler.z += R12.uniform(-0.006, 0.006)
        _bump12('seam_jitter')

# Skyline groups get small setbacks, height/width variation and yaw.
for _o in list(S.objects):
    if _o.type != 'EMPTY' or not _o.name.startswith('skyline'):
        continue
    _far = abs(_o.location.z) > 40
    _o.location.x += R12.uniform(-0.22, 0.22) if _far else R12.uniform(-0.12, 0.12)
    _o.location.z += R12.uniform(-0.55, 0.55) if _far else R12.uniform(-0.3, 0.3)
    _o.scale = (R12.uniform(0.97, 1.035), R12.uniform(0.97, 1.045),
                R12.uniform(0.98, 1.03))
    _o.rotation_euler.y += R12.uniform(-0.012, 0.012)
    _bump12('skyline_setback')

# Existing chimneys/pots and shutters stop marching in identical ranks.
for _o in list(S.objects):
    if _o.type != 'MESH':
        continue
    if _o.name.startswith(('chim1', 'chim2', 'chimpot', 'sky_chim', 'sky_pot')):
        _o.location.x += R12.uniform(-0.14, 0.14)
        _o.location.z += R12.uniform(-0.1, 0.1)
        _o.scale = (R12.uniform(0.85, 1.18), R12.uniform(0.88, 1.22),
                    R12.uniform(0.85, 1.18))
        _bump12('chimney_jitter')
    elif _o.name.startswith('win_shut'):
        if R12.random() < 0.42:
            _side = -1 if _o.name.startswith('win_shut_l') else 1
            _o.rotation_euler.y += _side * R12.uniform(0.08, 0.3)
            _o.location.z += R12.uniform(0.015, 0.055)
        _o.scale.x *= R12.uniform(0.88, 1.08)
        _bump12('shutter_variation')
    elif _o.name.startswith(('flower', 'poster')):
        _o.location.x += R12.uniform(-0.035, 0.035)
        _o.location.y += R12.uniform(-0.025, 0.035)
        _s = R12.uniform(0.82, 1.22)
        _o.scale = (_s, _s, _s)
        if _o.name.startswith('poster'):
            _o.rotation_euler.z += R12.uniform(-0.045, 0.045)
            _set_mat12(_o, R12.choice(_POSTER12))
        _bump12('small_detail_jitter')

# ================= 1B. NEAR ROOFS + FACADES ==============================
# Roof repair patches, extra stacks, antennas and offset dormers.
for _i, _bg in enumerate(_bldgs6[:6]):
    _w, _h = B_WS[_i], B_HS[_i]
    _mh = 1.35 + (_i % 3) * 0.22
    _fang = _m12.atan2(-1.75, _mh)
    _cy, _cz = _h + _mh / 2, 0.675
    for _k in range(3):
        _u = R12.uniform(-0.62, 0.62)
        _dx = R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _ny, _nz = -_m12.sin(_fang), _m12.cos(_fang)
        _loc = (_dx,
                _cy + _m12.cos(_fang) * _u + _ny * 0.082,
                _cz + _m12.sin(_fang) * _u + _nz * 0.082)
        _box12('v12_roof_patch',
               (R12.uniform(0.42, 0.95), R12.uniform(0.34, 0.78), 0.028),
               R12.choice(_ROOFPATCH12), _loc,
               (_fang, 0, R12.uniform(-0.035, 0.035)), parent=_bg)
    # one or two asymmetric chimney stacks on the ridge
    for _k in range(1 + (_i % 2)):
        _cx = R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _ch = R12.uniform(0.72, 1.18)
        _box12('v12_chimney', (0.42, _ch, 0.42), _TERRA12,
               (_cx, _h + _mh + _ch / 2 - 0.05, -0.2), parent=_bg)
        _box12('v12_chimney_cap', (0.56, 0.1, 0.56), _STONE12,
               (_cx, _h + _mh + _ch + 0.02, -0.2), parent=_bg)
        for _p in range(R12.randint(1, 3)):
            _cyl12('v12_chimney_pot', 0.09, 0.115, R12.uniform(0.3, 0.46),
                   _TERRA12,
                   (_cx + (_p - 1) * 0.16,
                    _h + _mh + _ch + 0.24, -0.2),
                   parent=_bg, seg=9)
    # TV antenna on alternate roofs (thin, unmistakably lived-in)
    if _i % 2 == 0:
        _ax = R12.uniform(-_w / 3, _w / 3)
        _ay = _h + _mh + 0.75
        _cyl12('v12_antenna_mast', 0.018, 0.024, 1.5, _DARK12,
               (_ax, _ay, -0.35), parent=_bg, seg=6)
        for _r in range(4):
            _beam12((_ax - 0.34 + _r * 0.045, _ay + 0.18 + _r * 0.17, -0.35),
                    (_ax + 0.34 - _r * 0.045, _ay + 0.18 + _r * 0.17, -0.35),
                    0.018, _DARK12, parent=_bg, name='v12_antenna_bar')
    # a smaller offset dormer breaks the paired-dormer rhythm
    if _i in (0, 2, 5):
        _dx = R12.uniform(-0.35, 0.35)
        _dy = _h + _mh * R12.uniform(0.3, 0.52)
        _box12('v12_offset_dormer', (0.48, 0.68, 0.46), _STONE12,
               (_dx, _dy, 1.2), parent=_bg)
        _plane12('v12_offset_dormer_win', (0.3, 0.44),
                 R12.choice(_LIT12 + _DARKWIN12), (_dx, _dy, 1.44),
                 parent=_bg)
        _box12('v12_offset_dormer_cap', (0.62, 0.08, 0.58),
               R12.choice(_ROOFPATCH12), (_dx, _dy + 0.4, 1.2),
               (0.38, 0, R12.uniform(-0.03, 0.03)), parent=_bg)

# Shopfronts, striped awnings, blade signs, posters and lanterns.
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    _cx = _x + _w / 8 + R12.uniform(-0.12, 0.12)
    _aw = _w * R12.uniform(0.56, 0.72)
    _acol = _AWN12[_i % len(_AWN12)]
    # display window opposite the door, with mullions and goods silhouettes
    _dx = _x + _w / 4
    _box12('v12_shop_frame', (1.48, 1.72, 0.1), _DARK12,
           (_dx, 1.06, FRONT_Z + 0.06))
    _plane12('v12_shop_glass', (1.3, 1.54),
             _WARMGLASS12 if _i % 2 == 0 else _GLASS12,
             (_dx, 1.06, FRONT_Z + 0.12))
    for _mx in (-0.43, 0.0, 0.43):
        _box12('v12_shop_mullion', (0.045, 1.54, 0.035), _DARK12,
               (_dx + _mx, 1.06, FRONT_Z + 0.145))
    _box12('v12_shop_sill', (1.58, 0.1, 0.22), _STONE12,
           (_dx, 0.16, FRONT_Z + 0.13))
    for _k in range(5):
        _gx = _dx - 0.48 + _k * 0.24 + R12.uniform(-0.03, 0.03)
        if _k % 2:
            _cyl12('v12_shop_bottle', 0.045, 0.06, R12.uniform(0.24, 0.42),
                   R12.choice(_POSTER12), (_gx, 0.48, FRONT_Z + 0.17),
                   seg=8)
        else:
            _box12('v12_shop_goods', (0.16, R12.uniform(0.2, 0.38), 0.08),
                   R12.choice(_POSTER12), (_gx, 0.43, FRONT_Z + 0.17),
                   (0, 0, R12.uniform(-0.05, 0.05)))
    # striped sloped awning + valance + support rods
    _box12('v12_awning', (_aw, 0.055, 0.98), _acol,
           (_cx, 2.3, FRONT_Z + 0.48), (0.42, 0, R12.uniform(-0.012, 0.012)))
    _stripes = max(5, int(_aw / 0.34))
    for _k in range(_stripes):
        if _k % 2 == 0:
            continue
        _sx = _cx - _aw / 2 + (_k + 0.5) * _aw / _stripes
        _box12('v12_awning_stripe', (_aw / _stripes * 0.92, 0.025, 1.0),
               _CREAM12, (_sx, 2.325, FRONT_Z + 0.48), (0.42, 0, 0))
    _box12('v12_awning_valance', (_aw, 0.24, 0.035), _acol,
           (_cx, 2.04, FRONT_Z + 0.92), (0, 0, R12.uniform(-0.01, 0.01)))
    for _sx in (-1, 1):
        _beam12((_cx + _sx * (_aw / 2 - 0.08), 2.52, FRONT_Z + 0.08),
                (_cx + _sx * (_aw / 2 - 0.08), 2.12, FRONT_Z + 0.9),
                0.025, _DARK12, name='v12_awning_rod')
    # perpendicular enamel blade sign with a simple symbol disc
    _bx = _x + (_w / 2 - 0.28 if _i % 2 == 0 else -_w / 2 + 0.28)
    _by = R12.uniform(2.85, 3.35)
    _beam12((_bx, _by + 0.42, FRONT_Z + 0.05),
            (_bx, _by + 0.42, FRONT_Z + 1.02), 0.035, _DARK12,
            name='v12_blade_bracket')
    _box12('v12_blade_sign', (0.07, 0.76, 0.92), _SIGN12[_i % len(_SIGN12)],
           (_bx, _by, FRONT_Z + 0.72), (0, 0, R12.uniform(-0.025, 0.025)))
    for _sx in (-1, 1):
        _cyl12('v12_blade_symbol', 0.2, 0.2, 0.025, _CREAM12,
               (_bx + _sx * 0.05, _by + 0.08, FRONT_Z + 0.72),
               (0, 0, P2), seg=18)
    # layered posters, plaque, vent and lantern at uneven heights
    for _k in range(2):
        _px = _x + R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _py = R12.uniform(0.85, 2.05)
        _pw, _ph = R12.uniform(0.42, 0.68), R12.uniform(0.58, 0.92)
        _rz = R12.uniform(-0.05, 0.05)
        _box12('v12_poster_back', (_pw + 0.05, _ph + 0.05, 0.018),
               _CREAM12, (_px, _py, FRONT_Z + 0.045), (0, 0, _rz))
        _plane12('v12_poster', (_pw, _ph), R12.choice(_POSTER12),
                 (_px, _py, FRONT_Z + 0.06), (0, 0, _rz))
        _plane12('v12_poster_art', (_pw * 0.58, _ph * 0.34),
                 R12.choice(_POSTER12),
                 (_px + R12.uniform(-0.05, 0.05), _py + _ph * 0.16,
                  FRONT_Z + 0.07), (0, 0, _rz))
    _box12('v12_house_plaque', (0.34, 0.24, 0.035),
           R12.choice(_SIGN12),
           (_x - _w / 4 + 0.72, 1.72, FRONT_Z + 0.07))
    _vx = _x + R12.uniform(-1.2, 1.2)
    _vy = R12.uniform(2.75, 3.25)
    _box12('v12_wall_vent', (0.42, 0.3, 0.05), _DARK12,
           (_vx, _vy, FRONT_Z + 0.06))
    for _k in range(3):
        _box12('v12_vent_slat', (0.36, 0.035, 0.025), _IRON12,
               (_vx, _vy - 0.09 + _k * 0.09, FRONT_Z + 0.09))
    _lx = _x - _w / 4 + 0.78
    _beam12((_lx, 2.48, FRONT_Z + 0.05), (_lx, 2.48, FRONT_Z + 0.42),
            0.03, _DARK12, name='v12_lantern_bracket')
    _box12('v12_lantern_glass', (0.18, 0.28, 0.18),
           mat_emit('#ffc46a', R12.uniform(0.8, 1.7)),
           (_lx, 2.28, FRONT_Z + 0.42))
    _cyl12('v12_lantern_cap', 0.03, 0.17, 0.16, _DARK12,
           (_lx, 2.5, FRONT_Z + 0.42), seg=10)

# Near-window blinds/curtains and trailing flower-box plants.
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    if R12.random() < 0.48:
        _lx, _ly, _lz = _o.location
        _side = R12.choice((-1, 1))
        _plane12('v12_window_blind',
                 (R12.uniform(0.24, 0.42), R12.uniform(0.38, 0.72)),
                 mat_toon(R12.choice(('#e8dcc4', '#c9d4e0', '#e0c4b8',
                                      '#d8c8a8')), 0.94),
                 (_lx + _side * R12.uniform(0.08, 0.18),
                  _ly + R12.uniform(-0.08, 0.12), _lz + 0.055),
                 parent=_o.parent)
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('fbox'):
        continue
    if R12.random() < 0.72:
        for _k in range(R12.randint(2, 4)):
            _sphere12('v12_trailing_plant', R12.uniform(0.09, 0.16),
                      _CORE8,
                      (_o.location.x + R12.uniform(-0.38, 0.38),
                       _o.location.y - R12.uniform(0.08, 0.3),
                       _o.location.z + R12.uniform(0.08, 0.2)),
                      scale=(1.25, 0.72, 0.9))

# ================= 1C. SKYLINE GAP-FILLERS + WINDOW VARIETY ==============
def _annex12(x, z, w, h, seed):
    """Lower setback annex so skyline blocks stop reading as slabs."""
    rnd = random.Random(seed)
    g = grp('skyline_annex', (x, 0, z), parent=ST)
    body = _wall8('sky12_annex%d' % seed, rnd.choice(_TINTS8),
                  rnd.choice(_SLUGS8), 0.13, seed)
    roof = rnd.choice(_ROOFS8)
    # depth 4.0 -> front face z=2.0, matching _window8's hard-coded z
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    mh = rnd.uniform(1.1, 1.8)
    slope = _m12.hypot(mh, 1.8)
    ang = _m12.atan2(-1.8, mh)
    obj('sky_mansard', g_box(w + 0.25, slope, 0.14), roof,
        (0, h + mh / 2, 1.05), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_cyl(0.12, 0.12, w + 0.3, 9), roof,
        (0, h + mh + 0.05, -0.55), (0, 0, P2), parent=g, ink=0)
    for _i in range(max(2, int(w / 1.5))):
        dx = -w / 2 + w * (_i + 0.5) / max(2, int(w / 1.5))
        obj('sky_dormer', g_box(0.5, 0.72, 0.46), body,
            (dx, h + mh * 0.36, 1.62), parent=g, ink=0)
        obj('sky_dormer_win', g_plane(0.3, 0.44),
            rnd.choice(_LIT12 + _DARKWIN12),
            (dx, h + mh * 0.36, 1.87), parent=g, ink=0)
    for _i in range(rnd.randint(1, 3)):
        cx = rnd.uniform(-w / 2 + 0.4, w / 2 - 0.4)
        obj('sky_chim', g_box(0.46, 1.0, 0.46), _TERRA8,
            (cx, h + mh + 0.38, -0.55), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.11, 0.14, 0.38, 8), _TERRA8,
            (cx, h + mh + 1.05, -0.55), parent=g, ink=0)
    cols = max(3, int(w / 1.05))
    rows = max(3, int(h / 1.55))
    for r in range(rows):
        wy = 1.75 + r * 1.55
        if wy > h - 0.75:
            break
        for c in range(cols):
            wx = -w / 2 + w * (c + 0.5) / cols
            _window8(g, wx, wy, rnd, 1 if z > -40 else 0)
    _bump12('skyline_annex', 8)
    return g

_GAPS12 = [
    (-21.5, -32.5, 5.5, 9.2, 1), (-5.8, -33.0, 5.0, 12.6, 1),
    (10.2, -32.0, 5.8, 10.2, 1), (27.5, -33.5, 6.5, 14.0, 1),
    (-28.0, -46.0, 7.0, 14.5, 0), (-6.0, -47.0, 6.5, 17.0, 0),
    (23.0, -46.0, 7.0, 18.0, 0), (39.0, -47.0, 8.0, 15.5, 0),
    (-20.0, -65.0, 10.0, 15.0, 0), (8.0, -66.0, 9.0, 22.0, 0),
    (34.0, -65.0, 11.0, 19.0, 0),
]
for _i, (_x, _z, _w, _h, _det) in enumerate(_GAPS12):
    _sky_block8(_x, _z, _w, _h, _det, 0.12 if _det else 0.17, 1201 + _i)
    _annex12(_x + _w * R12.uniform(0.34, 0.5), _z + R12.uniform(2.6, 3.6),
             _w * R12.uniform(0.42, 0.58), _h * R12.uniform(0.52, 0.72),
             1301 + _i)
print('e12: irregular skyline gap-fillers + annexes added', len(_GAPS12))

# Varied window warmth/brightness. Object-linked materials avoid changing
# every window that shares one mesh.
_win_var12 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith(
            ('sky8_glass', 'sky_dormer_win')):
        continue
    _cur = None
    if _o.material_slots:
        _cur = _o.material_slots[0].material
    _was_lit = (_cur == _WINLIT8)
    if _was_lit:
        _mat = R12.choice(_LIT12) if R12.random() < 0.88 else R12.choice(_DARKWIN12)
    else:
        _mat = R12.choice(_LIT12) if R12.random() < 0.13 else R12.choice(_DARKWIN12)
    if _set_mat12(_o, _mat):
        _win_var12 += 1
    # occasional flower box / laundry colour under near skyline windows
    _par = _o.parent
    if (_par is not None and _par.location.z > -34 and
            _o.name.startswith('sky8_glass') and R12.random() < 0.075):
        _box12('v12_sky_flowerbox', (0.72, 0.16, 0.2), _WOOD12,
               (_o.location.x, _o.location.y - 0.56, 2.24), parent=_par)
        for _k in range(3):
            _sphere12('v12_sky_flower', 0.075, R12.choice(FLOWER_MATS),
                      (_o.location.x - 0.22 + _k * 0.22,
                       _o.location.y - 0.43, 2.27), parent=_par)
print('e12: skyline window lighting varied on', _win_var12, 'windows')

# ================= 2A. CAMERA-FACING STREET DENSITY ======================
def _planter12(x, z, ry=0.0, s=1.0):
    g = grp('v12_planter', (x, 0, z), (0, ry, 0), parent=ST)
    _box12('v12_planter_box', (1.25, 0.42, 0.52), _WOOD12,
           (0, 0.24, 0), parent=g)
    _box12('v12_planter_soil', (1.12, 0.07, 0.4),
           mat_pbr_tint('park_dirt', '#6a5138', uv_scale=1.0),
           (0, 0.47, 0), parent=g)
    for _k in range(7):
        _sphere12('v12_planter_leaf', R12.uniform(0.16, 0.27), _CORE8,
                  (R12.uniform(-0.48, 0.48), R12.uniform(0.58, 0.82),
                   R12.uniform(-0.16, 0.16)), parent=g,
                  scale=(1.25, 0.72, 0.95))
    for _k in range(9):
        _sphere12('v12_planter_flower', R12.uniform(0.045, 0.075),
                  R12.choice(FLOWER_MATS),
                  (R12.uniform(-0.52, 0.52), R12.uniform(0.68, 0.94),
                   R12.uniform(-0.2, 0.2)), parent=g)
    g.scale = (s, s, s)
    return g

def _cafe12(x, z, ry=0.0, parasol=False):
    g = grp('v12_cafe', (x, 0, z), (0, ry, 0), parent=ST)
    _cyl12('v12_cafe_table', 0.46, 0.46, 0.045, _STONE12,
           (0, 0.74, 0), parent=g, seg=20)
    _cyl12('v12_cafe_pedestal', 0.035, 0.05, 0.72, _DARK12,
           (0, 0.37, 0), parent=g, seg=10)
    _cyl12('v12_cafe_base', 0.28, 0.32, 0.045, _DARK12,
           (0, 0.025, 0), parent=g, seg=16)
    for _a in (0.4, 2.7):
        _cx, _cz = _m12.cos(_a) * 0.78, _m12.sin(_a) * 0.78
        _box12('v12_cafe_chair_seat', (0.44, 0.045, 0.42), _WOOD12,
               (_cx, 0.46, _cz), (0, -_a, 0), parent=g)
        _box12('v12_cafe_chair_back', (0.44, 0.52, 0.045), _WOOD12,
               (_cx + _m12.cos(_a) * 0.22, 0.74,
                _cz + _m12.sin(_a) * 0.22), (0, -_a, 0), parent=g)
        for _sx in (-0.18, 0.18):
            for _sz in (-0.17, 0.17):
                _cyl12('v12_cafe_chair_leg', 0.018, 0.018, 0.46, _DARK12,
                       (_cx + _sx, 0.23, _cz + _sz), parent=g, seg=6)
    for _k in range(3):
        _cyl12('v12_cafe_cup', 0.045, 0.035, 0.07, _CREAM12,
               (R12.uniform(-0.28, 0.28), 0.8, R12.uniform(-0.28, 0.28)),
               parent=g, seg=10)
    _cyl12('v12_cafe_plate', 0.13, 0.1, 0.025, _CREAM12,
           (0.18, 0.78, -0.12), parent=g, seg=16)
    if parasol:
        _cyl12('v12_parasol_pole', 0.025, 0.03, 2.25, _WOOD12,
               (0, 1.12, 0), parent=g, seg=8)
        _o = obj('v12_parasol', g_cone(1.05, 0.42, 14, True),
                 R12.choice(_AWN12), (0, 2.28, 0), parent=g, ink=0)
        _bump12('v12_parasol')
    return g

def _bicycle12(x, z, ry=0.0, col='#31543a'):
    g = grp('v12_bicycle', (x, 0, z), (0, ry, 0), parent=ST)
    frame = mat_toon(col, 0.42, 0.35)
    for _wx in (-0.44, 0.44):
        _o = obj('v12_bike_wheel', g_torus(0.34, 0.025, 28, 8), _DARK12,
                 (_wx, 0.36, 0), parent=g, ink=0, smooth=True)
        _bump12('v12_bike_wheel')
        for _a in (0, 0.78, 1.57, 2.36):
            _beam12((_wx - _m12.cos(_a) * 0.32, 0.36 - _m12.sin(_a) * 0.32, 0),
                    (_wx + _m12.cos(_a) * 0.32, 0.36 + _m12.sin(_a) * 0.32, 0),
                    0.012, _IRON12, parent=g, name='v12_bike_spoke')
    _pts = {'rear': (-0.44, 0.36, 0), 'front': (0.44, 0.36, 0),
            'seat': (-0.16, 0.88, 0), 'head': (0.34, 0.86, 0),
            'crank': (-0.02, 0.38, 0)}
    for _a, _b in (('rear', 'seat'), ('seat', 'head'), ('head', 'front'),
                   ('rear', 'crank'), ('crank', 'head'), ('seat', 'crank')):
        _beam12(_pts[_a], _pts[_b], 0.035, frame, parent=g,
                name='v12_bike_frame')
    _box12('v12_bike_seat', (0.28, 0.06, 0.16), _DARK12,
           (-0.18, 0.94, 0), parent=g)
    _beam12((0.34, 0.86, 0), (0.38, 1.02, 0), 0.03, _IRON12,
            parent=g, name='v12_bike_stem')
    _beam12((0.38, 1.02, -0.28), (0.38, 1.02, 0.28), 0.028, _IRON12,
            parent=g, name='v12_bike_handlebar')
    _box12('v12_bike_basket', (0.34, 0.28, 0.42),
           mat_pbr_tint('brown_planks_03', '#b58a5a', uv_scale=1.0),
           (0.58, 0.78, 0), parent=g)
    for _k in range(5):
        _sphere12('v12_bike_flower', 0.055, R12.choice(FLOWER_MATS),
                  (0.58 + R12.uniform(-0.1, 0.1), 0.98,
                   R12.uniform(-0.14, 0.14)), parent=g)
    return g

def _wheelbarrow12(x, z, ry=0.0):
    g = grp('v12_wheelbarrow', (x, 0, z), (0, ry, 0), parent=ST)
    _o = obj('v12_barrow_tray', g_rbox(1.15, 0.38, 0.68, 0.05, 2, 1.12, 1.18),
             _IRON12, (0, 0.55, 0), parent=g, ink=0)
    _bump12('v12_barrow_tray')
    _o = obj('v12_barrow_wheel', g_torus(0.21, 0.045, 22, 8), _DARK12,
             (0.62, 0.23, 0), parent=g, ink=0, smooth=True)
    _bump12('v12_barrow_wheel')
    for _sz in (-0.26, 0.26):
        _beam12((-0.72, 0.62, _sz), (0.48, 0.42, _sz), 0.04, _WOOD12,
                parent=g, name='v12_barrow_handle')
        _beam12((-0.38, 0.42, _sz), (-0.46, 0.03, _sz), 0.035, _IRON12,
                parent=g, name='v12_barrow_leg')
    for _k in range(7):
        _box12('v12_barrow_brick', (0.24, 0.1, 0.12),
               mat_pbr('brick_wall_02', uv_scale=1.0),
               (R12.uniform(-0.36, 0.36), 0.78 + (_k // 4) * 0.1,
                R12.uniform(-0.2, 0.2)),
               (0, R12.uniform(-0.4, 0.4), 0), parent=g)
    return g

def _sawhorse12(x, z, ry=0.0):
    g = grp('v12_sawhorse', (x, 0, z), (0, ry, 0), parent=ST)
    _box12('v12_sawhorse_top', (1.25, 0.09, 0.18), _WOOD12,
           (0, 0.72, 0), parent=g)
    for _sx in (-0.48, 0.48):
        for _sz in (-0.22, 0.22):
            _beam12((_sx, 0.7, _sz * 0.55), (_sx * 1.18, 0.02, _sz),
                    0.045, _WOOD12, parent=g, name='v12_sawhorse_leg')
    for _k in range(3):
        _box12('v12_sawhorse_plank', (1.65, 0.045, 0.24), _WOOD12,
               (R12.uniform(-0.06, 0.06), 0.8 + _k * 0.05,
                -0.18 + _k * 0.18), (0, R12.uniform(-0.05, 0.05), 0),
               parent=g)
    return g

# Morris poster column: very Paris, strong foreground/midground marker.
_morris = grp('v12_morris_column', (-6.25, 0, -1.15), parent=ST)
_cyl12('v12_morris_base', 0.68, 0.76, 0.28, _STONE12,
       (0, 0.14, 0), parent=_morris, seg=20)
_cyl12('v12_morris_body', 0.56, 0.6, 2.35, _DARK12,
       (0, 1.45, 0), parent=_morris, seg=20)
for _k in range(6):
    _a = _k * _m12.pi / 3 + 0.18
    _plane12('v12_morris_poster', (0.52, 1.55), _POSTER12[_k % len(_POSTER12)],
             (_m12.sin(_a) * 0.585, 1.48, _m12.cos(_a) * 0.585),
             (0, _a, R12.uniform(-0.015, 0.015)), parent=_morris)
    _plane12('v12_morris_poster_art', (0.34, 0.52),
             _POSTER12[(_k + 3) % len(_POSTER12)],
             (_m12.sin(_a) * 0.6, 1.78, _m12.cos(_a) * 0.6),
             (0, _a, 0), parent=_morris)
_cyl12('v12_morris_cornice', 0.72, 0.64, 0.18, _STONE12,
       (0, 2.72, 0), parent=_morris, seg=20)
_o = obj('v12_morris_dome', g_cone(0.72, 0.62, 20), _SIGN12[1],
         (0, 3.12, 0), parent=_morris, ink=0, smooth=True)
_bump12('v12_morris_dome')
_sphere12('v12_morris_finial', 0.11, _TERRA12, (0, 3.52, 0), parent=_morris)

_cafe12(-6.45, -6.15, 0.42, parasol=True)
_cafe12(6.65, -6.35, -0.34, parasol=False)
_cafe12(-7.25, 3.85, 1.05, parasol=False)
_bicycle12(5.15, 4.25, -0.46, '#31543a')
_bicycle12(-5.75, 6.25, 0.68, '#7a2e2a')
_wheelbarrow12(4.25, -2.45, 0.72)
_wheelbarrow12(-4.55, -4.85, -0.52)
_sawhorse12(3.65, -5.65, 0.24)
_sawhorse12(-3.85, -6.05, -0.18)
_planter12(-5.15, -8.85, 0.12, 1.05)
_planter12(5.35, -8.7, -0.18, 0.95)
_planter12(-6.7, 6.65, 0.42, 0.9)
_planter12(6.85, 6.45, -0.36, 0.9)
_planter12(-8.9, -3.2, 1.35, 0.85)
_planter12(9.05, -3.45, -1.28, 0.85)

# Market goods and hanging produce at the three existing stalls.
for _mx in (-8.0, 0.0, 8.0):
    for _k in range(6):
        _hx = _mx - 0.95 + _k * 0.38 + R12.uniform(-0.05, 0.05)
        _beam12((_hx, 1.92, -9.72), (_hx, 1.48, -9.72), 0.012, _DARK12,
                name='v12_market_string')
        for _j in range(3):
            _sphere12('v12_market_produce', R12.uniform(0.045, 0.07),
                      R12.choice(FLOWER_MATS),
                      (_hx + R12.uniform(-0.035, 0.035),
                       1.82 - _j * 0.16, -9.72))
    for _k in range(7):
        _gx = _mx + R12.uniform(-1.0, 1.0)
        if _k % 3 == 0:
            _cyl12('v12_market_cheese', 0.16, 0.16, 0.09,
                   mat_toon('#e8c96a', 0.72), (_gx, 0.98, -10.02),
                   (P2, 0, 0), seg=16)
        elif _k % 3 == 1:
            _cyl12('v12_market_jar', 0.055, 0.07, R12.uniform(0.2, 0.34),
                   R12.choice(_POSTER12), (_gx, 1.0, -10.08), seg=10)
        else:
            _sphere12('v12_market_bread', 0.15,
                      mat_pbr_tint('brown_planks_03', '#c98a4a', uv_scale=1.0),
                      (_gx, 0.96, -10.05), scale=(1.45, 0.58, 0.8))
    crate_stack(_mx + R12.choice((-1.75, 1.75)), -9.35, 2)

# Laundry lines at the facade edges (colour + lived-in asymmetry).
def _laundry12(p1, p2):
    pts = []
    for _j in range(9):
        _u = _j / 8
        pts.append((p1[0] + (p2[0] - p1[0]) * _u,
                    p1[1] + (p2[1] - p1[1]) * _u -
                    0.22 * _m12.sin(_m12.pi * _u),
                    p1[2] + (p2[2] - p1[2]) * _u))
    obj('v12_laundry_line', g_tube(pts, 0.014, 6), _DARK12,
        parent=ST, ink=0)
    _bump12('v12_laundry_line')
    _ang = _m12.atan2(p2[2] - p1[2], p2[0] - p1[0])
    for _k in range(6):
        _u = 0.1 + _k * 0.16 + R12.uniform(-0.025, 0.025)
        _x = p1[0] + (p2[0] - p1[0]) * _u
        _y = p1[1] + (p2[1] - p1[1]) * _u - 0.22 * _m12.sin(_m12.pi * _u)
        _z = p1[2] + (p2[2] - p1[2]) * _u
        _cw, _ch = R12.uniform(0.34, 0.62), R12.uniform(0.42, 0.78)
        _plane12('v12_laundry_cloth', (_cw, _ch),
                 mat_toon(R12.choice(('#e8dcc4', '#c9d4e0', '#e0b8b0',
                                      '#a8c8b8', '#e8c96a', '#d97742')), 0.94),
                 (_x, _y - _ch / 2, _z),
                 (R12.uniform(-0.04, 0.04), -_ang, R12.uniform(-0.04, 0.04)))
        for _sx in (-0.36, 0.36):
            _box12('v12_laundry_pin', (0.035, 0.09, 0.035), _WOOD12,
                   (_x + _sx * _cw, _y - 0.025, _z), (0, -_ang, 0))

_laundry12((-10.55, 3.72, -10.9), (-6.85, 3.45, -9.72))
_laundry12((6.9, 3.55, -9.82), (10.65, 3.82, -10.92))

# Bollards + sagging chains at the side foreground (centre kept clear).
for _side in (-1, 1):
    _xs = [_side * (3.1 + _k * 1.18) for _k in range(4)]
    for _x in _xs:
        _cyl12('v12_bollard', 0.085, 0.105, 0.78, _DARK12,
               (_x, 0.39, 7.12), seg=12)
        _sphere12('v12_bollard_cap', 0.105, _IRON12, (_x, 0.8, 7.12),
                  scale=(1, 0.72, 1))
    for _a, _b in zip(_xs, _xs[1:]):
        _pts = [(_a, 0.72, 7.12),
                ((_a + _b) / 2, 0.58, 7.12),
                (_b, 0.72, 7.12)]
        obj('v12_bollard_chain', g_tube(_pts, 0.018, 6), _IRON12,
            parent=ST, ink=0)
        _bump12('v12_bollard_chain')

# Directional signposts and hanging lamp baskets.
for _x, _z, _ry in ((5.65, 1.75, -0.35), (-5.45, -0.65, 0.42)):
    _g = grp('v12_signpost', (_x, 0, _z), (0, _ry, 0), parent=ST)
    _cyl12('v12_signpost_pole', 0.04, 0.05, 2.35, _DARK12,
           (0, 1.18, 0), parent=_g, seg=10)
    for _k, _dir in enumerate((1, -1, 1)):
        _box12('v12_signpost_board', (0.92, 0.2, 0.045),
               _SIGN12[(_k + (0 if _x > 0 else 2)) % len(_SIGN12)],
               (_dir * 0.42, 2.05 - _k * 0.34, 0),
               (0, 0, R12.uniform(-0.025, 0.025)), parent=_g)
        _box12('v12_signpost_tip', (0.2, 0.2, 0.045), _CREAM12,
               (_dir * 0.94, 2.05 - _k * 0.34, 0),
               (0, 0, _dir * 0.78), parent=_g)
for _lx, _lz in ((-6, -3), (6, -3), (-6, -4), (6, -4)):
    _cyl12('v12_lamp_basket', 0.34, 0.2, 0.24, _WOOD12,
           (_lx + (0.42 if _lx < 0 else -0.42), 2.18, _lz), seg=14)
    for _k in range(6):
        _sphere12('v12_lamp_flower', R12.uniform(0.07, 0.12),
                  R12.choice(FLOWER_MATS + [_CORE8]),
                  (_lx + (0.42 if _lx < 0 else -0.42) +
                   R12.uniform(-0.24, 0.24),
                   R12.uniform(2.34, 2.52), _lz + R12.uniform(-0.2, 0.2)))

# A few asymmetric existing-model clusters at camera edges.
crate_stack(-4.95, 5.95, 2)
barrel_group(5.85, 6.15, 2)
sack(4.65, 5.75, 0.7)
sack(-4.35, 6.35, 2.1)
place('wooden_bucket_01', ST, (4.35, 0, 3.15), (0, 0.7, 0), 0.92,
      'v12_edge_props')
place('metal_toolbox', ST, (-4.25, 0, 2.85), (0, -0.5, 0), 0.95,
      'v12_edge_props')
place('vintage_suitcase', ST, (6.15, 0, 2.35), (0, 1.15, 0), 0.92,
      'v12_edge_props')
books(ST, 5.55, 0.05, 5.35, 6, 0.72)

# ================= 2B. COBBLE VARIATION + EDGE WEAR =======================
# Individual curb stones with gaps and uneven heights/rotations.
for _z, _x0, _x1 in ((7.38, -8.4, 8.4), (-10.82, -12.4, 12.4)):
    _x = _x0
    while _x < _x1:
        _w = R12.uniform(0.58, 0.92)
        if R12.random() > 0.08:
            _box12('v12_curb_stone', (_w, R12.uniform(0.13, 0.2), 0.3),
                   _STONE12, (_x + _w / 2, 0.085, _z),
                   (0, R12.uniform(-0.025, 0.025), R12.uniform(-0.012, 0.012)))
        _x += _w + R12.uniform(0.015, 0.07)

# Drain grates and manhole covers.
for _x, _z, _ry in ((2.95, 6.25, 0.12), (-4.15, -0.42, -0.2),
                    (5.9, -7.6, 0.35)):
    _g = grp('v12_drain', (_x, 0, _z), (0, _ry, 0), parent=ST)
    _box12('v12_drain_base', (0.92, 0.035, 0.58), _DARK12,
           (0, 0.025, 0), parent=_g)
    for _k in range(7):
        _box12('v12_drain_bar', (0.055, 0.045, 0.5), _IRON12,
               (-0.36 + _k * 0.12, 0.045, 0), parent=_g)
for _x, _z in ((-3.45, 5.82), (4.45, 0.18), (-6.1, -7.9)):
    _cyl12('v12_manhole', 0.43, 0.43, 0.032, _IRON12,
           (_x, 0.026, _z), seg=24)
    _o = obj('v12_manhole_ring', g_torus(0.31, 0.018, 28, 6), _DARK12,
             (_x, 0.048, _z), (P2, 0, 0), parent=ST, ink=0)
    _bump12('v12_manhole_ring')
    for _a in (0, 1.05, 2.09):
        _box12('v12_manhole_spoke', (0.68, 0.025, 0.045), _DARK12,
               (_x, 0.05, _z), (0, _a, 0))

# Irregular stone patches / broken slabs / worn lighter paths. These are
# flush paved detail only -- no grass, no dirt lawn, no damp mirror patches.
_patch_mats12 = [
    mat_pbr_tint('stone_tiles', '#b8a888', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#8f8678', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#c2b096', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#7d7468', uv_scale=1.0),
]
_patch_n12 = 0
while _patch_n12 < 105:
    _x, _z = R12.uniform(-8.6, 8.6), R12.uniform(-9.6, 7.4)
    if near_actor(_x, _z, 0.95) or in_tower(_x, _z):
        continue
    _o = _box12('v12_cobble_patch', (0.52, 0.026, 0.36),
                R12.choice(_patch_mats12), (_x, 0.018, _z),
                (0, R12.uniform(0, 6.28), 0), share='v12_cobble_patch')
    _o.scale = (R12.uniform(0.65, 1.9), 1.0, R12.uniform(0.65, 1.65))
    _patch_n12 += 1
for _k in range(34):
    _x = -7.5 + _k * 0.46 + R12.uniform(-0.12, 0.12)
    _z = -9.9 + R12.uniform(-0.18, 0.18)
    _box12('v12_facade_wear', (R12.uniform(0.28, 0.5), 0.022, 0.24),
           R12.choice(_patch_mats12), (_x, 0.02, _z),
           (0, R12.uniform(-0.2, 0.2), 0))

# Small camera-visible scatter: pebbles, leaves, paper, tile shards, caps.
_scatter_n12 = 0
while _scatter_n12 < 175:
    _x, _z = R12.uniform(-8.8, 8.8), R12.uniform(-9.8, 7.6)
    if near_actor(_x, _z, 0.82) or in_tower(_x, _z):
        continue
    _kind = R12.random()
    if _kind < 0.42:
        _o = _sphere12('v12_pebble', 0.075, _STONE12, (_x, 0.035, _z),
                       scale=(R12.uniform(0.7, 1.5), 0.42,
                              R12.uniform(0.7, 1.3)), share='v12_pebble')
    elif _kind < 0.68:
        _mi = R12.randrange(len(LEAF_MATS))
        _o = _plane12('v12_fallen_leaf', (0.11, 0.075), LEAF_MATS[_mi],
                      (_x, 0.032, _z), (-P2, 0, R12.uniform(0, 6.28)),
                      share='v12_leaf%d' % _mi)
        _o.scale = (R12.uniform(0.8, 1.6), R12.uniform(0.8, 1.5), 1)
    elif _kind < 0.84:
        _o = _plane12('v12_paper_scrap', (0.2, 0.28), _CREAM12,
                      (_x, 0.03, _z), (-P2, 0, R12.uniform(0, 6.28)),
                      share='v12_paper')
        _o.scale = (R12.uniform(0.65, 1.25), R12.uniform(0.65, 1.2), 1)
    elif _kind < 0.95:
        _o = _box12('v12_tile_shard', (0.2, 0.025, 0.14), _TERRA12,
                    (_x, 0.032, _z), (0, R12.uniform(0, 6.28), 0),
                    share='v12_tile_shard')
        _o.scale = (R12.uniform(0.7, 1.5), 1, R12.uniform(0.7, 1.4))
    else:
        _o = _cyl12('v12_bottle_cap', 0.035, 0.035, 0.018,
                    R12.choice(_POSTER12), (_x, 0.032, _z), seg=10,
                    share='v12_cap')
    _scatter_n12 += 1
print('e12: camera-facing density + cobble wear added; scatter', _scatter_n12)

# ================= 3. KIARA HILL + RICHER SUNSET SKY ======================
try:
    _thr6.inputs[1].default_value = 1.75    # right-side slope (v10: 1.30)
    _thr6.inputs[2].default_value = 0.54    # base threshold (v10: 0.44)
    _hmap6.inputs['From Max'].default_value = 0.26
    _hmix6.inputs[1].default_value = hexc('#f0a04e')  # warm horizon
    _hmix6.inputs[2].default_value = hexc('#b7c8d8')  # less pale upper haze
    print('e12: horizon haze strengthened again (thr 0.54+1.75r)')
except Exception as _e:
    print('e12 WARN haze strengthen failed:', _e)

# Camera-ray sunset gradient + subtle cloud bands. Inserted between the
# existing haze/HDRI mix and the camera/lighting final mix, so scene
# lighting still comes from the untouched HDRI path. Luminance protection
# keeps the bright sun disc itself out of the gradient.
try:
    _wnt12 = W.node_tree
    _old_links12 = list(_finalmix6.inputs[2].links)
    for _ln in _old_links12:
        _wnt12.links.remove(_ln)
    _elev12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _elev12.interpolation_type = 'SMOOTHSTEP'
    _elev12.inputs['From Min'].default_value = 0.08
    _elev12.inputs['From Max'].default_value = 0.62
    _elev12.inputs['To Min'].default_value = 0.0
    _elev12.inputs['To Max'].default_value = 1.0
    _wnt12.links.new(_neg6.outputs[0], _elev12.inputs['Value'])
    _grad12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _grad12.inputs[1].default_value = hexc('#e58a45')
    _grad12.inputs[2].default_value = hexc('#6f8fb4')
    _wnt12.links.new(_elev12.outputs['Result'], _grad12.inputs[0])
    # Direction-space noise, stretched vertically in direction space so it
    # reads as broad horizontal sunset cloud bands, not vertical streaks.
    _cmap12 = _wnt12.nodes.new('ShaderNodeMapping')
    _cmap12.inputs['Scale'].default_value = (1.35, 5.2, 1.35)
    _wnt12.links.new(_geo6.outputs['Incoming'], _cmap12.inputs['Vector'])
    _cnoise12 = _wnt12.nodes.new('ShaderNodeTexNoise')
    _cnoise12.inputs['Scale'].default_value = 1.65
    _cnoise12.inputs['Detail'].default_value = 3.2
    _cnoise12.inputs['Roughness'].default_value = 0.68
    _wnt12.links.new(_cmap12.outputs['Vector'], _cnoise12.inputs['Vector'])
    _cramp12 = _wnt12.nodes.new('ShaderNodeValToRGB')
    _cramp12.color_ramp.elements[0].position = 0.32
    _cramp12.color_ramp.elements[0].color = (0.9, 0.92, 0.98, 1)
    _cramp12.color_ramp.elements[1].position = 0.72
    _cramp12.color_ramp.elements[1].color = (1.08, 1.03, 0.96, 1)
    _wnt12.links.new(_cnoise12.outputs['Fac'], _cramp12.inputs['Fac'])
    _cmul12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _cmul12.blend_type = 'MULTIPLY'
    _cmul12.inputs['Fac'].default_value = 1.0
    _wnt12.links.new(_grad12.outputs['Color'], _cmul12.inputs['Color1'])
    _wnt12.links.new(_cramp12.outputs['Color'], _cmul12.inputs['Color2'])
    # Mix amount rises with elevation; bright-disc luminance suppresses it.
    _amt12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _amt12.interpolation_type = 'SMOOTHSTEP'
    _amt12.inputs['From Min'].default_value = 0.08
    _amt12.inputs['From Max'].default_value = 0.62
    _amt12.inputs['To Min'].default_value = 0.18
    _amt12.inputs['To Max'].default_value = 0.45
    _wnt12.links.new(_neg6.outputs[0], _amt12.inputs['Value'])
    _lum12 = _wnt12.nodes.new('ShaderNodeRGBToBW')
    _wnt12.links.new(_cammix6.outputs[0], _lum12.inputs['Color'])
    _protect12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _protect12.interpolation_type = 'SMOOTHSTEP'
    _protect12.inputs['From Min'].default_value = 1.05
    _protect12.inputs['From Max'].default_value = 2.7
    _protect12.inputs['To Min'].default_value = 1.0
    _protect12.inputs['To Max'].default_value = 0.0
    _wnt12.links.new(_lum12.outputs['Val'], _protect12.inputs['Value'])
    _fac12 = _wnt12.nodes.new('ShaderNodeMath')
    _fac12.operation = 'MULTIPLY'
    _wnt12.links.new(_amt12.outputs['Result'], _fac12.inputs[0])
    _wnt12.links.new(_protect12.outputs['Result'], _fac12.inputs[1])
    _sky12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _wnt12.links.new(_fac12.outputs[0], _sky12.inputs[0])
    _wnt12.links.new(_cammix6.outputs[0], _sky12.inputs[1])
    _wnt12.links.new(_cmul12.outputs['Color'], _sky12.inputs[2])
    _wnt12.links.new(_sky12.outputs[0], _finalmix6.inputs[2])
    print('e12: camera-ray sunset gradient + cloud bands armed (disc protected)')
except Exception as _e:
    print('e12 WARN sunset sky gradient failed:', _e)
    try:
        if not _finalmix6.inputs[2].links:
            W.node_tree.links.new(_cammix6.outputs[0], _finalmix6.inputs[2])
    except Exception:
        pass

# ================= 4. WARMTH TRIM (hold sat/val) =========================
_orig12_apply = apply_shot_light

def apply_shot_light(sid):
    """v11 rig + v12 small warmth trim and richer sunset sky."""
    _orig12_apply(sid)
    try:
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.62
            _SKY_HS['sunset'].inputs['Value'].default_value = 1.0
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.48
            _SKY_HS['day'].inputs['Value'].default_value = 1.0
        if sid == 'hero':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.54
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.955, 1.0, 1.02, 1.0)
                _CB10.inputs[6].default_value = (0.985, 1.0, 1.015, 1.0)
            fill.data.color = (1.0, 0.86, 0.70)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 22.0
        elif sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.53
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.0, 1.0, 0.97, 1.0)
                _CB10.inputs[6].default_value = (1.008, 1.0, 0.995, 1.0)
            fill.data.color = (1.0, 0.80, 0.60)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 34.0
        else:
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.46
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.945, 1.0, 1.065, 1.0)
                _CB10.inputs[6].default_value = (0.972, 1.0, 1.03, 1.0)
    except Exception as _e:
        print('e12 WARN per-shot warmth trim failed:', _e)

_tot12_objs = sum(1 for _o in S.objects if _o.type == 'MESH')
print('e12 DONE: density/detail variety, mesh objects=', _tot12_objs,
      'added=', sum(E12_COUNTS.values()), E12_COUNTS)
sys.stdout.flush()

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


# Own-kit part e_cards_cam_v13: V13 CHARACTER/CAMERA/PACING round (Dec 12, 2026).
# Runs after e_cards_cam (card_mat defined) and before f_drive.
# The character/camera/pacing work itself lives in web/story.js + web/toon.js
# (9 shots, stepped gesture arcs, expression swaps <=0.8s, kinetic macro zooms,
# group framing audited by scripts/audit_v13.mjs) and data/cards + frames.json.
# This part only carries the two render-side nudges:
#  1. FACE LUMINANCE: card emission 2^-0.45 -> 2^-0.32 (+9.5%) so white heads
#     stay >=65% luminance in sunset shots (day measured 0.81 on v12 frames),
#     face +15% over backdrop per spec. Characters only; world grade untouched.
#  2. COLOUR: compositor HS saturation +0.03 / value +0.01 on top of the v12
#     per-shot values (v12 measured sat 0.434 / val 0.588 / warmth +0.097 vs
#     REF 0.450 / 0.601 / +0.094 — tiny sat/val nudge up, warmth held).
# No new assets. World/lighting/AgX/bloom/mist untouched (no regression).

_orig13_card_mat = card_mat

def card_mat(i):
    m = _orig13_card_mat(i)
    try:
        for _n in m.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeEmission':
                _n.inputs[1].default_value = 2 ** -0.32
    except Exception as _e:
        print('e13 WARN card emission failed:', _e)
    return m

_orig13_apply = apply_shot_light

def apply_shot_light(sid):
    """v12 rig + small HS sat/val nudge toward REF."""
    _orig13_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.03
            _GRADE7['hs'].inputs['Value'].default_value += 0.01
    except Exception as _e:
        print('e13 WARN grade nudge failed:', _e)

print('e13 DONE: card emission 2^-0.32, HS sat +0.03 / value +0.01')
sys.stdout.flush()

# Own-kit part e_cards_cam_v14: 50K MEASURED CORRECTIONS grade (Dec 12, 2026).
# Bar: REFERENCE-50K-SPEC.md (58,072 frames) overrides Gemini spec.
#  1. WARMTH PER SEGMENT: day ~+0.06 (bright-day cluster median +0.058),
#     warm/sunset ~+0.20 (warm cluster median +0.197). v12/v13 graded the
#     whole video to +0.097: day too warm (hook +0.113, wide +0.096),
#     sunset too cool (hero +0.117, cheer +0.054). Corpus mean +0.026,
#     43.8% of frames cool — stop targeting +0.094 globally.
#  2. SATURATION +0.02: build 0.433 -> corpus mean 0.457 (HS sat +0.05).
#     Value hold: build 0.587 vs measured mean 0.582 (HS value -0.01).
#  3. SHADOW FLOOR LIFTED: measured p10 luminance median 0.19, never
#     crushed (Gemini 8-12% too dark). Colour-balance lift raised, slate
#     tint in day, warm tint at sunset (bottom-top warmth split +0.056).
# Proof 48989227358 overshot (day -0.04/-0.10, hero +0.34, cheer +0.46,
# sat 0.541): values below are the dialled-back v14.1 grade.
# Pacing/camera/framing corrections live in web/story.js (6 shots, push-only).
# No new assets. World/bloom/mist/AgX Medium High Contrast untouched.

_orig14_apply = apply_shot_light

def apply_shot_light(sid):
    """v13 rig + 50K per-segment warmth / sat / shadow-lift grade."""
    _orig14_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.0
            _GRADE7['hs'].inputs['Value'].default_value -= 0.05
        if _CB10 is not None:
            if sid in ('hook', 'wide'):          # day -> warmth ~+0.06
                _CB10.inputs[8].default_value = (0.965, 1.0, 1.035, 1.0)   # gain cool
                _CB10.inputs[6].default_value = (0.98, 1.0, 1.02, 1.0)   # gamma cool
                _CB10.inputs[4].default_value = (0.99, 1.0, 1.04, 1.0)  # slate lift
            elif sid == 'heat':                  # golden -> warmth ~+0.15
                _CB10.inputs[8].default_value = (0.97, 1.0, 1.04, 1.0)
                _CB10.inputs[6].default_value = (0.99, 1.0, 1.01, 1.0)
                _CB10.inputs[4].default_value = (1.02, 1.0, 1.02, 1.0)
            elif sid == 'hero':                  # sunset -> warmth ~+0.20
                _CB10.inputs[8].default_value = (0.99, 1.0, 0.99, 1.0)   # gain warm
                _CB10.inputs[6].default_value = (1.01, 1.0, 0.99, 1.0)   # gamma warm
                _CB10.inputs[4].default_value = (1.02, 1.0, 0.98, 1.0)   # warm lift
                fill.data.color = (1.0, 0.82, 0.62)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 26.0
            elif sid == 'cheer':                 # sunset -> warmth ~+0.20 (was +0.054)
                _CB10.inputs[8].default_value = (1.0, 1.0, 0.98, 1.0)
                _CB10.inputs[6].default_value = (1.005, 1.0, 0.995, 1.0)
                _CB10.inputs[4].default_value = (1.03, 1.0, 0.97, 1.0)
                fill.data.color = (1.0, 0.78, 0.56)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 34.0
    except Exception as _e:
        print('e14 WARN 50K grade failed:', _e)

print('e14 DONE: per-segment warmth day+0.06/sunset+0.20, HS sat +0.05, shadow lift')
sys.stdout.flush()

# Own-kit part e_cards_cam_v15: SUNSET GRADE TRIM + WORLD DETAIL (Dec 12, 2026).
# Bar: REFERENCE-50K-SPEC.md (58,072 frames). v14 batch vs bar:
#  cheer warmth +0.273 / sat 0.619 (warm cluster median +0.197 / sat 0.470),
#  hero +0.233 / sat 0.523, batch sat 0.472 vs corpus 0.457,
#  val 0.615 vs 0.582, shadow p10 over-lifted (0.239 vs measured 0.190).
#  Day hook +0.069 is correct -- day warmth untouched, only lift/val settle.
# Fixes: sunset HS sat/value down (cheer hardest), cooler CB gain/gamma,
# less warm fill/bounce, lift magnitude down toward p10 ~0.19 (never crush).
# World: de-toy v12 scatter (shrink/flatten/mute), plaza stains/cracks/
# leaf drifts, foreground prop variety in hero/cheer frames. NO grass floor.
# Eng occlusion fix lives in web/story.js (kid shifted left in heat MS).
# No new assets. Bloom/mist/AgX Medium High Contrast untouched.

import math as _m15
R15 = random.Random(20261215)
E15_COUNTS = {}

def _bump15(cat, n=1):
    E15_COUNTS[cat] = E15_COUNTS.get(cat, 0) + n

# ================= 1. DE-TOY V12 SCATTER ================================
# Pebbles read as smooth toy eggs at close crop: shrink + flatten.
# Tile shards too saturated terracotta: swap to muted stone tints.
_mute15 = [mat_pbr_tint('stone_tiles', '#9a8a74', uv_scale=1.0),
           mat_pbr_tint('cobblestone_01', '#8a7c68', uv_scale=1.0),
           mat_toon('#7d6a58', 0.92)]
_detoy15 = 0
for _o in list(S.objects):
    if _o.type != 'MESH':
        continue
    if _o.name.startswith('v12_pebble'):
        _o.scale = (_o.scale[0] * 0.72, _o.scale[1] * 0.62,
                    _o.scale[2] * 0.72)
        _o.location[1] *= 0.7
        _detoy15 += 1
    elif _o.name.startswith('v12_tile_shard'):
        _set_mat12(_o, R15.choice(_mute15))
        _o.scale = (_o.scale[0] * 0.85, 1.0, _o.scale[2] * 0.85)
        _detoy15 += 1
    elif _o.name.startswith(('v12_paper_scrap', 'v12_fallen_leaf')):
        _o.scale = (_o.scale[0] * 0.85, _o.scale[1] * 0.85, 1.0)
        _detoy15 += 1
    elif _o.name.startswith('v12_bottle_cap'):
        _set_mat12(_o, R15.choice(_mute15))
        _detoy15 += 1
print('e15: scatter de-toyed', _detoy15)

# ================= 2. PLAZA IMPERFECTION ================================
# Dark wear stains, hairline cracks, damp gloss patches, leaf drifts.
# Flush paved detail only -- no grass, no dirt, no mirror puddles.
_stain15 = [mat_toon('#5d5348', 0.95), mat_toon('#6b5f4e', 0.95),
            mat_toon('#4f463c', 0.92)]
_damp15 = mat_toon('#4a4238', 0.28, 0.5)
_crack15 = mat_toon('#3d362e', 0.95)
_leaf15 = [mat_toon(c, 0.95) for c in
           ('#8a6a3a', '#7a5a34', '#96742f', '#6e5636', '#857040')]
_n15 = 0
while _n15 < 46:  # wear stains (flattened discs, irregular scale)
    _x, _z = R15.uniform(-8.4, 8.4), R15.uniform(-9.4, 7.2)
    if near_actor(_x, _z, 0.9) or in_tower(_x, _z):
        continue
    _o = _cyl12('v15_stain', 0.42, 0.42, 0.012, R15.choice(_stain15),
                (_x, 0.012, _z), seg=18, share='v15_stain')
    _o.scale = (R15.uniform(0.7, 2.2), 1.0, R15.uniform(0.5, 1.4))
    _o.rotation_euler = (0, R15.uniform(0, 6.28), 0)
    _bump15('stain'); _n15 += 1
_n15 = 0
while _n15 < 14:  # damp gloss patches (small, dark, low rough)
    _x, _z = R15.uniform(-7.6, 7.6), R15.uniform(-8.6, 6.8)
    if near_actor(_x, _z, 1.0) or in_tower(_x, _z):
        continue
    _o = _cyl12('v15_damp', 0.34, 0.34, 0.01, _damp15,
                (_x, 0.014, _z), seg=18, share='v15_damp')
    _o.scale = (R15.uniform(0.8, 1.8), 1.0, R15.uniform(0.5, 1.1))
    _o.rotation_euler = (0, R15.uniform(0, 6.28), 0)
    _bump15('damp'); _n15 += 1
_n15 = 0
while _n15 < 60:  # hairline cracks (thin dark slivers, segmented)
    _x, _z = R15.uniform(-8.2, 8.2), R15.uniform(-9.2, 7.0)
    if near_actor(_x, _z, 0.8) or in_tower(_x, _z):
        continue
    _a = R15.uniform(0, 6.28)
    for _k in range(R15.randint(2, 4)):
        _o = _box12('v15_crack', (R15.uniform(0.22, 0.42), 0.008, 0.022),
                    _crack15, (_x, 0.016, _z),
                    (0, _a + R15.uniform(-0.35, 0.35), 0),
                    share='v15_crack')
        _x += _m15.cos(_a) * 0.3; _z -= _m15.sin(_a) * 0.3
        _bump15('crack')
    _n15 += 1
for _cx, _cz in ((-4.6, 5.6), (4.9, 4.6), (-5.8, 0.6), (5.6, -1.8),
                 (-3.2, -4.6), (3.6, -5.4)):  # leaf drifts at edges
    for _k in range(26):
        _x = _cx + R15.gauss(0, 0.42); _z = _cz + R15.gauss(0, 0.3)
        _o = _plane12('v15_leaf_drift', (0.1, 0.07), R15.choice(_leaf15),
                      (_x, 0.02 + R15.random() * 0.03, _z),
                      (-P2 + R15.uniform(-0.25, 0.25), 0,
                       R15.uniform(0, 6.28)), share='v15_leaf')
        _o.scale = (R15.uniform(0.7, 1.4), R15.uniform(0.7, 1.3), 1)
        _bump15('leaf_drift')

# ================= 3. FOREGROUND PROP VARIETY ===========================
# Belonging detail where hero/cheer cameras look: frame edges, never
# centre stage. Crates with slats, barrel+bucket, ladder, sacks, rope
# coil, broom, roof-tile stack, bottles on a crate, folded canvas.
_wood15 = mat_pbr('brown_planks_03', uv_scale=1.0)
_wood15b = mat_pbr_tint('brown_planks_03', '#8a6a4c', uv_scale=1.0)
_iron15 = mat_pbr_tint('metal_plate', '#5a514c', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.9)
_canvas15 = mat_toon('#b8a888', 0.95)
_sack15 = mat_toon('#9a8464', 0.97)
_rope15 = mat_toon('#a08a64', 0.95)
_glass15 = [mat_toon('#3a5a44', 0.25, 0.5), mat_toon('#6a4a2c', 0.25, 0.5),
            mat_toon('#44586a', 0.25, 0.5)]

def _crate15(x, z, s, ry, y=0.0):
    g = grp('v15_crate', (x, y, z), (0, ry, 0), parent=ST)
    _box12('v15_crate_body', (s, s * 0.82, s), _wood15,
           (0, s * 0.41, 0), parent=g)
    for _k in range(3):  # front slats
        _box12('v15_crate_slat', (s * 1.02, s * 0.13, 0.03), _wood15b,
               (0, s * (0.18 + _k * 0.28), s * 0.51), parent=g)
    for _sx in (-1, 1):  # corner battens
        _box12('v15_crate_batten', (0.05, s * 0.84, 0.05), _wood15b,
               (_sx * s * 0.48, s * 0.41, s * 0.48), parent=g)
    _bump15('crate')
    return g

_crate15(-3.75, 6.15, 0.78, 0.22)
_crate15(-3.55, 6.3, 0.6, -0.14, y=0.64)
_crate15(4.35, 1.15, 0.7, -0.3)
_crate15(-4.7, 1.9, 0.66, 0.42)
for _k in range(4):  # bottles on the foreground crate
    _bx, _bz = -3.72 + R15.uniform(-0.16, 0.16), 6.28 + R15.uniform(-0.14, 0.14)
    _cyl12('v15_bottle', 0.035, 0.045, 0.24, R15.choice(_glass15),
           (_bx, 1.25, _bz), seg=10)
    _cyl12('v15_bottle_neck', 0.014, 0.03, 0.09, R15.choice(_glass15),
           (_bx, 1.41, _bz), seg=8)
    _bump15('bottle')
# barrel + bucket right foreground
_cyl12('v15_barrel', 0.3, 0.34, 0.82, _wood15, (3.95, 0.41, 5.7), seg=16)
for _hy in (0.16, 0.44, 0.7):
    _o = obj('v15_barrel_hoop', g_torus(0.335, 0.016, 24, 6), _iron15,
             (3.95, _hy, 5.7), (P2, 0, 0), parent=ST, ink=0)
    _bump15('barrel_hoop')
_cyl12('v15_bucket', 0.17, 0.13, 0.3, _iron15, (3.42, 0.15, 6.15), seg=14)
_o = obj('v15_bucket_handle', g_torus(0.16, 0.012, 20, 6, _m15.pi),
         _iron15, (3.42, 0.3, 6.15), (0, 0.4, 0), parent=ST, ink=0)
_bump15('bucket')
# ladder leaning left midground
_lad = grp('v15_ladder', (-4.45, 0, 0.4), (0, 0.5, 0), parent=ST)
for _sx in (-0.21, 0.21):
    _box12('v15_ladder_rail', (0.055, 2.7, 0.035), _wood15b,
           (_sx, 1.3, 0), (-0.24, 0, 0), parent=_lad)
for _k in range(7):
    _yy = 0.32 + _k * 0.36
    _box12('v15_ladder_rung', (0.42, 0.04, 0.03), _wood15,
           (0, _yy, -_m15.tan(0.24) * (_yy - 1.3)), parent=_lad)
_bump15('ladder')
# sacks + rope coil + broom + tile stack + folded canvas
for _sx, _sz, _ss in ((4.85, 3.3, 0.42), (5.25, 3.05, 0.36),
                      (-5.15, 3.6, 0.4)):
    _o = _sphere12('v15_sack', _ss, _sack15, (_sx, _ss * 0.62, _sz),
                   scale=(1.0, 0.78, 0.9))
    _cyl12('v15_sack_neck', 0.07, 0.1, 0.16, _sack15,
           (_sx, _ss * 1.32, _sz), seg=10)
    _bump15('sack')
for _k in range(3):
    _o = obj('v15_rope_coil', g_torus(0.24 - _k * 0.035, 0.032, 26, 7),
             _rope15, (-3.15, 0.04 + _k * 0.055, 5.35), (P2, 0, 0),
             parent=ST, ink=0)
    _bump15('rope')
_beam12((4.62, 0.02, 6.5), (4.35, 1.28, 6.28), 0.022, _wood15b,
        name='v15_broom_handle')
_box12('v15_broom_head', (0.3, 0.16, 0.07), _rope15, (4.66, 0.09, 6.54),
       (0, 0.5, 0.18))
_bump15('broom')
for _k in range(6):  # stacked roof tiles, slight offsets
    _box12('v15_tile_stack', (0.44, 0.035, 0.34),
           R15.choice(_mute15), (-4.95 + R15.uniform(-0.02, 0.02),
                                 0.04 + _k * 0.04, 4.85),
           (0, 0.3 + R15.uniform(-0.05, 0.05), 0))
    _bump15('tile_stack')
_box12('v15_canvas_fold', (0.72, 0.14, 0.5), _canvas15, (5.05, 0.08, 5.15),
       (0, -0.35, 0))
_box12('v15_canvas_fold2', (0.6, 0.11, 0.42), _canvas15, (5.02, 0.2, 5.18),
       (0, -0.2, 0))
_bump15('canvas')
print('e15: world detail added', E15_COUNTS)

# ================= 4. SUNSET GRADE TRIM ================================
_orig15_apply = apply_shot_light

def apply_shot_light(sid):
    """v14 rig + v15 sunset warmth/sat trim + shadow-floor settle."""
    _orig15_apply(sid)
    try:
        if sid == 'cheer':      # +0.273/0.619 -> warm cluster +0.20/0.47
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.38
                _GRADE7['hs'].inputs['Value'].default_value = 1.07
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.03, 1.0, 0.97, 1.0)
                _CB10.inputs[6].default_value = (0.997, 1.0, 1.003, 1.0)
                _CB10.inputs[4].default_value = (1.005, 1.0, 0.995, 1.0)
            fill.data.color = (1.0, 0.78, 0.56)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 32.0
        elif sid == 'hero':     # +0.233/0.523 -> ~+0.20/0.47, disc kept
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.47
                _GRADE7['hs'].inputs['Value'].default_value = 1.05
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.985, 1.0)
                _CB10.inputs[6].default_value = (0.996, 1.0, 1.004, 1.0)
                _CB10.inputs[4].default_value = (1.0, 1.0, 1.0, 1.0)
            fill.data.color = (1.0, 0.82, 0.62)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 26.0
        elif sid == 'heat':     # +0.199 already at cluster; sat/val settle
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.41
                _GRADE7['hs'].inputs['Value'].default_value = 1.05
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.985, 1.0, 1.015, 1.0)
                _CB10.inputs[4].default_value = (1.0, 1.0, 1.0, 1.0)
        elif sid in ('hook', 'wide'):  # day warmth correct; lift/val settle
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Value'].default_value = 1.07
            if _CB10 is not None:
                _CB10.inputs[4].default_value = (0.995, 1.0, 1.02, 1.0)
    except Exception as _e:
        print('e15 WARN sunset trim failed:', _e)

print('e15 DONE: sunset trim cheer/hero, shadow settle, world detail')
sys.stdout.flush()

# Own-kit part e_cards_cam_v16: COSTUME DETAIL support (Dec 12, 2026).
# Costume detail itself lives in web/toon.js (OUTFIT tee/vest/dress/hoodie
# overrides: plackets, buttons, pockets, belts, stitch, folds, patterns,
# shoe detail) + muted cast palette in web/story.js + re-exported cards.
# This part carries the two render-side calibrations:
#  1. IN-RENDER SATURATION: card emission + compositor HS (sat ~1.4) made
#     green/magenta costumes read brighter/more saturated in render than
#     drawn. Insert a HueSaturation node (sat 0.80) between card texture
#     and emission so rendered costume colour matches the drawn muted
#     values. White heads/ink are near-neutral -> face luminance held.
#  2. SUNSET WARMTH NUDGE: v15 hero +0.172 / cheer +0.151 vs warm cluster
#     ~+0.20 (v14 cheer +0.273 was mustard -- stay well under). Small CB
#     gain/fill/bounce step up on hero+cheer only; HS sat/val untouched
#     (batch 0.454/0.593 vs corpus 0.457/0.582 already on bar).
# No new assets. World/bloom/mist/AgX Medium High Contrast untouched.

_orig16_card_mat = card_mat

def card_mat(i):
    m = _orig16_card_mat(i)
    try:
        nt = m.node_tree
        tex = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage')
        emi = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission')
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.80
        hs.inputs['Value'].default_value = 1.0
        for lk in list(nt.links):
            if lk.from_node == tex and lk.to_node == emi:
                nt.links.remove(lk)
        nt.links.new(tex.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], emi.inputs[0])
    except Exception as _e:
        print('e16 WARN card saturation calibration failed:', _e)
    return m

_orig16_apply = apply_shot_light

def apply_shot_light(sid):
    """v15 rig + small sunset warmth nudge toward warm cluster +0.20."""
    _orig16_apply(sid)
    try:
        if sid == 'cheer':      # +0.151 -> ~+0.19, far under v14 +0.273
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.07, 1.0, 0.94, 1.0)
                _CB10.inputs[6].default_value = (0.995, 1.0, 1.005, 1.0)
            fill.data.color = (1.0, 0.72, 0.48)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 40.0
        elif sid == 'hero':     # +0.172 -> ~+0.20, sun disc kept
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.05, 1.0, 0.955, 1.0)
                _CB10.inputs[6].default_value = (0.994, 1.0, 1.006, 1.0)
            fill.data.color = (1.0, 0.77, 0.54)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 32.0
    except Exception as _e:
        print('e16 WARN warmth nudge failed:', _e)

print('e16 DONE: card saturation 0.80 calibration, sunset warmth nudge')
sys.stdout.flush()

# Own-kit part e_cards_cam_v17: GRADE TO CLUSTER + WORLD/CHARACTER POLISH.
# Bar: REFERENCE-50K-SPEC.md (58,072 frames). v16 measured batch:
#  sat 0.439 (corpus 0.457), val 0.593 (hold), hook warmth +0.111
#  (bright-day target ~+0.06), hero +0.180 / cheer +0.166
#  (warm-cluster median +0.197; v14 cheer +0.273 was mustard).
# Character hand/shoe size + kid shoe colour + group spread live in
# web/toon.js + web/story.js with re-exported cards. This part carries:
#  1. per-segment grade: cool hook, small sunset warmth/sat lift;
#  2. richer sunset sky above the sun (disc luminance protection held);
#  3. scatter de-toy pass + edge detail variety. NO grass floor.
# No new assets. Bloom/mist/AgX Medium High Contrast untouched.

import math as _m17
R17 = random.Random(20261217)
E17_COUNTS = {}

def _bump17(cat, n=1):
    E17_COUNTS[cat] = E17_COUNTS.get(cat, 0) + n

# ================= 1. SCATTER REALISM (close-crop de-toy) =================
# v16 foreground still had blue-grey faceted pebbles, pale rectangular
# cobble patches and bright paper/tile bits reading as toy blocks.
# Shrink/flatten them again and move them to muted warm stone/paper.
_stone17 = [
    mat_pbr_tint('stone_tiles', '#8d7f6d', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#7e7264', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#998873', uv_scale=1.0),
]
_paper17 = [mat_toon(c, 0.94) for c in ('#d8c9a8', '#cbb995', '#e2d5ba')]
_tile17 = [mat_toon(c, 0.94) for c in ('#8a6248', '#7d5a44', '#967052')]
_detoy17 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if _n.startswith('v12_pebble'):
        _o.scale = (_o.scale[0] * 0.78, _o.scale[1] * 0.68,
                    _o.scale[2] * 0.78)
        _o.location.y *= 0.78
        _set_mat12(_o, _stone17[_i % len(_stone17)])
        _detoy17 += 1
    elif _n.startswith(('v12_cobble_patch', 'v12_facade_wear')):
        _o.scale = (_o.scale[0] * 0.88, _o.scale[1] * 0.72,
                    _o.scale[2] * 0.88)
        _o.location.y = min(_o.location.y, 0.015)
        _set_mat12(_o, _stone17[_i % len(_stone17)])
        _detoy17 += 1
    elif _n.startswith('v12_paper_scrap'):
        _o.scale = (_o.scale[0] * 0.82, _o.scale[1] * 0.82, 1.0)
        _set_mat12(_o, _paper17[_i % len(_paper17)])
        _detoy17 += 1
    elif _n.startswith('v12_tile_shard'):
        _o.scale = (_o.scale[0] * 0.8, 1.0, _o.scale[2] * 0.8)
        _set_mat12(_o, _tile17[_i % len(_tile17)])
        _detoy17 += 1
    elif _n.startswith(('v15_stain', 'v15_damp')):
        _o.scale = (_o.scale[0] * 0.92, _o.scale[1] * 0.72,
                    _o.scale[2] * 0.92)
        _detoy17 += 1
    elif _n.startswith('v15_leaf_drift'):
        _o.scale = (_o.scale[0] * 0.88, _o.scale[1] * 0.88, 1.0)
        _detoy17 += 1
print('e17: scatter de-toyed/muted', _detoy17)

# ================= 2. EDGE DETAIL VARIETY ================================
# Belonging Paris-plaza detail at frame edges / midground only. Nothing
# centre-stage, nothing on the actor marks, no grass/dirt.
_wood17 = mat_pbr('brown_planks_03', uv_scale=1.0)
_wood17b = mat_pbr_tint('brown_planks_03', '#7d5f43', uv_scale=1.0)
_iron17 = mat_pbr_tint('metal_plate', '#554d47', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_enamel17 = mat_toon('#31566b', 0.38, 0.35)
_terra17 = mat_toon('#96644a', 0.94)
_cream17 = mat_toon('#e4d7ba', 0.94)
_dark17 = mat_toon('#3d352d', 0.92)

# A-frame cafe sign, left foreground edge (blank poster face, worn frame).
_sign17 = grp('v17_aframe', (-4.95, 0, 5.85), (0, 0.34, 0), parent=ST)
for _s17 in (-1, 1):
    _box12('v17_aframe_board', (0.72, 1.02, 0.045), _wood17b,
           (0, 0.5, _s17 * 0.17), (_s17 * 0.24, 0, 0), parent=_sign17)
    _plane12('v17_aframe_poster', (0.58, 0.78),
             _paper17[0] if _s17 > 0 else _paper17[1],
             (0, 0.52, _s17 * 0.205), (_s17 * 0.24, 0, 0),
             parent=_sign17)
_box12('v17_aframe_bar', (0.76, 0.05, 0.05), _iron17,
       (0, 0.98, 0), parent=_sign17)
_bump17('aframe_sign', 5)

# Tied newspaper bundles, right foreground.
for _k17 in range(3):
    _bx17 = 5.02 + (_k17 % 2) * 0.08
    _bz17 = 4.92 - _k17 * 0.035
    _by17 = 0.09 + _k17 * 0.17
    _box12('v17_news_bundle', (0.62, 0.16, 0.44), _cream17,
           (_bx17, _by17, _bz17), (0, -0.18 + _k17 * 0.07, 0))
    _box12('v17_news_twine', (0.64, 0.018, 0.035), _dark17,
           (_bx17, _by17 + 0.085, _bz17), (0, -0.18 + _k17 * 0.07, 0))
    _box12('v17_news_twine2', (0.035, 0.018, 0.46), _dark17,
           (_bx17, _by17 + 0.086, _bz17), (0, -0.18 + _k17 * 0.07, 0))
    _bump17('news_bundle', 3)

# Enamel watering can, left midground.
_cyl12('v17_can_body', 0.17, 0.2, 0.34, _enamel17,
       (-4.25, 0.18, 4.65), seg=16)
_beam12((-4.38, 0.24, 4.72), (-4.72, 0.42, 4.92), 0.026, _enamel17,
        name='v17_can_spout')
_cyl12('v17_can_rose', 0.055, 0.035, 0.07, _iron17,
       (-4.76, 0.45, 4.95), (0.7, 0, -0.7), seg=10)
_o17 = obj('v17_can_handle', g_torus(0.17, 0.014, 22, 6, _m17.pi),
           _iron17, (-4.25, 0.36, 4.65), (0, 0.35, 0),
           parent=ST, ink=0)
_bump17('watering_can', 4)

# Stacked terracotta pots + one fallen pot, right midground.
for _k17, (_px17, _pz17, _py17, _pr17) in enumerate((
        (4.72, 3.55, 0.16, 0.19), (4.72, 3.55, 0.43, 0.165),
        (4.72, 3.55, 0.67, 0.14), (5.08, 3.82, 0.15, 0.17))):
    _cyl12('v17_pot', _pr17, _pr17 * 0.72, 0.3, _terra17,
           (_px17, _py17, _pz17), seg=14)
    _o17 = obj('v17_pot_rim', g_torus(_pr17, 0.018, 22, 6), _terra17,
               (_px17, _py17 + 0.15, _pz17), (P2, 0, 0),
               parent=ST, ink=0)
    _bump17('terracotta_pot', 2)
_cyl12('v17_pot_fallen', 0.16, 0.12, 0.3, _terra17,
       (4.38, 0.15, 4.12), (P2, 0, 0.5), seg=14)
_bump17('terracotta_pot')

# Broken stone slabs / repair seams at plaza edges (flush, paved only).
for _k17 in range(18):
    _side17 = -1 if _k17 % 2 == 0 else 1
    _x17 = _side17 * R17.uniform(3.4, 7.8)
    _z17 = R17.uniform(-6.8, 6.6)
    if near_actor(_x17, _z17, 1.0) or in_tower(_x17, _z17):
        continue
    _box12('v17_repair_slab',
           (R17.uniform(0.42, 0.86), 0.018, R17.uniform(0.28, 0.52)),
           _stone17[_k17 % len(_stone17)], (_x17, 0.012, _z17),
           (0, R17.uniform(0, 6.28), 0), share='v17_repair_slab')
    _bump17('repair_slab')
print('e17: edge detail added', E17_COUNTS)

# ================= 3. RICHER SUNSET SKY ==================================
# v16 hero sky above the sun washed pale. Deepen the camera-ray gradient
# and cloud-band contrast; v12 luminance protection keeps the disc clean.
try:
    _grad12.inputs[1].default_value = hexc('#dd7f3e')   # horizon
    _grad12.inputs[2].default_value = hexc('#5f7fa8')   # upper sky
    _amt12.inputs['To Min'].default_value = 0.22
    _amt12.inputs['To Max'].default_value = 0.52
    _cramp12.color_ramp.elements[0].color = (0.84, 0.88, 0.98, 1)
    _cramp12.color_ramp.elements[1].color = (1.12, 1.04, 0.94, 1)
    _hmix6.inputs[1].default_value = hexc('#e58a45')
    _hmix6.inputs[2].default_value = hexc('#aebfd2')
    print('e17: sunset sky gradient/cloud richness up (disc protected)')
except Exception as _e:
    print('e17 WARN sky richness failed:', _e)

# ================= 4. CHARACTER CARD READ ================================
# v16 card saturation 0.80 muted costumes correctly but batch sat fell
# under corpus. 0.83 restores a little costume/shoe read; faces are
# near-neutral so luminance is held.
_orig17_card_mat = card_mat

def card_mat(i):
    m = _orig17_card_mat(i)
    try:
        for _node in m.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = 0.83
    except Exception as _e:
        print('e17 WARN card saturation failed:', _e)
    return m

# ================= 5. GRADE TO CLUSTER ===================================
_orig17_apply = apply_shot_light

def apply_shot_light(sid):
    """v16 rig + hook cooling + final sunset warmth/sat nudge."""
    _orig17_apply(sid)
    try:
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.68
            _SKY_HS['sunset'].inputs['Value'].default_value = 1.0
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.50
            _SKY_HS['day'].inputs['Value'].default_value = 1.0
        if 'hs' in _GRADE7:
            _hs17 = {
                'hook': (1.53, 1.065),   # sat up, val held
                'wide': (1.53, 1.065),
                'heat': (1.45, 1.045),
                'hero': (1.52, 1.045),
                'cheer': (1.44, 1.065),
            }.get(sid)
            if _hs17:
                _GRADE7['hs'].inputs['Saturation'].default_value = _hs17[0]
                _GRADE7['hs'].inputs['Value'].default_value = _hs17[1]
        if _CB10 is not None:
            if sid == 'hook':       # +0.111 -> bright-day ~+0.06
                _CB10.inputs[8].default_value = (0.938, 1.0, 1.052, 1.0)
                _CB10.inputs[6].default_value = (0.968, 1.0, 1.034, 1.0)
                _CB10.inputs[4].default_value = (0.988, 1.0, 1.032, 1.0)
                fill.data.color = (0.96, 0.99, 1.0)
            elif sid == 'wide':     # +0.054 already on cluster; hold
                _CB10.inputs[8].default_value = (0.955, 1.0, 1.040, 1.0)
                _CB10.inputs[6].default_value = (0.975, 1.0, 1.025, 1.0)
                _CB10.inputs[4].default_value = (0.992, 1.0, 1.028, 1.0)
            elif sid == 'heat':     # +0.211 at cluster; tiny cool settle
                _CB10.inputs[8].default_value = (0.982, 1.0, 1.012, 1.0)
                _CB10.inputs[6].default_value = (0.992, 1.0, 1.008, 1.0)
                _CB10.inputs[4].default_value = (1.0, 1.0, 1.0, 1.0)
            elif sid == 'hero':     # +0.180 -> ~+0.20, disc kept
                _CB10.inputs[8].default_value = (1.068, 1.0, 0.942, 1.0)
                _CB10.inputs[6].default_value = (0.990, 1.0, 1.010, 1.0)
                _CB10.inputs[4].default_value = (1.004, 1.0, 0.996, 1.0)
                fill.data.color = (1.0, 0.74, 0.50)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 38.0
            elif sid == 'cheer':    # +0.166 -> ~+0.20, under mustard
                _CB10.inputs[8].default_value = (1.095, 1.0, 0.925, 1.0)
                _CB10.inputs[6].default_value = (0.990, 1.0, 1.010, 1.0)
                _CB10.inputs[4].default_value = (1.008, 1.0, 0.992, 1.0)
                fill.data.color = (1.0, 0.68, 0.44)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 48.0
    except Exception as _e:
        print('e17 WARN grade-to-cluster failed:', _e)

print('e17 DONE: grade to cluster, richer sky, scatter/detail polish')
sys.stdout.flush()

# Own-kit part e_cards_cam_v18: WORLD CEILING PUSH.
# v17 measured: sat 0.456/val 0.594 (corpus 0.457/0.582), hook +0.056,
# hero +0.194, cheer +0.178 (warm cluster ~+0.20). Biggest gap = world
# clean-diorama ceiling: pale sky above sun, toy-like foreground scatter
# at close crop, stylised facades. This part carries:
#  1. deeper sunset zenith + warm horizon band + stronger cloud contrast
#     (v12 sun-disc luminance protection untouched);
#  2. scatter bevels + rotation/scale jitter + wear tint variety +
#     soft contact-shadow discs under foreground props;
#  3. facade relief: window mullions/curtains/sills, grime streaks,
#     fascia sign boards, awning fold ridges;
#  4. cheer warmth tiny nudge toward +0.20 (no mustard); grade else held.
# Occlusion spread lives in web/story.js (positions only, cards same).
# No new assets. Paved plaza, NO grass. Bloom/mist/AgX untouched.

import math as _m18
R18 = random.Random(20261218)
E18_COUNTS = {}

def _bump18(cat, n=1):
    E18_COUNTS[cat] = E18_COUNTS.get(cat, 0) + n

# ================= 1. SCATTER BEVEL / JITTER / WEAR =====================
# v17 blocks still read toy-like at close crop: perfect sharp boxes.
# Bevel modifier (EEVEE-safe) + deterministic jitter breaks perfection.
_wear18 = [
    mat_pbr_tint('stone_tiles', '#7c6f5e', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#6f6355', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#8a7a66', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#7a6a58', uv_scale=1.0),
]
_bevel18 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if _n.startswith(('v12_pebble', 'v12_cobble_patch', 'v12_tile_shard',
                      'v17_repair_slab', 'v17_news_bundle')):
        try:
            _mod = _o.modifiers.new('v18_bevel', 'BEVEL')
            _mod.width = 0.012
            _mod.segments = 2
            _mod.limit_method = 'ANGLE'
        except Exception:
            pass
        _o.rotation_euler[1] += R18.uniform(-0.14, 0.14)
        _o.rotation_euler[0] += R18.uniform(-0.03, 0.03)
        _o.rotation_euler[2] += R18.uniform(-0.03, 0.03)
        _js = R18.uniform(0.86, 1.1)
        _o.scale = (_o.scale[0] * _js, _o.scale[1] * R18.uniform(0.8, 1.0),
                    _o.scale[2] * R18.uniform(0.86, 1.1))
        if _n.startswith(('v12_pebble', 'v12_cobble_patch',
                          'v17_repair_slab')) and _i % 2 == 0:
            _set_mat12(_o, _wear18[_i % len(_wear18)])
        _bevel18 += 1
print('e18: scatter bevelled/jittered/worn', _bevel18)

# Soft contact-shadow discs ground the foreground props (fake AO).
_shadow18 = mat_fade('#241c14')
set_alpha(_shadow18, 0.34)
_grime18 = mat_fade('#3a3128')
set_alpha(_grime18, 0.30)
for _sx, _sz, _sr in ((-4.95, 5.85, 0.62), (5.05, 4.9, 0.55),
                      (-4.25, 4.65, 0.34), (4.8, 3.7, 0.5),
                      (-5.4, 3.2, 0.8), (5.6, 2.6, 0.8),
                      (-3.6, 6.4, 0.7), (3.9, 6.2, 0.7)):
    _o = _cyl12('v18_contact_shadow', _sr, _sr, 0.008, _shadow18,
                (_sx, 0.006, _sz), seg=20, share='v18_contact_shadow')
    _o.scale = (1.0, 1.0, 0.72)
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump18('contact_shadow')
print('e18: contact shadows', E18_COUNTS.get('contact_shadow', 0))

# ================= 2. FACADE RELIEF =====================================
# Row facades: front plane FRONT_Z=-11.5, buildings b_xs/b_ws/b_hs.
_dark18 = mat_toon('#33291f', 0.85)
_cream18 = mat_toon('#e6d9bc', 0.92)
_curtain18 = [mat_toon(c, 0.94) for c in
              ('#cbb894', '#b8a888', '#9a8a76', '#c4b096')]
_fascia18 = [mat_toon(c, 0.8) for c in
             ('#6e2f28', '#24443e', '#2c3e5a', '#5a4028', '#4a2c3e',
              '#31543a')]

# Window detail from existing win_glass objects (row buildings only).
_win18 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    _loc = _o.matrix_world.translation
    if abs(_loc.x) > 12.5 or _loc.z > -10.0:
        continue
    _wx, _wy, _wz = _loc.x, _loc.y, _loc.z
    # mullion cross in front of glass
    _box12('v18_win_mullion_v', (0.035, 0.8, 0.02), _dark18,
           (_wx, _wy, _wz + 0.035))
    _box12('v18_win_mullion_h', (0.6, 0.035, 0.02), _dark18,
           (_wx, _wy + 0.08, _wz + 0.035))
    # half curtain, varied side/height
    _side = -1 if _win18 % 2 == 0 else 1
    _plane12('v18_win_curtain', (0.26, R18.uniform(0.5, 0.78)),
             _curtain18[_win18 % len(_curtain18)],
             (_wx + _side * 0.16, _wy + 0.06, _wz + 0.028))
    # stone sill + grime streak below it
    _box12('v18_win_sill', (0.92, 0.07, 0.16),
           _wear18[_win18 % len(_wear18)], (_wx, _wy - 0.55, _wz + 0.05))
    _plane12('v18_grime_streak',
             (R18.uniform(0.18, 0.4), R18.uniform(0.5, 1.1)),
             _grime18, (_wx + R18.uniform(-0.2, 0.2),
                        _wy - R18.uniform(0.85, 1.15), FRONT_Z + 0.03))
    _win18 += 1
    _bump18('window_detail', 5)
print('e18: windows detailed', _win18)

# Fascia sign boards + grime wash at ground floor, per row building.
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    _fw = _bw * R18.uniform(0.62, 0.8)
    _box12('v18_fascia', (_fw, 0.42, 0.07), _fascia18[_i % len(_fascia18)],
           (_bx, 2.78, FRONT_Z + 0.1))
    _box12('v18_fascia_trim', (_fw, 0.05, 0.09), _cream18,
           (_bx, 2.99, FRONT_Z + 0.1))
    _box12('v18_fascia_trim2', (_fw, 0.05, 0.09), _cream18,
           (_bx, 2.57, FRONT_Z + 0.1))
    # letter-blob discs (abstract signage, no fake text)
    for _k in range(6):
        _lx = _bx - _fw / 2 + (_k + 0.5) * _fw / 6
        _cyl12('v18_fascia_letter', 0.085, 0.085, 0.03, _cream18,
               (_lx, 2.78, FRONT_Z + 0.15), (P2, 0, 0), seg=12)
    _plane12('v18_grime_wash', (_bw * 0.96, R18.uniform(0.5, 0.9)),
             _grime18, (_bx, R18.uniform(0.3, 0.5), FRONT_Z + 0.025))
    _bump18('fascia_sign', 10)
print('e18: fascia signs + grime wash done')

# Awning fold ridges: thin ribs across each existing awning slope.
_fold18 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('v12_awning'):
        continue
    if 'stripe' in _o.name or 'valance' in _o.name or 'rod' in _o.name:
        continue
    _loc = _o.matrix_world.translation
    _aw = max(0.6, _o.dimensions.x)
    _ribs = max(5, int(_aw / 0.3))
    for _k in range(_ribs):
        _rx = _loc.x - _aw / 2 + (_k + 0.5) * _aw / _ribs
        _box12('v18_awning_fold', (0.028, 0.035, 1.0), _dark18,
               (_rx, _loc.y + 0.035, _loc.z), (0.42, 0, 0))
        _fold18 += 1
    _bump18('awning_fold', _ribs)
print('e18: awning fold ribs', _fold18)

# ================= 3. DEEPER SUNSET SKY =================================
# v17 zenith still pale/washed above the sun. Deepen zenith, enrich
# horizon band, strengthen cloud contrast; disc protection untouched.
try:
    _grad12.inputs[1].default_value = hexc('#e07a34')   # warm horizon
    _grad12.inputs[2].default_value = hexc('#3e5c88')   # deep zenith
    _amt12.inputs['To Min'].default_value = 0.30
    _amt12.inputs['To Max'].default_value = 0.62
    _cramp12.color_ramp.elements[0].color = (0.76, 0.83, 0.99, 1)
    _cramp12.color_ramp.elements[1].color = (1.17, 1.05, 0.91, 1)
    _hmix6.inputs[1].default_value = hexc('#dd7f3e')
    _hmix6.inputs[2].default_value = hexc('#87a3c0')
    print('e18: deeper zenith + warm horizon (disc protected)')
except Exception as _e:
    print('e18 WARN sky deepen failed:', _e)

# ================= 4. CHEER WARMTH NUDGE ================================
_orig18_apply = apply_shot_light

def apply_shot_light(sid):
    """v17 rig + cheer +0.178 -> ~+0.20 only; all else held."""
    _orig18_apply(sid)
    try:
        if sid == 'cheer' and _CB10 is not None:
            _CB10.inputs[8].default_value = (1.112, 1.0, 0.912, 1.0)
            fill.data.color = (1.0, 0.66, 0.42)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 52.0
    except Exception as _e:
        print('e18 WARN cheer nudge failed:', _e)

print('e18 DONE: world ceiling push', E18_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v19: WORLD CEILING PUSH 2.
# v18 measured: sat 0.457/val 0.594 (corpus 0.457/0.582 exact), hook
# +0.052, hero +0.198, cheer +0.181/sat 0.519 (warm cluster ~+0.20,
# sat 0.470). Biggest gap still world clean-diorama ceiling:
#  1. zenith above sun soft pink-grey (HDRI glow dominates) -> deepen
#     blue zenith + cloud contrast, warm horizon held, disc protected;
#  2. foreground cream blocks clean/toy at close crop -> stained PBR
#     tints, chipped edges, varied tones, grounding shadows;
#  3. facades denser but stylised -> glass reflection variation,
#     curtain variety, AC units/pipes/wires, real signage text,
#     balcony clutter;
#  4. cheer warm slightly + desaturate a touch; grade else exact.
# No new assets (signage = Blender FONT objects). Character type,
# 6 shots, push-in, captions, paved plaza NO grass, bloom, AgX held.

import math as _m19
R19 = random.Random(20261219)
E19_COUNTS = {}

def _bump19(cat, n=1):
    E19_COUNTS[cat] = E19_COUNTS.get(cat, 0) + n

# ================= 1. DEEPER BLUE ZENITH ================================
# v18 zenith #3e5c88 at mix 0.62 still washed pink-grey by HDRI glow.
# Push zenith colour + mix amount + elevation reach + cloud contrast.
# v12 luminance mask still protects the sun disc; horizon band held.
try:
    _grad12.inputs[1].default_value = hexc('#e8843a')   # warm horizon held
    _grad12.inputs[2].default_value = hexc('#24406e')   # deep blue zenith
    _amt12.inputs['To Min'].default_value = 0.38
    _amt12.inputs['To Max'].default_value = 0.92
    _elev12.inputs['From Max'].default_value = 0.42    # blue reached sooner
    _cramp12.color_ramp.elements[0].color = (0.62, 0.72, 0.95, 1)
    _cramp12.color_ramp.elements[1].color = (1.24, 1.08, 0.90, 1)
    _cnoise12.inputs['Scale'].default_value = 2.1
    _cnoise12.inputs['Detail'].default_value = 4.0
    _hmix6.inputs[1].default_value = hexc('#e07a34')    # warm horizon held
    _hmix6.inputs[2].default_value = hexc('#6d8cb2')    # bluer upper haze
    print('e19: deep blue zenith + cloud contrast (disc protected)')
except Exception as _e:
    print('e19 WARN zenith deepen failed:', _e)

# ================= 2. FOREGROUND BLOCKS: STAIN / CHIP / GROUND ==========
_stain19 = [
    mat_pbr_tint('stone_tiles', '#6e6050', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#5f554a', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#7d6c56', uv_scale=1.0),
    mat_pbr_tint('brick_wall_02', '#7a5c4c', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#6a5f52', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#65584a', uv_scale=1.0),
]
_paper19 = [mat_toon(c, 0.95) for c in
            ('#c9b48e', '#bfa87f', '#d3bf9c', '#b39a72')]
_chip19 = mat_toon('#4a4036', 0.95)
_stainplane19 = mat_fade('#38302a')
set_alpha(_stainplane19, 0.32)
_shadow19 = mat_fade('#241c14')
set_alpha(_shadow19, 0.36)

_blocks19 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if not _n.startswith(('v12_cobble_patch', 'v17_repair_slab',
                          'v12_tile_shard', 'v12_pebble',
                          'v17_news_bundle', 'v12_curb_stone',
                          'brick', 'v12_barrow_brick')):
        continue
    _loc = _o.matrix_world.translation
    # varied stained tones on every block (was near-uniform cream)
    if _n.startswith('v17_news_bundle'):
        _set_mat12(_o, _paper19[_i % len(_paper19)])
    elif _n.startswith('v12_curb_stone') or _i % 3 != 2:
        _set_mat12(_o, _stain19[_i % len(_stain19)])
    # stronger bevel = worn, not machined, edges
    for _mod in _o.modifiers:
        if _mod.name == 'v18_bevel':
            _mod.width = 0.02
    # sink slightly into the plaza so blocks sit, not float
    _o.location.y *= 0.9
    _dx, _dy, _dz = _o.dimensions
    if _dx > 0.18 and _dz > 0.1 and _i % 2 == 0:
        # chipped corner: small dark wedge biting one top edge
        _sx = 1 if _i % 2 == 0 else -1
        _box12('v19_chip', (R19.uniform(0.05, 0.1), 0.025,
                            R19.uniform(0.04, 0.08)), _chip19,
               (_loc.x + _sx * _dx * 0.42, _loc.y + _dy * 0.5,
                _loc.z + R19.uniform(-0.3, 0.3) * _dz),
               (0, R19.uniform(0, 3.14), R19.uniform(-0.2, 0.2)))
        _bump19('chip')
        # stain blotch on the top face
        _plane12('v19_block_stain',
                 (_dx * R19.uniform(0.4, 0.7), _dz * R19.uniform(0.4, 0.7)),
                 _stainplane19,
                 (_loc.x + R19.uniform(-0.15, 0.15) * _dx,
                  _loc.y + _dy * 0.52, _loc.z),
                 (P2, 0, R19.uniform(0, 3.14)))
        _bump19('block_stain')
        # grounding contact shadow, slightly larger than the block
        _sh = _cyl12('v19_block_shadow', 0.5, 0.5, 0.008, _shadow19,
                     (_loc.x, 0.007, _loc.z), seg=18,
                     share='v19_block_shadow')
        _sh.scale = (_dx * 1.25, 1.0, _dz * 1.25)
        try:
            _sh.visible_shadow = False
        except Exception:
            pass
        _bump19('block_shadow')
    _blocks19 += 1
print('e19: foreground blocks stained/chipped/grounded', _blocks19,
      E19_COUNTS)

# ================= 3. FACADES: PHOTOREAL DENSITY CUES ===================
_dark19 = mat_toon('#33291f', 0.85)
_cream19 = mat_toon('#e6d9bc', 0.92)
_metal19 = mat_pbr_tint('metal_plate', '#8a8d90', uv_scale=1.0,
                        metallic=0.3, rough_mul=0.9)
_metal19b = mat_pbr_tint('rusty_painted_metal', '#9a8f82', uv_scale=1.0,
                         metallic=0.2)
_pipe19 = mat_pbr_tint('metal_plate', '#5c564e', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_curtain19 = [mat_toon(c, 0.94) for c in
              ('#d8c8a8', '#a8b4bc', '#c4a0a0', '#98a888', '#e0d4bc',
               '#b09878')]
# glass reflection overlays: sky / warm / dark variants, varied alpha
_glass19 = []
for _c, _a in (('#a8c4dc', 0.30), ('#e8c498', 0.26), ('#5c6c7c', 0.34),
               ('#c8d8e4', 0.20), ('#8a9cae', 0.28)):
    _gm = mat_fade(_c)
    set_alpha(_gm, _a)
    _glass19.append(_gm)
_sheen19 = mat_fade('#ffffff')
set_alpha(_sheen19, 0.13)
_grime19 = mat_fade('#3a3128')
set_alpha(_grime19, 0.30)

_win19 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    # matrix_world is stale during build (no depsgraph update) -- v18's
    # window loop matched 0 for this reason. Compute world pos from the
    # parent chain manually; row buildings sit at z=-13, rot_y=0.
    _par = _o.parent
    if _par is None or abs(_par.location.z + 13.0) > 0.01:
        continue
    if abs(_par.rotation_euler.y) > 0.01:
        continue
    _wx = _par.location.x + _o.location.x
    _wy = _o.location.y
    _wz = _par.location.z + _o.location.z
    if abs(_wx) > 12.5:
        continue
    # glass reflection variation (behind v18 mullions at +0.035)
    _plane12('v19_glass_refl', (0.56, 0.76),
             _glass19[_win19 % len(_glass19)], (_wx, _wy, _wz + 0.02))
    if _win19 % 3 == 0:  # diagonal sky sheen streak
        _plane12('v19_glass_sheen', (0.16, 0.85), _sheen19,
                 (_wx + R19.uniform(-0.12, 0.12), _wy, _wz + 0.024),
                 (0, 0, 0.5))
    # curtain variety: second curtain / valance / blind slats
    _mode = _win19 % 4
    if _mode == 0:
        _side = 1 if _win19 % 8 == 0 else -1
        _plane12('v19_curtain2', (0.24, R19.uniform(0.45, 0.75)),
                 _curtain19[_win19 % len(_curtain19)],
                 (_wx + _side * 0.17, _wy + 0.05, _wz + 0.03))
    elif _mode == 1:
        _plane12('v19_valance', (0.58, 0.16),
                 _curtain19[(_win19 + 2) % len(_curtain19)],
                 (_wx, _wy + 0.31, _wz + 0.03))
    elif _mode == 2:
        for _k in range(4):
            _box12('v19_blind_slat', (0.54, 0.03, 0.015), _cream19,
                   (_wx, _wy + 0.3 - _k * 0.09, _wz + 0.03), (0.35, 0, 0))
    # AC unit under ~1/3 of windows: box + fan + grille + drip streak
    if _win19 % 3 == 1:
        _ax = _wx + (0.42 if _win19 % 2 == 0 else -0.42)
        _ay = _wy - 0.95
        _box12('v19_ac_unit', (0.56, 0.42, 0.26),
               _metal19 if _win19 % 2 == 0 else _metal19b,
               (_ax, _ay, FRONT_Z + 0.2))
        _cyl12('v19_ac_fan', 0.13, 0.13, 0.03, _dark19,
               (_ax - 0.12, _ay, FRONT_Z + 0.34), (P2, 0, 0), seg=16)
        for _k in range(3):
            _box12('v19_ac_grille', (0.2, 0.025, 0.02), _dark19,
                   (_ax + 0.14, _ay + 0.1 - _k * 0.1, FRONT_Z + 0.34))
        _box12('v19_ac_bracket', (0.5, 0.04, 0.3), _pipe19,
               (_ax, _ay - 0.24, FRONT_Z + 0.16))
        _plane12('v19_ac_drip', (0.16, R19.uniform(0.5, 0.9)), _grime19,
                 (_ax, _ay - R19.uniform(0.55, 0.8), FRONT_Z + 0.035))
        _bump19('ac_unit', 7)
    # Juliet railing + balcony clutter on some upper windows
    if _win19 % 4 == 3 and _wy > 3.0:
        _ry = _wy - 0.52
        _box12('v19_juliet_rail', (0.95, 0.035, 0.035), _dark19,
               (_wx, _ry + 0.42, FRONT_Z + 0.3))
        for _k in range(6):
            _box12('v19_juliet_bar', (0.025, 0.42, 0.025), _dark19,
                   (_wx - 0.42 + _k * 0.17, _ry + 0.21, FRONT_Z + 0.3))
        _clut = _win19 % 3
        if _clut == 0:  # terracotta pot + plant blob on the sill
            _cyl12('v19_balc_pot', 0.09, 0.07, 0.14,
                   mat_toon('#96644a', 0.94),
                   (_wx - 0.28, _ry + 0.07, FRONT_Z + 0.22), seg=10)
            _sphere12('v19_balc_plant', 0.11, mat_toon('#4a6e3a', 0.95),
                      (_wx - 0.28, _ry + 0.2, FRONT_Z + 0.22),
                      scale=(1.1, 0.8, 1.0))
        elif _clut == 1:  # laundry cloth over the rail
            _plane12('v19_balc_laundry', (0.34, 0.4),
                     _curtain19[(_win19 + 1) % len(_curtain19)],
                     (_wx + 0.2, _ry + 0.24, FRONT_Z + 0.32),
                     (0.12, 0, R19.uniform(-0.06, 0.06)))
        else:  # crate + bottle cluster
            _box12('v19_balc_crate', (0.3, 0.2, 0.22),
                   mat_pbr_tint('brown_planks_03', '#7d5f43',
                                uv_scale=1.0),
                   (_wx + 0.26, _ry + 0.1, FRONT_Z + 0.2))
            _cyl12('v19_balc_bottle', 0.035, 0.035, 0.2,
                   mat_toon('#3a5a44', 0.4),
                   (_wx + 0.2, _ry + 0.3, FRONT_Z + 0.2), seg=8)
        _bump19('balcony_clutter', 9)
    _win19 += 1
    _bump19('window_density', 2)
print('e19: windows densified', _win19)

# Pipes + junction boxes per row building, sagging wires across facades.
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    _px = _bx + R19.uniform(-0.35, 0.35) * _bw
    _cyl12('v19_pipe', 0.045, 0.045, _bh * 0.92, _pipe19,
           (_px, _bh * 0.46, FRONT_Z + 0.09), seg=10)
    for _k in range(3):  # pipe clamps
        _cyl12('v19_pipe_clamp', 0.058, 0.058, 0.05, _dark19,
               (_px, 1.2 + _k * _bh * 0.3, FRONT_Z + 0.09), seg=10)
    _box12('v19_junction', (0.22, 0.3, 0.1), _metal19b,
           (_px + 0.2, R19.uniform(2.2, 3.2), FRONT_Z + 0.08))
    _beam12((_px, _bh * 0.9, FRONT_Z + 0.09),
            (_bx - _bw / 2, _bh * 0.9 + 0.15, FRONT_Z + 0.09),
            0.035, _pipe19, name='v19_conduit')
    _bump19('pipe_run', 6)
for _span in range(4):
    _x0 = -11 + _span * 6.2 + R19.uniform(-0.5, 0.5)
    _x1 = _x0 + R19.uniform(4.5, 6.0)
    _wy = R19.uniform(4.6, 6.4)
    _sag = R19.uniform(0.35, 0.6)
    _prev = None
    for _k in range(9):
        _t = _k / 8
        _pt = (_x0 + (_x1 - _x0) * _t,
               _wy - _sag * 4 * _t * (1 - _t), FRONT_Z + 0.45)
        if _prev is not None:
            _beam12(_prev, _pt, 0.014, _dark19, name='v19_wire')
        _prev = _pt
    _bump19('wire_span', 8)
print('e19: pipes/wires done', E19_COUNTS)

# Real signage text on the v18 fascia boards (FONT objects, no assets).
for _o in list(S.objects):
    if _o.type == 'MESH' and _o.name.startswith('v18_fascia_letter'):
        _o.hide_render = True
_sign19 = ('CAFE', 'TABAC', 'PAPIER', 'MARCHE', 'VINS', 'BAR')
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    try:
        _cu = bpy.data.curves.new('v19_sign_' + _sign19[_i], 'FONT')
        _cu.body = _sign19[_i]
        _cu.size = 0.4
        _cu.align_x = 'CENTER'
        _cu.align_y = 'CENTER'
        _cu.extrude = 0.012
        _cu.space_character = 1.25
        _so = bpy.data.objects.new('v19_sign_text', _cu)
        S.collection.objects.link(_so)
        _so.location = (_bx, 2.78, FRONT_Z + 0.16)
        _so.data.materials.append(_cream19)
        _bump19('sign_text')
    except Exception as _e:
        print('e19 WARN sign text failed:', _e)
print('e19: signage text done', E19_COUNTS.get('sign_text', 0))

# ================= 4. CHEER WARM + DESAT, HERO HOLD =====================
# Cheer +0.181/sat 0.519 -> ~+0.20/~0.49. Hero tiny warmth hold
# against the bluer zenith. All other segments untouched (exact).
_orig19_apply = apply_shot_light

def apply_shot_light(sid):
    """v18 rig + cheer warm/desat + hero zenith-cooling hold."""
    _orig19_apply(sid)
    try:
        if sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.37
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.16, 1.0, 0.87, 1.0)
            fill.data.color = (1.0, 0.63, 0.38)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 56.0
        elif sid == 'hero' and _CB10 is not None:
            _CB10.inputs[8].default_value = (1.076, 1.0, 0.938, 1.0)
    except Exception as _e:
        print('e19 WARN cheer/hero grade failed:', _e)

print('e19 DONE: world ceiling push 2', E19_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v20: FINAL POLISH (diminishing returns).
# v19 measured: batch sat 0.460/val 0.591, hook +0.051, hero +0.200
# (all on the 50K bar), cheer sat 0.514 vs warm-cluster 0.470 with
# warmth +0.193 held. Named flaws only:
#  1. bottom-edge curb slabs read navy/teal toy-like: the PBR tint
#     multiply over the dark blue-grey stone_tiles diffuse collapses
#     to flat navy at close crop. Replace with procedural weathered
#     stone (object-space noise -> warm ramp + bump), varied tones,
#     chipped edges, crack lines, contact-shadow grounding;
#  2. cheer-only desaturation toward 0.470, warmth held ~+0.19;
#  3. character card contact shadows (hand/foot/expression/costume
#     polish lives in web/toon.js + web/story.js, cards re-exported);
#  4. facade detail where hero/cheer cameras actually look: hanging
#     CAFE/HOTEL boards above the tree line, larger AC units beside
#     upper windows, flower boxes under clear upper windows.
# No new assets. 6 shots, push-in, captions, paved plaza NO grass,
# sun disc, bloom, AgX Medium High Contrast all held.

import math as _m20
R20 = random.Random(20261220)
E20_COUNTS = {}

def _bump20(cat, n=1):
    E20_COUNTS[cat] = E20_COUNTS.get(cat, 0) + n

# ================= 1. WEATHERED STONE (procedural, warm) ===============
def _stone20(name, dark, mid, light, scale, off):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = off
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 5.0
    nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.85
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hexc(dark)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = hexc(light)
    e_mid = ramp.color_ramp.elements.new(0.48)
    e_mid.color = hexc(mid)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs[0])
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.94
    try:
        b.inputs['Specular IOR Level'].default_value = 0.08
    except Exception:
        pass
    return m

_STONE20 = [
    _stone20('v20_stone_a', '#5d5042', '#8a7860', '#a89478', 1.0, (0, 0, 0)),
    _stone20('v20_stone_b', '#66584a', '#97836a', '#b3a184', 1.35, (3.1, 1.7, 0.4)),
    _stone20('v20_stone_c', '#574a3e', '#7d6c58', '#a89478', 0.8, (7.3, 2.9, 1.1)),
    _stone20('v20_stone_d', '#6b5b4b', '#9c8870', '#b8a88e', 1.6, (1.9, 5.2, 2.3)),
    _stone20('v20_stone_e', '#60544a', '#8f7d68', '#b8a88e', 1.15, (5.7, 0.8, 4.1)),
    _stone20('v20_stone_f', '#53463c', '#776552', '#a08a6e', 0.65, (2.6, 8.4, 0.9)),
]
_chip20 = mat_toon('#a89478', 0.95)
_crack20 = mat_toon('#55463a', 0.95)
_shadow20 = mat_fade('#241c14')
set_alpha(_shadow20, 0.34)

def _dims20(o):
    try:
        xs = [c[0] for c in o.bound_box]
        ys = [c[1] for c in o.bound_box]
        zs = [c[2] for c in o.bound_box]
        return ((max(xs) - min(xs)) * abs(o.scale[0]),
                (max(ys) - min(ys)) * abs(o.scale[1]),
                (max(zs) - min(zs)) * abs(o.scale[2]))
    except Exception:
        return tuple(o.dimensions)

_curbs20 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if not _n.startswith(('v12_curb_stone', 'v17_repair_slab',
                          'v12_cobble_patch', 'v12_pebble')):
        continue
    _set_mat12(_o, _STONE20[_i % len(_STONE20)])
    _bump20('restained')
    if not _n.startswith('v12_curb_stone'):
        continue
    # worn edges + sit into the plaza, not on it
    _has_bevel = False
    for _mod in _o.modifiers:
        if _mod.name == 'v18_bevel':
            _mod.width = 0.028
            _has_bevel = True
    if not _has_bevel:
        try:
            _mod = _o.modifiers.new('v20_bevel', 'BEVEL')
            _mod.width = 0.028
            _mod.segments = 2
            _mod.limit_method = 'ANGLE'
        except Exception:
            pass
    _o.location.y *= 0.82
    _o.rotation_euler[2] += R20.uniform(-0.012, 0.012)
    _dx, _dy, _dz = _dims20(_o)
    _lx, _ly, _lz = _o.location.x, _o.location.y, _o.location.z
    _top = _ly + _dy * 0.5
    # chipped corner: pale worn wedge biting one top edge
    _sx = 1 if _i % 2 == 0 else -1
    _box12('v20_curb_chip', (R20.uniform(0.05, 0.09), 0.022,
                             R20.uniform(0.04, 0.07)), _chip20,
           (_lx + _sx * _dx * 0.4, _top - 0.004,
            _lz + R20.uniform(-0.3, 0.3) * _dz),
           (0, R20.uniform(0, 3.14), R20.uniform(-0.25, 0.25)))
    _bump20('curb_chip')
    # hairline crack across the top face
    _box12('v20_curb_crack', (_dx * R20.uniform(0.35, 0.6), 0.005, 0.009),
           _crack20, (_lx + R20.uniform(-0.1, 0.1) * _dx, _top + 0.002, _lz),
           (0, R20.uniform(-0.5, 0.5), 0))
    _bump20('curb_crack')
    # grounding contact shadow, slightly larger than the slab
    _sh = _box12('v20_curb_shadow', (_dx * 1.08, 0.006, _dz * 1.5),
                 _shadow20, (_lx, 0.006, _lz + 0.03))
    try:
        _sh.visible_shadow = False
    except Exception:
        pass
    _bump20('curb_shadow')
    _curbs20 += 1
print('e20: curb slabs weathered/chipped/grounded', _curbs20, E20_COUNTS)

# ================= 2. CHARACTER CARD CONTACT SHADOWS ===================
# Soft elliptical AO under each actor mark so cards sit on the plaza
# (feet read grounded in MS; jump beats keep the shadow = height cue).
_card_shadow20 = mat_fade('#2a1e14')
set_alpha(_card_shadow20, 0.38)
_card_core20 = mat_fade('#241a10')
set_alpha(_card_core20, 0.30)
for _ax, _az, _ar in ((0.78, 2.55, 0.46), (-1.24, 3.05, 0.44),
                      (1.6, 3.05, 0.44), (0.2, 4.25, 0.4)):
    _o = _cyl12('v20_card_shadow', 0.5, 0.5, 0.008, _card_shadow20,
                (_ax + 0.09, 0.009, _az + 0.06), seg=24,
                share='v20_card_shadow')
    _o.scale = (_ar * 2, 1.0, _ar * 0.85)
    _o.rotation_euler[1] = -0.35
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _o = _cyl12('v20_card_shadow_core', 0.5, 0.5, 0.008, _card_core20,
                (_ax + 0.03, 0.012, _az + 0.02), seg=24,
                share='v20_card_shadow_core')
    _o.scale = (_ar * 1.25, 1.0, _ar * 0.5)
    _o.rotation_euler[1] = -0.35
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump20('card_shadow', 2)
print('e20: card contact shadows', E20_COUNTS.get('card_shadow', 0))

# ================= 3. FACADE DETAIL IN CAMERA SIGHTLINES ===============
_dark20 = mat_toon('#33291f', 0.85)
_cream20 = mat_toon('#e6d9bc', 0.92)
_metal20 = mat_pbr_tint('metal_plate', '#96938c', uv_scale=1.0,
                        metallic=0.3, rough_mul=0.9)
_metal20b = mat_pbr_tint('rusty_painted_metal', '#a3988a', uv_scale=1.0,
                         metallic=0.2)
_pipe20 = mat_pbr_tint('metal_plate', '#5c564e', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_grime20 = mat_fade('#3a3128')
set_alpha(_grime20, 0.3)

# Hanging sign boards above the tree line, offset off the facade so
# hero (right board) and cheer (left board) cameras both read text.
for _word, _bx, _board in (('CAFE', -3.4, '#24443e'),
                           ('HOTEL', 6.4, '#6e2f28')):
    _bz = FRONT_Z + 0.62
    _box12('v20_hang_sign', (1.7, 0.46, 0.07), mat_toon(_board, 0.82),
           (_bx, 4.35, _bz))
    _box12('v20_hang_sign_trim', (1.7, 0.045, 0.09), _cream20,
           (_bx, 4.59, _bz))
    _box12('v20_hang_sign_trim2', (1.7, 0.045, 0.09), _cream20,
           (_bx, 4.11, _bz))
    for _sx in (-1, 1):
        _beam12((_bx + _sx * 0.7, 4.75, FRONT_Z + 0.05),
                (_bx + _sx * 0.7, 4.58, _bz), 0.03, _dark20,
                name='v20_sign_bracket')
        _cyl12('v20_sign_chain', 0.016, 0.016, 0.2, _dark20,
               (_bx + _sx * 0.7, 4.65, _bz), seg=8)
    try:
        _cu = bpy.data.curves.new('v20_sign_' + _word, 'FONT')
        _cu.body = _word
        _cu.size = 0.34
        _cu.align_x = 'CENTER'
        _cu.align_y = 'CENTER'
        _cu.extrude = 0.012
        _cu.space_character = 1.3
        _so = bpy.data.objects.new('v20_sign_text', _cu)
        S.collection.objects.link(_so)
        _so.parent = ST  # Y-up set coords; unparented = under the floor
        _so.location = (_bx, 4.35, _bz + 0.055)
        _so.data.materials.append(_cream20)
    except Exception as _e:
        print('e20 WARN hang sign text failed:', _e)
    _bump20('hang_sign', 7)

# Larger AC units beside upper windows in clear sightline gaps
# (v19 units sat under windows behind trees/actors/signage).
for _k, (_ax, _ay) in enumerate(((-4.62, 3.55), (-8.57, 3.55),
                                 (-0.22, 5.45), (3.22, 5.45),
                                 (7.62, 3.55), (10.9, 3.55))):
    _box12('v20_ac_unit', (0.62, 0.46, 0.3),
           _metal20 if _k % 2 == 0 else _metal20b,
           (_ax, _ay, FRONT_Z + 0.22))
    _cyl12('v20_ac_fan', 0.15, 0.15, 0.03, _dark20,
           (_ax - 0.14, _ay, FRONT_Z + 0.38), (P2, 0, 0), seg=18)
    _cyl12('v20_ac_fan_hub', 0.045, 0.045, 0.04, _pipe20,
           (_ax - 0.14, _ay, FRONT_Z + 0.39), (P2, 0, 0), seg=10)
    for _j in range(3):
        _box12('v20_ac_grille', (0.22, 0.028, 0.02), _dark20,
               (_ax + 0.16, _ay + 0.11 - _j * 0.11, FRONT_Z + 0.38))
    _box12('v20_ac_bracket', (0.56, 0.045, 0.34), _pipe20,
           (_ax, _ay - 0.26, FRONT_Z + 0.18))
    _plane12('v20_ac_drip', (0.18, R20.uniform(0.6, 1.0)), _grime20,
             (_ax, _ay - R20.uniform(0.65, 0.9), FRONT_Z + 0.035))
    _bump20('ac_visible', 7)

# Flower boxes under clear upper windows (hero/cheer upper frame).
_terra20 = mat_toon('#96644a', 0.94)
_leaf20 = mat_toon('#4a6e3a', 0.95)
_flower20 = [mat_toon(c, 0.85) for c in
             ('#c25a6a', '#e0b04a', '#e8dcc0', '#a83a4a')]
for _wx in (-4.0, -2.0, 5.0, 7.0):
    _box12('v20_flower_box', (0.92, 0.18, 0.26), _terra20,
           (_wx, 3.16, FRONT_Z + 0.3))
    for _j in range(5):
        _fx = _wx - 0.34 + _j * 0.17
        _sphere12('v20_flower_leaf', 0.085, _leaf20,
                  (_fx, 3.3, FRONT_Z + 0.3), scale=(1.1, 0.75, 1.0))
        _sphere12('v20_flower', 0.045, _flower20[(_j + int(_wx)) % 4],
                  (_fx + 0.04, 3.38, FRONT_Z + 0.34))
    _bump20('flower_box', 11)
for _o in list(S.objects):
    if _o.name.startswith('v19_sign_text') and _o.parent is None:
        _o.parent = ST
        _bump20('v19_text_reparented')
print('e20: facade sightline detail', E20_COUNTS)

# ================= 4. CHEER DESAT ONLY, WARMTH HELD ====================
# v19 cheer sat 0.514 (node 1.37) -> node 1.27 scales to ~0.476,
# near warm-cluster 0.470. Desat alone would cool warmth +0.193 by
# the same ratio, so gain R-B widens slightly (1.16/0.87 -> 1.19/0.85)
# and fill/bounce warm a touch. Hero/hook/everything else untouched.
_orig20_apply = apply_shot_light

def apply_shot_light(sid):
    """v19 rig + cheer-only desaturation, warmth held."""
    _orig20_apply(sid)
    try:
        if sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.21
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.205, 1.0, 0.84, 1.0)
            fill.data.color = (1.0, 0.62, 0.37)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 58.0
    except Exception as _e:
        print('e20 WARN cheer desat failed:', _e)

print('e20 DONE: final polish', E20_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v21: POLISH round.
# v20 measured: batch sat 0.448/val 0.595 (corpus 0.457/0.582),
# hook +0.058, hero +0.197, cheer +0.199/sat 0.478 (cluster-exact).
# Named targets only:
#  1. sun-glow centre pale/washed -> richer warm glow falloff in the
#     sunset sky gradient/cloud ramp, sun disc protection untouched;
#  2. HOTEL hanging sign only a fragment (x=6.4, tree + frame edge)
#     -> shift into hero/heat sightline, raised above tree line;
#     CAFE readable, untouched;
#  3. batch sat tiny lift outside cheer (+0.025 grade saturation on
#     hook/wide/heat/hero; cheer exact, untouched);
#  4. character grounding: card contact-shadow core a touch stronger
#     (pose/expression/costume/ink polish lives in web/toon.js +
#     web/story.js, cards re-exported).
# No new assets. 6 shots, push-in, captions, paved plaza NO grass,
# sun disc, bloom, AgX Medium High Contrast all held.

E21_COUNTS = {}

def _bump21(cat, n=1):
    E21_COUNTS[cat] = E21_COUNTS.get(cat, 0) + n

# ================= 1. RICHER WARM SUN-GLOW FALLOFF =====================
# Horizon band + lit-cloud colour deepened toward saturated amber so
# the glow around the disc reads warm instead of washed white-pink.
# Zenith (v19 deep blue) and v12 disc luminance protection held.
try:
    _grad12.inputs[1].default_value = hexc('#f08a3c')   # warm horizon
    _hmix6.inputs[1].default_value = hexc('#e87f36')    # warm haze band
    _cramp12.color_ramp.elements[1].color = (1.30, 1.05, 0.82, 1)
    print('e21: warm sun-glow falloff richer (disc protected)')
except Exception as _e:
    print('e21 WARN sun-glow failed:', _e)

# ================= 2. HOTEL SIGN INTO SIGHTLINE =======================
# v20 HOTEL board at x=6.4/y=4.35: fragment at hero right edge,
# "HO" behind tree in heat. Shift the whole assembly left + up.
_moved21 = 0
for _o in list(S.objects):
    if not _o.name.startswith(('v20_hang_sign', 'v20_sign_')):
        continue
    if _o.location.x < 5.5:
        continue
    _o.location.x -= 1.3
    _o.location.y += 0.35
    _moved21 += 1
    _bump21('hotel_moved')
print('e21: HOTEL sign assembly shifted into sightline', _moved21)

# ================= 3. CARD GROUNDING ==================================
try:
    set_alpha(_card_shadow20, 0.42)
    set_alpha(_card_core20, 0.38)
    print('e21: card contact shadows strengthened')
except Exception as _e:
    print('e21 WARN card shadow failed:', _e)

# ================= 4. SAT LIFT OUTSIDE CHEER ==========================
# Batch sat 0.448 -> corpus 0.457. +0.025 grade saturation on every
# segment except cheer (0.478/+0.199 cluster-exact, do not touch).
# v17 wrapper sets per-segment values each call, so += is exact.
_orig21_apply = apply_shot_light

def apply_shot_light(sid):
    """v20 rig + tiny saturation lift outside cheer."""
    _orig21_apply(sid)
    try:
        if sid != 'cheer' and 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.025
    except Exception as _e:
        print('e21 WARN sat lift failed:', _e)

print('e21 DONE: polish', E21_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v22: POLISH round.
# v21 measured: batch sat 0.452/val 0.594 (corpus 0.457/0.582),
# hook +0.061, hero +0.199, cheer +0.201/sat 0.480. Grade is held:
# this part makes NO grade/light/sky change.
# World targets only:
#  1. facade density in hero/cheer/hook sightlines: shutters, lanterns,
#     hanging planters, poster/menu boards, drainpipe offsets;
#  2. foliage realism: broken canopy-edge leaf cards in three tones
#     (deep shade / mid / sunlit) over the uniform bright shells;
#  3. plaza surface variation: large soft wear tonal patches, expansion
#     joints, drain grates, edge leaf litter. Paved only, NO grass.
# Character stance/head-tilt/expression/silhouette polish lives in
# web/toon.js + web/story.js, cards re-exported.
# No new assets. 6 shots, push-in, captions, sun disc, bloom, AgX held.

import math as _m22
R22 = random.Random(20261222)
E22_COUNTS = {}

def _bump22(cat, n=1):
    E22_COUNTS[cat] = E22_COUNTS.get(cat, 0) + n

# ================= 1. FACADE SIGHTLINE DENSITY ========================
_dark22 = mat_toon('#33291f', 0.85)
_cream22 = mat_toon('#e6d9bc', 0.92)
_iron22 = mat_pbr_tint('metal_plate', '#554d47', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_terra22 = mat_toon('#96644a', 0.94)
_leaf22 = mat_toon('#4a6e3a', 0.95)
_shutter22 = [mat_toon(c, 0.9) for c in
              ('#31566b', '#5d6e4a', '#7a4a3a', '#44586a')]
_poster22 = [mat_toon(c, 0.9) for c in
             ('#e2d5ba', '#b8c4c8', '#d8b878', '#c8a8a0')]
_lamp22 = mat_emit('#ffc98a', 1.25)

# Shutter pairs + slats at upper sightline heights. Positions sit
# between existing window columns; varied open angles break the grid.
for _i, (_sx, _sy) in enumerate((
        (-6.2, 3.55), (-4.1, 4.25), (-1.2, 3.7), (1.8, 4.35),
        (4.3, 3.6), (7.4, 4.2), (-8.6, 4.15), (9.6, 3.75))):
    _mat = _shutter22[_i % len(_shutter22)]
    for _s in (-1, 1):
        _ang = _s * R22.uniform(0.04, 0.22)
        _box12('v22_shutter', (0.34, 0.92, 0.035), _mat,
               (_sx + _s * 0.48, _sy, FRONT_Z + 0.16), (0, _ang, 0))
        for _k in range(5):
            _box12('v22_shutter_slat', (0.28, 0.035, 0.018), _dark22,
                   (_sx + _s * 0.48, _sy - 0.32 + _k * 0.16,
                    FRONT_Z + 0.19), (0, _ang, 0))
        _bump22('shutter', 6)

# Wall lanterns: bracket + cage + warm glass, flanking sightlines.
for _lx, _ly in ((-5.15, 2.75), (-0.15, 3.05), (3.25, 2.8), (8.45, 3.1)):
    _beam12((_lx, _ly + 0.28, FRONT_Z + 0.08),
            (_lx, _ly + 0.28, FRONT_Z + 0.42), 0.025, _iron22,
            name='v22_lantern_arm')
    _box12('v22_lantern_top', (0.24, 0.05, 0.24), _dark22,
           (_lx, _ly + 0.22, FRONT_Z + 0.42))
    _box12('v22_lantern_glass', (0.17, 0.26, 0.17), _lamp22,
           (_lx, _ly + 0.05, FRONT_Z + 0.42))
    _box12('v22_lantern_base', (0.22, 0.04, 0.22), _dark22,
           (_lx, _ly - 0.1, FRONT_Z + 0.42))
    _bump22('lantern', 4)

# Hanging planters under upper windows: pot, soil, trailing leaf blobs.
for _px, _py in ((-3.0, 3.05), (0.7, 3.35), (5.6, 3.1), (-7.3, 3.3),
                 (8.9, 3.35)):
    _cyl12('v22_hang_pot', 0.24, 0.17, 0.24, _terra22,
           (_px, _py, FRONT_Z + 0.34), seg=12)
    _sphere12('v22_hang_leaf', 0.24, _leaf22,
              (_px, _py + 0.18, FRONT_Z + 0.34), scale=(1.25, 0.72, 1.0))
    for _k in range(4):
        _sphere12('v22_hang_trail', R22.uniform(0.07, 0.11), _leaf22,
                  (_px + R22.uniform(-0.24, 0.24),
                   _py - R22.uniform(0.16, 0.42), FRONT_Z + 0.4),
                  scale=(0.85, 1.35, 0.85))
    _beam12((_px, _py + 0.42, FRONT_Z + 0.12),
            (_px, _py + 0.16, FRONT_Z + 0.34), 0.014, _iron22,
            name='v22_hang_chain')
    _bump22('hanging_planter', 7)

# Poster / menu boards at shopfront height, slight tilts and wear strips.
for _i, (_px, _py) in enumerate(((-6.7, 1.55), (-2.2, 1.42),
                                 (2.9, 1.58), (6.9, 1.45))):
    _tilt = R22.uniform(-0.035, 0.035)
    _box12('v22_poster_frame', (0.72, 1.0, 0.05), _dark22,
           (_px, _py, FRONT_Z + 0.2), (0, 0, _tilt))
    _plane12('v22_poster', (0.62, 0.9), _poster22[_i % len(_poster22)],
             (_px, _py, FRONT_Z + 0.235), (0, 0, _tilt))
    for _k in range(4):
        _box12('v22_poster_line', (R22.uniform(0.3, 0.48), 0.035, 0.012),
               _dark22, (_px + R22.uniform(-0.04, 0.04),
                         _py + 0.28 - _k * 0.17, FRONT_Z + 0.25),
               (0, 0, _tilt))
    _bump22('poster_board', 6)

# Offset drainpipes with elbows/clamps in the visible facade band.
for _px in (-9.35, -5.65, 0.15, 5.05, 9.15):
    _cyl12('v22_drainpipe', 0.045, 0.045, 4.5, _iron22,
           (_px, 2.25, FRONT_Z + 0.14), seg=10)
    for _py in (0.75, 2.2, 3.65):
        _cyl12('v22_pipe_clamp', 0.06, 0.06, 0.055, _dark22,
               (_px, _py, FRONT_Z + 0.14), seg=10)
    _beam12((_px, 0.18, FRONT_Z + 0.14), (_px + 0.22, 0.03, FRONT_Z + 0.34),
            0.04, _iron22, name='v22_pipe_elbow')
    _bump22('drainpipe', 5)
print('e22: facade sightline density', E22_COUNTS)

# ================= 2. FOLIAGE EDGE / TONE VARIATION ===================
# Three leaf-card tones cloned from LEAF7: deep shade, mid (as-is),
# sunlit. Cards concentrate on canopy rims so silhouettes break up
# instead of reading as one uniform bright shell.
def _leaf22_mat(name, sat, val, emit):
    m = LEAF7.copy()
    m.name = name
    try:
        for _node in m.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = sat
                _node.inputs['Value'].default_value = val
        _b = m.node_tree.nodes['Principled BSDF']
        _b.inputs['Emission Strength'].default_value = emit
    except Exception as _e:
        print('e22 WARN leaf tone failed:', _e)
    return m

_LEAF22 = [
    _leaf22_mat('leaf22_shade', 1.75, 0.82, 0.16),
    LEAF7,
    _leaf22_mat('leaf22_sunlit', 2.25, 1.38, 0.38),
]

def _canopy_edge22(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R22.uniform(0, 6.283)
        _ph = R22.uniform(0.15, 2.85)
        _rr = R22.uniform(0.88, 1.18)
        _px = cx + _m22.sin(_ph) * _m22.cos(_th) * rx * _rr
        _py = cy + _m22.cos(_ph) * ry * _rr
        _pz = cz + _m22.sin(_ph) * _m22.sin(_th) * rx * 0.72 * _rr + 0.35
        if _py < 0.35:
            continue
        # lower/front cards darker, upper cards sunlit: tone by height
        _tone = 0 if _py < cy - ry * 0.25 else (2 if _py > cy + ry * 0.35 else 1)
        if R22.random() < 0.22:
            _tone = R22.randrange(3)
        _o = obj('leafcard22', g_plane(0.72, 0.54), _LEAF22[_tone],
                 (_px, _py, _pz),
                 (R22.uniform(0, 6.28), R22.uniform(0, 6.28),
                  R22.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _s = R22.uniform(0.75, 1.35)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_leaf_n22 = 0
_leaf_n22 += _canopy_edge22(-5.5, 1.8, -7.5, 2.6, 1.55, 150)
_leaf_n22 += _canopy_edge22(5.5, 1.75, -8.0, 2.5, 1.5, 140)
_leaf_n22 += _canopy_edge22(-2.8, 1.25, -6.5, 1.75, 1.05, 110)
_leaf_n22 += _canopy_edge22(-9.0, 2.6, -6.0, 2.8, 1.8, 110)
_leaf_n22 += _canopy_edge22(9.5, 2.8, -7.0, 2.5, 1.7, 90)
_leaf_n22 += _canopy_edge22(-8.2, 4.1, -9.6, 2.2, 1.7, 80)
_leaf_n22 += _canopy_edge22(8.8, 3.9, -10.0, 2.1, 1.6, 80)
_bump22('canopy_edge_cards', _leaf_n22)
print('e22: canopy edge cards', _leaf_n22)

# ================= 3. PLAZA SURFACE VARIATION =========================
# Large soft tonal wear patches (very low alpha, flush), expansion
# joints, drain grates, and dry leaf litter along edges. Paved only.
_wear22 = []
for _c, _a in (('#6b5f4e', 0.16), ('#8a7a62', 0.13), ('#575046', 0.15),
               ('#97876c', 0.11)):
    _m = mat_fade(_c)
    set_alpha(_m, _a)
    _wear22.append(_m)
_joint22 = mat_fade('#3d362e')
set_alpha(_joint22, 0.42)
_grate22 = mat_pbr_tint('metal_plate', '#4c463f', uv_scale=1.0,
                        metallic=0.35, rough_mul=0.9)
_litter22 = [mat_toon(c, 0.95) for c in
             ('#8a6a3a', '#7a5a34', '#96742f', '#6e5636')]

_n22 = 0
while _n22 < 34:
    _x, _z = R22.uniform(-8.6, 8.6), R22.uniform(-9.6, 7.4)
    if near_actor(_x, _z, 0.85) or in_tower(_x, _z):
        continue
    _o = _cyl12('v22_wear_patch', 0.55, 0.55, 0.008,
                _wear22[_n22 % len(_wear22)], (_x, 0.018, _z),
                seg=20, share='v22_wear_patch')
    _o.scale = (R22.uniform(1.1, 3.0), 1.0, R22.uniform(0.7, 1.9))
    _o.rotation_euler = (0, R22.uniform(0, 6.28), 0)
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump22('wear_patch')
    _n22 += 1

# Expansion joints: broken dark seams across the paved field.
for _jx, _jz, _len, _ang in ((-4.5, 5.8, 5.5, 0.06), (3.8, 4.9, 6.0, -0.04),
                             (-3.6, -2.8, 6.4, 0.03), (4.4, -4.2, 5.6, -0.05),
                             (0.2, 7.0, 7.2, 0.0), (-5.2, -7.6, 5.0, 0.08)):
    _segs = 5
    for _k in range(_segs):
        _t = (_k + 0.5) / _segs - 0.5
        _box12('v22_joint', (_len / _segs * 0.92, 0.007, 0.035), _joint22,
               (_jx + _t * _len * _m22.cos(_ang), 0.02,
                _jz - _t * _len * _m22.sin(_ang)),
               (0, _ang + R22.uniform(-0.015, 0.015), 0),
               share='v22_joint')
        _bump22('joint')

# Drain grates near facade base / plaza edges.
for _gx, _gz, _ga in ((-6.4, -10.25, 0.04), (-1.8, -10.3, -0.03),
                      (3.4, -10.25, 0.02), (7.6, -10.3, -0.05),
                      (-7.9, 6.9, 0.5), (8.1, 6.7, -0.45)):
    _box12('v22_grate', (0.78, 0.025, 0.42), _grate22,
           (_gx, 0.018, _gz), (0, _ga, 0))
    for _k in range(6):
        _box12('v22_grate_slot', (0.07, 0.012, 0.32), _dark22,
               (_gx - 0.3 + _k * 0.12, 0.034, _gz), (0, _ga, 0))
    _bump22('drain_grate', 7)

# Dry leaf litter drifts at edges (not centre stage, not grass).
for _cx, _cz in ((-6.8, 5.9), (6.9, 5.4), (-7.4, -1.2), (7.5, -2.4),
                 (-4.8, -9.7), (5.1, -9.8)):
    for _k in range(30):
        _x = _cx + R22.gauss(0, 0.55)
        _z = _cz + R22.gauss(0, 0.34)
        if near_actor(_x, _z, 0.8):
            continue
        _o = _plane12('v22_leaf_litter', (0.1, 0.07),
                      _litter22[_k % len(_litter22)],
                      (_x, 0.022 + R22.random() * 0.025, _z),
                      (-P2 + R22.uniform(-0.22, 0.22), 0,
                       R22.uniform(0, 6.28)), share='v22_leaf')
        _o.scale = (R22.uniform(0.7, 1.35), R22.uniform(0.7, 1.25), 1)
        _bump22('leaf_litter')
print('e22 DONE: polish', E22_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v23: POLISH round.
# v22 measured: batch sat 0.453/val 0.594 (corpus 0.457/0.582),
# hook +0.060, hero +0.198, cheer +0.200/sat 0.480. Grade is held:
# this part makes NO grade/light/sky change.
# World targets only:
#  1. foliage cores: v22 broke canopy rims, cores still bright/uniform.
#     Smaller interior leaf cards in five tones (deep shade -> warm
#     sunlit), front-biased, tone by height/depth so cores read as
#     clustered leaf masses with inner shadow, not one bright shell;
#  2. facade sightlines: v22 lanterns/posters mostly occluded/small.
#     Bigger lanterns + poster boards raised into the hero/cheer/hook
#     sightline band (clear of CAFE x=-3.4 / HOTEL x=5.1 boards),
#     hanging baskets, foreground A-frame menu boards at frame edges.
# Character blink/eye-direction/mouth/hand/fold polish lives in
# web/toon.js + web/story.js, cards re-exported.
# No new assets. 6 shots, push-in, captions, sun disc, bloom, AgX held.

import math as _m23
R23 = random.Random(20261223)
E23_COUNTS = {}

def _bump23(cat, n=1):
    E23_COUNTS[cat] = E23_COUNTS.get(cat, 0) + n

# ================= 1. FOLIAGE CORE TONE / CLUSTER BREAKUP ============
def _leaf23_mat(name, sat, val, emit, hue=0.5):
    m = LEAF7.copy()
    m.name = name
    try:
        for _node in m.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = sat
                _node.inputs['Value'].default_value = val
                _node.inputs['Hue'].default_value = hue
        _b = m.node_tree.nodes['Principled BSDF']
        _b.inputs['Emission Strength'].default_value = emit
    except Exception as _e:
        print('e23 WARN leaf tone failed:', _e)
    return m

_LEAF23 = [
    _leaf23_mat('leaf23_deep', 1.55, 0.60, 0.06),          # inner shadow
    _leaf23_mat('leaf23_shade', 1.75, 0.80, 0.13),         # lower core
    LEAF7,                                                  # mid
    _leaf23_mat('leaf23_lit', 2.2, 1.30, 0.34, hue=0.475), # warm sunlit
]

def _canopy_core23(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R23.uniform(0, 6.283)
        _ph = R23.uniform(0.12, 2.95)
        _rr = R23.uniform(0.30, 0.90)          # interior, inside v22 rim
        _px = cx + _m23.sin(_ph) * _m23.cos(_th) * rx * _rr
        _py = cy + _m23.cos(_ph) * ry * _rr
        _pz = cz + _m23.sin(_ph) * _m23.sin(_th) * rx * 0.72 * _rr + 0.55
        if _py < 0.30:
            continue
        # tone by height + depth: low/inner = deep shade, high = lit
        _h = (_py - (cy - ry)) / max(0.01, 2 * ry)
        if _h < 0.34 or _rr < 0.45:
            _tone = 0 if R23.random() < 0.62 else 1
        elif _h > 0.78:
            _tone = 3 if R23.random() < 0.55 else 2
        elif _h > 0.58:
            _tone = 2 if R23.random() < 0.7 else 3
        else:
            _tone = 1 if R23.random() < 0.55 else 2
        _o = obj('leafcore23', g_plane(0.58, 0.44), _LEAF23[_tone],
                 (_px, _py, _pz),
                 (R23.uniform(0, 6.28), R23.uniform(0, 6.28),
                  R23.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _s = R23.uniform(0.6, 1.15)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_core_n23 = 0
_core_n23 += _canopy_core23(-5.5, 1.8, -7.5, 2.6, 1.55, 150)
_core_n23 += _canopy_core23(5.5, 1.75, -8.0, 2.5, 1.5, 140)
_core_n23 += _canopy_core23(-2.8, 1.25, -6.5, 1.75, 1.05, 105)
_core_n23 += _canopy_core23(-9.0, 2.6, -6.0, 2.8, 1.8, 105)
_core_n23 += _canopy_core23(9.5, 2.8, -7.0, 2.5, 1.7, 90)
_core_n23 += _canopy_core23(-8.2, 4.1, -9.6, 2.2, 1.7, 75)
_core_n23 += _canopy_core23(8.8, 3.9, -10.0, 2.1, 1.6, 75)
_bump23('canopy_core_cards', _core_n23)
print('e23: canopy core cards', _core_n23)

# ================= 2. FACADE SIGHTLINE DETAIL (BIGGER, RAISED) =======
_dark23 = mat_toon('#33291f', 0.85)
_iron23 = mat_pbr_tint('metal_plate', '#554d47', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_terra23 = mat_toon('#96644a', 0.94)
_leaf23 = mat_toon('#4a6e3a', 0.95)
_flower23 = [mat_toon(c, 0.92) for c in ('#b8556a', '#d8a03c', '#e6d9bc')]
_poster23 = [mat_toon(c, 0.9) for c in
             ('#e2d5ba', '#a83a2c', '#2a4f6e', '#d8b878')]
_lamp23 = mat_emit('#ffc98a', 1.6)

# Big wall lanterns in the sightline band above actor heads,
# clear of the CAFE (-3.4) and HOTEL (5.1) hanging boards.
for _lx, _ly in ((-6.1, 3.75), (0.9, 3.95), (3.55, 3.65), (8.3, 3.9)):
    _beam12((_lx, _ly + 0.42, FRONT_Z + 0.08),
            (_lx, _ly + 0.42, FRONT_Z + 0.62), 0.035, _iron23,
            name='v23_lantern_arm')
    _beam12((_lx, _ly + 0.05, FRONT_Z + 0.1),
            (_lx, _ly + 0.42, FRONT_Z + 0.58), 0.022, _iron23,
            name='v23_lantern_brace')
    _box12('v23_lantern_top', (0.38, 0.07, 0.38), _dark23,
           (_lx, _ly + 0.34, FRONT_Z + 0.62))
    _box12('v23_lantern_glass', (0.27, 0.42, 0.27), _lamp23,
           (_lx, _ly + 0.08, FRONT_Z + 0.62))
    for _dx in (-0.15, 0.15):
        _box12('v23_lantern_bar', (0.035, 0.46, 0.035), _dark23,
               (_lx + _dx, _ly + 0.08, FRONT_Z + 0.76))
    _box12('v23_lantern_base', (0.34, 0.06, 0.34), _dark23,
           (_lx, _ly - 0.16, FRONT_Z + 0.62))
    _bump23('big_lantern', 7)

# Big poster boards raised to y~2.4 (above heads in MS, in hero band).
for _i, (_px, _py) in enumerate(((-8.4, 2.45), (-1.05, 2.55),
                                 (7.95, 2.5))):
    _tilt = R23.uniform(-0.03, 0.03)
    _box12('v23_poster_frame', (0.98, 1.34, 0.06), _dark23,
           (_px, _py, FRONT_Z + 0.22), (0, 0, _tilt))
    _plane12('v23_poster', (0.86, 1.22), _poster23[_i % len(_poster23)],
             (_px, _py, FRONT_Z + 0.26), (0, 0, _tilt))
    _box12('v23_poster_head', (0.62, 0.16, 0.015),
           _poster23[(_i + 1) % len(_poster23)],
           (_px, _py + 0.42, FRONT_Z + 0.275), (0, 0, _tilt))
    for _k in range(5):
        _box12('v23_poster_line', (R23.uniform(0.42, 0.66), 0.045, 0.012),
               _dark23, (_px + R23.uniform(-0.05, 0.05),
                         _py + 0.2 - _k * 0.17, FRONT_Z + 0.275),
               (0, 0, _tilt))
    _bump23('big_poster', 8)

# Hanging flower baskets in sightlines between lanterns.
for _px, _py in ((-1.95, 3.3), (4.65, 3.35), (-7.6, 3.25)):
    _cyl12('v23_basket', 0.3, 0.2, 0.28, _terra23,
           (_px, _py, FRONT_Z + 0.5), seg=12)
    _sphere12('v23_basket_leaf', 0.3, _leaf23,
              (_px, _py + 0.2, FRONT_Z + 0.5), scale=(1.3, 0.72, 1.05))
    for _k in range(7):
        _sphere12('v23_basket_flower', R23.uniform(0.05, 0.085),
                  _flower23[_k % len(_flower23)],
                  (_px + R23.uniform(-0.3, 0.3),
                   _py + R23.uniform(0.12, 0.38),
                   FRONT_Z + R23.uniform(0.42, 0.68)),
                  scale=(1, 0.8, 1))
    for _s in (-1, 1):
        _beam12((_px, _py + 0.78, FRONT_Z + 0.14),
                (_px + _s * 0.26, _py + 0.14, FRONT_Z + 0.5), 0.013,
                _iron23, name='v23_basket_chain')
    _bump23('hanging_basket', 12)

# Foreground A-frame menu boards at frame edges (hook/cheer corners).
_chalk23 = mat_toon('#2e3a34', 0.92)
_wood23 = mat_pbr('brown_planks_03', uv_scale=1.0)
for _mx, _mz, _ma in ((-4.95, 6.15, 0.32), (5.25, 5.95, -0.3)):
    for _s in (-1, 1):
        _box12('v23_aframe', (0.72, 1.02, 0.045), _wood23,
               (_mx, 0.5, _mz + _s * 0.17), (_s * 0.24, _ma, 0))
    _plane12('v23_aframe_board', (0.6, 0.88), _chalk23,
             (_mx, 0.52, _mz + 0.215), (0.24, _ma, 0))
    for _k in range(4):
        _box12('v23_aframe_line', (R23.uniform(0.3, 0.44), 0.035, 0.01),
               _poster23[0], (_mx, 0.78 - _k * 0.17, _mz + 0.235),
               (0.24, _ma, 0))
    _box12('v23_aframe_top', (0.76, 0.06, 0.1), _dark23,
           (_mx, 1.03, _mz), (0, _ma, 0))
    _bump23('aframe_board', 8)
print('e23 DONE: polish', E23_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v24: PUSH TO 9.9 (user order Dec 13).
# Character transform lives in web/toon.js + web/story.js (wider
# flatter bean head, ref-bold ink, smaller lower face, stronger body
# form shading, plain dark feet, hat fit). This part closes the
# integration gap: character cards were flat emission, unlit by the
# scene — now tinted per shot so sunset warms them and day cools
# them, like the reference characters sitting in their world.
# Plus depth/atmosphere: foreground framing silhouettes at frame
# edges + midground haze cards (very low alpha) for aerial depth.
# Grade values untouched (tint is on cards only, measured after).
# No new assets. 6 shots, push-in, captions, sun disc, AgX held.

import math as _m24
R24 = random.Random(20261224)
E24_COUNTS = {}

def _bump24(cat, n=1):
    E24_COUNTS[cat] = E24_COUNTS.get(cat, 0) + n

# ================= 1. CARD LIGHT INTEGRATION =========================
_CARD_TINTS24 = []

_orig24_card_mat = card_mat

def card_mat(i):
    m = _orig24_card_mat(i)
    try:
        nt = m.node_tree
        emi = next(n for n in nt.nodes
                   if n.bl_idname == 'ShaderNodeEmission')
        src = None
        for lk in list(nt.links):
            if lk.to_node == emi and lk.to_socket == emi.inputs[0]:
                src = lk.from_socket
                nt.links.remove(lk)
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.name = 'CARD_TINT24'
        mix.inputs['Fac'].default_value = 1.0
        mix.inputs['Color2'].default_value = (1.0, 1.0, 1.0, 1.0)
        if src is not None:
            nt.links.new(src, mix.inputs['Color1'])
        nt.links.new(mix.outputs['Color'], emi.inputs[0])
        _CARD_TINTS24.append(mix)
    except Exception as _e:
        print('e24 WARN card tint failed:', _e)
    return m

_orig24_apply = apply_shot_light

# per-shot card tint: sunset shots warm the characters into the
# scene; day shots stay neutral-cool. Values kept small so the
# measured segment warmth (hero/cheer ~+0.20) does not overshoot.
_TINT24 = {
    'hook': (0.99, 1.0, 1.03, 1.0),
    'wide': (0.99, 1.0, 1.02, 1.0),
    'heat': (1.02, 0.99, 0.96, 1.0),
    'diagram': (1.0, 1.0, 1.0, 1.0),
    'hero': (1.07, 0.96, 0.86, 1.0),
    'cheer': (1.08, 0.95, 0.84, 1.0),
}

def apply_shot_light(sid):
    """v23 rig + per-shot character-card light tint."""
    _orig24_apply(sid)
    try:
        tint = _TINT24.get(sid, (1.0, 1.0, 1.0, 1.0))
        for mix in _CARD_TINTS24:
            mix.inputs['Color2'].default_value = tint
    except Exception as _e:
        print('e24 WARN card tint apply failed:', _e)

print('e24: card light integration armed')

# ================= 2. DEPTH / ATMOSPHERE =============================
# Foreground framing: dark out-of-focus-feel silhouettes at extreme
# frame edges (branch + hanging sign edge + bollard tops) so shots
# have fg/mg/bg layers like the reference, without occluding actors.
_dark24 = mat_toon('#2c2620', 0.9)
_leaf24 = mat_toon('#33502e', 0.95)

# overhanging branch top-left / top-right corners (hook/cheer cams)
for _sx, _sz in ((-5.4, 7.8), (5.7, 7.6)):  # v24.1 proof: hero blob -> higher/further/smaller
    _beam12((_sx - 1.6, 4.7, _sz), (_sx + 0.6, 4.3, _sz - 0.3), 0.05,
            _dark24, name='v24_fg_branch')
    for _k in range(10):
        _sphere12('v24_fg_leaf', R24.uniform(0.1, 0.18), _leaf24,
                  (_sx + R24.uniform(-1.5, 0.7),
                   R24.uniform(4.15, 4.75),
                   _sz + R24.uniform(-0.4, 0.25)),
                  scale=(1.25, 0.75, 1.0))
    _bump24('fg_branch', 11)

# midground haze veils behind actors, in front of facades:
# very low alpha warm/cool planes = aerial perspective depth.
for _hz, _hc, _ha in ((-4.6, '#e8d8c0', 0.016), (-7.8, '#d8d0c4', 0.024)):  # v24.1 proof: 0.05/0.07 washed facades, sat 0.456->0.428
    _m = mat_fade(_hc)
    set_alpha(_m, _ha)
    _o = _plane12('v24_haze', (26, 7.5), _m, (0, 2.6, _hz))
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump24('haze_veil')

# distant birds: tiny dark chevrons in day sky band (reference life)
for _k in range(9):
    _bx = R24.uniform(-9, 9)
    _by = R24.uniform(6.2, 8.4)
    _bz = R24.uniform(-13.5, -12.5)
    _w = R24.uniform(0.16, 0.3)
    _beam12((_bx - _w, _by, _bz), (_bx, _by + _w * 0.45, _bz), 0.018,
            _dark24, name='v24_bird')
    _beam12((_bx, _by + _w * 0.45, _bz), (_bx + _w, _by, _bz), 0.018,
            _dark24, name='v24_bird')
    _bump24('bird', 2)

print('e24 DONE: push to 9.9', E24_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v25: PUSH TO 9.9 round 2 (user order Dec 13).
# v24 blockers attacked:
#  1. tower toy-red in day -> weathered brown-grey iron (desat+val+
#     tint on IRON, darker clone on braces/arch = lattice depth,
#     metallic down so it stops reading as painted plastic);
#  2. character light integration -> sun-side rim band in card shader
#     (alpha minus offset-alpha), per-shot rim colour/strength,
#     stronger contact shadows;
#  3. foliage cores bright/uniform -> every leaf material desaturated,
#     value + emission cut, deep-core clones cut further;
#  4. fg branch lollipop blobs in wide -> deleted;
#  5. batch sat 0.440 -> corpus 0.457: grade HS lift compensating
#     tower/foliage desat (cheer near-exact, tiny lift only);
#  6. sightline life: pigeons, festoon string lights (sunset glow),
#     extra cafe parasol in hero/cheer sightline.
# No new assets. Character type, 6 shots, push-in, captions, paved
# plaza NO grass, sun disc, AgX, CAFE/HOTEL held.

import math as _m25
R25 = random.Random(20261225)
E25_COUNTS = {}

def _bump25(cat, n=1):
    E25_COUNTS[cat] = E25_COUNTS.get(cat, 0) + n

# ================= 1. TOWER IRON: TOY-RED -> WEATHERED IRON ==========
def _iron25(mat, sat, val, tint):
    """Insert HueSat + multiply tint into a PBR base-colour chain."""
    nt = mat.node_tree
    b = nt.nodes['Principled BSDF']
    src = None
    for lk in list(nt.links):
        if lk.to_node == b and lk.to_socket == b.inputs['Base Color']:
            src = lk.from_socket
            nt.links.remove(lk)
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    hs.inputs['Value'].default_value = val
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1.0
    mix.inputs['Color2'].default_value = tint
    if src is not None:
        nt.links.new(src, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], mix.inputs['Color1'])
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.35
    try:
        b.inputs['Roughness'].default_value = 0.82
    except Exception:
        pass
    return mat

try:
    _iron25(IRON, 0.46, 0.84, (0.88, 0.76, 0.65, 1.0))  # v25.1 proof: too pale lavender
    _IRON_DARK25 = IRON.copy()
    _IRON_DARK25.name = 'iron25_dark'
    # darken the clone's inserted HS value further (braces/arch depth)
    for _n in _IRON_DARK25.node_tree.nodes:
        if _n.bl_idname == 'ShaderNodeHueSaturation':
            _n.inputs['Value'].default_value = 0.60
            _n.inputs['Saturation'].default_value = 0.28
    _dark_n25 = 0
    for _o in S.objects:
        if _o.name.startswith(('leg_brace', 'arch')) and _o.data \
                and hasattr(_o.data, 'materials') and _o.data.materials:
            _o.data.materials[0] = _IRON_DARK25
            _dark_n25 += 1
    print('e25: tower iron weathered, dark braces/arch', _dark_n25)
except Exception as _e:
    print('e25 WARN tower iron failed:', _e)

# ================= 2. FOLIAGE: DEEPER, LESS NEON =====================
_leaf_n25 = 0
for _m in bpy.data.materials:
    if 'leaf' not in _m.name.lower() or not _m.use_nodes:
        continue
    try:
        _deep = ('deep' in _m.name or 'shade' in _m.name)
        for _n in _m.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.70
                _n.inputs['Value'].default_value *= 0.80 if _deep else 0.88
        _b = _m.node_tree.nodes.get('Principled BSDF')
        if _b is not None:
            _b.inputs['Emission Strength'].default_value *= \
                0.40 if _deep else 0.55
        _leaf_n25 += 1
    except Exception as _e:
        print('e25 WARN leaf', _m.name, _e)
print('e25: leaf materials deepened', _leaf_n25)

# ================= 3. REMOVE FG BRANCH LOLLIPOPS =====================
_rm25 = 0
for _o in list(S.objects):
    if _o.name.startswith(('v24_fg_branch', 'v24_fg_leaf')):
        bpy.data.objects.remove(_o, do_unlink=True)
        _rm25 += 1
print('e25: fg branch objects removed', _rm25)

# ================= 4. CARD RIM LIGHT + SHADOWS =======================
_RIM25 = []   # (strength math node, rim colour mix node)
_orig25_card_mat = card_mat

def card_mat(i):
    m = _orig25_card_mat(i)
    try:
        nt = m.node_tree
        emi = next(n for n in nt.nodes
                   if n.bl_idname == 'ShaderNodeEmission')
        img = nt.nodes['IMG']
        src = None
        for lk in list(nt.links):
            if lk.to_node == emi and lk.to_socket == emi.inputs[0]:
                src = lk.from_socket
                nt.links.remove(lk)
        # offset-alpha sample (sun upper-left: rim on left/top edge)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Location'].default_value = (-0.007, 0.005, 0.0)
        rim_img = nt.nodes.new('ShaderNodeTexImage')
        rim_img.name = 'RIMIMG'
        rim_img.interpolation = 'Linear'
        nt.links.new(tc.outputs['UV'], mp.inputs[0])
        nt.links.new(mp.outputs[0], rim_img.inputs[0])
        sub = nt.nodes.new('ShaderNodeMath')
        sub.operation = 'SUBTRACT'
        sub.use_clamp = True
        nt.links.new(img.outputs['Alpha'], sub.inputs[0])
        nt.links.new(rim_img.outputs['Alpha'], sub.inputs[1])
        gain = nt.nodes.new('ShaderNodeMath')
        gain.operation = 'MULTIPLY'
        gain.use_clamp = True
        gain.inputs[1].default_value = 0.4
        nt.links.new(sub.outputs[0], gain.inputs[0])
        col = nt.nodes.new('ShaderNodeMixRGB')
        col.inputs['Color1'].default_value = (0.0, 0.0, 0.0, 1.0)
        col.inputs['Color2'].default_value = (1.0, 0.9, 0.75, 1.0)
        nt.links.new(gain.outputs[0], col.inputs['Fac'])
        add = nt.nodes.new('ShaderNodeMixRGB')
        add.blend_type = 'ADD'
        add.inputs['Fac'].default_value = 1.0
        if src is not None:
            nt.links.new(src, add.inputs['Color1'])
        nt.links.new(col.outputs['Color'], add.inputs['Color2'])
        nt.links.new(add.outputs['Color'], emi.inputs[0])
        _RIM25.append((gain, col))
    except Exception as _e:
        print('e25 WARN card rim failed:', _e)
    return m

try:
    set_alpha(_card_shadow20, 0.48)
    set_alpha(_card_core20, 0.44)
    print('e25: card contact shadows strengthened')
except Exception as _e:
    print('e25 WARN card shadow failed:', _e)

# per-shot rim: sunset strong amber from sun side, day soft cool
_RIM_SHOT25 = {
    'hook':    (0.35, (0.85, 0.92, 1.0, 1.0)),
    'wide':    (0.30, (0.85, 0.92, 1.0, 1.0)),
    'heat':    (0.45, (1.0, 0.88, 0.66, 1.0)),
    'diagram': (0.20, (0.9, 0.94, 1.0, 1.0)),
    'hero':    (0.90, (1.0, 0.72, 0.42, 1.0)),
    'cheer':   (0.95, (1.0, 0.70, 0.40, 1.0)),
}

_orig25_apply = apply_shot_light

def apply_shot_light(sid):
    """v24 rig + card rim per shot + sat compensation lift."""
    _orig25_apply(sid)
    try:
        _str, _col = _RIM_SHOT25.get(sid, (0.35, (1.0, 0.9, 0.75, 1.0)))
        for _gain, _mix in _RIM25:
            _gain.inputs[1].default_value = _str
            _mix.inputs['Color2'].default_value = _col
        # sat: tower/foliage desat + white heads pulled batch to
        # 0.440 vs corpus 0.457; lift grade outside cheer, cheer
        # (0.465 vs cluster 0.470) gets a touch only.
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.10 if sid == 'cheer' else 0.17  # v25.2 batch sat 0.430 vs corpus 0.457
    except Exception as _e:
        print('e25 WARN rim/sat apply failed:', _e)

print('e25: card rim + sat compensation armed')

# ================= 5. SIGHTLINE LIFE =================================
_dark25 = mat_toon('#33291f', 0.85)
_pigeon25 = mat_toon('#7d8494', 0.9)
_pigeon25b = mat_toon('#5d6474', 0.9)
_beak25 = mat_toon('#c96a3a', 0.8)

# pigeons pecking on the plaza (foreground life, clear of actors)
for _px, _pz, _ry in ((-3.4, 4.6, 0.6), (-3.05, 4.85, -0.4),
                      (3.6, 4.4, 2.4), (4.0, 4.75, 1.8),
                      (-4.6, 3.4, 1.1), (5.2, 3.2, -2.2)):
    _pm = _pigeon25 if R25.random() < 0.6 else _pigeon25b
    _sphere12('v25_pigeon', 0.085, _pm, (_px, 0.10, _pz),
              scale=(1.35, 0.95, 0.9))
    _hx = _px + 0.11 * _m25.cos(_ry)
    _hz = _pz - 0.11 * _m25.sin(_ry)
    _sphere12('v25_pigeon_head', 0.045, _pm, (_hx, 0.17, _hz))
    _sphere12('v25_pigeon_beak', 0.018, _beak25,
              (_hx + 0.05 * _m25.cos(_ry), 0.165,
               _hz - 0.05 * _m25.sin(_ry)))
    _beam12((_px - 0.10 * _m25.cos(_ry), 0.11,
             _pz + 0.10 * _m25.sin(_ry)),
            (_px - 0.20 * _m25.cos(_ry), 0.16,
             _pz + 0.20 * _m25.sin(_ry)), 0.03, _pm,
            name='v25_pigeon_tail')
    _bump25('pigeon', 4)

# festoon string lights across the plaza backdrop (sunset glow dots,
# subtle in day): two catenary spans, warm emissive bulbs
_bulb25 = mat_toon('#ffd9a0', 0.4, emit='#ffb35c', emit_s=1.6)
_wire25 = mat_toon('#241f1a', 0.9)
for _x0, _x1, _y0, _z in ((-7.5, 7.5, 5.6, -6.2), (-6.5, 6.5, 6.3, -9.0)):
    _prev = None
    for _k in range(25):
        _t = _k / 24.0
        _x = _x0 + (_x1 - _x0) * _t
        _y = _y0 - 0.85 * 4 * _t * (1 - _t)   # catenary sag
        if _prev is not None:
            _beam12(_prev, (_x, _y, _z), 0.012, _wire25,
                    name='v25_festoon_wire')
        if _k % 2 == 0:
            _sphere12('v25_festoon_bulb', 0.045, _bulb25,
                      (_x, _y - 0.07, _z), scale=(0.85, 1.15, 0.85))
            _bump25('festoon_bulb')
        _prev = (_x, _y, _z)
    _bump25('festoon_span')

# extra cafe parasol right sightline (hero/cheer), striped cream/rust
try:
    _cafe12(7.6, -4.6, -0.5, parasol=True)
    _bump25('cafe_parasol')
except Exception as _e:
    print('e25 WARN cafe parasol failed:', _e)

print('e25 DONE: push to 9.9 round 2', E25_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v26: PUSH TO 9.9 round 3.
# Colour to corpus/cluster, left canopy deepened, facade/plaza
# photoreal cues in sightlines, costume richness up. Captions/camera
# audited in data/captions.ass + web/story.js (fov variety).
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL held.

import math as _m26
R26 = random.Random(20261226)
E26_COUNTS = {}
def _bump26(c, n=1): E26_COUNTS[c] = E26_COUNTS.get(c, 0) + n

# ---- 1. LEFT CANOPY: darker clones on left leaf cards/cores ----
_dark26 = {}
def _dark_leaf26(m):
    if m.name in _dark26: return _dark26[m.name]
    c = m.copy(); c.name = m.name + '_v26L'
    try:
        for _n in c.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.88
                _n.inputs['Value'].default_value *= 0.70
        _b = c.node_tree.nodes.get('Principled BSDF')
        if _b is not None:
            _b.inputs['Emission Strength'].default_value *= 0.45
    except Exception as _e:
        print('e26 WARN dark leaf', m.name, _e)
    _dark26[m.name] = c
    return c

_n26 = 0
for _o in S.objects:
    if _o.name.startswith(('leafcard22', 'leafcore23')) and _o.location.x < -1.0 \
            and _o.data and hasattr(_o.data, 'materials') and _o.data.materials:
        try:
            _o.material_slots[0].link = 'OBJECT'
        except Exception:
            pass
        _o.material_slots[0].material = _dark_leaf26(_o.data.materials[0])
        _n26 += 1
print('e26: left canopy cards deepened', _n26)

# ---- 2. FACADE PHOTOREAL CUES (sightlines) ----
_stone26 = mat_toon('#cfc0a4', 0.92)
_stain26 = mat_fade('#4a4034'); set_alpha(_stain26, 0.20)
_pot26 = mat_toon('#9a6a4c', 0.9)
_roof26 = mat_toon('#5d6068', 0.85)
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    # stone string courses at floor lines
    for _fy in (1.55, 3.05, 4.55):
        if _fy < _bh - 0.4:
            _box12('v26_string_course', (_bw - 0.15, 0.09, 0.07), _stone26,
                   (_bx, _fy, FRONT_Z + 0.03))
            _bump26('string_course')
    # rain streaks under course lines
    for _k in range(5):
        _sx = _bx + R26.uniform(-_bw/2 + 0.4, _bw/2 - 0.4)
        _plane12('v26_rain_streak', (R26.uniform(0.10, 0.22), R26.uniform(0.7, 1.5)),
                 _stain26, (_sx, R26.uniform(1.2, _bh - 1.2), FRONT_Z + 0.045))
        _bump26('rain_streak')
    # chimney stacks + pots on roofline silhouette
    for _k in range(2):
        _cx = _bx + R26.uniform(-_bw/2 + 0.6, _bw/2 - 0.6)
        _box12('v26_chimney', (0.42, 0.75, 0.42), _roof26, (_cx, _bh + 0.55, -12.6))
        for _p in range(3):
            _cyl12('v26_chimney_pot', 0.075, 0.09, 0.34, _pot26,
                   (_cx - 0.13 + _p * 0.13, _bh + 1.08, -12.6), seg=10)
        _bump26('chimney', 4)

# ---- 3. PLAZA MICRO-DETAIL ----
_crack26 = mat_toon('#3d372f', 0.95)
_puddle26 = mat_toon('#46525c', 0.18, 0.55, '#8fa5b5', 0.10)
_paper26 = mat_toon('#e6dcc4', 0.9)
for _k in range(26):  # hairline cracks, flush segments
    _x, _z = R26.uniform(-6.5, 6.5), R26.uniform(-2.5, 6.0)
    _a = R26.uniform(0, 6.28); _l = R26.uniform(0.35, 0.9)
    _beam12((_x, 0.012, _z), (_x + _l * _m26.cos(_a), 0.012, _z + _l * _m26.sin(_a)),
            0.016, _crack26, name='v26_crack')
    _bump26('crack')
for _px, _pz, _pr in ((-4.2, 3.1, 0.55), (4.8, 2.2, 0.45), (1.8, 5.6, 0.38), (-2.6, -0.8, 0.42)):
    _o = _cyl12('v26_puddle', _pr, _pr, 0.012, _puddle26, (_px, 0.008, _pz), seg=20)
    _o.scale = (1.35, 1.0, 0.8)
    _bump26('puddle')
for _k in range(14):
    _plane12('v26_paper_bit', (R26.uniform(0.10, 0.20), R26.uniform(0.08, 0.15)),
             _paper26, (R26.uniform(-6, 6), 0.015, R26.uniform(-2, 6)),
             rot=(-1.5708, 0, R26.uniform(0, 6.28)))
    _bump26('paper_bit')

# ---- 4. COSTUME RICHNESS: card saturation 0.83 -> 0.88 ----
_orig26_card_mat = card_mat
def card_mat(i):
    m = _orig26_card_mat(i)
    try:
        for _node in m.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = 0.88
    except Exception as _e:
        print('e26 WARN card sat failed:', _e)
    return m

# ---- 5. GRADE: sat to corpus, heat cool, cheer warm ----
_orig26_apply = apply_shot_light
def apply_shot_light(sid):
    _orig26_apply(sid)
    try:
        if 'hs' in _GRADE7:
            # v25 batch sat 0.444 vs corpus 0.457; +0.06 lift
            # (cheer 0.458 vs cluster 0.470 gets +0.05)
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                -0.02 if sid == 'cheer' else 0.06
        if _CB10 is not None:
            if sid == 'heat':    # warmth +0.250 -> ~+0.20 settle
                for _idx, _mul in ((8, (0.972, 1.0, 1.033, 1.0)),
                                   (6, (0.985, 1.0, 1.018, 1.0)),
                                   (4, (0.994, 1.0, 1.007, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'cheer':  # warmth +0.184 -> cluster +0.197
                for _idx, _mul in ((8, (1.014, 1.0, 0.986, 1.0)),
                                   (6, (1.006, 1.0, 0.994, 1.0)),
                                   (4, (1.003, 1.0, 0.998, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e26 WARN grade failed:', _e)

print('e26 DONE: push to 9.9 r3', E26_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v27: PUSH TO 9.9 round 4.
# Pacing reframe beats in web/story.js camAt (punch-ins <=2.5s apart);
# diagram foliage deepened, grade sat exact + heat settle + wide warm,
# rim integration up, sightline planters/benches. No new assets.
# Type, 6 shots, push-in, paved plaza NO grass, sun disc, AgX held.

R27 = random.Random(20261227)
E27_COUNTS = {}
def _bump27(c, n=1): E27_COUNTS[c] = E27_COUNTS.get(c, 0) + n

# ---- 1. FOLIAGE DEEPEN (diagram tree + remaining bright cores) ----
_dark27 = {}
def _dark_leaf27(m):
    if m.name in _dark27: return _dark27[m.name]
    c = m.copy(); c.name = m.name + '_v27D'
    try:
        for _n in c.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.94
                _n.inputs['Value'].default_value *= 0.80
        _b = c.node_tree.nodes.get('Principled BSDF')
        if _b is not None:
            _b.inputs['Emission Strength'].default_value *= 0.55
    except Exception as _e:
        print('e27 WARN dark leaf', m.name, _e)
    _dark27[m.name] = c
    return c

_n27 = 0
for _o in S.objects:
    if _o.name.startswith(('leafcard22', 'leafcore23')) \
            and _o.data and hasattr(_o.data, 'materials') and _o.data.materials \
            and not _o.data.materials[0].name.endswith('_v26L'):
        try:
            _o.material_slots[0].link = 'OBJECT'
        except Exception:
            pass
        _o.material_slots[0].material = _dark_leaf27(_o.data.materials[0])
        _n27 += 1
print('e27: foliage cards deepened', _n27)

# ---- 2. SIGHTLINE DENSITY: planters + benches at plaza edges ----
_pot27 = mat_toon('#8a5f45', 0.9)
_leaf27 = mat_toon('#3f6b34', 0.95)
_flw27 = [mat_toon(c, 0.8) for c in ('#c45a6a', '#d9a03c', '#e6dcc4')]
_wood27 = mat_toon('#6e5138', 0.9)
_iron27 = mat_toon('#3a3d42', 0.6, 0.4)
for _px, _pz in ((-4.6, 4.6), (4.9, 4.2), (-5.4, 0.6), (5.6, 0.2)):
    _box12('v27_planter', (1.15, 0.42, 0.45), _pot27, (_px, 0.21, _pz))
    _box12('v27_planter_soil', (1.05, 0.06, 0.36), _leaf27, (_px, 0.45, _pz))
    for _k in range(9):
        _fx = _px + R27.uniform(-0.48, 0.48)
        _cyl12('v27_flower', 0.045, 0.045, 0.05, _flw27[_k % 3],
               (_fx, 0.52 + R27.uniform(0, 0.05), _pz + R27.uniform(-0.12, 0.12)), seg=8)
    _bump27('planter', 11)
for _bx, _bz, _ry in ((-3.9, 5.4, 0.25), (4.2, 5.6, -0.25)):
    for _s in (-0.75, 0.75):
        _box12('v27_bench_leg', (0.08, 0.45, 0.5), _iron27,
               (_bx + _s, 0.22, _bz), rot=(0, _ry, 0))
    for _sl in range(3):
        _box12('v27_bench_slat', (1.8, 0.05, 0.13), _wood27,
               (_bx, 0.47, _bz - 0.16 + _sl * 0.16), rot=(0, _ry, 0))
    for _sl in range(2):
        _box12('v27_bench_back', (1.8, 0.12, 0.04), _wood27,
               (_bx, 0.72 + _sl * 0.2, _bz - 0.26), rot=(-0.18, _ry, 0))
    _bump27('bench', 7)

# ---- 3. RIM INTEGRATION UP (sunset stronger, day held) ----
try:
    for _sid27 in ('hero', 'cheer', 'heat'):
        _s27, _c27 = _RIM_SHOT25[_sid27]
        _RIM_SHOT25[_sid27] = (min(1.15, _s27 * 1.18), _c27)
    print('e27: rim strengths up', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e27 WARN rim failed:', _e)

# ---- 4. GRADE: sat exact, heat settle, wide warm ----
_orig27_apply = apply_shot_light
def apply_shot_light(sid):
    _orig27_apply(sid)
    try:
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.015
        if _CB10 is not None:
            if sid == 'heat':    # warmth +0.221 -> ~+0.20
                for _idx, _mul in ((8, (0.980, 1.0, 1.023, 1.0)),
                                   (6, (0.990, 1.0, 1.013, 1.0)),
                                   (4, (0.996, 1.0, 1.005, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'wide':  # warmth -0.009 -> ~+0.02 day
                for _idx, _mul in ((8, (1.018, 1.0, 0.982, 1.0)),
                                   (6, (1.009, 1.0, 0.991, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e27 WARN grade failed:', _e)

print('e27 DONE: push to 9.9 r4', E27_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v28: PUSH TO 9.9 round 5.
# Asset-tree foliage deepened to match leafcards, facade photoreal cues
# in sightlines, lighting softness/atmosphere, grade sat to corpus.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL held.

R28 = random.Random(20261228)
E28_COUNTS = {}
def _bump28(c, n=1): E28_COUNTS[c] = E28_COUNTS.get(c, 0) + n

# ---- 1. ASSET-TREE FOLIAGE: bright lime -> deep canopy green ----
# Clone each foliage material with HueSat (sat x0.72, val x0.66,
# hue toward deep green) + dark-green multiply inserted before the
# Principled base colour. Trunk/bark materials untouched.
_deep28 = {}
def _deep_foliage28(m):
    if m.name in _deep28: return _deep28[m.name]
    c = m.copy(); c.name = m.name + '_v28F'
    try:
        nt = c.node_tree
        # tame pre-existing neon boosts (leaf7 sat 2.1/val 1.22,
        # leaf8_core sat 2.0) before adding our deepen chain
        for _n in nt.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.45
                _n.inputs['Value'].default_value *= 0.75
        b = nt.nodes.get('Principled BSDF')
        if b is not None:
            bc = b.inputs['Base Color']
            hs = nt.nodes.new('ShaderNodeHueSaturation')
            hs.inputs['Hue'].default_value = 0.52
            hs.inputs['Saturation'].default_value = 0.72
            hs.inputs['Value'].default_value = 0.66
            hs.inputs['Fac'].default_value = 1.0
            mul = nt.nodes.new('ShaderNodeMixRGB')
            mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.55
            mul.inputs[2].default_value = (0.16, 0.34, 0.13, 1.0)
            if bc.links:
                src = bc.links[0].from_socket
                nt.links.remove(bc.links[0])
                nt.links.new(src, hs.inputs['Color'])
            else:
                hs.inputs['Color'].default_value = bc.default_value
            nt.links.new(hs.outputs['Color'], mul.inputs[1])
            nt.links.new(mul.outputs[0], bc)
            try:
                b.inputs['Emission Strength'].default_value *= 0.25
            except Exception:
                pass
    except Exception as _e:
        print('e28 WARN deep foliage', m.name, _e)
    _deep28[m.name] = c
    return c

_TREE28 = ('island_tree', 'searsia', 'fir_sapling')
_LEAF28 = ('leaf', 'leaves', 'foliage', 'canopy', 'frond', 'needle')
_BARK28 = ('bark', 'trunk', 'wood', 'branch')
_n28 = 0
for _o in S.objects:
    if _o.type != 'MESH' or not _o.data or not hasattr(_o.data, 'materials'):
        continue
    if _o.name.startswith(('leafcard22', 'leafcore23')):
        continue  # already deepened v22-v27; leafcard7 shell included
    _chain = []
    _p = _o
    while _p is not None:
        _chain.append(_p.name.lower()); _p = _p.parent
    _is_tree = any(any(t in n for t in _TREE28) for n in _chain) \
        or _o.name == 'leaf' or _o.name.startswith('leaf.')
    for _si, _slot in enumerate(_o.material_slots):
        _m = _slot.material
        if _m is None or _m.name.endswith(('_v28F', '_v27D', '_v26L')):
            continue
        _mn = _m.name.lower()
        if any(t in _mn for t in _BARK28):
            continue
        if _is_tree or any(t in _mn for t in _LEAF28):
            try:
                _slot.link = 'OBJECT'
            except Exception:
                pass
            _slot.material = _deep_foliage28(_m)
            _n28 += 1
print('e28: asset-tree foliage slots deepened', _n28,
      'materials', len(_deep28))

# ---- 2. FACADE PHOTOREAL CUES (sightlines) ----
# Per window: reveal shadow frame, varied glass tint, sill grime.
# Per building: stone variation patches + corner quoins.
_reveal28 = mat_fade('#241d16'); set_alpha(_reveal28, 0.42)
_grime28 = mat_fade('#3a3128'); set_alpha(_grime28, 0.26)
_glass28 = []
for _c, _a in (('#f2c98a', 0.10), ('#b9cdd8', 0.10), ('#7d8b96', 0.12),
               ('#e8dcc2', 0.08), ('#5d6a72', 0.14)):
    _gm = mat_fade(_c); set_alpha(_gm, _a); _glass28.append(_gm)
_win28 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    _par = _o.parent
    if _par is None or abs(_par.location.z + 13.0) > 0.01:
        continue
    if abs(_par.rotation_euler.y) > 0.01:
        continue
    _wx = _par.location.x + _o.location.x
    _wy = _o.location.y
    _wz = _par.location.z + _o.location.z
    if abs(_wx) > 12.5:
        continue
    # reveal shadow: top + side strips give the opening depth
    _plane12('v28_reveal_top', (0.62, 0.07), _reveal28,
             (_wx, _wy + 0.40, _wz + 0.028))
    _plane12('v28_reveal_side', (0.06, 0.82), _reveal28,
             (_wx - 0.31, _wy, _wz + 0.028))
    # varied glass tint over v19 reflection (warm interiors / cool sky)
    _plane12('v28_glass_tint', (0.56, 0.76),
             _glass28[_win28 % len(_glass28)], (_wx, _wy, _wz + 0.026))
    # sill grime streak below
    if _win28 % 2 == 0:
        _plane12('v28_sill_grime', (R28.uniform(0.3, 0.5),
                 R28.uniform(0.35, 0.7)), _grime28,
                 (_wx + R28.uniform(-0.08, 0.08), _wy - 0.62, _wz + 0.02))
    _win28 += 1
    _bump28('window_cues', 3)
print('e28: windows cued', _win28)

_stone28 = []
for _c, _a in (('#d8c8a8', 0.16), ('#b8a888', 0.16), ('#cbb894', 0.14),
               ('#a89878', 0.15), ('#e2d4b4', 0.12)):
    _sm = mat_fade(_c); set_alpha(_sm, _a); _stone28.append(_sm)
_quo28 = mat_toon('#d3c3a2', 0.92)
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    for _k in range(9):  # stone tone variation patches
        _plane12('v28_stone_patch',
                 (R28.uniform(0.7, 1.6), R28.uniform(0.5, 1.1)),
                 _stone28[R28.randrange(len(_stone28))],
                 (_bx + R28.uniform(-_bw/2 + 0.5, _bw/2 - 0.5),
                  R28.uniform(0.8, max(1.0, _bh - 0.6)), FRONT_Z + 0.018))
        _bump28('stone_patch')
    for _side in (-1, 1):  # corner quoins, alternating proud stones
        _qy = 0.45
        _qi = 0
        while _qy < _bh - 0.3:
            _box12('v28_quoin', (0.30 if _qi % 2 == 0 else 0.22, 0.34, 0.06),
                   _quo28, (_bx + _side * (_bw/2 - 0.14), _qy,
                            FRONT_Z + 0.03))
            _qy += 0.72; _qi += 1
            _bump28('quoin')

# ---- 3. LIGHTING: soft shadows, cool fill, glow falloff ----
try:
    if '_gl10' in dir() and _gl10 is not None:
        try:
            _gl10.mix = -0.92
        except Exception:
            pass
        if 'Mix' in _gl10.inputs:
            _gl10.inputs['Mix'].default_value = -0.92
        print('e28: glare mix -0.92 (softer sun glow falloff)')
except Exception as _e:
    print('e28 WARN glare failed:', _e)

_orig28_apply = apply_shot_light
def apply_shot_light(sid):
    _orig28_apply(sid)
    try:
        # sun angular size -> softer shadow edges (sunset softest)
        sun.data.angle = 0.28 if sid in ('hero', 'cheer') else 0.08
        # fill slightly cool so shadows read slate, never crushed
        fill.data.color = (0.86, 0.92, 1.0)
        # grade: foliage desat pulled same-frame sat -0.016 (proof2);
        # compensate to corpus 0.457, warm day segments back
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.030
        if _CB10 is not None and sid in ('wide', 'hook'):
            _mul28 = (1.022, 1.0, 0.978, 1.0) if sid == 'wide' \
                else (1.010, 1.0, 0.990, 1.0)
            for _idx in (8, 6):
                _cur = _CB10.inputs[_idx].default_value
                _m = _mul28 if _idx == 8 else tuple(
                    1.0 + (_x - 1.0) * 0.5 for _x in _mul28)
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _m[_j] for _j in range(4))
    except Exception as _e:
        print('e28 WARN light/grade failed:', _e)

print('e28 DONE: push to 9.9 r5', E28_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v29: PUSH TO 9.9 round 6.
# Grade to corpus (sat/heat/wide), character/camera/captions
# micro-push, facade lit windows + atmosphere in sightlines.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R29 = random.Random(20261229)
E29_COUNTS = {}
def _bump29(c, n=1): E29_COUNTS[c] = E29_COUNTS.get(c, 0) + n

# ---- 1. FACADE LIT WINDOWS + MULLIONS (sightlines) ----
# Warm interior glow on a subset (reads at sunset, subtle by day)
# + dark mullion cross on every cued window for photoreal density.
_glow29 = mat_fade('#ffc27a'); set_alpha(_glow29, 0.20)
_glow29b = mat_fade('#ffdfae'); set_alpha(_glow29b, 0.14)
_mull29 = mat_fade('#2a2118'); set_alpha(_mull29, 0.55)
_win29 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    _par = _o.parent
    if _par is None or abs(_par.location.z + 13.0) > 0.01:
        continue
    if abs(_par.rotation_euler.y) > 0.01:
        continue
    _wx = _par.location.x + _o.location.x
    _wy = _o.location.y
    _wz = _par.location.z + _o.location.z
    if abs(_wx) > 12.5:
        continue
    if _win29 % 3 != 1:  # ~2/3 lit, varied warmth
        _plane12('v29_win_glow', (0.50, 0.70),
                 _glow29 if _win29 % 2 == 0 else _glow29b,
                 (_wx, _wy, _wz + 0.030))
        _bump29('lit_window')
    _plane12('v29_mull_v', (0.035, 0.78), _mull29, (_wx, _wy, _wz + 0.032))
    _plane12('v29_mull_h', (0.58, 0.035), _mull29, (_wx, _wy, _wz + 0.032))
    _bump29('mullion', 2)
    _win29 += 1
print('e29: windows lit/mullioned', _win29)

# ---- 2. ATMOSPHERE: chimney smoke wisps + plaza sheen ----
_smoke29 = mat_fade('#e8e2d8'); set_alpha(_smoke29, 0.10)
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    for _k in range(3):
        _sx = _bx + R29.uniform(-_bw/2 + 0.4, _bw/2 - 0.4)
        _sy = _bh + 0.55 + _k * 0.42
        _plane12('v29_smoke', (0.55 + _k * 0.45, 0.30 + _k * 0.16),
                 _smoke29, (_sx + _k * 0.22, _sy, FRONT_Z - 0.6))
        _bump29('smoke')

# ---- 3. CHARACTER INTEGRATION: day rim up, shadows grounded ----
try:
    for _sid29 in ('hook', 'wide', 'heat'):
        _s29, _c29 = _RIM_SHOT25[_sid29]
        _RIM_SHOT25[_sid29] = (min(1.15, _s29 * 1.15), _c29)
    set_alpha(_card_shadow20, 0.52)
    set_alpha(_card_core20, 0.47)
    print('e29: day rim up, contact shadows grounded')
except Exception as _e:
    print('e29 WARN rim/shadow failed:', _e)

# ---- 4. GRADE TO CORPUS ----
# v28 batch sat 0.444 vs corpus 0.457 (compensation insufficient);
# heat warmth +0.152 -> ~+0.19; wide +0.006 -> ~+0.03.
# Hook +0.060 / hero +0.209 / cheer +0.199 exact: warmth held,
# sat lift only (cheer 0.462 vs cluster 0.470, touch).
_orig29_apply = apply_shot_light
def apply_shot_light(sid):
    _orig29_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.040 if sid == 'cheer' else 0.090
        if _CB10 is not None:
            if sid == 'heat':
                for _idx, _mul in ((8, (1.018, 1.0, 0.982, 1.0)),
                                   (6, (1.009, 1.0, 0.991, 1.0)),
                                   (4, (1.004, 1.0, 0.996, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'hook':
                for _idx, _mul in ((8, (1.008, 1.0, 0.992, 1.0)),
                                   (6, (1.004, 1.0, 0.996, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'wide':
                for _idx, _mul in ((8, (1.028, 1.0, 0.972, 1.0)),
                                   (6, (1.014, 1.0, 0.986, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e29 WARN grade failed:', _e)

print('e29 DONE: push to 9.9 r6', E29_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v30: PUSH TO 9.9 round 7.
# Hero warmth +0.214 -> ~+0.20, batch sat 0.461 -> 0.457;
# sightline density + sunset lighting; rim sunset up.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R30 = random.Random(20261230)
E30_COUNTS = {}
def _bump30(c, n=1): E30_COUNTS[c] = E30_COUNTS.get(c, 0) + n

# ---- 1. SIGHTLINE DENSITY: awning valances, cafe tables, crates ----
# Striped valance scallops under existing awnings (front row),
# small cafe tables + chairs at plaza edges, stacked crates/barrels
# in hero/cheer foreground sightlines. Paved only, NO grass.
_val30a = mat_fade('#8a4a3a'); set_alpha(_val30a, 0.92)
_val30b = mat_fade('#e8dcc8'); set_alpha(_val30b, 0.92)
for _bx, _bw in zip(b_xs, b_ws):
    if abs(_bx) > 11:
        continue
    _n30 = max(4, int(_bw / 0.55))
    for _i30 in range(_n30):
        _vx = _bx - _bw/2 + 0.35 + _i30 * (_bw - 0.7) / max(1, _n30 - 1)
        _plane12('v30_valance', (0.30, 0.34),
                 _val30a if _i30 % 2 == 0 else _val30b,
                 (_vx, 2.62, FRONT_Z + 0.85))
        _bump30('valance')
_top30 = mat_fade('#d8cfc0'); set_alpha(_top30, 0.95)
_leg30 = mat_fade('#3a332c'); set_alpha(_leg30, 0.95)
for _tx, _tz in ((-4.6, -3.4), (-3.7, -2.6), (4.8, -3.2), (5.7, -2.4),
                 (-5.5, -1.8), (6.5, -1.6)):
    _cyl12('v30_table_top', 0.34, 0.34, 0.035, _top30, (_tx, 0.72, _tz))
    _cyl12('v30_table_leg', 0.03, 0.05, 0.70, _leg30, (_tx, 0.36, _tz))
    _box12('v30_chair', (0.34, 0.45, 0.05), _leg30,
           (_tx + 0.48, 0.42, _tz + 0.1), rot=(0, 0.4, 0))
    _bump30('cafe_table')
_crate30 = mat_fade('#9a7a52'); set_alpha(_crate30, 0.96)
_crate30b = mat_fade('#7d6242'); set_alpha(_crate30b, 0.96)
for _cx, _cz, _s30 in ((-3.9, 0.8, 0.52), (-3.35, 0.75, 0.44),
                        (-3.65, 0.82, 0.40), (4.3, 0.6, 0.5),
                        (4.85, 0.55, 0.42)):
    _cy = _s30/2 if _s30 > 0.43 else 0.52 + _s30/2
    _box12('v30_crate', (_s30, _s30, _s30),
           _crate30 if _cx < 0 else _crate30b,
           (_cx, _cy, _cz), rot=(0, R30.uniform(-0.25, 0.25), 0))
    _bump30('crate')
for _bx30, _bz30 in ((-4.5, 0.4), (5.4, 0.2)):
    _cyl12('v30_barrel', 0.26, 0.30, 0.72, _crate30b, (_bx30, 0.36, _bz30))
    _bump30('barrel')

# ---- 2. SUNSET LIGHTING: festoon + lit-window glow up ----
try:
    _bsdf30 = _bulb25.node_tree.nodes['Principled BSDF']
    for _inp30 in ('Emission Strength',):
        if _inp30 in _bsdf30.inputs:
            _bsdf30.inputs[_inp30].default_value *= 1.35
    set_alpha(_glow29, 0.26)
    set_alpha(_glow29b, 0.19)
    print('e30: festoon/window glow up')
except Exception as _e:
    print('e30 WARN glow failed:', _e)

# ---- 3. CHARACTER: sunset rim up (integration) ----
try:
    for _sid30 in ('hero', 'cheer'):
        _s30, _c30 = _RIM_SHOT25[_sid30]
        _RIM_SHOT25[_sid30] = (min(1.25, _s30 * 1.08), _c30)
    print('e30: sunset rim up',
          {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e30 WARN rim failed:', _e)

# ---- 4. GRADE PRECISION ----
# Hero warmth +0.214 -> ~+0.20 (cool CB), batch sat 0.461 ->
# corpus 0.457 (small sat trim; cheer 0.463 held near cluster).
# Hook +0.068 / wide +0.026 / heat +0.199 / cheer +0.198 exact:
# warmth untouched outside hero.
_orig30_apply = apply_shot_light
def apply_shot_light(sid):
    _orig30_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value -= \
                0.010 if sid == 'cheer' else 0.020
        if _CB10 is not None and sid == 'hero':
            for _idx, _mul in ((8, (0.992, 1.0, 1.008, 1.0)),
                               (6, (0.996, 1.0, 1.004, 1.0)),
                               (4, (0.998, 1.0, 1.002, 1.0))):
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e30 WARN grade failed:', _e)

print('e30 DONE: push to 9.9 r7', E30_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v31: PUSH TO 9.9 round 8.
# Captions audited pixel-exact (y74.01%, h3.91% incl outline) +
# gapless presence fix in gen_captions.py. Grade EXACT: untouched.
# Micro: character rim/contact, sightline life, festoon warmth.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R31 = random.Random(20261231)
E31_COUNTS = {}
def _bump31(c, n=1): E31_COUNTS[c] = E31_COUNTS.get(c, 0) + n

# ---- 1. CHARACTER/CAMERA micro: rim all shots, contact shadow ----
try:
    for _sid31 in list(_RIM_SHOT25):
        _s31, _c31 = _RIM_SHOT25[_sid31]
        _RIM_SHOT25[_sid31] = (min(1.30, _s31 * 1.05), _c31)
    print('e31: rim micro up',
          {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e31 WARN rim failed:', _e)

# ---- 2. WORLD micro: sightline life (pigeons, planters, menu) ----
_pig31 = mat_fade('#6a7078'); set_alpha(_pig31, 0.96)
_pig31b = mat_fade('#4a4e56'); set_alpha(_pig31b, 0.96)
for _px, _pz, _ry in ((-2.8, -1.2, 0.6), (-2.45, -1.5, -0.4),
                       (3.1, -0.9, 2.4), (3.45, -1.3, 1.8),
                       (-4.9, 0.9, 0.2), (5.9, 1.1, -1.1)):
    _cyl12('v31_pigeon', 0.055, 0.075, 0.16, _pig31,
           (_px, 0.10, _pz), rot=(0.5, _ry, 0))
    _cyl12('v31_pigeon_head', 0.035, 0.035, 0.07, _pig31b,
           (_px + 0.07 * math.sin(_ry), 0.20,
            _pz + 0.07 * math.cos(_ry)))
    _bump31('pigeon')
_pot31 = mat_fade('#9a5a40'); set_alpha(_pot31, 0.96)
_flw31 = mat_fade('#c85a6a'); set_alpha(_flw31, 0.95)
_flw31b = mat_fade('#e0a83c'); set_alpha(_flw31b, 0.95)
for _px, _pz in ((-3.3, -2.9), (4.1, -2.7), (-5.9, -0.6), (6.8, -0.4)):
    _cyl12('v31_planter', 0.22, 0.16, 0.34, _pot31, (_px, 0.17, _pz))
    for _i31 in range(7):
        _a31 = R31.uniform(0, 6.28); _r31 = R31.uniform(0.02, 0.16)
        _cyl12('v31_flower', 0.045, 0.045, 0.05,
               _flw31 if _i31 % 2 else _flw31b,
               (_px + _r31 * math.cos(_a31), 0.40,
                _pz + _r31 * math.sin(_a31)))
    _bump31('planter')

# ---- 3. LIGHTING micro: festoon/window glow tiny up ----
try:
    _bsdf31 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf31.inputs['Emission Strength'].default_value *= 1.15
    print('e31: festoon glow micro up')
except Exception as _e:
    print('e31 WARN glow failed:', _e)

print('e31 DONE: push to 9.9 r8', E31_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v32: PUSH TO 9.9 round 9 (final micro).
# Grade EXACT untouched. Captions pixel-exact untouched.
# Micro: character rim, sightline lamps/bollards/bunting, festoon glow.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R32 = random.Random(20261232)
E32_COUNTS = {}
def _bump32(c, n=1): E32_COUNTS[c] = E32_COUNTS.get(c, 0) + n

# ---- 1. CHARACTER micro: rim final nudge ----
try:
    for _sid32 in list(_RIM_SHOT25):
        _s32, _c32 = _RIM_SHOT25[_sid32]
        _RIM_SHOT25[_sid32] = (min(1.32, _s32 * 1.03), _c32)
    print('e32: rim final', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e32 WARN rim failed:', _e)

# ---- 2. WORLD micro: lamps, bollards, bunting at sightline edges ----
_iron32 = mat_fade('#33383e'); set_alpha(_iron32, 0.97)
_globe32 = mat_fade('#ffe2b0'); set_alpha(_globe32, 0.97)
try:
    _g32 = _globe32.node_tree.nodes['Principled BSDF']
    _g32.inputs['Emission Color'].default_value = (1.0, 0.78, 0.45, 1.0)
    _g32.inputs['Emission Strength'].default_value = 0.85
except Exception as _e:
    print('e32 WARN globe emit failed:', _e)
for _lx, _lz in ((-7.6, -0.4), (7.8, -0.2), (-8.6, 2.6), (8.8, 2.8)):
    _cyl12('v32_lamp_post', 0.045, 0.065, 3.1, _iron32, (_lx, 1.55, _lz))
    _cyl12('v32_lamp_cap', 0.02, 0.20, 0.16, _iron32, (_lx, 3.32, _lz))
    _sphere12('v32_lamp_globe', 0.15, _globe32, (_lx, 3.16, _lz))
    _cyl12('v32_lamp_base', 0.13, 0.17, 0.34, _iron32, (_lx, 0.17, _lz))
    _bump32('lamp')
for _bx, _bz in ((-5.6, -2.2), (-4.4, -2.5), (4.6, -2.4), (5.8, -2.1),
                 (-6.9, 0.6), (7.0, 0.8)):
    _cyl12('v32_bollard', 0.085, 0.10, 0.62, _iron32, (_bx, 0.31, _bz))
    _sphere12('v32_bollard_top', 0.09, _iron32, (_bx, 0.64, _bz))
    _bump32('bollard')
_flag32 = [mat_fade(c) for c in ('#b84a42', '#e0e4e8', '#3e5c88')]
for _m32 in _flag32: set_alpha(_m32, 0.96)
for _x0, _x1, _zz, _yy in ((-7.6, -3.4, 1.8, 3.5), (3.6, 7.8, 1.9, 3.5)):
    for _i32 in range(9):
        _t32 = _i32 / 8.0
        _fx = _x0 + (_x1 - _x0) * _t32
        _fy = _yy - 0.35 * math.sin(math.pi * _t32)
        _cyl12('v32_bunting', 0.001, 0.11, 0.26, _flag32[_i32 % 3],
               (_fx, _fy - 0.13, _zz), rot=(0, 0, 0))
        _bump32('bunting')

# ---- 3. LIGHTING micro: festoon glow final nudge ----
try:
    _bsdf32 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf32.inputs['Emission Strength'].default_value *= 1.08
    print('e32: festoon glow final')
except Exception as _e:
    print('e32 WARN glow failed:', _e)

print('e32 DONE: push to 9.9 r9', E32_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v33: PUSH TO 9.9 round 10 (camera/pacing).
# Framing audit vs 50K head centroid x0.50/y0.42: MS heads sat high+left,
# cheer low+large -> story.js look/fov recentered, punch beats earlier
# (heat 128, hero 218, cheer 278). Grade + captions EXACT untouched.
# Character micro: rim nudge. No new assets. Type, 6 shots, push-in,
# paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep foliage held.

E33_COUNTS = {}
try:
    for _sid33 in list(_RIM_SHOT25):
        _s33, _c33 = _RIM_SHOT25[_sid33]
        _RIM_SHOT25[_sid33] = (min(1.34, _s33 * 1.02), _c33)
    E33_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e33: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e33 WARN rim failed:', _e)

print('e33 DONE: push to 9.9 r10', E33_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v34: PUSH TO 9.9 round 11.
# Hook warmth +0.037 -> ~+0.06 (hook-only warm CB; recentered v33
# frame has more sky), batch sat 0.459 -> corpus 0.457 (tiny trim
# non-cheer; cheer 0.468 vs cluster 0.470 held). Other segments
# exact: wide +0.028 / heat +0.191 / hero +0.201 / cheer +0.205.
# Character rim micro. Pacing: second punch beat heat f150 / hero
# f240 (story.js + frames.json). Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep foliage, centred framing held.

E34_COUNTS = {}

# ---- 1. CHARACTER micro: rim nudge ----
try:
    for _sid34 in list(_RIM_SHOT25):
        _s34, _c34 = _RIM_SHOT25[_sid34]
        _RIM_SHOT25[_sid34] = (min(1.36, _s34 * 1.02), _c34)
    E34_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e34: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e34 WARN rim failed:', _e)

# ---- 2. GRADE: hook warmth to day target, sat to corpus ----
_orig34_apply = apply_shot_light
def apply_shot_light(sid):
    _orig34_apply(sid)
    try:
        # proof1: hook +0.059 exact; white clouds pulled sat down
        # (proof subset 0.432) + hero warmth to +0.181 -> compensate
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.010 if sid == 'cheer' else 0.050
        if _CB10 is not None and sid in ('hook', 'hero', 'wide'):
            _muls34 = {'hook': ((8, (1.010, 1.0, 0.990, 1.0)),
                                (6, (1.005, 1.0, 0.995, 1.0)),
                                (4, (1.002, 1.0, 0.998, 1.0))),
                       'hero': ((8, (1.008, 1.0, 0.992, 1.0)),
                                (6, (1.004, 1.0, 0.996, 1.0))),
                       'wide': ((8, (0.996, 1.0, 1.004, 1.0)),)}[sid]
            for _idx, _mul in _muls34:
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e34 WARN grade failed:', _e)

# ---- 3. TINY HOURGLASS supplement (BIOxb9noVh4, user Dec 13) ----
# Took: stylized puffy cumulus clouds + background crowd density.
# NOT took: caption position / golden grade / character size —
# 50K measured values govern (y74%, segment warmth, framing).
try:
    _cloud34 = mat_fade('#f9ecdc'); set_alpha(_cloud34, 0.88)
    _cloud34b = mat_fade('#eeddc8'); set_alpha(_cloud34b, 0.84)
    for _cm34 in (_cloud34, _cloud34b):  # warm self-light: no blue-grey sunset blobs (proof1)
        _cb34 = _cm34.node_tree.nodes['Principled BSDF']
        _cb34.inputs['Emission Color'].default_value = hexc('#f3ddc2')
        _cb34.inputs['Emission Strength'].default_value = 0.38
    for _cx34, _cy34, _s34 in ((-15, 18.5, 0.98), (-6, 21, 0.78),
                               (4, 19.5, 1.1), (13, 22, 0.86),
                               (19, 17.5, 0.7), (-20, 22.5, 0.74)):
        for _dx34, _dy34, _r34 in ((0, 0, 2.2), (-2.0, -0.35, 1.55),
                                   (2.0, -0.3, 1.7), (-0.9, 0.65, 1.5),
                                   (1.0, 0.7, 1.35)):
            _sphere12('v34_cloud', _r34 * _s34,
                      _cloud34 if _dy34 >= 0 else _cloud34b,
                      (_cx34 + _dx34 * _s34, _cy34 + _dy34 * _s34, -27),
                      scale=(1.25, 0.62, 0.7))
            E34_COUNTS['cloud'] = E34_COUNTS.get('cloud', 0) + 1
    print('e34: puffy clouds', E34_COUNTS.get('cloud'))
except Exception as _e:
    print('e34 WARN clouds failed:', _e)
try:
    import random as _rnd34
    _R34 = _rnd34.Random(20261234)
    _skin34 = mat_fade('#f2ede2'); set_alpha(_skin34, 0.97)
    _crowd34 = [mat_fade(c) for c in
                ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a')]
    for _m34 in _crowd34:
        set_alpha(_m34, 0.97)
    for _i34 in range(44):
        _x34 = -10.5 + (_i34 % 22) * 1.0 + _R34.uniform(-0.22, 0.22)
        _z34 = -5.2 - (_i34 // 22) * 2.1 + _R34.uniform(-0.4, 0.4)
        if abs(_x34) < 1.6 and _z34 > -6.5:
            continue  # keep centre sightline clear
        _h34 = _R34.uniform(0.92, 1.08)
        _cyl12('v34_crowd_body', 0.13, 0.17, 0.52 * _h34,
               _crowd34[_i34 % 5], (_x34, 0.26 * _h34, _z34))
        _sphere12('v34_crowd_head', 0.135, _skin34,
                  (_x34, 0.52 * _h34 + 0.12, _z34), scale=(1.25, 0.85, 0.9))
        E34_COUNTS['crowd'] = E34_COUNTS.get('crowd', 0) + 1
    print('e34: background crowd', E34_COUNTS.get('crowd'))
except Exception as _e:
    print('e34 WARN crowd failed:', _e)

print('e34 DONE: push to 9.9 r11', E34_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v35: PUSH TO 9.9 round 12.
# Tiny Hourglass deeper costume construction is in web/toon.js
# (collar band, epaulettes, side seams, satchel strap, stronger
# form shading; cards re-exported). Here: crowd repositioned into
# sightlines (v34 crowd hid behind trees at z=-5.2/-7.3), grade
# sat 0.465 -> corpus 0.457, wide +0.051 -> ~+0.03, hero
# +0.211 -> +0.20. Hook/heat/cheer hold. Captions timing EXACT
# untouched (shadow micro only, in captions.ass). No new assets.
# Type, 6 shots, push-in, paved plaza NO grass, sun disc, AgX,
# CAFE/HOTEL, deep foliage, puffy clouds held.

E35_COUNTS = {}

# ---- 1. GRADE: sat to corpus, wide/hero warmth settle ----
_orig35_apply = apply_shot_light
def apply_shot_light(sid):
    _orig35_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value -= \
                0.010 if sid == 'cheer' else 0.030
        if _CB10 is not None and sid in ('wide', 'hero'):
            _muls35 = {'wide': ((8, (0.992, 1.0, 1.008, 1.0)),
                                (6, (0.996, 1.0, 1.004, 1.0))),
                       'hero': ((8, (0.994, 1.0, 1.006, 1.0)),
                                (6, (0.997, 1.0, 1.003, 1.0)))}[sid]
            for _idx, _mul in _muls35:
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e35 WARN grade failed:', _e)

# ---- 2. CROWD into sightlines: plaza edges + centre-back gaps ----
# v34 crowd sat at z=-5.2/-7.3 behind the tree line (weak read).
# Delete and rebuild nearer (z=-2.4..-3.6), along both plaza
# edges and the back gaps flanking the tower, clear of cast centre.
try:
    _gone35 = 0
    for _o35 in list(bpy.data.objects):
        if _o35.name.startswith('v34_crowd'):
            bpy.data.objects.remove(_o35, do_unlink=True)
            _gone35 += 1
    E35_COUNTS['crowd_removed'] = _gone35
    import random as _rnd35
    _R35 = _rnd35.Random(20261235)
    _skin35 = mat_fade('#f2ede2'); set_alpha(_skin35, 0.97)
    _crowd35 = [mat_fade(c) for c in
                ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a',
                 '#7d4a4a', '#4a5a6a')]
    for _m35 in _crowd35:
        set_alpha(_m35, 0.97)
    # proof1: edge placement still hidden behind props/trees.
    # Mid-ground rows behind cast (Tiny Hourglass army read):
    # heads peek between/around cast in MS, full row in wide.
    _spots35 = []
    for _i35 in range(13):   # front crowd row
        _spots35.append((-3.3 + _i35 * 0.55, -2.05))
    for _i35 in range(12):   # back crowd row, offset
        _spots35.append((-3.05 + _i35 * 0.55, -2.85))
    for _i35 in range(10):   # third row, tower-flank gaps
        _x35 = -3.6 + _i35 * 0.8
        if abs(_x35) < 1.2:
            continue
        _spots35.append((_x35, -3.7))
    for _i35, (_x35, _z35) in enumerate(_spots35):
        _x35 += _R35.uniform(-0.14, 0.14)
        _z35 += _R35.uniform(-0.18, 0.18)
        _h35 = _R35.uniform(0.95, 1.12)
        _cyl12('v35_crowd_body', 0.14, 0.185, 0.56 * _h35,
               _crowd35[_i35 % 7], (_x35, 0.28 * _h35, _z35))
        _sphere12('v35_crowd_head', 0.145, _skin35,
                  (_x35, 0.56 * _h35 + 0.13, _z35), scale=(1.28, 0.85, 0.9))
        E35_COUNTS['crowd'] = E35_COUNTS.get('crowd', 0) + 1
    print('e35: crowd repositioned', E35_COUNTS)
except Exception as _e:
    print('e35 WARN crowd failed:', _e)

print('e35 DONE: push to 9.9 r12', E35_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v36: PUSH TO 9.9 round 13.
# Costume micro-push is in web/toon.js layer36 (belt+buckle detail,
# pocket flaps, cuff bands, placket buttons; cards re-exported).
# Captions visual polish in gen_captions.py/captions.ass (spacing,
# soft shadow; timing/words/position EXACT untouched). Here: wide
# warmth +0.042 -> ~+0.03 cool CB, batch sat 0.459 -> 0.457 trim,
# crowd left-flank rows into sightlines + de-pawn trim (hem bands,
# caps, colour variety). Hook/heat/hero/cheer hold. No new assets.
# Type, 6 shots, push-in, paved plaza NO grass, sun disc, AgX,
# CAFE/HOTEL, deep foliage, puffy clouds held.

E36_COUNTS = {}

# ---- 1. GRADE: wide warmth settle, sat to corpus ----
_orig36_apply = apply_shot_light
def apply_shot_light(sid):
    _orig36_apply(sid)
    try:
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value -= 0.005
        if _CB10 is not None and sid == 'wide':
            for _idx, _mul in ((8, (0.990, 1.0, 1.010, 1.0)),
                               (6, (0.995, 1.0, 1.005, 1.0))):
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e36 WARN grade failed:', _e)

# ---- 2. CROWD left flank + de-pawn trim ----
# v35 crowd reads right of cast; left rows hid behind trees/cast.
# Add left-flank rows in the open plaza sightline (x<=-3.9, clear of
# cast centre/faces) and give every crowd figure a hem trim band +
# cap on alternate heads so they read as dressed people, not pawns.
try:
    import random as _rnd36
    _R36 = _rnd36.Random(20261236)
    _skin36 = mat_fade('#f2ede2'); set_alpha(_skin36, 0.97)
    _body36 = [mat_fade(c) for c in
               ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a',
                '#7d4a4a', '#4a5a6a', '#74624a', '#4f5e73')]
    _trim36 = [mat_fade(c) for c in
               ('#e8dcc0', '#c9a24e', '#e5c158', '#d8c9a8', '#b8c4c9')]
    for _m36 in _body36 + _trim36:
        set_alpha(_m36, 0.97)

    def _figure36(_x, _z, _i):
        _h = _R36.uniform(0.95, 1.12)
        _r = _R36.uniform(0.13, 0.16)
        _cyl12('v36_crowd_body', _r, _r + 0.045, 0.56 * _h,
               _body36[_i % len(_body36)], (_x, 0.28 * _h, _z))
        _cyl12('v36_crowd_hem', _r + 0.052, _r + 0.058, 0.055,
               _trim36[_i % len(_trim36)], (_x, 0.055, _z))
        _sphere12('v36_crowd_head', 0.145, _skin36,
                  (_x, 0.56 * _h + 0.13, _z), scale=(1.28, 0.85, 0.9))
        if _i % 2 == 0:
            _sphere12('v36_crowd_cap', 0.15,
                      _body36[(_i + 3) % len(_body36)],
                      (_x, 0.56 * _h + 0.225, _z), scale=(1.32, 0.42, 0.95))
        E36_COUNTS['crowd_left'] = E36_COUNTS.get('crowd_left', 0) + 1

    # v36.1: proof1 left flank at x<=-3.9 was out of frame; move into
    # the visible left sightline, peeking left of / between cast pairs
    _spots36 = []
    for _i36 in range(4):    # left of cast, mid-ground
        _spots36.append((-2.90 + _i36 * 0.52, -2.15))
    for _i36 in range(4):    # back row offset, tower-flank gap
        _spots36.append((-3.10 + _i36 * 0.52, -3.00))
    for _i36 in range(3):    # centre-left gap behind cast pairs
        _spots36.append((-1.30 + _i36 * 0.52, -3.45))
    for _i36 in range(3):    # v36.4 left foreground plaza (only open
        _spots36.append((-2.75 + _i36 * 0.50, 1.35))  # left sightline)
    for _i36, (_x36, _z36) in enumerate(_spots36):
        _figure36(_x36 + _R36.uniform(-0.10, 0.10),
                  _z36 + _R36.uniform(-0.14, 0.14), _i36)

    # de-pawn the existing v35 rows in place: hem band + alternate caps
    _bodies36 = [o for o in bpy.data.objects
                 if o.name.startswith('v35_crowd_body')]
    _heads36 = [o for o in bpy.data.objects
                if o.name.startswith('v35_crowd_head')]
    for _i36, _o36 in enumerate(_bodies36):
        _l36 = _o36.location
        _cyl12('v36_crowd_hem', 0.238, 0.244, 0.055,
               _trim36[_i36 % len(_trim36)], (_l36.x, 0.055, _l36.z))
        E36_COUNTS['hem_bands'] = E36_COUNTS.get('hem_bands', 0) + 1
    for _i36, _o36 in enumerate(_heads36):
        if _i36 % 2:
            continue
        _l36 = _o36.location
        _sphere12('v36_crowd_cap', 0.15,
                  _body36[(_i36 + 3) % len(_body36)],
                  (_l36.x, _l36.y + 0.095, _l36.z), scale=(1.32, 0.42, 0.95))
        E36_COUNTS['caps'] = E36_COUNTS.get('caps', 0) + 1
    print('e36: crowd left flank + de-pawn', E36_COUNTS)
except Exception as _e:
    print('e36 WARN crowd failed:', _e)

print('e36 DONE: push to 9.9 r13', E36_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v37: PUSH TO 9.9 round 14.
# Lighting/camera/pacing 9.7 -> 9.9 micro-push. Pacing/camera beats
# in web/story.js (2nd punch beat hook/aerial/diagram/cheer; frames.json
# fov patched to match). Here: rim x1.02, festoon glow x1.06, plaza
# lamp row at sightline edges (world detail). Grade EXACT untouched.
# Captions timing EXACT untouched. No new assets. Type, 6 shots,
# push-in, paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep
# foliage, puffy clouds, layered costumes, crowd rows held.

E37_COUNTS = {}

# ---- 1. LIGHTING micro: rim + festoon glow ----
try:
    for _sid37 in list(_RIM_SHOT25):
        _s37, _c37 = _RIM_SHOT25[_sid37]
        _RIM_SHOT25[_sid37] = (min(1.38, _s37 * 1.02), _c37)
    E37_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e37: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e37 WARN rim failed:', _e)
try:
    _bsdf37 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf37.inputs['Emission Strength'].default_value *= 1.06
    print('e37: festoon glow up')
except Exception as _e:
    print('e37 WARN glow failed:', _e)

# ---- 2. WORLD detail: plaza lamp row, sightline edges ----
try:
    _iron37 = mat_fade('#33383e'); set_alpha(_iron37, 0.97)
    _globe37 = mat_fade('#ffe2b0'); set_alpha(_globe37, 0.97)
    try:
        _g37 = _globe37.node_tree.nodes['Principled BSDF']
        _g37.inputs['Emission Color'].default_value = (1.0, 0.78, 0.45, 1.0)
        _g37.inputs['Emission Strength'].default_value = 0.9
    except Exception as _e:
        print('e37 WARN globe emit failed:', _e)
    for _lx, _lz in ((-6.4, -3.6), (6.6, -3.4), (-5.2, 3.9), (5.4, 4.1)):
        _cyl12('v37_lamp_post', 0.04, 0.06, 2.9, _iron37, (_lx, 1.45, _lz))
        _cyl12('v37_lamp_cap', 0.02, 0.19, 0.15, _iron37, (_lx, 3.10, _lz))
        _sphere12('v37_lamp_globe', 0.14, _globe37, (_lx, 2.95, _lz))
        _cyl12('v37_lamp_base', 0.12, 0.16, 0.32, _iron37, (_lx, 0.16, _lz))
        E37_COUNTS['lamp'] = E37_COUNTS.get('lamp', 0) + 1
    print('e37: lamp row', E37_COUNTS)
except Exception as _e:
    print('e37 WARN lamps failed:', _e)

print('e37 DONE: push to 9.9 r14', E37_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v38: PUSH TO 9.9 round 15.
# Remaining-flaw micro vs Ricks + Tiny Hourglass: atmosphere dust motes
# in sun sightlines, diagram/foreground edge props (sparse centre shot),
# rim x1.01. Grade EXACT untouched. Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass, sun
# disc, AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered
# costumes, crowd rows held.

E38_COUNTS = {}

# ---- 1. ATMOSPHERE: warm dust motes drifting in light ----
try:
    import random as _rnd38
    _rnd38.seed(38)
    _mote38 = mat_fade('#ffe9c4'); set_alpha(_mote38, 0.55)
    try:
        _mb38 = _mote38.node_tree.nodes['Principled BSDF']
        _mb38.inputs['Emission Color'].default_value = (1.0, 0.85, 0.55, 1.0)
        _mb38.inputs['Emission Strength'].default_value = 0.55
    except Exception as _e:
        print('e38 WARN mote emit failed:', _e)
    for _i38 in range(90):
        _sphere12('v38_mote', _rnd38.uniform(0.008, 0.02), _mote38,
                  (_rnd38.uniform(-5.5, 5.5), _rnd38.uniform(0.4, 3.4),
                   _rnd38.uniform(-4.5, 3.5)))
        E38_COUNTS['mote'] = E38_COUNTS.get('mote', 0) + 1
    print('e38: motes', E38_COUNTS)
except Exception as _e:
    print('e38 WARN motes failed:', _e)

# ---- 2. EDGE PROPS: planters + crates framing sightlines ----
try:
    _wood38 = mat_fade('#8a5a34'); set_alpha(_wood38, 0.97)
    _leaf38 = mat_fade('#2e5d3a'); set_alpha(_leaf38, 0.97)
    _terra38 = mat_fade('#b05c38'); set_alpha(_terra38, 0.97)
    for _px, _pz in ((-4.6, 2.6), (4.7, 2.4), (-5.6, -1.8), (5.7, -2.0)):
        _box12('v38_planter', (0.9, 0.45, 0.45), _wood38, (_px, 0.23, _pz))
        for _ox in (-0.28, 0.0, 0.28):
            _sphere12('v38_shrub', 0.24, _leaf38, (_px + _ox, 0.62, _pz),
                      scale=(1, 0.8, 1))
        E38_COUNTS['planter'] = E38_COUNTS.get('planter', 0) + 1
    for _cx, _cz, _cy in ((-3.9, 3.4, 0.26), (4.0, 3.5, 0.26),
                           (-3.9, 3.4, 0.78)):
        _box12('v38_crate', (0.52, 0.52, 0.52), _terra38, (_cx, _cy, _cz),
               rot=(0, 0.2, 0))
        E38_COUNTS['crate'] = E38_COUNTS.get('crate', 0) + 1
    print('e38: edge props', E38_COUNTS)
except Exception as _e:
    print('e38 WARN props failed:', _e)

# ---- 3. CHARACTER micro: rim x1.01 ----
try:
    for _sid38 in list(_RIM_SHOT25):
        _s38, _c38 = _RIM_SHOT25[_sid38]
        _RIM_SHOT25[_sid38] = (min(1.40, _s38 * 1.01), _c38)
    E38_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e38: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e38 WARN rim failed:', _e)

print('e38 DONE: push to 9.9 r15', E38_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v39: PUSH TO 9.9 round 16.
# Micro vs Ricks + Tiny Hourglass: character rim x1.01, warm leaf
# litter on plaza edges, window flower boxes in sightlines, lamp
# glow micro. Grade EXACT untouched. Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass, sun
# disc, AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered
# costumes, crowd rows, dust motes held.

E39_COUNTS = {}

# ---- 1. CHARACTER micro: rim x1.01 ----
try:
    for _sid39 in list(_RIM_SHOT25):
        _s39, _c39 = _RIM_SHOT25[_sid39]
        _RIM_SHOT25[_sid39] = (min(1.40, _s39 * 1.01), _c39)
    E39_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e39: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e39 WARN rim failed:', _e)

# ---- 2. WORLD micro: warm leaf litter, plaza edges only ----
try:
    import random as _rnd39
    _rnd39.seed(39)
    _leafcols39 = ['#b5762e', '#9c5a24', '#c48a3a', '#8a6a2a']
    _leafmats39 = []
    for _lc39 in _leafcols39:
        _lm39 = mat_fade(_lc39); set_alpha(_lm39, 0.95)
        _leafmats39.append(_lm39)
    for _i39 in range(140):
        _side39 = _rnd39.choice([-1, 1])
        _x39 = _side39 * _rnd39.uniform(2.6, 6.2)
        _z39 = _rnd39.uniform(-4.0, 4.2)
        _sphere12('v39_leaf', _rnd39.uniform(0.05, 0.11),
                  _rnd39.choice(_leafmats39), (_x39, 0.015, _z39),
                  scale=(1, 0.12, 0.7))
        E39_COUNTS['leaf'] = E39_COUNTS.get('leaf', 0) + 1
    print('e39: leaf litter', E39_COUNTS)
except Exception as _e:
    print('e39 WARN leaf failed:', _e)

# ---- 3. WORLD micro: window flower boxes, facade sightlines ----
try:
    _boxm39 = mat_fade('#6e4526'); set_alpha(_boxm39, 0.97)
    _fl39 = mat_fade('#c24a5e'); set_alpha(_fl39, 0.97)
    _gr39 = mat_fade('#2e5d3a'); set_alpha(_gr39, 0.97)
    for _fx39, _fy39, _fz39 in ((-5.8, 2.1, -6.4), (-3.4, 2.1, -6.4),
                                 (3.6, 2.1, -6.4), (5.9, 2.1, -6.4),
                                 (-4.6, 3.3, -6.4), (4.8, 3.3, -6.4)):
        _box12('v39_flowerbox', (0.85, 0.22, 0.3), _boxm39,
               (_fx39, _fy39, _fz39))
        for _ox39 in (-0.3, -0.1, 0.1, 0.3):
            _sphere12('v39_flower', 0.09, _fl39,
                      (_fx39 + _ox39, _fy39 + 0.16, _fz39),
                      scale=(1, 0.75, 1))
            _sphere12('v39_leafball', 0.11, _gr39,
                      (_fx39 + _ox39 * 0.8, _fy39 + 0.1, _fz39 + 0.05),
                      scale=(1, 0.7, 1))
        E39_COUNTS['flowerbox'] = E39_COUNTS.get('flowerbox', 0) + 1
    print('e39: flower boxes', E39_COUNTS)
except Exception as _e:
    print('e39 WARN flowerbox failed:', _e)

print('e39 DONE: push to 9.9 r16', E39_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v40: PUSH TO 9.9 round 17.
# Micro vs Ricks + Tiny Hourglass: festoon bulb strings in bg
# sightlines (colour richness), cafe awning scallop trim, pigeon
# life detail, lamp hanging baskets. Grade EXACT untouched.
# Captions timing EXACT untouched. No new assets. Type, 6 shots,
# push-in, paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep
# foliage, puffy clouds, layered costumes, crowd, dust motes held.

E40_COUNTS = {}

# ---- 1. COLOUR micro: festoon bulb strings, bg sightlines ----
try:
    import math as _m40
    _bulb40 = mat_fade('#ffd9a0'); set_alpha(_bulb40, 0.97)
    _bb40 = _bulb40.node_tree.nodes['Principled BSDF']
    _bb40.inputs['Emission Color'].default_value = (1.0, 0.76, 0.42, 1.0)
    _bb40.inputs['Emission Strength'].default_value = 1.0
    _sock40 = mat_fade('#2c2620'); set_alpha(_sock40, 0.97)
    for _z40, _yt40 in ((-5.4, 3.65), (-4.4, 3.35)):
        for _i40 in range(27):
            _x40 = -6.5 + _i40 * 0.5
            _sag40 = 0.38 * (1 - (_x40 / 6.5) ** 2)
            _y40 = _yt40 - _sag40
            _sphere12('v40_bulb', 0.055, _bulb40, (_x40, _y40, _z40))
            _sphere12('v40_socket', 0.032, _sock40,
                      (_x40, _y40 + 0.07, _z40), scale=(1, 1.4, 1))
            E40_COUNTS['bulb'] = E40_COUNTS.get('bulb', 0) + 1
    print('e40: festoon bulbs', E40_COUNTS)
except Exception as _e:
    print('e40 WARN festoon failed:', _e)

# ---- 2. WORLD micro: cafe awning scallop trim ----
try:
    _cream40 = mat_fade('#f2e4c8'); set_alpha(_cream40, 0.97)
    _red40 = mat_fade('#b03a30'); set_alpha(_red40, 0.97)
    for _i40 in range(25):
        _x40 = -6.0 + _i40 * 0.5
        _sphere12('v40_scallop', 0.16,
                  _cream40 if _i40 % 2 else _red40,
                  (_x40, 1.82, -6.22), scale=(1, 0.62, 0.55))
        E40_COUNTS['scallop'] = E40_COUNTS.get('scallop', 0) + 1
    print('e40: awning scallops', E40_COUNTS)
except Exception as _e:
    print('e40 WARN scallop failed:', _e)

# ---- 3. LIFE micro: pigeons, plaza edges ----
try:
    import random as _rnd40
    _rnd40.seed(40)
    _pig40 = mat_fade('#7d8794'); set_alpha(_pig40, 0.97)
    _pigh40 = mat_fade('#4d6472'); set_alpha(_pigh40, 0.97)
    for _i40 in range(9):
        _side40 = _rnd40.choice([-1, 1])
        _x40 = _side40 * _rnd40.uniform(3.0, 5.6)
        _z40 = _rnd40.uniform(1.4, 3.6)
        _sphere12('v40_pigeon', 0.095, _pig40, (_x40, 0.10, _z40),
                  scale=(1, 0.82, 1.35))
        _sphere12('v40_pigeon_head', 0.052, _pigh40,
                  (_x40, 0.20, _z40 + 0.10))
        E40_COUNTS['pigeon'] = E40_COUNTS.get('pigeon', 0) + 1
    print('e40: pigeons', E40_COUNTS)
except Exception as _e:
    print('e40 WARN pigeon failed:', _e)

# ---- 4. WORLD micro: hanging baskets on lamp posts ----
try:
    _gr40 = mat_fade('#2e5d3a'); set_alpha(_gr40, 0.97)
    _fl40 = mat_fade('#d45a72'); set_alpha(_fl40, 0.97)
    for _lx40, _lz40 in ((-7.6, -0.4), (7.8, -0.2),
                         (-8.6, 2.6), (8.8, 2.8)):
        _sphere12('v40_basket', 0.24, _gr40, (_lx40, 2.45, _lz40),
                  scale=(1, 0.72, 1))
        for _ox40, _oz40 in ((-0.14, 0.05), (0.12, -0.08),
                             (0.02, 0.15), (-0.05, -0.14)):
            _sphere12('v40_basket_flower', 0.06, _fl40,
                      (_lx40 + _ox40, 2.60, _lz40 + _oz40))
        E40_COUNTS['basket'] = E40_COUNTS.get('basket', 0) + 1
    print('e40: lamp baskets', E40_COUNTS)
except Exception as _e:
    print('e40 WARN basket failed:', _e)

print('e40 DONE: push to 9.9 r17', E40_COUNTS)
sys.stdout.flush()

# Own-kit part e_cards_cam_v41: PUSH TO 9.9 round 18.
# Camera/captions/pacing micro: 3rd punch beat per shot (story.js
# PUNCH3 + frames.json fov -0.6 smooth 6f at f44/98/165/206/306,
# push-in only, centred), caption visual polish (outline 9->10,
# shadow alpha &H73->&H66; timing/words/position EXACT untouched),
# hex aperture blades for bokeh polish. Grade EXACT untouched.
# No new assets. Type, 6 shots, paved plaza NO grass, sun disc,
# AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered costumes,
# crowd rows, dust motes, festoon bulbs held.

E41_COUNTS = {}

# ---- CAMERA micro: hex bokeh aperture blades ----
try:
    camd.dof.aperture_blades = 6
    E41_COUNTS['aperture_blades'] = 6
    print('e41: aperture blades', E41_COUNTS)
except Exception as _e:
    print('e41 WARN aperture failed:', _e)

print('e41 DONE: push to 9.9 r18', E41_COUNTS)
sys.stdout.flush()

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
        _rim = o.active_material.node_tree.nodes.get('RIMIMG')
        if _rim is not None: _rim.image = IMG_CACHE[path]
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
