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
