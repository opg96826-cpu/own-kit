# Own-kit part e_cards_cam_v19: WORLD CEILING PUSH 2.
# v18 measured: sat 0.457/val 0.594 (corpus 0.457/0.582 exact), hook
# +0.052, hero +0.198, cheer +0.181/sat 0.519 (warm cluster ~+0.20,
# sat 0.470). Biggest gap still world clean-diorama ceiling:
#  1. zenith above sun soft pink-grey (HDRI glow dominates) -> deepen
#     blue zenith + cloud contrast, warm horizon held, disc protected;
#  2. foreground cream blocks clean/toy at close crop -> stained PBR
#     tints, chipped edges, varied tones, grounding shadows;
#  3. facades denser but stylised -> glass reflection variation,
#     curtain variety, AC units/pipes/wires, real signage text,
#     balcony clutter;
#  4. cheer warm slightly + desaturate a touch; grade else exact.
# No new assets (signage = Blender FONT objects). Character type,
# 6 shots, push-in, captions, paved plaza NO grass, bloom, AgX held.

import math as _m19
R19 = random.Random(20261219)
E19_COUNTS = {}

def _bump19(cat, n=1):
    E19_COUNTS[cat] = E19_COUNTS.get(cat, 0) + n

# ================= 1. DEEPER BLUE ZENITH ================================
# v18 zenith #3e5c88 at mix 0.62 still washed pink-grey by HDRI glow.
# Push zenith colour + mix amount + elevation reach + cloud contrast.
# v12 luminance mask still protects the sun disc; horizon band held.
try:
    _grad12.inputs[1].default_value = hexc('#e8843a')   # warm horizon held
    _grad12.inputs[2].default_value = hexc('#24406e')   # deep blue zenith
    _amt12.inputs['To Min'].default_value = 0.38
    _amt12.inputs['To Max'].default_value = 0.92
    _elev12.inputs['From Max'].default_value = 0.42    # blue reached sooner
    _cramp12.color_ramp.elements[0].color = (0.62, 0.72, 0.95, 1)
    _cramp12.color_ramp.elements[1].color = (1.24, 1.08, 0.90, 1)
    _cnoise12.inputs['Scale'].default_value = 2.1
    _cnoise12.inputs['Detail'].default_value = 4.0
    _hmix6.inputs[1].default_value = hexc('#e07a34')    # warm horizon held
    _hmix6.inputs[2].default_value = hexc('#6d8cb2')    # bluer upper haze
    print('e19: deep blue zenith + cloud contrast (disc protected)')
except Exception as _e:
    print('e19 WARN zenith deepen failed:', _e)

