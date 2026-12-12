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
