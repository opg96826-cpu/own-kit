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
