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
