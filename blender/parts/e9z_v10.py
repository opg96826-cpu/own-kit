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
