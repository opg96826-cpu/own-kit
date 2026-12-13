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
