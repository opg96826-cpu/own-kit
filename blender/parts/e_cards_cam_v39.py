# Own-kit part e_cards_cam_v39: PUSH TO 9.9 round 16.
# Micro vs Ricks + Tiny Hourglass: character rim x1.01, warm leaf
# litter on plaza edges, window flower boxes in sightlines, lamp
# glow micro. Grade EXACT untouched. Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass, sun
# disc, AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered
# costumes, crowd rows, dust motes held.

E39_COUNTS = {}

# ---- 1. CHARACTER micro: rim x1.01 ----
try:
    for _sid39 in list(_RIM_SHOT25):
        _s39, _c39 = _RIM_SHOT25[_sid39]
        _RIM_SHOT25[_sid39] = (min(1.40, _s39 * 1.01), _c39)
    E39_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e39: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e39 WARN rim failed:', _e)

# ---- 2. WORLD micro: warm leaf litter, plaza edges only ----
try:
    import random as _rnd39
    _rnd39.seed(39)
    _leafcols39 = ['#b5762e', '#9c5a24', '#c48a3a', '#8a6a2a']
    _leafmats39 = []
    for _lc39 in _leafcols39:
        _lm39 = mat_fade(_lc39); set_alpha(_lm39, 0.95)
        _leafmats39.append(_lm39)
    for _i39 in range(140):
        _side39 = _rnd39.choice([-1, 1])
        _x39 = _side39 * _rnd39.uniform(2.6, 6.2)
        _z39 = _rnd39.uniform(-4.0, 4.2)
        _sphere12('v39_leaf', _rnd39.uniform(0.05, 0.11),
                  _rnd39.choice(_leafmats39), (_x39, 0.015, _z39),
                  scale=(1, 0.12, 0.7))
        E39_COUNTS['leaf'] = E39_COUNTS.get('leaf', 0) + 1
    print('e39: leaf litter', E39_COUNTS)
except Exception as _e:
    print('e39 WARN leaf failed:', _e)

# ---- 3. WORLD micro: window flower boxes, facade sightlines ----
try:
    _boxm39 = mat_fade('#6e4526'); set_alpha(_boxm39, 0.97)
    _fl39 = mat_fade('#c24a5e'); set_alpha(_fl39, 0.97)
    _gr39 = mat_fade('#2e5d3a'); set_alpha(_gr39, 0.97)
    for _fx39, _fy39, _fz39 in ((-5.8, 2.1, -6.4), (-3.4, 2.1, -6.4),
                                 (3.6, 2.1, -6.4), (5.9, 2.1, -6.4),
                                 (-4.6, 3.3, -6.4), (4.8, 3.3, -6.4)):
        _box12('v39_flowerbox', (0.85, 0.22, 0.3), _boxm39,
               (_fx39, _fy39, _fz39))
        for _ox39 in (-0.3, -0.1, 0.1, 0.3):
            _sphere12('v39_flower', 0.09, _fl39,
                      (_fx39 + _ox39, _fy39 + 0.16, _fz39),
                      scale=(1, 0.75, 1))
            _sphere12('v39_leafball', 0.11, _gr39,
                      (_fx39 + _ox39 * 0.8, _fy39 + 0.1, _fz39 + 0.05),
                      scale=(1, 0.7, 1))
        E39_COUNTS['flowerbox'] = E39_COUNTS.get('flowerbox', 0) + 1
    print('e39: flower boxes', E39_COUNTS)
except Exception as _e:
    print('e39 WARN flowerbox failed:', _e)

print('e39 DONE: push to 9.9 r16', E39_COUNTS)
sys.stdout.flush()
