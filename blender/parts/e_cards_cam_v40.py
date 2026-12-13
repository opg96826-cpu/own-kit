# Own-kit part e_cards_cam_v40: PUSH TO 9.9 round 17.
# Micro vs Ricks + Tiny Hourglass: festoon bulb strings in bg
# sightlines (colour richness), cafe awning scallop trim, pigeon
# life detail, lamp hanging baskets. Grade EXACT untouched.
# Captions timing EXACT untouched. No new assets. Type, 6 shots,
# push-in, paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep
# foliage, puffy clouds, layered costumes, crowd, dust motes held.

E40_COUNTS = {}

# ---- 1. COLOUR micro: festoon bulb strings, bg sightlines ----
try:
    import math as _m40
    _bulb40 = mat_fade('#ffd9a0'); set_alpha(_bulb40, 0.97)
    _bb40 = _bulb40.node_tree.nodes['Principled BSDF']
    _bb40.inputs['Emission Color'].default_value = (1.0, 0.76, 0.42, 1.0)
    _bb40.inputs['Emission Strength'].default_value = 1.0
    _sock40 = mat_fade('#2c2620'); set_alpha(_sock40, 0.97)
    for _z40, _yt40 in ((-5.4, 3.65), (-4.4, 3.35)):
        for _i40 in range(27):
            _x40 = -6.5 + _i40 * 0.5
            _sag40 = 0.38 * (1 - (_x40 / 6.5) ** 2)
            _y40 = _yt40 - _sag40
            _sphere12('v40_bulb', 0.055, _bulb40, (_x40, _y40, _z40))
            _sphere12('v40_socket', 0.032, _sock40,
                      (_x40, _y40 + 0.07, _z40), scale=(1, 1.4, 1))
            E40_COUNTS['bulb'] = E40_COUNTS.get('bulb', 0) + 1
    print('e40: festoon bulbs', E40_COUNTS)
except Exception as _e:
    print('e40 WARN festoon failed:', _e)

# ---- 2. WORLD micro: cafe awning scallop trim ----
try:
    _cream40 = mat_fade('#f2e4c8'); set_alpha(_cream40, 0.97)
    _red40 = mat_fade('#b03a30'); set_alpha(_red40, 0.97)
    for _i40 in range(25):
        _x40 = -6.0 + _i40 * 0.5
        _sphere12('v40_scallop', 0.16,
                  _cream40 if _i40 % 2 else _red40,
                  (_x40, 1.82, -6.22), scale=(1, 0.62, 0.55))
        E40_COUNTS['scallop'] = E40_COUNTS.get('scallop', 0) + 1
    print('e40: awning scallops', E40_COUNTS)
except Exception as _e:
    print('e40 WARN scallop failed:', _e)

# ---- 3. LIFE micro: pigeons, plaza edges ----
try:
    import random as _rnd40
    _rnd40.seed(40)
    _pig40 = mat_fade('#7d8794'); set_alpha(_pig40, 0.97)
    _pigh40 = mat_fade('#4d6472'); set_alpha(_pigh40, 0.97)
    for _i40 in range(9):
        _side40 = _rnd40.choice([-1, 1])
        _x40 = _side40 * _rnd40.uniform(3.0, 5.6)
        _z40 = _rnd40.uniform(1.4, 3.6)
        _sphere12('v40_pigeon', 0.095, _pig40, (_x40, 0.10, _z40),
                  scale=(1, 0.82, 1.35))
        _sphere12('v40_pigeon_head', 0.052, _pigh40,
                  (_x40, 0.20, _z40 + 0.10))
        E40_COUNTS['pigeon'] = E40_COUNTS.get('pigeon', 0) + 1
    print('e40: pigeons', E40_COUNTS)
except Exception as _e:
    print('e40 WARN pigeon failed:', _e)

# ---- 4. WORLD micro: hanging baskets on lamp posts ----
try:
    _gr40 = mat_fade('#2e5d3a'); set_alpha(_gr40, 0.97)
    _fl40 = mat_fade('#d45a72'); set_alpha(_fl40, 0.97)
    for _lx40, _lz40 in ((-7.6, -0.4), (7.8, -0.2),
                         (-8.6, 2.6), (8.8, 2.8)):
        _sphere12('v40_basket', 0.24, _gr40, (_lx40, 2.45, _lz40),
                  scale=(1, 0.72, 1))
        for _ox40, _oz40 in ((-0.14, 0.05), (0.12, -0.08),
                             (0.02, 0.15), (-0.05, -0.14)):
            _sphere12('v40_basket_flower', 0.06, _fl40,
                      (_lx40 + _ox40, 2.60, _lz40 + _oz40))
        E40_COUNTS['basket'] = E40_COUNTS.get('basket', 0) + 1
    print('e40: lamp baskets', E40_COUNTS)
except Exception as _e:
    print('e40 WARN basket failed:', _e)

print('e40 DONE: push to 9.9 r17', E40_COUNTS)
sys.stdout.flush()