# ================= 2. FOREGROUND BLOCKS: STAIN / CHIP / GROUND ==========
_stain19 = [
    mat_pbr_tint('stone_tiles', '#6e6050', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#5f554a', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#7d6c56', uv_scale=1.0),
    mat_pbr_tint('brick_wall_02', '#7a5c4c', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#6a5f52', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#65584a', uv_scale=1.0),
]
_paper19 = [mat_toon(c, 0.95) for c in
            ('#c9b48e', '#bfa87f', '#d3bf9c', '#b39a72')]
_chip19 = mat_toon('#4a4036', 0.95)
_stainplane19 = mat_fade('#38302a')
set_alpha(_stainplane19, 0.32)
_shadow19 = mat_fade('#241c14')
set_alpha(_shadow19, 0.36)

_blocks19 = 0
for _i, _o in enumerate(list(S.objects)):
    if _o.type != 'MESH':
        continue
    _n = _o.name
    if not _n.startswith(('v12_cobble_patch', 'v17_repair_slab',
                          'v12_tile_shard', 'v12_pebble',
                          'v17_news_bundle', 'v12_curb_stone',
                          'brick', 'v12_barrow_brick')):
        continue
    _loc = _o.matrix_world.translation
    # varied stained tones on every block (was near-uniform cream)
    if _n.startswith('v17_news_bundle'):
        _set_mat12(_o, _paper19[_i % len(_paper19)])
    elif _n.startswith('v12_curb_stone') or _i % 3 != 2:
        _set_mat12(_o, _stain19[_i % len(_stain19)])
    # stronger bevel = worn, not machined, edges
    for _mod in _o.modifiers:
        if _mod.name == 'v18_bevel':
            _mod.width = 0.02
    # sink slightly into the plaza so blocks sit, not float
    _o.location.y *= 0.9
    _dx, _dy, _dz = _o.dimensions
    if _dx > 0.18 and _dz > 0.1 and _i % 2 == 0:
        # chipped corner: small dark wedge biting one top edge
        _sx = 1 if _i % 2 == 0 else -1
        _box12('v19_chip', (R19.uniform(0.05, 0.1), 0.025,
                            R19.uniform(0.04, 0.08)), _chip19,
               (_loc.x + _sx * _dx * 0.42, _loc.y + _dy * 0.5,
                _loc.z + R19.uniform(-0.3, 0.3) * _dz),
               (0, R19.uniform(0, 3.14), R19.uniform(-0.2, 0.2)))
        _bump19('chip')
        # stain blotch on the top face
        _plane12('v19_block_stain',
                 (_dx * R19.uniform(0.4, 0.7), _dz * R19.uniform(0.4, 0.7)),
                 _stainplane19,
                 (_loc.x + R19.uniform(-0.15, 0.15) * _dx,
                  _loc.y + _dy * 0.52, _loc.z),
                 (P2, 0, R19.uniform(0, 3.14)))
        _bump19('block_stain')
        # grounding contact shadow, slightly larger than the block
        _sh = _cyl12('v19_block_shadow', 0.5, 0.5, 0.008, _shadow19,
                     (_loc.x, 0.007, _loc.z), seg=18,
                     share='v19_block_shadow')
        _sh.scale = (_dx * 1.25, 1.0, _dz * 1.25)
        try:
            _sh.visible_shadow = False
        except Exception:
            pass
        _bump19('block_shadow')
    _blocks19 += 1
print('e19: foreground blocks stained/chipped/grounded', _blocks19,
      E19_COUNTS)

# ================= 3. FACADES: PHOTOREAL DENSITY CUES ===================
_dark19 = mat_toon('#33291f', 0.85)
_cream19 = mat_toon('#e6d9bc', 0.92)
_metal19 = mat_pbr_tint('metal_plate', '#8a8d90', uv_scale=1.0,
                        metallic=0.3, rough_mul=0.9)
_metal19b = mat_pbr_tint('rusty_painted_metal', '#9a8f82', uv_scale=1.0,
                         metallic=0.2)
_pipe19 = mat_pbr_tint('metal_plate', '#5c564e', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.92)
_curtain19 = [mat_toon(c, 0.94) for c in
              ('#d8c8a8', '#a8b4bc', '#c4a0a0', '#98a888', '#e0d4bc',
               '#b09878')]
# glass reflection overlays: sky / warm / dark variants, varied alpha
_glass19 = []
for _c, _a in (('#a8c4dc', 0.30), ('#e8c498', 0.26), ('#5c6c7c', 0.34),
               ('#c8d8e4', 0.20), ('#8a9cae', 0.28)):
    _gm = mat_fade(_c)
    set_alpha(_gm, _a)
    _glass19.append(_gm)
_sheen19 = mat_fade('#ffffff')
set_alpha(_sheen19, 0.13)
_grime19 = mat_fade('#3a3128')
set_alpha(_grime19, 0.30)

_win19 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    # matrix_world is stale during build (no depsgraph update) -- v18's
    # window loop matched 0 for this reason. Compute world pos from the
    # parent chain manually; row buildings sit at z=-13, rot_y=0.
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
    # glass reflection variation (behind v18 mullions at +0.035)
    _plane12('v19_glass_refl', (0.56, 0.76),
             _glass19[_win19 % len(_glass19)], (_wx, _wy, _wz + 0.02))
    if _win19 % 3 == 0:  # diagonal sky sheen streak
        _plane12('v19_glass_sheen', (0.16, 0.85), _sheen19,
                 (_wx + R19.uniform(-0.12, 0.12), _wy, _wz + 0.024),
                 (0, 0, 0.5))
    # curtain variety: second curtain / valance / blind slats
    _mode = _win19 % 4
    if _mode == 0:
        _side = 1 if _win19 % 8 == 0 else -1
        _plane12('v19_curtain2', (0.24, R19.uniform(0.45, 0.75)),
                 _curtain19[_win19 % len(_curtain19)],
                 (_wx + _side * 0.17, _wy + 0.05, _wz + 0.03))
    elif _mode == 1:
        _plane12('v19_valance', (0.58, 0.16),
                 _curtain19[(_win19 + 2) % len(_curtain19)],
                 (_wx, _wy + 0.31, _wz + 0.03))
    elif _mode == 2:
        for _k in range(4):
            _box12('v19_blind_slat', (0.54, 0.03, 0.015), _cream19,
                   (_wx, _wy + 0.3 - _k * 0.09, _wz + 0.03), (0.35, 0, 0))
    # AC unit under ~1/3 of windows: box + fan + grille + drip streak
    if _win19 % 3 == 1:
        _ax = _wx + (0.42 if _win19 % 2 == 0 else -0.42)
        _ay = _wy - 0.95
        _box12('v19_ac_unit', (0.56, 0.42, 0.26),
               _metal19 if _win19 % 2 == 0 else _metal19b,
               (_ax, _ay, FRONT_Z + 0.2))
        _cyl12('v19_ac_fan', 0.13, 0.13, 0.03, _dark19,
               (_ax - 0.12, _ay, FRONT_Z + 0.34), (P2, 0, 0), seg=16)
        for _k in range(3):
            _box12('v19_ac_grille', (0.2, 0.025, 0.02), _dark19,
                   (_ax + 0.14, _ay + 0.1 - _k * 0.1, FRONT_Z + 0.34))
        _box12('v19_ac_bracket', (0.5, 0.04, 0.3), _pipe19,
               (_ax, _ay - 0.24, FRONT_Z + 0.16))
        _plane12('v19_ac_drip', (0.16, R19.uniform(0.5, 0.9)), _grime19,
                 (_ax, _ay - R19.uniform(0.55, 0.8), FRONT_Z + 0.035))
        _bump19('ac_unit', 7)
    # Juliet railing + balcony clutter on some upper windows
    if _win19 % 4 == 3 and _wy > 3.0:
        _ry = _wy - 0.52
        _box12('v19_juliet_rail', (0.95, 0.035, 0.035), _dark19,
               (_wx, _ry + 0.42, FRONT_Z + 0.3))
        for _k in range(6):
            _box12('v19_juliet_bar', (0.025, 0.42, 0.025), _dark19,
                   (_wx - 0.42 + _k * 0.17, _ry + 0.21, FRONT_Z + 0.3))
        _clut = _win19 % 3
        if _clut == 0:  # terracotta pot + plant blob on the sill
            _cyl12('v19_balc_pot', 0.09, 0.07, 0.14,
                   mat_toon('#96644a', 0.94),
                   (_wx - 0.28, _ry + 0.07, FRONT_Z + 0.22), seg=10)
            _sphere12('v19_balc_plant', 0.11, mat_toon('#4a6e3a', 0.95),
                      (_wx - 0.28, _ry + 0.2, FRONT_Z + 0.22),
                      scale=(1.1, 0.8, 1.0))
        elif _clut == 1:  # laundry cloth over the rail
            _plane12('v19_balc_laundry', (0.34, 0.4),
                     _curtain19[(_win19 + 1) % len(_curtain19)],
                     (_wx + 0.2, _ry + 0.24, FRONT_Z + 0.32),
                     (0.12, 0, R19.uniform(-0.06, 0.06)))
        else:  # crate + bottle cluster
            _box12('v19_balc_crate', (0.3, 0.2, 0.22),
                   mat_pbr_tint('brown_planks_03', '#7d5f43',
                                uv_scale=1.0),
                   (_wx + 0.26, _ry + 0.1, FRONT_Z + 0.2))
            _cyl12('v19_balc_bottle', 0.035, 0.035, 0.2,
                   mat_toon('#3a5a44', 0.4),
                   (_wx + 0.2, _ry + 0.3, FRONT_Z + 0.2), seg=8)
        _bump19('balcony_clutter', 9)
    _win19 += 1
    _bump19('window_density', 2)
print('e19: windows densified', _win19)

# Pipes + junction boxes per row building, sagging wires across facades.
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    _px = _bx + R19.uniform(-0.35, 0.35) * _bw
    _cyl12('v19_pipe', 0.045, 0.045, _bh * 0.92, _pipe19,
           (_px, _bh * 0.46, FRONT_Z + 0.09), seg=10)
    for _k in range(3):  # pipe clamps
        _cyl12('v19_pipe_clamp', 0.058, 0.058, 0.05, _dark19,
               (_px, 1.2 + _k * _bh * 0.3, FRONT_Z + 0.09), seg=10)
    _box12('v19_junction', (0.22, 0.3, 0.1), _metal19b,
           (_px + 0.2, R19.uniform(2.2, 3.2), FRONT_Z + 0.08))
    _beam12((_px, _bh * 0.9, FRONT_Z + 0.09),
            (_bx - _bw / 2, _bh * 0.9 + 0.15, FRONT_Z + 0.09),
            0.035, _pipe19, name='v19_conduit')
    _bump19('pipe_run', 6)
for _span in range(4):
    _x0 = -11 + _span * 6.2 + R19.uniform(-0.5, 0.5)
    _x1 = _x0 + R19.uniform(4.5, 6.0)
    _wy = R19.uniform(4.6, 6.4)
    _sag = R19.uniform(0.35, 0.6)
    _prev = None
    for _k in range(9):
        _t = _k / 8
        _pt = (_x0 + (_x1 - _x0) * _t,
               _wy - _sag * 4 * _t * (1 - _t), FRONT_Z + 0.45)
        if _prev is not None:
            _beam12(_prev, _pt, 0.014, _dark19, name='v19_wire')
        _prev = _pt
    _bump19('wire_span', 8)
print('e19: pipes/wires done', E19_COUNTS)

# Real signage text on the v18 fascia boards (FONT objects, no assets).
for _o in list(S.objects):
    if _o.type == 'MESH' and _o.name.startswith('v18_fascia_letter'):
        _o.hide_render = True
_sign19 = ('CAFE', 'TABAC', 'PAPIER', 'MARCHE', 'VINS', 'BAR')
for _i, (_bx, _bw, _bh) in enumerate(zip(b_xs, b_ws, b_hs)):
    try:
        _cu = bpy.data.curves.new('v19_sign_' + _sign19[_i], 'FONT')
        _cu.body = _sign19[_i]
        _cu.size = 0.4
        _cu.align_x = 'CENTER'
        _cu.align_y = 'CENTER'
        _cu.extrude = 0.012
        _cu.space_character = 1.25
        _so = bpy.data.objects.new('v19_sign_text', _cu)
        S.collection.objects.link(_so)
        _so.location = (_bx, 2.78, FRONT_Z + 0.16)
        _so.data.materials.append(_cream19)
        _bump19('sign_text')
    except Exception as _e:
        print('e19 WARN sign text failed:', _e)
print('e19: signage text done', E19_COUNTS.get('sign_text', 0))

# ================= 4. CHEER WARM + DESAT, HERO HOLD =====================
# Cheer +0.181/sat 0.519 -> ~+0.20/~0.49. Hero tiny warmth hold
# against the bluer zenith. All other segments untouched (exact).
_orig19_apply = apply_shot_light

def apply_shot_light(sid):
    """v18 rig + cheer warm/desat + hero zenith-cooling hold."""
    _orig19_apply(sid)
    try:
        if sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.37
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.16, 1.0, 0.87, 1.0)
            fill.data.color = (1.0, 0.63, 0.38)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 56.0
        elif sid == 'hero' and _CB10 is not None:
            _CB10.inputs[8].default_value = (1.076, 1.0, 0.938, 1.0)
    except Exception as _e:
        print('e19 WARN cheer/hero grade failed:', _e)

print('e19 DONE: world ceiling push 2', E19_COUNTS)
sys.stdout.flush()
