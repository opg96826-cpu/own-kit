# Own-kit part e_cards_cam_v28: PUSH TO 9.9 round 5.
# Asset-tree foliage deepened to match leafcards, facade photoreal cues
# in sightlines, lighting softness/atmosphere, grade sat to corpus.
# No new assets. Type, 6 shots, push-in, paved plaza NO grass,
# sun disc, AgX, CAFE/HOTEL held.

R28 = random.Random(20261228)
E28_COUNTS = {}
def _bump28(c, n=1): E28_COUNTS[c] = E28_COUNTS.get(c, 0) + n

# ---- 1. ASSET-TREE FOLIAGE: bright lime -> deep canopy green ----
# Clone each foliage material with HueSat (sat x0.72, val x0.66,
# hue toward deep green) + dark-green multiply inserted before the
# Principled base colour. Trunk/bark materials untouched.
_deep28 = {}
def _deep_foliage28(m):
    if m.name in _deep28: return _deep28[m.name]
    c = m.copy(); c.name = m.name + '_v28F'
    try:
        nt = c.node_tree
        # tame pre-existing neon boosts (leaf7 sat 2.1/val 1.22,
        # leaf8_core sat 2.0) before adding our deepen chain
        for _n in nt.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.45
                _n.inputs['Value'].default_value *= 0.75
        b = nt.nodes.get('Principled BSDF')
        if b is not None:
            bc = b.inputs['Base Color']
            hs = nt.nodes.new('ShaderNodeHueSaturation')
            hs.inputs['Hue'].default_value = 0.52
            hs.inputs['Saturation'].default_value = 0.72
            hs.inputs['Value'].default_value = 0.66
            hs.inputs['Fac'].default_value = 1.0
            mul = nt.nodes.new('ShaderNodeMixRGB')
            mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.55
            mul.inputs[2].default_value = (0.16, 0.34, 0.13, 1.0)
            if bc.links:
                src = bc.links[0].from_socket
                nt.links.remove(bc.links[0])
                nt.links.new(src, hs.inputs['Color'])
            else:
                hs.inputs['Color'].default_value = bc.default_value
            nt.links.new(hs.outputs['Color'], mul.inputs[1])
            nt.links.new(mul.outputs[0], bc)
            try:
                b.inputs['Emission Strength'].default_value *= 0.25
            except Exception:
                pass
    except Exception as _e:
        print('e28 WARN deep foliage', m.name, _e)
    _deep28[m.name] = c
    return c

_TREE28 = ('island_tree', 'searsia', 'fir_sapling')
_LEAF28 = ('leaf', 'leaves', 'foliage', 'canopy', 'frond', 'needle')
_BARK28 = ('bark', 'trunk', 'wood', 'branch')
_n28 = 0
for _o in S.objects:
    if _o.type != 'MESH' or not _o.data or not hasattr(_o.data, 'materials'):
        continue
    if _o.name.startswith(('leafcard22', 'leafcore23')):
        continue  # already deepened v22-v27; leafcard7 shell included
    _chain = []
    _p = _o
    while _p is not None:
        _chain.append(_p.name.lower()); _p = _p.parent
    _is_tree = any(any(t in n for t in _TREE28) for n in _chain) \
        or _o.name == 'leaf' or _o.name.startswith('leaf.')
    for _si, _slot in enumerate(_o.material_slots):
        _m = _slot.material
        if _m is None or _m.name.endswith(('_v28F', '_v27D', '_v26L')):
            continue
        _mn = _m.name.lower()
        if any(t in _mn for t in _BARK28):
            continue
        if _is_tree or any(t in _mn for t in _LEAF28):
            try:
                _slot.link = 'OBJECT'
            except Exception:
                pass
            _slot.material = _deep_foliage28(_m)
            _n28 += 1
print('e28: asset-tree foliage slots deepened', _n28,
      'materials', len(_deep28))

# ---- 2. FACADE PHOTOREAL CUES (sightlines) ----
# Per window: reveal shadow frame, varied glass tint, sill grime.
# Per building: stone variation patches + corner quoins.
_reveal28 = mat_fade('#241d16'); set_alpha(_reveal28, 0.42)
_grime28 = mat_fade('#3a3128'); set_alpha(_grime28, 0.26)
_glass28 = []
for _c, _a in (('#f2c98a', 0.10), ('#b9cdd8', 0.10), ('#7d8b96', 0.12),
               ('#e8dcc2', 0.08), ('#5d6a72', 0.14)):
    _gm = mat_fade(_c); set_alpha(_gm, _a); _glass28.append(_gm)
