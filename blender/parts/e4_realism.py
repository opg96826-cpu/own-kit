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
