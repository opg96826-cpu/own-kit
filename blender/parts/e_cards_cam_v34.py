# Own-kit part e_cards_cam_v34: PUSH TO 9.9 round 11.
# Hook warmth +0.037 -> ~+0.06 (hook-only warm CB; recentered v33
# frame has more sky), batch sat 0.459 -> corpus 0.457 (tiny trim
# non-cheer; cheer 0.468 vs cluster 0.470 held). Other segments
# exact: wide +0.028 / heat +0.191 / hero +0.201 / cheer +0.205.
# Character rim micro. Pacing: second punch beat heat f150 / hero
# f240 (story.js + frames.json). Captions timing EXACT untouched.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep foliage, centred framing held.

E34_COUNTS = {}

# ---- 1. CHARACTER micro: rim nudge ----
try:
    for _sid34 in list(_RIM_SHOT25):
        _s34, _c34 = _RIM_SHOT25[_sid34]
        _RIM_SHOT25[_sid34] = (min(1.36, _s34 * 1.02), _c34)
    E34_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e34: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e34 WARN rim failed:', _e)

# ---- 2. GRADE: hook warmth to day target, sat to corpus ----
_orig34_apply = apply_shot_light
def apply_shot_light(sid):
    _orig34_apply(sid)
    try:
        # proof1: hook +0.059 exact; white clouds pulled sat down
        # (proof subset 0.432) + hero warmth to +0.181 -> compensate
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.010 if sid == 'cheer' else 0.050
        if _CB10 is not None and sid in ('hook', 'hero', 'wide'):
            _muls34 = {'hook': ((8, (1.010, 1.0, 0.990, 1.0)),
                                (6, (1.005, 1.0, 0.995, 1.0)),
                                (4, (1.002, 1.0, 0.998, 1.0))),
                       'hero': ((8, (1.008, 1.0, 0.992, 1.0)),
                                (6, (1.004, 1.0, 0.996, 1.0))),
                       'wide': ((8, (0.996, 1.0, 1.004, 1.0)),)}[sid]
            for _idx, _mul in _muls34:
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e34 WARN grade failed:', _e)

# ---- 3. TINY HOURGLASS supplement (BIOxb9noVh4, user Dec 13) ----
# Took: stylized puffy cumulus clouds + background crowd density.
# NOT took: caption position / golden grade / character size —
# 50K measured values govern (y74%, segment warmth, framing).
try:
    _cloud34 = mat_fade('#f9ecdc'); set_alpha(_cloud34, 0.88)
    _cloud34b = mat_fade('#eeddc8'); set_alpha(_cloud34b, 0.84)
    for _cm34 in (_cloud34, _cloud34b):  # warm self-light: no blue-grey sunset blobs (proof1)
        _cb34 = _cm34.node_tree.nodes['Principled BSDF']
        _cb34.inputs['Emission Color'].default_value = hexc('#f3ddc2')
        _cb34.inputs['Emission Strength'].default_value = 0.38
    for _cx34, _cy34, _s34 in ((-15, 18.5, 0.98), (-6, 21, 0.78),
                               (4, 19.5, 1.1), (13, 22, 0.86),
                               (19, 17.5, 0.7), (-20, 22.5, 0.74)):
        for _dx34, _dy34, _r34 in ((0, 0, 2.2), (-2.0, -0.35, 1.55),
                                   (2.0, -0.3, 1.7), (-0.9, 0.65, 1.5),
                                   (1.0, 0.7, 1.35)):
            _sphere12('v34_cloud', _r34 * _s34,
                      _cloud34 if _dy34 >= 0 else _cloud34b,
                      (_cx34 + _dx34 * _s34, _cy34 + _dy34 * _s34, -27),
                      scale=(1.25, 0.62, 0.7))
            E34_COUNTS['cloud'] = E34_COUNTS.get('cloud', 0) + 1
    print('e34: puffy clouds', E34_COUNTS.get('cloud'))
except Exception as _e:
    print('e34 WARN clouds failed:', _e)
try:
    import random as _rnd34
    _R34 = _rnd34.Random(20261234)
    _skin34 = mat_fade('#f2ede2'); set_alpha(_skin34, 0.97)
    _crowd34 = [mat_fade(c) for c in
                ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a')]
    for _m34 in _crowd34:
        set_alpha(_m34, 0.97)
    for _i34 in range(44):
        _x34 = -10.5 + (_i34 % 22) * 1.0 + _R34.uniform(-0.22, 0.22)
        _z34 = -5.2 - (_i34 // 22) * 2.1 + _R34.uniform(-0.4, 0.4)
        if abs(_x34) < 1.6 and _z34 > -6.5:
            continue  # keep centre sightline clear
        _h34 = _R34.uniform(0.92, 1.08)
        _cyl12('v34_crowd_body', 0.13, 0.17, 0.52 * _h34,
               _crowd34[_i34 % 5], (_x34, 0.26 * _h34, _z34))
        _sphere12('v34_crowd_head', 0.135, _skin34,
                  (_x34, 0.52 * _h34 + 0.12, _z34), scale=(1.25, 0.85, 0.9))
        E34_COUNTS['crowd'] = E34_COUNTS.get('crowd', 0) + 1
    print('e34: background crowd', E34_COUNTS.get('crowd'))
except Exception as _e:
    print('e34 WARN crowd failed:', _e)

print('e34 DONE: push to 9.9 r11', E34_COUNTS)
sys.stdout.flush()
