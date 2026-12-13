# Own-kit part e_cards_cam_v29: PUSH TO 9.9 round 6.
# Grade to corpus (sat/heat/wide), character/camera/captions
# micro-push, facade lit windows + atmosphere in sightlines.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R29 = random.Random(20261229)
E29_COUNTS = {}
def _bump29(c, n=1): E29_COUNTS[c] = E29_COUNTS.get(c, 0) + n

# ---- 1. FACADE LIT WINDOWS + MULLIONS (sightlines) ----
# Warm interior glow on a subset (reads at sunset, subtle by day)
# + dark mullion cross on every cued window for photoreal density.
_glow29 = mat_fade('#ffc27a'); set_alpha(_glow29, 0.20)
_glow29b = mat_fade('#ffdfae'); set_alpha(_glow29b, 0.14)
_mull29 = mat_fade('#2a2118'); set_alpha(_mull29, 0.55)
_win29 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    _par = _o.parent
    if _par is None or abs(_par.location.z + 13.0) > 0.01:
        continue
    if abs(_par.rotation_euler.y) > 0.01:
        continue
    _wx = _par.location.x + _o.location.x
    _wy = _o.location.y
    _wz = _par.location.z + _o.location.z
    if abs(_wx) > 12.5:
        continue
    if _win29 % 3 != 1:  # ~2/3 lit, varied warmth
        _plane12('v29_win_glow', (0.50, 0.70),
                 _glow29 if _win29 % 2 == 0 else _glow29b,
                 (_wx, _wy, _wz + 0.030))
        _bump29('lit_window')
    _plane12('v29_mull_v', (0.035, 0.78), _mull29, (_wx, _wy, _wz + 0.032))
    _plane12('v29_mull_h', (0.58, 0.035), _mull29, (_wx, _wy, _wz + 0.032))
    _bump29('mullion', 2)
    _win29 += 1
print('e29: windows lit/mullioned', _win29)

# ---- 2. ATMOSPHERE: chimney smoke wisps + plaza sheen ----
_smoke29 = mat_fade('#e8e2d8'); set_alpha(_smoke29, 0.10)
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    for _k in range(3):
        _sx = _bx + R29.uniform(-_bw/2 + 0.4, _bw/2 - 0.4)
        _sy = _bh + 0.55 + _k * 0.42
        _plane12('v29_smoke', (0.55 + _k * 0.45, 0.30 + _k * 0.16),
                 _smoke29, (_sx + _k * 0.22, _sy, FRONT_Z - 0.6))
        _bump29('smoke')

# ---- 3. CHARACTER INTEGRATION: day rim up, shadows grounded ----
try:
    for _sid29 in ('hook', 'wide', 'heat'):
        _s29, _c29 = _RIM_SHOT25[_sid29]
        _RIM_SHOT25[_sid29] = (min(1.15, _s29 * 1.15), _c29)
    set_alpha(_card_shadow20, 0.52)
    set_alpha(_card_core20, 0.47)
    print('e29: day rim up, contact shadows grounded')
except Exception as _e:
    print('e29 WARN rim/shadow failed:', _e)

# ---- 4. GRADE TO CORPUS ----
# v28 batch sat 0.444 vs corpus 0.457 (compensation insufficient);
# heat warmth +0.152 -> ~+0.19; wide +0.006 -> ~+0.03.
# Hook +0.060 / hero +0.209 / cheer +0.199 exact: warmth held,
# sat lift only (cheer 0.462 vs cluster 0.470, touch).
_orig29_apply = apply_shot_light
def apply_shot_light(sid):
    _orig29_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.040 if sid == 'cheer' else 0.090
        if _CB10 is not None:
            if sid == 'heat':
                for _idx, _mul in ((8, (1.018, 1.0, 0.982, 1.0)),
                                   (6, (1.009, 1.0, 0.991, 1.0)),
                                   (4, (1.004, 1.0, 0.996, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'hook':
                for _idx, _mul in ((8, (1.008, 1.0, 0.992, 1.0)),
                                   (6, (1.004, 1.0, 0.996, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
            elif sid == 'wide':
                for _idx, _mul in ((8, (1.028, 1.0, 0.972, 1.0)),
                                   (6, (1.014, 1.0, 0.986, 1.0))):
                    _cur = _CB10.inputs[_idx].default_value
                    _CB10.inputs[_idx].default_value = tuple(
                        _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e29 WARN grade failed:', _e)

print('e29 DONE: push to 9.9 r6', E29_COUNTS)
sys.stdout.flush()
