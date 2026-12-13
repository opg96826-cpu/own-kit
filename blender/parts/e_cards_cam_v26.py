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
