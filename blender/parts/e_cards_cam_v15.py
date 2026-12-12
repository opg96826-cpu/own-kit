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
