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
