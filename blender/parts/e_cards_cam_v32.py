# Own-kit part e_cards_cam_v32: PUSH TO 9.9 round 9 (final micro).
# Grade EXACT untouched. Captions pixel-exact untouched.
# Micro: character rim, sightline lamps/bollards/bunting, festoon glow.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R32 = random.Random(20261232)
E32_COUNTS = {}
def _bump32(c, n=1): E32_COUNTS[c] = E32_COUNTS.get(c, 0) + n

# ---- 1. CHARACTER micro: rim final nudge ----
try:
    for _sid32 in list(_RIM_SHOT25):
        _s32, _c32 = _RIM_SHOT25[_sid32]
        _RIM_SHOT25[_sid32] = (min(1.32, _s32 * 1.03), _c32)
    print('e32: rim final', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e32 WARN rim failed:', _e)

# ---- 2. WORLD micro: lamps, bollards, bunting at sightline edges ----
_iron32 = mat_fade('#33383e'); set_alpha(_iron32, 0.97)
_globe32 = mat_fade('#ffe2b0'); set_alpha(_globe32, 0.97)
try:
    _g32 = _globe32.node_tree.nodes['Principled BSDF']
    _g32.inputs['Emission Color'].default_value = (1.0, 0.78, 0.45, 1.0)
    _g32.inputs['Emission Strength'].default_value = 0.85
except Exception as _e:
    print('e32 WARN globe emit failed:', _e)
for _lx, _lz in ((-7.6, -0.4), (7.8, -0.2), (-8.6, 2.6), (8.8, 2.8)):
    _cyl12('v32_lamp_post', 0.045, 0.065, 3.1, _iron32, (_lx, 1.55, _lz))
    _cyl12('v32_lamp_cap', 0.02, 0.20, 0.16, _iron32, (_lx, 3.32, _lz))
    _sphere12('v32_lamp_globe', 0.15, _globe32, (_lx, 3.16, _lz))
    _cyl12('v32_lamp_base', 0.13, 0.17, 0.34, _iron32, (_lx, 0.17, _lz))
    _bump32('lamp')
for _bx, _bz in ((-5.6, -2.2), (-4.4, -2.5), (4.6, -2.4), (5.8, -2.1),
                 (-6.9, 0.6), (7.0, 0.8)):
    _cyl12('v32_bollard', 0.085, 0.10, 0.62, _iron32, (_bx, 0.31, _bz))
    _sphere12('v32_bollard_top', 0.09, _iron32, (_bx, 0.64, _bz))
    _bump32('bollard')
_flag32 = [mat_fade(c) for c in ('#b84a42', '#e0e4e8', '#3e5c88')]
for _m32 in _flag32: set_alpha(_m32, 0.96)
for _x0, _x1, _zz, _yy in ((-7.6, -3.4, 1.8, 3.5), (3.6, 7.8, 1.9, 3.5)):
    for _i32 in range(9):
        _t32 = _i32 / 8.0
        _fx = _x0 + (_x1 - _x0) * _t32
        _fy = _yy - 0.35 * math.sin(math.pi * _t32)
        _cyl12('v32_bunting', 0.001, 0.11, 0.26, _flag32[_i32 % 3],
               (_fx, _fy - 0.13, _zz), rot=(0, 0, 0))
        _bump32('bunting')

# ---- 3. LIGHTING micro: festoon glow final nudge ----
try:
    _bsdf32 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf32.inputs['Emission Strength'].default_value *= 1.08
    print('e32: festoon glow final')
except Exception as _e:
    print('e32 WARN glow failed:', _e)

print('e32 DONE: push to 9.9 r9', E32_COUNTS)
sys.stdout.flush()
