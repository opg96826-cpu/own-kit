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
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value -= 0.010
        if _CB10 is not None and sid == 'hook':
            for _idx, _mul in ((8, (1.010, 1.0, 0.990, 1.0)),
                               (6, (1.005, 1.0, 0.995, 1.0)),
                               (4, (1.002, 1.0, 0.998, 1.0))):
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e34 WARN grade failed:', _e)

print('e34 DONE: push to 9.9 r11', E34_COUNTS)
sys.stdout.flush()
