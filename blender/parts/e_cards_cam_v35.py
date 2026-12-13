# Own-kit part e_cards_cam_v35: PUSH TO 9.9 round 12.
# Tiny Hourglass deeper costume construction is in web/toon.js
# (collar band, epaulettes, side seams, satchel strap, stronger
# form shading; cards re-exported). Here: crowd repositioned into
# sightlines (v34 crowd hid behind trees at z=-5.2/-7.3), grade
# sat 0.465 -> corpus 0.457, wide +0.051 -> ~+0.03, hero
# +0.211 -> +0.20. Hook/heat/cheer hold. Captions timing EXACT
# untouched (shadow micro only, in captions.ass). No new assets.
# Type, 6 shots, push-in, paved plaza NO grass, sun disc, AgX,
# CAFE/HOTEL, deep foliage, puffy clouds held.

E35_COUNTS = {}

# ---- 1. GRADE: sat to corpus, wide/hero warmth settle ----
_orig35_apply = apply_shot_light
def apply_shot_light(sid):
    _orig35_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value -= \
                0.010 if sid == 'cheer' else 0.030
        if _CB10 is not None and sid in ('wide', 'hero'):
            _muls35 = {'wide': ((8, (0.992, 1.0, 1.008, 1.0)),
                                (6, (0.996, 1.0, 1.004, 1.0))),
                       'hero': ((8, (0.994, 1.0, 1.006, 1.0)),
                                (6, (0.997, 1.0, 1.003, 1.0)))}[sid]
            for _idx, _mul in _muls35:
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e35 WARN grade failed:', _e)

# ---- 2. CROWD into sightlines: plaza edges + centre-back gaps ----
# v34 crowd sat at z=-5.2/-7.3 behind the tree line (weak read).
# Delete and rebuild nearer (z=-2.4..-3.6), along both plaza
# edges and the back gaps flanking the tower, clear of cast centre.
try:
    _gone35 = 0
    for _o35 in list(bpy.data.objects):
        if _o35.name.startswith('v34_crowd'):
            bpy.data.objects.remove(_o35, do_unlink=True)
            _gone35 += 1
    E35_COUNTS['crowd_removed'] = _gone35
    import random as _rnd35
    _R35 = _rnd35.Random(20261235)
    _skin35 = mat_fade('#f2ede2'); set_alpha(_skin35, 0.97)
    _crowd35 = [mat_fade(c) for c in
                ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a',
                 '#7d4a4a', '#4a5a6a')]
    for _m35 in _crowd35:
        set_alpha(_m35, 0.97)
    # proof1: edge placement still hidden behind props/trees.
    # Mid-ground rows behind cast (Tiny Hourglass army read):
    # heads peek between/around cast in MS, full row in wide.
    _spots35 = []
    for _i35 in range(13):   # front crowd row
        _spots35.append((-3.3 + _i35 * 0.55, -2.05))
    for _i35 in range(12):   # back crowd row, offset
        _spots35.append((-3.05 + _i35 * 0.55, -2.85))
    for _i35 in range(10):   # third row, tower-flank gaps
        _x35 = -3.6 + _i35 * 0.8
        if abs(_x35) < 1.2:
            continue
        _spots35.append((_x35, -3.7))
    for _i35, (_x35, _z35) in enumerate(_spots35):
        _x35 += _R35.uniform(-0.14, 0.14)
        _z35 += _R35.uniform(-0.18, 0.18)
        _h35 = _R35.uniform(0.95, 1.12)
        _cyl12('v35_crowd_body', 0.14, 0.185, 0.56 * _h35,
               _crowd35[_i35 % 7], (_x35, 0.28 * _h35, _z35))
        _sphere12('v35_crowd_head', 0.145, _skin35,
                  (_x35, 0.56 * _h35 + 0.13, _z35), scale=(1.28, 0.85, 0.9))
        E35_COUNTS['crowd'] = E35_COUNTS.get('crowd', 0) + 1
    print('e35: crowd repositioned', E35_COUNTS)
except Exception as _e:
    print('e35 WARN crowd failed:', _e)

print('e35 DONE: push to 9.9 r12', E35_COUNTS)
sys.stdout.flush()