_win28 = 0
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
    # reveal shadow: top + side strips give the opening depth
    _plane12('v28_reveal_top', (0.62, 0.07), _reveal28,
             (_wx, _wy + 0.40, _wz + 0.028))
    _plane12('v28_reveal_side', (0.06, 0.82), _reveal28,
             (_wx - 0.31, _wy, _wz + 0.028))
    # varied glass tint over v19 reflection (warm interiors / cool sky)
    _plane12('v28_glass_tint', (0.56, 0.76),
             _glass28[_win28 % len(_glass28)], (_wx, _wy, _wz + 0.026))
    # sill grime streak below
    if _win28 % 2 == 0:
        _plane12('v28_sill_grime', (R28.uniform(0.3, 0.5),
                 R28.uniform(0.35, 0.7)), _grime28,
                 (_wx + R28.uniform(-0.08, 0.08), _wy - 0.62, _wz + 0.02))
    _win28 += 1
    _bump28('window_cues', 3)
print('e28: windows cued', _win28)

_stone28 = []
for _c, _a in (('#d8c8a8', 0.16), ('#b8a888', 0.16), ('#cbb894', 0.14),
               ('#a89878', 0.15), ('#e2d4b4', 0.12)):
    _sm = mat_fade(_c); set_alpha(_sm, _a); _stone28.append(_sm)
_quo28 = mat_toon('#d3c3a2', 0.92)
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    for _k in range(9):  # stone tone variation patches
        _plane12('v28_stone_patch',
                 (R28.uniform(0.7, 1.6), R28.uniform(0.5, 1.1)),
                 _stone28[R28.randrange(len(_stone28))],
                 (_bx + R28.uniform(-_bw/2 + 0.5, _bw/2 - 0.5),
                  R28.uniform(0.8, max(1.0, _bh - 0.6)), FRONT_Z + 0.018))
        _bump28('stone_patch')
    for _side in (-1, 1):  # corner quoins, alternating proud stones
        _qy = 0.45
        _qi = 0
        while _qy < _bh - 0.3:
            _box12('v28_quoin', (0.30 if _qi % 2 == 0 else 0.22, 0.34, 0.06),
                   _quo28, (_bx + _side * (_bw/2 - 0.14), _qy,
                            FRONT_Z + 0.03))
            _qy += 0.72; _qi += 1
            _bump28('quoin')

# ---- 3. LIGHTING: soft shadows, cool fill, glow falloff ----
try:
    if '_gl10' in dir() and _gl10 is not None:
        try:
            _gl10.mix = -0.92
        except Exception:
            pass
        if 'Mix' in _gl10.inputs:
            _gl10.inputs['Mix'].default_value = -0.92
        print('e28: glare mix -0.92 (softer sun glow falloff)')
except Exception as _e:
    print('e28 WARN glare failed:', _e)

_orig28_apply = apply_shot_light
def apply_shot_light(sid):
    _orig28_apply(sid)
    try:
        # sun angular size -> softer shadow edges (sunset softest)
        sun.data.angle = 0.28 if sid in ('hero', 'cheer') else 0.08
        # fill slightly cool so shadows read slate, never crushed
        fill.data.color = (0.86, 0.92, 1.0)
        # grade: foliage desat pulled same-frame sat -0.016 (proof2);
        # compensate to corpus 0.457, warm day segments back
        if 'hs' in _GRADE7 and sid != 'cheer':
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.030
        if _CB10 is not None and sid in ('wide', 'hook'):
            _mul28 = (1.022, 1.0, 0.978, 1.0) if sid == 'wide' \
                else (1.010, 1.0, 0.990, 1.0)
            for _idx in (8, 6):
                _cur = _CB10.inputs[_idx].default_value
                _m = _mul28 if _idx == 8 else tuple(
                    1.0 + (_x - 1.0) * 0.5 for _x in _mul28)
                _CB10.inputs[_idx].default_value = tuple(
                    _cur[_j] * _m[_j] for _j in range(4))
    except Exception as _e:
        print('e28 WARN light/grade failed:', _e)

print('e28 DONE: push to 9.9 r5', E28_COUNTS)
sys.stdout.flush()
