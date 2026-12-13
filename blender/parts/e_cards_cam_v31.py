# Own-kit part e_cards_cam_v31: PUSH TO 9.9 round 8.
# Captions audited pixel-exact (y74.01%, h3.91% incl outline) +
# gapless presence fix in gen_captions.py. Grade EXACT: untouched.
# Micro: character rim/contact, sightline life, festoon warmth.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R31 = random.Random(20261231)
E31_COUNTS = {}
def _bump31(c, n=1): E31_COUNTS[c] = E31_COUNTS.get(c, 0) + n

# ---- 1. CHARACTER/CAMERA micro: rim all shots, contact shadow ----
try:
    for _sid31 in list(_RIM_SHOT25):
        _s31, _c31 = _RIM_SHOT25[_sid31]
        _RIM_SHOT25[_sid31] = (min(1.30, _s31 * 1.05), _c31)
    print('e31: rim micro up',
          {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e31 WARN rim failed:', _e)

# ---- 2. WORLD micro: sightline life (pigeons, planters, menu) ----
_pig31 = mat_fade('#6a7078'); set_alpha(_pig31, 0.96)
_pig31b = mat_fade('#4a4e56'); set_alpha(_pig31b, 0.96)
for _px, _pz, _ry in ((-2.8, -1.2, 0.6), (-2.45, -1.5, -0.4),
                       (3.1, -0.9, 2.4), (3.45, -1.3, 1.8),
                       (-4.9, 0.9, 0.2), (5.9, 1.1, -1.1)):
    _cyl12('v31_pigeon', 0.055, 0.075, 0.16, _pig31,
           (_px, 0.10, _pz), rot=(0.5, _ry, 0))
    _cyl12('v31_pigeon_head', 0.035, 0.035, 0.07, _pig31b,
           (_px + 0.07 * math.sin(_ry), 0.20,
            _pz + 0.07 * math.cos(_ry)))
    _bump31('pigeon')
_pot31 = mat_fade('#9a5a40'); set_alpha(_pot31, 0.96)
_flw31 = mat_fade('#c85a6a'); set_alpha(_flw31, 0.95)
_flw31b = mat_fade('#e0a83c'); set_alpha(_flw31b, 0.95)
for _px, _pz in ((-3.3, -2.9), (4.1, -2.7), (-5.9, -0.6), (6.8, -0.4)):
    _cyl12('v31_planter', 0.22, 0.16, 0.34, _pot31, (_px, 0.17, _pz))
    for _i31 in range(7):
        _a31 = R31.uniform(0, 6.28); _r31 = R31.uniform(0.02, 0.16)
        _cyl12('v31_flower', 0.045, 0.045, 0.05,
               _flw31 if _i31 % 2 else _flw31b,
               (_px + _r31 * math.cos(_a31), 0.40,
                _pz + _r31 * math.sin(_a31)))
    _bump31('planter')

# ---- 3. LIGHTING micro: festoon/window glow tiny up ----
try:
    _bsdf31 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf31.inputs['Emission Strength'].default_value *= 1.15
    print('e31: festoon glow micro up')
except Exception as _e:
    print('e31 WARN glow failed:', _e)

print('e31 DONE: push to 9.9 r8', E31_COUNTS)
sys.stdout.flush()
