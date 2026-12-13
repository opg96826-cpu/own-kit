# Own-kit part e_cards_cam_v30: PUSH TO 9.9 round 7.
# Hero warmth +0.214 -> ~+0.20, batch sat 0.461 -> 0.457;
# sightline density + sunset lighting; rim sunset up.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL, deep slate foliage held.

R30 = random.Random(20261230)
E30_COUNTS = {}
def _bump30(c, n=1): E30_COUNTS[c] = E30_COUNTS.get(c, 0) + n

# ---- 1. SIGHTLINE DENSITY: awning valances, cafe tables, crates ----
# Striped valance scallops under existing awnings (front row),
# small cafe tables + chairs at plaza edges, stacked crates/barrels
# in hero/cheer foreground sightlines. Paved only, NO grass.
_val30a = mat_fade('#8a4a3a'); set_alpha(_val30a, 0.92)
_val30b = mat_fade('#e8dcc8'); set_alpha(_val30b, 0.92)
for _bx, _bw in zip(b_xs, b_ws):
    if abs(_bx) > 11:
        continue
    _n30 = max(4, int(_bw / 0.55))
    for _i30 in range(_n30):
        _vx = _bx - _bw/2 + 0.35 + _i30 * (_bw - 0.7) / max(1, _n30 - 1)
        _plane12('v30_valance', (0.30, 0.34),
                 _val30a if _i30 % 2 == 0 else _val30b,
                 (_vx, 2.62, FRONT_Z + 0.85))
        _bump30('valance')
_top30 = mat_fade('#d8cfc0'); set_alpha(_top30, 0.95)
_leg30 = mat_fade('#3a332c'); set_alpha(_leg30, 0.95)
for _tx, _tz in ((-4.6, -3.4), (-3.7, -2.6), (4.8, -3.2), (5.7, -2.4),
                 (-5.5, -1.8), (6.5, -1.6)):
    _cyl12('v30_table_top', 0.34, 0.34, 0.035, _top30, (_tx, 0.72, _tz))
    _cyl12('v30_table_leg', 0.03, 0.05, 0.70, _leg30, (_tx, 0.36, _tz))
    _box12('v30_chair', (0.34, 0.45, 0.05), _leg30,
           (_tx + 0.48, 0.42, _tz + 0.1), rot=(0, 0.4, 0))
    _bump30('cafe_table')
_crate30 = mat_fade('#9a7a52'); set_alpha(_crate30, 0.96)
_crate30b = mat_fade('#7d6242'); set_alpha(_crate30b, 0.96)
for _cx, _cz, _s30 in ((-3.9, 0.8, 0.52), (-3.35, 0.75, 0.44),
                        (-3.65, 0.82, 0.40), (4.3, 0.6, 0.5),
                        (4.85, 0.55, 0.42)):
    _cy = _s30/2 if _s30 > 0.43 else 0.52 + _s30/2
    _box12('v30_crate', (_s30, _s30, _s30),
           _crate30 if _cx < 0 else _crate30b,
           (_cx, _cy, _cz), rot=(0, R30.uniform(-0.25, 0.25), 0))
    _bump30('crate')
for _bx30, _bz30 in ((-4.5, 0.4), (5.4, 0.2)):
    _cyl12('v30_barrel', 0.26, 0.30, 0.72, _crate30b, (_bx30, 0.36, _bz30))
    _bump30('barrel')

# ---- 2. SUNSET LIGHTING: festoon + lit-window glow up ----
try:
    _bsdf30 = _bulb25.node_tree.nodes['Principled BSDF']
    for _inp30 in ('Emission Strength',):
        if _inp30 in _bsdf30.inputs:
            _bsdf30.inputs[_inp30].default_value *= 1.35
    set_alpha(_glow29, 0.26)
    set_alpha(_glow29b, 0.19)
    print('e30: festoon/window glow up')
except Exception as _e:
    print('e30 WARN glow failed:', _e)

# ---- 3. CHARACTER: sunset rim up (integration) ----
try:
    for _sid30 in ('hero', 'cheer'):
        _s30, _c30 = _RIM_SHOT25[_sid30]
        _RIM_SHOT25[_sid30] = (min(1.25, _s30 * 1.08), _c30)
    print('e30: sunset rim up',
          {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e30 WARN rim failed:', _e)

# ---- 4. GRADE PRECISION ----
# Hero warmth +0.214 -> ~+0.20 (cool CB), batch sat 0.461 ->
# corpus 0.457 (small sat trim; cheer 0.463 held near cluster).
# Hook +0.068 / wide +0.026 / heat +0.199 / cheer +0.198 exact:
# warmth untouched outside hero.
_orig30_apply = apply_shot_light
def apply_shot_light(sid):
    _orig30_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value -= \
                0.010 if sid == 'cheer' else 0.020
        if _CB10 is not None and sid == 'hero':
            for _idx, _mul in ((8, (0.992, 1.0, 1.008, 1.0)),
                               (6, (0.996, 1.0, 1.004, 1.0)),
                               (4, (0.998, 1.0, 1.002, 1.0))):
                _cur = _CB10.inputs[_idx].default_value
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _mul[_j] for _j in range(4))
    except Exception as _e:
        print('e30 WARN grade failed:', _e)

print('e30 DONE: push to 9.9 r7', E30_COUNTS)
sys.stdout.flush()
