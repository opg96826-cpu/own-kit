# Own-kit part e_cards_cam_v36: PUSH TO 9.9 round 13.
# Costume micro-push is in web/toon.js layer36 (belt+buckle detail,
# pocket flaps, cuff bands, placket buttons; cards re-exported).
# Captions visual polish in gen_captions.py/captions.ass (spacing,
# soft shadow; timing/words/position EXACT untouched). Here: wide
# warmth +0.042 -> ~+0.03 cool CB, batch sat 0.459 -> 0.457 trim,
# crowd left-flank rows into sightlines + de-pawn trim (hem bands,
# caps, colour variety). Hook/heat/hero/cheer hold. No new assets.
# Type, 6 shots, push-in, paved plaza NO grass, sun disc, AgX,
# CAFE/HOTEL, deep foliage, puffy clouds held.

E36_COUNTS = {}

# ---- 1. GRADE: wide warmth settle, sat to corpus ----
_orig36_apply = apply_shot_light
def apply_shot_light(sid):
    _orig36_apply(sid)
    try:
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value -= 0.005
        if _CB10 is not None and sid == 'wide':
            for _idx, _mul in ((8, (0.990, 1.0, 1.010, 1.0)),
                               (6, (0.995, 1.0, 1.005, 1.0))):
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e36 WARN grade failed:', _e)

# ---- 2. CROWD left flank + de-pawn trim ----
# v35 crowd reads right of cast; left rows hid behind trees/cast.
# Add left-flank rows in the open plaza sightline (x<=-3.9, clear of
# cast centre/faces) and give every crowd figure a hem trim band +
# cap on alternate heads so they read as dressed people, not pawns.
try:
    import random as _rnd36
    _R36 = _rnd36.Random(20261236)
    _skin36 = mat_fade('#f2ede2'); set_alpha(_skin36, 0.97)
    _body36 = [mat_fade(c) for c in
               ('#5a6a7d', '#7d5a4a', '#4a6a5a', '#6a5a7d', '#8a6a4a',
                '#7d4a4a', '#4a5a6a', '#74624a', '#4f5e73')]
    _trim36 = [mat_fade(c) for c in
               ('#e8dcc0', '#c9a24e', '#e5c158', '#d8c9a8', '#b8c4c9')]
    for _m36 in _body36 + _trim36:
        set_alpha(_m36, 0.97)

    def _figure36(_x, _z, _i):
        _h = _R36.uniform(0.95, 1.12)
        _r = _R36.uniform(0.13, 0.16)
        _cyl12('v36_crowd_body', _r, _r + 0.045, 0.56 * _h,
               _body36[_i % len(_body36)], (_x, 0.28 * _h, _z))
        _cyl12('v36_crowd_hem', _r + 0.052, _r + 0.058, 0.055,
               _trim36[_i % len(_trim36)], (_x, 0.055, _z))
        _sphere12('v36_crowd_head', 0.145, _skin36,
                  (_x, 0.56 * _h + 0.13, _z), scale=(1.28, 0.85, 0.9))
        if _i % 2 == 0:
            _sphere12('v36_crowd_cap', 0.15,
                      _body36[(_i + 3) % len(_body36)],
                      (_x, 0.56 * _h + 0.225, _z), scale=(1.32, 0.42, 0.95))
        E36_COUNTS['crowd_left'] = E36_COUNTS.get('crowd_left', 0) + 1

    # v36.1: proof1 left flank at x<=-3.9 was out of frame; move into
    # the visible left sightline, peeking left of / between cast pairs
    _spots36 = []
    for _i36 in range(4):    # left of cast, mid-ground
        _spots36.append((-2.90 + _i36 * 0.52, -2.15))
    for _i36 in range(4):    # back row offset, tower-flank gap
        _spots36.append((-3.10 + _i36 * 0.52, -3.00))
    for _i36 in range(3):    # centre-left gap behind cast pairs
        _spots36.append((-1.30 + _i36 * 0.52, -3.45))
    for _i36 in range(3):    # v36.4 left foreground plaza (only open
        _spots36.append((-2.75 + _i36 * 0.50, 1.35))  # left sightline)
    for _i36, (_x36, _z36) in enumerate(_spots36):
        _figure36(_x36 + _R36.uniform(-0.10, 0.10),
                  _z36 + _R36.uniform(-0.14, 0.14), _i36)

    # de-pawn the existing v35 rows in place: hem band + alternate caps
    _bodies36 = [o for o in bpy.data.objects
                 if o.name.startswith('v35_crowd_body')]
    _heads36 = [o for o in bpy.data.objects
                if o.name.startswith('v35_crowd_head')]
    for _i36, _o36 in enumerate(_bodies36):
        _l36 = _o36.location
        _cyl12('v36_crowd_hem', 0.238, 0.244, 0.055,
               _trim36[_i36 % len(_trim36)], (_l36.x, 0.055, _l36.z))
        E36_COUNTS['hem_bands'] = E36_COUNTS.get('hem_bands', 0) + 1
    for _i36, _o36 in enumerate(_heads36):
        if _i36 % 2:
            continue
        _l36 = _o36.location
        _sphere12('v36_crowd_cap', 0.15,
                  _body36[(_i36 + 3) % len(_body36)],
                  (_l36.x, _l36.y + 0.095, _l36.z), scale=(1.32, 0.42, 0.95))
        E36_COUNTS['caps'] = E36_COUNTS.get('caps', 0) + 1
    print('e36: crowd left flank + de-pawn', E36_COUNTS)
except Exception as _e:
    print('e36 WARN crowd failed:', _e)

print('e36 DONE: push to 9.9 r13', E36_COUNTS)
sys.stdout.flush()
