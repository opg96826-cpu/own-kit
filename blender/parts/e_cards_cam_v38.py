# Own-kit part e_cards_cam_v38: PUSH TO 9.9 round 15.
# Remaining-flaw micro vs Ricks + Tiny Hourglass: atmosphere dust motes
# in sun sightlines, diagram/foreground edge props (sparse centre shot),
# rim x1.01. Grade EXACT untouched. Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass, sun
# disc, AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered
# costumes, crowd rows held.

E38_COUNTS = {}

# ---- 1. ATMOSPHERE: warm dust motes drifting in light ----
try:
    import random as _rnd38
    _rnd38.seed(38)
    _mote38 = mat_fade('#ffe9c4'); set_alpha(_mote38, 0.55)
    try:
        _mb38 = _mote38.node_tree.nodes['Principled BSDF']
        _mb38.inputs['Emission Color'].default_value = (1.0, 0.85, 0.55, 1.0)
        _mb38.inputs['Emission Strength'].default_value = 0.55
    except Exception as _e:
        print('e38 WARN mote emit failed:', _e)
    for _i38 in range(90):
        _sphere12('v38_mote', _rnd38.uniform(0.008, 0.02), _mote38,
                  (_rnd38.uniform(-5.5, 5.5), _rnd38.uniform(0.4, 3.4),
                   _rnd38.uniform(-4.5, 3.5)))
        E38_COUNTS['mote'] = E38_COUNTS.get('mote', 0) + 1
    print('e38: motes', E38_COUNTS)
except Exception as _e:
    print('e38 WARN motes failed:', _e)

# ---- 2. EDGE PROPS: planters + crates framing sightlines ----
try:
    _wood38 = mat_fade('#8a5a34'); set_alpha(_wood38, 0.97)
    _leaf38 = mat_fade('#2e5d3a'); set_alpha(_leaf38, 0.97)
    _terra38 = mat_fade('#b05c38'); set_alpha(_terra38, 0.97)
    for _px, _pz in ((-4.6, 2.6), (4.7, 2.4), (-5.6, -1.8), (5.7, -2.0)):
        _box12('v38_planter', (0.9, 0.45, 0.45), _wood38, (_px, 0.23, _pz))
        for _ox in (-0.28, 0.0, 0.28):
            _sphere12('v38_shrub', 0.24, _leaf38, (_px + _ox, 0.62, _pz),
                      scale=(1, 0.8, 1))
        E38_COUNTS['planter'] = E38_COUNTS.get('planter', 0) + 1
    for _cx, _cz, _cy in ((-3.9, 3.4, 0.26), (4.0, 3.5, 0.26),
                           (-3.9, 3.4, 0.78)):
        _box12('v38_crate', (0.52, 0.52, 0.52), _terra38, (_cx, _cy, _cz),
               rot=(0, 0.2, 0))
        E38_COUNTS['crate'] = E38_COUNTS.get('crate', 0) + 1
    print('e38: edge props', E38_COUNTS)
except Exception as _e:
    print('e38 WARN props failed:', _e)

# ---- 3. CHARACTER micro: rim x1.01 ----
try:
    for _sid38 in list(_RIM_SHOT25):
        _s38, _c38 = _RIM_SHOT25[_sid38]
        _RIM_SHOT25[_sid38] = (min(1.40, _s38 * 1.01), _c38)
    E38_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e38: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e38 WARN rim failed:', _e)

print('e38 DONE: push to 9.9 r15', E38_COUNTS)
sys.stdout.flush()
