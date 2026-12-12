# Own-kit part e_cards_cam_v18: WORLD CEILING PUSH.
# v17 measured: sat 0.456/val 0.594 (corpus 0.457/0.582), hook +0.056,
# hero +0.194, cheer +0.178 (warm cluster ~+0.20). Biggest gap = world
# clean-diorama ceiling: pale sky above sun, toy-like foreground scatter
# at close crop, stylised facades. This part carries:
#  1. deeper sunset zenith + warm horizon band + stronger cloud contrast
#     (v12 sun-disc luminance protection untouched);
#  2. scatter bevels + rotation/scale jitter + wear tint variety +
#     soft contact-shadow discs under foreground props;
#  3. facade relief: window mullions/curtains/sills, grime streaks,
#     fascia sign boards, awning fold ridges;
#  4. cheer warmth tiny nudge toward +0.20 (no mustard); grade else held.
# Occlusion spread lives in web/story.js (positions only, cards same).
# No new assets. Paved plaza, NO grass. Bloom/mist/AgX untouched.

import math as _m18
R18 = random.Random(20261218)
E18_COUNTS = {}

def _bump18(cat, n=1):
    E18_COUNTS[cat] = E18_COUNTS.get(cat, 0) + n

# ================= 1. SCATTER BEVEL / JITTER / WEAR =====================
# v17 blocks still read toy-like at close crop: perfect sharp boxes.
# Bevel modifier (EEVEE-safe) + deterministic jitter breaks perfection.
_wear18 = [
    mat_pbr_tint('stone_tiles', '#7c6f5e', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#6f6355', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#8a7a66', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#7a6a58', uv_scale=1.0),
]
_bevel18 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if _n.startswith(('v12_pebble', 'v12_cobble_patch', 'v12_tile_shard',
                      'v17_repair_slab', 'v17_news_bundle')):
        try:
            _mod = _o.modifiers.new('v18_bevel', 'BEVEL')
            _mod.width = 0.012
            _mod.segments = 2
            _mod.limit_method = 'ANGLE'
        except Exception:
            pass
        _o.rotation_euler[1] += R18.uniform(-0.14, 0.14)
        _o.rotation_euler[0] += R18.uniform(-0.03, 0.03)
        _o.rotation_euler[2] += R18.uniform(-0.03, 0.03)
        _js = R18.uniform(0.86, 1.1)
        _o.scale = (_o.scale[0] * _js, _o.scale[1] * R18.uniform(0.8, 1.0),
                    _o.scale[2] * R18.uniform(0.86, 1.1))
        if _n.startswith(('v12_pebble', 'v12_cobble_patch',
                          'v17_repair_slab')) and _i % 2 == 0:
            _set_mat12(_o, _wear18[_i % len(_wear18)])
        _bevel18 += 1
print('e18: scatter bevelled/jittered/worn', _bevel18)

# Soft contact-shadow discs ground the foreground props (fake AO).
_shadow18 = mat_fade('#241c14')
set_alpha(_shadow18, 0.34)
_grime18 = mat_fade('#3a3128')
set_alpha(_grime18, 0.30)
for _sx, _sz, _sr in ((-4.95, 5.85, 0.62), (5.05, 4.9, 0.55),
                      (-4.25, 4.65, 0.34), (4.8, 3.7, 0.5),
                      (-5.4, 3.2, 0.8), (5.6, 2.6, 0.8),
                      (-3.6, 6.4, 0.7), (3.9, 6.2, 0.7)):
    _o = _cyl12('v18_contact_shadow', _sr, _sr, 0.008, _shadow18,
                (_sx, 0.006, _sz), seg=20, share='v18_contact_shadow')
    _o.scale = (1.0, 1.0, 0.72)
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump18('contact_shadow')
print('e18: contact shadows', E18_COUNTS.get('contact_shadow', 0))

# ================= 2. FACADE RELIEF =====================================
# Row facades: front plane FRONT_Z=-11.5, buildings b_xs/b_ws/b_hs.
_dark18 = mat_toon('#33291f', 0.85)
_cream18 = mat_toon('#e6d9bc', 0.92)
_curtain18 = [mat_toon(c, 0.94) for c in
              ('#cbb894', '#b8a888', '#9a8a76', '#c4b096')]
_fascia18 = [mat_toon(c, 0.8) for c in
             ('#6e2f28', '#24443e', '#2c3e5a', '#5a4028', '#4a2c3e',
              '#31543a')]

# Window detail from existing win_glass objects (row buildings only).
_win18 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    _loc = _o.matrix_world.translation
    if abs(_loc.x) > 12.5 or _loc.z > -10.0:
        continue
    _wx, _wy, _wz = _loc.x, _loc.y, _loc.z
    # mullion cross in front of glass
    _box12('v18_win_mullion_v', (0.035, 0.8, 0.02), _dark18,
           (_wx, _wy, _wz + 0.035))
    _box12('v18_win_mullion_h', (0.6, 0.035, 0.02), _dark18,
           (_wx, _wy + 0.08, _wz + 0.035))
    # half curtain, varied side/height
    _side = -1 if _win18 % 2 == 0 else 1
    _plane12('v18_win_curtain', (0.26, R18.uniform(0.5, 0.78)),
             _curtain18[_win18 % len(_curtain18)],
             (_wx + _side * 0.16, _wy + 0.06, _wz + 0.028))
    # stone sill + grime streak below it
    _box12('v18_win_sill', (0.92, 0.07, 0.16),
           _wear18[_win18 % len(_wear18)], (_wx, _wy - 0.55, _wz + 0.05))
    _plane12('v18_grime_streak',
             (R18.uniform(0.18, 0.4), R18.uniform(0.5, 1.1)),
             _grime18, (_wx + R18.uniform(-0.2, 0.2),
                        _wy - R18.uniform(0.85, 1.15), FRONT_Z + 0.03))
    _win18 += 1
    _bump18('window_detail', 5)
print('e18: windows detailed', _win18)

# Fascia sign boards + grime wash at ground floor, per row building.
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    _fw = _bw * R18.uniform(0.62, 0.8)
    _box12('v18_fascia', (_fw, 0.42, 0.07), _fascia18[_i % len(_fascia18)],
           (_bx, 2.78, FRONT_Z + 0.1))
    _box12('v18_fascia_trim', (_fw, 0.05, 0.09), _cream18,
           (_bx, 2.99, FRONT_Z + 0.1))
    _box12('v18_fascia_trim2', (_fw, 0.05, 0.09), _cream18,
           (_bx, 2.57, FRONT_Z + 0.1))
    # letter-blob discs (abstract signage, no fake text)
    for _k in range(6):
        _lx = _bx - _fw / 2 + (_k + 0.5) * _fw / 6
        _cyl12('v18_fascia_letter', 0.085, 0.085, 0.03, _cream18,
               (_lx, 2.78, FRONT_Z + 0.15), (P2, 0, 0), seg=12)
    _plane12('v18_grime_wash', (_bw * 0.96, R18.uniform(0.5, 0.9)),
             _grime18, (_bx, R18.uniform(0.3, 0.5), FRONT_Z + 0.025))
    _bump18('fascia_sign', 10)
print('e18: fascia signs + grime wash done')

# Awning fold ridges: thin ribs across each existing awning slope.
_fold18 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('v12_awning'):
        continue
    if 'stripe' in _o.name or 'valance' in _o.name or 'rod' in _o.name:
        continue
    _loc = _o.matrix_world.translation
    _aw = max(0.6, _o.dimensions.x)
    _ribs = max(5, int(_aw / 0.3))
    for _k in range(_ribs):
        _rx = _loc.x - _aw / 2 + (_k + 0.5) * _aw / _ribs
        _box12('v18_awning_fold', (0.028, 0.035, 1.0), _dark18,
               (_rx, _loc.y + 0.035, _loc.z), (0.42, 0, 0))
        _fold18 += 1
    _bump18('awning_fold', _ribs)
print('e18: awning fold ribs', _fold18)

# ================= 3. DEEPER SUNSET SKY =================================
# v17 zenith still pale/washed above the sun. Deepen zenith, enrich
# horizon band, strengthen cloud contrast; disc protection untouched.
try:
    _grad12.inputs[1].default_value = hexc('#e07a34')   # warm horizon
    _grad12.inputs[2].default_value = hexc('#3e5c88')   # deep zenith
    _amt12.inputs['To Min'].default_value = 0.30
    _amt12.inputs['To Max'].default_value = 0.62
    _cramp12.color_ramp.elements[0].color = (0.76, 0.83, 0.99, 1)
    _cramp12.color_ramp.elements[1].color = (1.17, 1.05, 0.91, 1)
    _hmix6.inputs[1].default_value = hexc('#dd7f3e')
    _hmix6.inputs[2].default_value = hexc('#87a3c0')
    print('e18: deeper zenith + warm horizon (disc protected)')
except Exception as _e:
    print('e18 WARN sky deepen failed:', _e)

# ================= 4. CHEER WARMTH NUDGE ================================
_orig18_apply = apply_shot_light

def apply_shot_light(sid):
    """v17 rig + cheer +0.178 -> ~+0.20 only; all else held."""
    _orig18_apply(sid)
    try:
        if sid == 'cheer' and _CB10 is not None:
            _CB10.inputs[8].default_value = (1.112, 1.0, 0.912, 1.0)
            fill.data.color = (1.0, 0.66, 0.42)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 52.0
    except Exception as _e:
        print('e18 WARN cheer nudge failed:', _e)

print('e18 DONE: world ceiling push', E18_COUNTS)
sys.stdout.flush()
