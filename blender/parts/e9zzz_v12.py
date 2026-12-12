# Own-kit part e9zzz: V12 GEOMETRY DENSITY + DETAIL VARIETY (Dec 12, 2026).
# Runs after e9zz_v11 and before e_cards_cam / f_drive.
# V11 verdict 8.4/10: character 8, world 8, lighting 9, colour 9,
# camera 8, captions 9, pacing 8. Measured warmth +0.113 vs REF +0.094;
# saturation/value essentially exact. The remaining world gap is clean,
# regular diorama geometry rather than grade.
#
# V12 FIXES:
#  1. BREAK REGULARITY: jitter/remove mansard seams, add roof repair
#     patches, extra chimney stacks/antennas/offset dormers, scale/setback
#     skyline groups, add irregular gap-filler skyline blocks + annexes,
#     vary lit/dark window colour and strength, asymmetric shutters,
#     blinds/curtains, shopfronts/awnings/blade signs/posters/lanterns.
#  2. CAMERA-FACING DENSITY: cafe sets, Morris poster column, bicycles,
#     wheelbarrows, sawhorses, tile stacks, market goods, laundry,
#     planters, bollards/chains, signposts, curb/drain/manhole detail and
#     irregular cobble wear. NO grass on the plaza floor.
#  3. KIARA HILL / PALE SKY: stronger azimuth-aware horizon haze, more
#     physical skyline occlusion, and a camera-ray-only sunset gradient
#     with subtle cloud-band variation. A luminance mask protects the
#     bright HDRI sun disc from the gradient.
#  4. WARMTH TRIM: small per-shot gain/gamma/fill/bounce cooling while
#     holding saturation/value and the golden hero/cheer read.
# No new external assets. Mist/bloom/AgX/shots/captions untouched.

import math as _m12

R12 = random.Random(20261212)
E12_COUNTS = {}

def _bump12(cat, n=1):
    E12_COUNTS[cat] = E12_COUNTS.get(cat, 0) + n

def _set_mat12(o, mat):
    """Assign a material per-object (safe with shared mesh data)."""
    if o is None or o.type != 'MESH' or mat is None:
        return False
    if not o.material_slots:
        o.data.materials.append(mat)
    slot = o.material_slots[0]
    try:
        slot.link = 'OBJECT'
    except Exception:
        pass
    slot.material = mat
    return True

def _box12(name, dims, mat, loc, rot=(0, 0, 0), parent=None, share=None):
    o = obj(name, g_box(*dims), mat, loc, rot, parent=parent or ST,
            ink=0, share=share)
    _bump12(name)
    return o

def _plane12(name, dims, mat, loc, rot=(0, 0, 0), parent=None, share=None):
    o = obj(name, g_plane(*dims), mat, loc, rot, parent=parent or ST,
            ink=0, share=share)
    _bump12(name)
    return o

def _cyl12(name, rt, rb, h, mat, loc, rot=(0, 0, 0), parent=None,
           seg=14, share=None):
    o = obj(name, g_cyl(rt, rb, h, seg), mat, loc, rot,
            parent=parent or ST, ink=0, share=share)
    _bump12(name)
    return o

def _sphere12(name, r, mat, loc, parent=None, scale=(1, 1, 1), share=None):
    o = obj(name, g_sphere(r, 12, 8), mat, loc, parent=parent or ST,
            ink=0, share=share, smooth=True)
    o.scale = scale
    _bump12(name)
    return o

def _beam12(p1, p2, t, mat, parent=None, name='v12_beam'):
    o = beam(p1, p2, t, mat, parent or ST, name)
    _bump12(name)
    return o

# Shared materials. Existing PBR sets only; no new downloads.
_STONE12 = mat_pbr('stone_tiles', uv_scale=1.0)
_WOOD12 = mat_pbr('brown_planks_03', uv_scale=1.0)
_DARK12 = mat_toon('#2c2723', 0.78)
_IRON12 = mat_pbr_tint('metal_plate', '#5a514c', uv_scale=1.0,
                       metallic=0.35, rough_mul=0.9)
_TERRA12 = mat_toon('#a96f4e', 0.9, 0.08, '#96603f', 0.10)
_CREAM12 = mat_toon('#ead9b8', 0.88)
_GLASS12 = mat_toon('#33424e', 0.22, 0.45, '#7d94a4', 0.08)
_WARMGLASS12 = mat_toon('#6b4a2c', 0.35, 0.25, '#ffb45e', 0.55)
_POSTER12 = [mat_toon(c, 0.88) for c in
             ('#e8dcc0', '#a83a2c', '#2a4f9c', '#c9a13a',
              '#31543a', '#7a3a5a', '#d97742', '#405a78')]
_AWN12 = [mat_toon(c, 0.92) for c in
          ('#7a2e2a', '#1f4a44', '#c8a24a', '#2c3e5a',
           '#6a3a4a', '#31543a')]
_SIGN12 = [mat_toon(c, 0.82) for c in
           ('#7a2e2a', '#1f4a44', '#c8b088', '#2c3e5a',
            '#6a3a4a', '#31543a')]
_LIT12 = [mat_emit('#ffc06a', 1.55), mat_emit('#ffd58a', 1.15),
          mat_emit('#ff9a4e', 1.9), mat_emit('#ffe3ae', 0.82),
          mat_emit('#f4c7a0', 1.05), mat_emit('#d8e2ea', 0.55)]
_DARKWIN12 = [mat_toon('#3a2e26', 0.42, 0.3, '#5a4030', 0.06),
              mat_toon('#26333d', 0.28, 0.45, '#526a78', 0.05),
              mat_toon('#4a3428', 0.55, 0.2, '#6a4c30', 0.08),
              mat_toon('#20262c', 0.35, 0.35, '#3c4c58', 0.04)]
_ROOFPATCH12 = [
    mat_pbr_tint('metal_plate', '#8a7460', uv_scale=1.0, metallic=0.25),
    mat_pbr_tint('metal_plate', '#6f6258', uv_scale=1.0, metallic=0.25),
    mat_pbr_tint('clay_roof_tiles', '#9a6248', uv_scale=1.0),
    mat_pbr_tint('rusty_metal_02', '#8a5a42', uv_scale=1.0, metallic=0.2),
]

# ================= 1A. BREAK EXISTING REGULARITY ==========================
# Mansard standing seams: remove a deterministic minority, jitter the
# rest in position/length/thickness so the roof grid stops reading CAD.
_seams12 = [o for o in list(S.objects)
            if o.type == 'MESH' and o.name.startswith('mansard_vseam')]
_seam_removed12 = 0
for _i, _o in enumerate(_seams12):
    if _i % 7 == 3:
        bpy.data.objects.remove(_o, do_unlink=True)
        _seam_removed12 += 1
        continue
    _o.location.x += R12.uniform(-0.085, 0.085)
    _o.location.y += R12.uniform(-0.035, 0.035)
    _o.scale = (R12.uniform(0.75, 1.35), R12.uniform(0.76, 1.0),
                R12.uniform(0.8, 1.3))
    _o.rotation_euler.z += R12.uniform(-0.012, 0.012)
print('e12: mansard seams irregularised', len(_seams12) - _seam_removed12,
      'removed', _seam_removed12)

# Horizontal roof seams on near facades + skyline: uneven lengths/offsets.
for _o in list(S.objects):
    if _o.type != 'MESH':
        continue
    if _o.name.startswith(('mansard_seam', 'sky_seam')):
        _o.location.x += R12.uniform(-0.16, 0.16)
        _o.location.y += R12.uniform(-0.025, 0.025)
        _o.scale.x *= R12.uniform(0.88, 1.0)
        _o.rotation_euler.z += R12.uniform(-0.006, 0.006)
        _bump12('seam_jitter')

# Skyline groups get small setbacks, height/width variation and yaw.
for _o in list(S.objects):
    if _o.type != 'EMPTY' or not _o.name.startswith('skyline'):
        continue
    _far = abs(_o.location.z) > 40
    _o.location.x += R12.uniform(-0.22, 0.22) if _far else R12.uniform(-0.12, 0.12)
    _o.location.z += R12.uniform(-0.55, 0.55) if _far else R12.uniform(-0.3, 0.3)
    _o.scale = (R12.uniform(0.97, 1.035), R12.uniform(0.97, 1.045),
                R12.uniform(0.98, 1.03))
    _o.rotation_euler.y += R12.uniform(-0.012, 0.012)
    _bump12('skyline_setback')

# Existing chimneys/pots and shutters stop marching in identical ranks.
for _o in list(S.objects):
    if _o.type != 'MESH':
        continue
    if _o.name.startswith(('chim1', 'chim2', 'chimpot', 'sky_chim', 'sky_pot')):
        _o.location.x += R12.uniform(-0.14, 0.14)
        _o.location.z += R12.uniform(-0.1, 0.1)
        _o.scale = (R12.uniform(0.85, 1.18), R12.uniform(0.88, 1.22),
                    R12.uniform(0.85, 1.18))
        _bump12('chimney_jitter')
    elif _o.name.startswith('win_shut'):
        if R12.random() < 0.42:
            _side = -1 if _o.name.startswith('win_shut_l') else 1
            _o.rotation_euler.y += _side * R12.uniform(0.08, 0.3)
            _o.location.z += R12.uniform(0.015, 0.055)
        _o.scale.x *= R12.uniform(0.88, 1.08)
        _bump12('shutter_variation')
    elif _o.name.startswith(('flower', 'poster')):
        _o.location.x += R12.uniform(-0.035, 0.035)
        _o.location.y += R12.uniform(-0.025, 0.035)
        _s = R12.uniform(0.82, 1.22)
        _o.scale = (_s, _s, _s)
        if _o.name.startswith('poster'):
            _o.rotation_euler.z += R12.uniform(-0.045, 0.045)
            _set_mat12(_o, R12.choice(_POSTER12))
        _bump12('small_detail_jitter')

# ================= 1B. NEAR ROOFS + FACADES ==============================
# Roof repair patches, extra stacks, antennas and offset dormers.
for _i, _bg in enumerate(_bldgs6[:6]):
    _w, _h = B_WS[_i], B_HS[_i]
    _mh = 1.35 + (_i % 3) * 0.22
    _fang = _m12.atan2(-1.75, _mh)
    _cy, _cz = _h + _mh / 2, 0.675
    for _k in range(3):
        _u = R12.uniform(-0.62, 0.62)
        _dx = R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _ny, _nz = -_m12.sin(_fang), _m12.cos(_fang)
        _loc = (_dx,
                _cy + _m12.cos(_fang) * _u + _ny * 0.082,
                _cz + _m12.sin(_fang) * _u + _nz * 0.082)
        _box12('v12_roof_patch',
               (R12.uniform(0.42, 0.95), R12.uniform(0.34, 0.78), 0.028),
               R12.choice(_ROOFPATCH12), _loc,
               (_fang, 0, R12.uniform(-0.035, 0.035)), parent=_bg)
    # one or two asymmetric chimney stacks on the ridge
    for _k in range(1 + (_i % 2)):
        _cx = R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _ch = R12.uniform(0.72, 1.18)
        _box12('v12_chimney', (0.42, _ch, 0.42), _TERRA12,
               (_cx, _h + _mh + _ch / 2 - 0.05, -0.2), parent=_bg)
        _box12('v12_chimney_cap', (0.56, 0.1, 0.56), _STONE12,
               (_cx, _h + _mh + _ch + 0.02, -0.2), parent=_bg)
        for _p in range(R12.randint(1, 3)):
            _cyl12('v12_chimney_pot', 0.09, 0.115, R12.uniform(0.3, 0.46),
                   _TERRA12,
                   (_cx + (_p - 1) * 0.16,
                    _h + _mh + _ch + 0.24, -0.2),
                   parent=_bg, seg=9)
    # TV antenna on alternate roofs (thin, unmistakably lived-in)
    if _i % 2 == 0:
        _ax = R12.uniform(-_w / 3, _w / 3)
        _ay = _h + _mh + 0.75
        _cyl12('v12_antenna_mast', 0.018, 0.024, 1.5, _DARK12,
               (_ax, _ay, -0.35), parent=_bg, seg=6)
        for _r in range(4):
            _beam12((_ax - 0.34 + _r * 0.045, _ay + 0.18 + _r * 0.17, -0.35),
                    (_ax + 0.34 - _r * 0.045, _ay + 0.18 + _r * 0.17, -0.35),
                    0.018, _DARK12, parent=_bg, name='v12_antenna_bar')
    # a smaller offset dormer breaks the paired-dormer rhythm
    if _i in (0, 2, 5):
        _dx = R12.uniform(-0.35, 0.35)
        _dy = _h + _mh * R12.uniform(0.3, 0.52)
        _box12('v12_offset_dormer', (0.48, 0.68, 0.46), _STONE12,
               (_dx, _dy, 1.2), parent=_bg)
        _plane12('v12_offset_dormer_win', (0.3, 0.44),
                 R12.choice(_LIT12 + _DARKWIN12), (_dx, _dy, 1.44),
                 parent=_bg)
        _box12('v12_offset_dormer_cap', (0.62, 0.08, 0.58),
               R12.choice(_ROOFPATCH12), (_dx, _dy + 0.4, 1.2),
               (0.38, 0, R12.uniform(-0.03, 0.03)), parent=_bg)

# Shopfronts, striped awnings, blade signs, posters and lanterns.
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    _cx = _x + _w / 8 + R12.uniform(-0.12, 0.12)
    _aw = _w * R12.uniform(0.56, 0.72)
    _acol = _AWN12[_i % len(_AWN12)]
    # display window opposite the door, with mullions and goods silhouettes
    _dx = _x + _w / 4
    _box12('v12_shop_frame', (1.48, 1.72, 0.1), _DARK12,
           (_dx, 1.06, FRONT_Z + 0.06))
    _plane12('v12_shop_glass', (1.3, 1.54),
             _WARMGLASS12 if _i % 2 == 0 else _GLASS12,
             (_dx, 1.06, FRONT_Z + 0.12))
    for _mx in (-0.43, 0.0, 0.43):
        _box12('v12_shop_mullion', (0.045, 1.54, 0.035), _DARK12,
               (_dx + _mx, 1.06, FRONT_Z + 0.145))
    _box12('v12_shop_sill', (1.58, 0.1, 0.22), _STONE12,
           (_dx, 0.16, FRONT_Z + 0.13))
    for _k in range(5):
        _gx = _dx - 0.48 + _k * 0.24 + R12.uniform(-0.03, 0.03)
        if _k % 2:
            _cyl12('v12_shop_bottle', 0.045, 0.06, R12.uniform(0.24, 0.42),
                   R12.choice(_POSTER12), (_gx, 0.48, FRONT_Z + 0.17),
                   seg=8)
        else:
            _box12('v12_shop_goods', (0.16, R12.uniform(0.2, 0.38), 0.08),
                   R12.choice(_POSTER12), (_gx, 0.43, FRONT_Z + 0.17),
                   (0, 0, R12.uniform(-0.05, 0.05)))
    # striped sloped awning + valance + support rods
    _box12('v12_awning', (_aw, 0.055, 0.98), _acol,
           (_cx, 2.3, FRONT_Z + 0.48), (0.42, 0, R12.uniform(-0.012, 0.012)))
    _stripes = max(5, int(_aw / 0.34))
    for _k in range(_stripes):
        if _k % 2 == 0:
            continue
        _sx = _cx - _aw / 2 + (_k + 0.5) * _aw / _stripes
        _box12('v12_awning_stripe', (_aw / _stripes * 0.92, 0.025, 1.0),
               _CREAM12, (_sx, 2.325, FRONT_Z + 0.48), (0.42, 0, 0))
    _box12('v12_awning_valance', (_aw, 0.24, 0.035), _acol,
           (_cx, 2.04, FRONT_Z + 0.92), (0, 0, R12.uniform(-0.01, 0.01)))
    for _sx in (-1, 1):
        _beam12((_cx + _sx * (_aw / 2 - 0.08), 2.52, FRONT_Z + 0.08),
                (_cx + _sx * (_aw / 2 - 0.08), 2.12, FRONT_Z + 0.9),
                0.025, _DARK12, name='v12_awning_rod')
    # perpendicular enamel blade sign with a simple symbol disc
    _bx = _x + (_w / 2 - 0.28 if _i % 2 == 0 else -_w / 2 + 0.28)
    _by = R12.uniform(2.85, 3.35)
    _beam12((_bx, _by + 0.42, FRONT_Z + 0.05),
            (_bx, _by + 0.42, FRONT_Z + 1.02), 0.035, _DARK12,
            name='v12_blade_bracket')
    _box12('v12_blade_sign', (0.07, 0.76, 0.92), _SIGN12[_i % len(_SIGN12)],
           (_bx, _by, FRONT_Z + 0.72), (0, 0, R12.uniform(-0.025, 0.025)))
    for _sx in (-1, 1):
        _cyl12('v12_blade_symbol', 0.2, 0.2, 0.025, _CREAM12,
               (_bx + _sx * 0.05, _by + 0.08, FRONT_Z + 0.72),
               (0, 0, P2), seg=18)
    # layered posters, plaque, vent and lantern at uneven heights
    for _k in range(2):
        _px = _x + R12.uniform(-_w / 2 + 0.45, _w / 2 - 0.45)
        _py = R12.uniform(0.85, 2.05)
        _pw, _ph = R12.uniform(0.42, 0.68), R12.uniform(0.58, 0.92)
        _rz = R12.uniform(-0.05, 0.05)
        _box12('v12_poster_back', (_pw + 0.05, _ph + 0.05, 0.018),
               _CREAM12, (_px, _py, FRONT_Z + 0.045), (0, 0, _rz))
        _plane12('v12_poster', (_pw, _ph), R12.choice(_POSTER12),
                 (_px, _py, FRONT_Z + 0.06), (0, 0, _rz))
        _plane12('v12_poster_art', (_pw * 0.58, _ph * 0.34),
                 R12.choice(_POSTER12),
                 (_px + R12.uniform(-0.05, 0.05), _py + _ph * 0.16,
                  FRONT_Z + 0.07), (0, 0, _rz))
    _box12('v12_house_plaque', (0.34, 0.24, 0.035),
           R12.choice(_SIGN12),
           (_x - _w / 4 + 0.72, 1.72, FRONT_Z + 0.07))
    _vx = _x + R12.uniform(-1.2, 1.2)
    _vy = R12.uniform(2.75, 3.25)
    _box12('v12_wall_vent', (0.42, 0.3, 0.05), _DARK12,
           (_vx, _vy, FRONT_Z + 0.06))
    for _k in range(3):
        _box12('v12_vent_slat', (0.36, 0.035, 0.025), _IRON12,
               (_vx, _vy - 0.09 + _k * 0.09, FRONT_Z + 0.09))
    _lx = _x - _w / 4 + 0.78
    _beam12((_lx, 2.48, FRONT_Z + 0.05), (_lx, 2.48, FRONT_Z + 0.42),
            0.03, _DARK12, name='v12_lantern_bracket')
    _box12('v12_lantern_glass', (0.18, 0.28, 0.18),
           mat_emit('#ffc46a', R12.uniform(0.8, 1.7)),
           (_lx, 2.28, FRONT_Z + 0.42))
    _cyl12('v12_lantern_cap', 0.03, 0.17, 0.16, _DARK12,
           (_lx, 2.5, FRONT_Z + 0.42), seg=10)

# Near-window blinds/curtains and trailing flower-box plants.
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('win_glass'):
        continue
    if R12.random() < 0.48:
        _lx, _ly, _lz = _o.location
        _side = R12.choice((-1, 1))
        _plane12('v12_window_blind',
                 (R12.uniform(0.24, 0.42), R12.uniform(0.38, 0.72)),
                 mat_toon(R12.choice(('#e8dcc4', '#c9d4e0', '#e0c4b8',
                                      '#d8c8a8')), 0.94),
                 (_lx + _side * R12.uniform(0.08, 0.18),
                  _ly + R12.uniform(-0.08, 0.12), _lz + 0.055),
                 parent=_o.parent)
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith('fbox'):
        continue
    if R12.random() < 0.72:
        for _k in range(R12.randint(2, 4)):
            _sphere12('v12_trailing_plant', R12.uniform(0.09, 0.16),
                      _CORE8,
                      (_o.location.x + R12.uniform(-0.38, 0.38),
                       _o.location.y - R12.uniform(0.08, 0.3),
                       _o.location.z + R12.uniform(0.08, 0.2)),
                      scale=(1.25, 0.72, 0.9))

# ================= 1C. SKYLINE GAP-FILLERS + WINDOW VARIETY ==============
def _annex12(x, z, w, h, seed):
    """Lower setback annex so skyline blocks stop reading as slabs."""
    rnd = random.Random(seed)
    g = grp('skyline_annex', (x, 0, z), parent=ST)
    body = _wall8('sky12_annex%d' % seed, rnd.choice(_TINTS8),
                  rnd.choice(_SLUGS8), 0.13, seed)
    roof = rnd.choice(_ROOFS8)
    # depth 4.0 -> front face z=2.0, matching _window8's hard-coded z
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    mh = rnd.uniform(1.1, 1.8)
    slope = _m12.hypot(mh, 1.8)
    ang = _m12.atan2(-1.8, mh)
    obj('sky_mansard', g_box(w + 0.25, slope, 0.14), roof,
        (0, h + mh / 2, 1.05), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_cyl(0.12, 0.12, w + 0.3, 9), roof,
        (0, h + mh + 0.05, -0.55), (0, 0, P2), parent=g, ink=0)
    for _i in range(max(2, int(w / 1.5))):
        dx = -w / 2 + w * (_i + 0.5) / max(2, int(w / 1.5))
        obj('sky_dormer', g_box(0.5, 0.72, 0.46), body,
            (dx, h + mh * 0.36, 1.62), parent=g, ink=0)
        obj('sky_dormer_win', g_plane(0.3, 0.44),
            rnd.choice(_LIT12 + _DARKWIN12),
            (dx, h + mh * 0.36, 1.87), parent=g, ink=0)
    for _i in range(rnd.randint(1, 3)):
        cx = rnd.uniform(-w / 2 + 0.4, w / 2 - 0.4)
        obj('sky_chim', g_box(0.46, 1.0, 0.46), _TERRA8,
            (cx, h + mh + 0.38, -0.55), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.11, 0.14, 0.38, 8), _TERRA8,
            (cx, h + mh + 1.05, -0.55), parent=g, ink=0)
    cols = max(3, int(w / 1.05))
    rows = max(3, int(h / 1.55))
    for r in range(rows):
        wy = 1.75 + r * 1.55
        if wy > h - 0.75:
            break
        for c in range(cols):
            wx = -w / 2 + w * (c + 0.5) / cols
            _window8(g, wx, wy, rnd, 1 if z > -40 else 0)
    _bump12('skyline_annex', 8)
    return g

_GAPS12 = [
    (-21.5, -32.5, 5.5, 9.2, 1), (-5.8, -33.0, 5.0, 12.6, 1),
    (10.2, -32.0, 5.8, 10.2, 1), (27.5, -33.5, 6.5, 14.0, 1),
    (-28.0, -46.0, 7.0, 14.5, 0), (-6.0, -47.0, 6.5, 17.0, 0),
    (23.0, -46.0, 7.0, 18.0, 0), (39.0, -47.0, 8.0, 15.5, 0),
    (-20.0, -65.0, 10.0, 15.0, 0), (8.0, -66.0, 9.0, 22.0, 0),
    (34.0, -65.0, 11.0, 19.0, 0),
]
for _i, (_x, _z, _w, _h, _det) in enumerate(_GAPS12):
    _sky_block8(_x, _z, _w, _h, _det, 0.12 if _det else 0.17, 1201 + _i)
    _annex12(_x + _w * R12.uniform(0.34, 0.5), _z + R12.uniform(2.6, 3.6),
             _w * R12.uniform(0.42, 0.58), _h * R12.uniform(0.52, 0.72),
             1301 + _i)
print('e12: irregular skyline gap-fillers + annexes added', len(_GAPS12))

# Varied window warmth/brightness. Object-linked materials avoid changing
# every window that shares one mesh.
_win_var12 = 0
for _o in list(S.objects):
    if _o.type != 'MESH' or not _o.name.startswith(
            ('sky8_glass', 'sky_dormer_win')):
        continue
    _cur = None
    if _o.material_slots:
        _cur = _o.material_slots[0].material
    _was_lit = (_cur == _WINLIT8)
    if _was_lit:
        _mat = R12.choice(_LIT12) if R12.random() < 0.88 else R12.choice(_DARKWIN12)
    else:
        _mat = R12.choice(_LIT12) if R12.random() < 0.13 else R12.choice(_DARKWIN12)
    if _set_mat12(_o, _mat):
        _win_var12 += 1
    # occasional flower box / laundry colour under near skyline windows
    _par = _o.parent
    if (_par is not None and _par.location.z > -34 and
            _o.name.startswith('sky8_glass') and R12.random() < 0.075):
        _box12('v12_sky_flowerbox', (0.72, 0.16, 0.2), _WOOD12,
               (_o.location.x, _o.location.y - 0.56, 2.24), parent=_par)
        for _k in range(3):
            _sphere12('v12_sky_flower', 0.075, R12.choice(FLOWER_MATS),
                      (_o.location.x - 0.22 + _k * 0.22,
                       _o.location.y - 0.43, 2.27), parent=_par)
print('e12: skyline window lighting varied on', _win_var12, 'windows')

# ================= 2A. CAMERA-FACING STREET DENSITY ======================
def _planter12(x, z, ry=0.0, s=1.0):
    g = grp('v12_planter', (x, 0, z), (0, ry, 0), parent=ST)
    _box12('v12_planter_box', (1.25, 0.42, 0.52), _WOOD12,
           (0, 0.24, 0), parent=g)
    _box12('v12_planter_soil', (1.12, 0.07, 0.4),
           mat_pbr_tint('park_dirt', '#6a5138', uv_scale=1.0),
           (0, 0.47, 0), parent=g)
    for _k in range(7):
        _sphere12('v12_planter_leaf', R12.uniform(0.16, 0.27), _CORE8,
                  (R12.uniform(-0.48, 0.48), R12.uniform(0.58, 0.82),
                   R12.uniform(-0.16, 0.16)), parent=g,
                  scale=(1.25, 0.72, 0.95))
    for _k in range(9):
        _sphere12('v12_planter_flower', R12.uniform(0.045, 0.075),
                  R12.choice(FLOWER_MATS),
                  (R12.uniform(-0.52, 0.52), R12.uniform(0.68, 0.94),
                   R12.uniform(-0.2, 0.2)), parent=g)
    g.scale = (s, s, s)
    return g

def _cafe12(x, z, ry=0.0, parasol=False):
    g = grp('v12_cafe', (x, 0, z), (0, ry, 0), parent=ST)
    _cyl12('v12_cafe_table', 0.46, 0.46, 0.045, _STONE12,
           (0, 0.74, 0), parent=g, seg=20)
    _cyl12('v12_cafe_pedestal', 0.035, 0.05, 0.72, _DARK12,
           (0, 0.37, 0), parent=g, seg=10)
    _cyl12('v12_cafe_base', 0.28, 0.32, 0.045, _DARK12,
           (0, 0.025, 0), parent=g, seg=16)
    for _a in (0.4, 2.7):
        _cx, _cz = _m12.cos(_a) * 0.78, _m12.sin(_a) * 0.78
        _box12('v12_cafe_chair_seat', (0.44, 0.045, 0.42), _WOOD12,
               (_cx, 0.46, _cz), (0, -_a, 0), parent=g)
        _box12('v12_cafe_chair_back', (0.44, 0.52, 0.045), _WOOD12,
               (_cx + _m12.cos(_a) * 0.22, 0.74,
                _cz + _m12.sin(_a) * 0.22), (0, -_a, 0), parent=g)
        for _sx in (-0.18, 0.18):
            for _sz in (-0.17, 0.17):
                _cyl12('v12_cafe_chair_leg', 0.018, 0.018, 0.46, _DARK12,
                       (_cx + _sx, 0.23, _cz + _sz), parent=g, seg=6)
    for _k in range(3):
        _cyl12('v12_cafe_cup', 0.045, 0.035, 0.07, _CREAM12,
               (R12.uniform(-0.28, 0.28), 0.8, R12.uniform(-0.28, 0.28)),
               parent=g, seg=10)
    _cyl12('v12_cafe_plate', 0.13, 0.1, 0.025, _CREAM12,
           (0.18, 0.78, -0.12), parent=g, seg=16)
    if parasol:
        _cyl12('v12_parasol_pole', 0.025, 0.03, 2.25, _WOOD12,
               (0, 1.12, 0), parent=g, seg=8)
        _o = obj('v12_parasol', g_cone(1.05, 0.42, 14, True),
                 R12.choice(_AWN12), (0, 2.28, 0), parent=g, ink=0)
        _bump12('v12_parasol')
    return g

def _bicycle12(x, z, ry=0.0, col='#31543a'):
    g = grp('v12_bicycle', (x, 0, z), (0, ry, 0), parent=ST)
    frame = mat_toon(col, 0.42, 0.35)
    for _wx in (-0.44, 0.44):
        _o = obj('v12_bike_wheel', g_torus(0.34, 0.025, 28, 8), _DARK12,
                 (_wx, 0.36, 0), parent=g, ink=0, smooth=True)
        _bump12('v12_bike_wheel')
        for _a in (0, 0.78, 1.57, 2.36):
            _beam12((_wx - _m12.cos(_a) * 0.32, 0.36 - _m12.sin(_a) * 0.32, 0),
                    (_wx + _m12.cos(_a) * 0.32, 0.36 + _m12.sin(_a) * 0.32, 0),
                    0.012, _IRON12, parent=g, name='v12_bike_spoke')
    _pts = {'rear': (-0.44, 0.36, 0), 'front': (0.44, 0.36, 0),
            'seat': (-0.16, 0.88, 0), 'head': (0.34, 0.86, 0),
            'crank': (-0.02, 0.38, 0)}
    for _a, _b in (('rear', 'seat'), ('seat', 'head'), ('head', 'front'),
                   ('rear', 'crank'), ('crank', 'head'), ('seat', 'crank')):
        _beam12(_pts[_a], _pts[_b], 0.035, frame, parent=g,
                name='v12_bike_frame')
    _box12('v12_bike_seat', (0.28, 0.06, 0.16), _DARK12,
           (-0.18, 0.94, 0), parent=g)
    _beam12((0.34, 0.86, 0), (0.38, 1.02, 0), 0.03, _IRON12,
            parent=g, name='v12_bike_stem')
    _beam12((0.38, 1.02, -0.28), (0.38, 1.02, 0.28), 0.028, _IRON12,
            parent=g, name='v12_bike_handlebar')
    _box12('v12_bike_basket', (0.34, 0.28, 0.42),
           mat_pbr_tint('brown_planks_03', '#b58a5a', uv_scale=1.0),
           (0.58, 0.78, 0), parent=g)
    for _k in range(5):
        _sphere12('v12_bike_flower', 0.055, R12.choice(FLOWER_MATS),
                  (0.58 + R12.uniform(-0.1, 0.1), 0.98,
                   R12.uniform(-0.14, 0.14)), parent=g)
    return g

def _wheelbarrow12(x, z, ry=0.0):
    g = grp('v12_wheelbarrow', (x, 0, z), (0, ry, 0), parent=ST)
    _o = obj('v12_barrow_tray', g_rbox(1.15, 0.38, 0.68, 0.05, 2, 1.12, 1.18),
             _IRON12, (0, 0.55, 0), parent=g, ink=0)
    _bump12('v12_barrow_tray')
    _o = obj('v12_barrow_wheel', g_torus(0.21, 0.045, 22, 8), _DARK12,
             (0.62, 0.23, 0), parent=g, ink=0, smooth=True)
    _bump12('v12_barrow_wheel')
    for _sz in (-0.26, 0.26):
        _beam12((-0.72, 0.62, _sz), (0.48, 0.42, _sz), 0.04, _WOOD12,
                parent=g, name='v12_barrow_handle')
        _beam12((-0.38, 0.42, _sz), (-0.46, 0.03, _sz), 0.035, _IRON12,
                parent=g, name='v12_barrow_leg')
    for _k in range(7):
        _box12('v12_barrow_brick', (0.24, 0.1, 0.12),
               mat_pbr('brick_wall_02', uv_scale=1.0),
               (R12.uniform(-0.36, 0.36), 0.78 + (_k // 4) * 0.1,
                R12.uniform(-0.2, 0.2)),
               (0, R12.uniform(-0.4, 0.4), 0), parent=g)
    return g

def _sawhorse12(x, z, ry=0.0):
    g = grp('v12_sawhorse', (x, 0, z), (0, ry, 0), parent=ST)
    _box12('v12_sawhorse_top', (1.25, 0.09, 0.18), _WOOD12,
           (0, 0.72, 0), parent=g)
    for _sx in (-0.48, 0.48):
        for _sz in (-0.22, 0.22):
            _beam12((_sx, 0.7, _sz * 0.55), (_sx * 1.18, 0.02, _sz),
                    0.045, _WOOD12, parent=g, name='v12_sawhorse_leg')
    for _k in range(3):
        _box12('v12_sawhorse_plank', (1.65, 0.045, 0.24), _WOOD12,
               (R12.uniform(-0.06, 0.06), 0.8 + _k * 0.05,
                -0.18 + _k * 0.18), (0, R12.uniform(-0.05, 0.05), 0),
               parent=g)
    return g

# Morris poster column: very Paris, strong foreground/midground marker.
_morris = grp('v12_morris_column', (-6.25, 0, -1.15), parent=ST)
_cyl12('v12_morris_base', 0.68, 0.76, 0.28, _STONE12,
       (0, 0.14, 0), parent=_morris, seg=20)
_cyl12('v12_morris_body', 0.56, 0.6, 2.35, _DARK12,
       (0, 1.45, 0), parent=_morris, seg=20)
for _k in range(6):
    _a = _k * _m12.pi / 3 + 0.18
    _plane12('v12_morris_poster', (0.52, 1.55), _POSTER12[_k % len(_POSTER12)],
             (_m12.sin(_a) * 0.585, 1.48, _m12.cos(_a) * 0.585),
             (0, _a, R12.uniform(-0.015, 0.015)), parent=_morris)
    _plane12('v12_morris_poster_art', (0.34, 0.52),
             _POSTER12[(_k + 3) % len(_POSTER12)],
             (_m12.sin(_a) * 0.6, 1.78, _m12.cos(_a) * 0.6),
             (0, _a, 0), parent=_morris)
_cyl12('v12_morris_cornice', 0.72, 0.64, 0.18, _STONE12,
       (0, 2.72, 0), parent=_morris, seg=20)
_o = obj('v12_morris_dome', g_cone(0.72, 0.62, 20), _SIGN12[1],
         (0, 3.12, 0), parent=_morris, ink=0, smooth=True)
_bump12('v12_morris_dome')
_sphere12('v12_morris_finial', 0.11, _TERRA12, (0, 3.52, 0), parent=_morris)

_cafe12(-6.45, -6.15, 0.42, parasol=True)
_cafe12(6.65, -6.35, -0.34, parasol=False)
_cafe12(-7.25, 3.85, 1.05, parasol=False)
_bicycle12(5.15, 4.25, -0.46, '#31543a')
_bicycle12(-5.75, 6.25, 0.68, '#7a2e2a')
_wheelbarrow12(4.25, -2.45, 0.72)
_wheelbarrow12(-4.55, -4.85, -0.52)
_sawhorse12(3.65, -5.65, 0.24)
_sawhorse12(-3.85, -6.05, -0.18)
_planter12(-5.15, -8.85, 0.12, 1.05)
_planter12(5.35, -8.7, -0.18, 0.95)
_planter12(-6.7, 6.65, 0.42, 0.9)
_planter12(6.85, 6.45, -0.36, 0.9)
_planter12(-8.9, -3.2, 1.35, 0.85)
_planter12(9.05, -3.45, -1.28, 0.85)

# Market goods and hanging produce at the three existing stalls.
for _mx in (-8.0, 0.0, 8.0):
    for _k in range(6):
        _hx = _mx - 0.95 + _k * 0.38 + R12.uniform(-0.05, 0.05)
        _beam12((_hx, 1.92, -9.72), (_hx, 1.48, -9.72), 0.012, _DARK12,
                name='v12_market_string')
        for _j in range(3):
            _sphere12('v12_market_produce', R12.uniform(0.045, 0.07),
                      R12.choice(FLOWER_MATS),
                      (_hx + R12.uniform(-0.035, 0.035),
                       1.82 - _j * 0.16, -9.72))
    for _k in range(7):
        _gx = _mx + R12.uniform(-1.0, 1.0)
        if _k % 3 == 0:
            _cyl12('v12_market_cheese', 0.16, 0.16, 0.09,
                   mat_toon('#e8c96a', 0.72), (_gx, 0.98, -10.02),
                   (P2, 0, 0), seg=16)
        elif _k % 3 == 1:
            _cyl12('v12_market_jar', 0.055, 0.07, R12.uniform(0.2, 0.34),
                   R12.choice(_POSTER12), (_gx, 1.0, -10.08), seg=10)
        else:
            _sphere12('v12_market_bread', 0.15,
                      mat_pbr_tint('brown_planks_03', '#c98a4a', uv_scale=1.0),
                      (_gx, 0.96, -10.05), scale=(1.45, 0.58, 0.8))
    crate_stack(_mx + R12.choice((-1.75, 1.75)), -9.35, 2)

# Laundry lines at the facade edges (colour + lived-in asymmetry).
def _laundry12(p1, p2):
    pts = []
    for _j in range(9):
        _u = _j / 8
        pts.append((p1[0] + (p2[0] - p1[0]) * _u,
                    p1[1] + (p2[1] - p1[1]) * _u -
                    0.22 * _m12.sin(_m12.pi * _u),
                    p1[2] + (p2[2] - p1[2]) * _u))
    obj('v12_laundry_line', g_tube(pts, 0.014, 6), _DARK12,
        parent=ST, ink=0)
    _bump12('v12_laundry_line')
    _ang = _m12.atan2(p2[2] - p1[2], p2[0] - p1[0])
    for _k in range(6):
        _u = 0.1 + _k * 0.16 + R12.uniform(-0.025, 0.025)
        _x = p1[0] + (p2[0] - p1[0]) * _u
        _y = p1[1] + (p2[1] - p1[1]) * _u - 0.22 * _m12.sin(_m12.pi * _u)
        _z = p1[2] + (p2[2] - p1[2]) * _u
        _cw, _ch = R12.uniform(0.34, 0.62), R12.uniform(0.42, 0.78)
        _plane12('v12_laundry_cloth', (_cw, _ch),
                 mat_toon(R12.choice(('#e8dcc4', '#c9d4e0', '#e0b8b0',
                                      '#a8c8b8', '#e8c96a', '#d97742')), 0.94),
                 (_x, _y - _ch / 2, _z),
                 (R12.uniform(-0.04, 0.04), -_ang, R12.uniform(-0.04, 0.04)))
        for _sx in (-0.36, 0.36):
            _box12('v12_laundry_pin', (0.035, 0.09, 0.035), _WOOD12,
                   (_x + _sx * _cw, _y - 0.025, _z), (0, -_ang, 0))

_laundry12((-10.55, 3.72, -10.9), (-6.85, 3.45, -9.72))
_laundry12((6.9, 3.55, -9.82), (10.65, 3.82, -10.92))

# Bollards + sagging chains at the side foreground (centre kept clear).
for _side in (-1, 1):
    _xs = [_side * (3.1 + _k * 1.18) for _k in range(4)]
    for _x in _xs:
        _cyl12('v12_bollard', 0.085, 0.105, 0.78, _DARK12,
               (_x, 0.39, 7.12), seg=12)
        _sphere12('v12_bollard_cap', 0.105, _IRON12, (_x, 0.8, 7.12),
                  scale=(1, 0.72, 1))
    for _a, _b in zip(_xs, _xs[1:]):
        _pts = [(_a, 0.72, 7.12),
                ((_a + _b) / 2, 0.58, 7.12),
                (_b, 0.72, 7.12)]
        obj('v12_bollard_chain', g_tube(_pts, 0.018, 6), _IRON12,
            parent=ST, ink=0)
        _bump12('v12_bollard_chain')

# Directional signposts and hanging lamp baskets.
for _x, _z, _ry in ((5.65, 1.75, -0.35), (-5.45, -0.65, 0.42)):
    _g = grp('v12_signpost', (_x, 0, _z), (0, _ry, 0), parent=ST)
    _cyl12('v12_signpost_pole', 0.04, 0.05, 2.35, _DARK12,
           (0, 1.18, 0), parent=_g, seg=10)
    for _k, _dir in enumerate((1, -1, 1)):
        _box12('v12_signpost_board', (0.92, 0.2, 0.045),
               _SIGN12[(_k + (0 if _x > 0 else 2)) % len(_SIGN12)],
               (_dir * 0.42, 2.05 - _k * 0.34, 0),
               (0, 0, R12.uniform(-0.025, 0.025)), parent=_g)
        _box12('v12_signpost_tip', (0.2, 0.2, 0.045), _CREAM12,
               (_dir * 0.94, 2.05 - _k * 0.34, 0),
               (0, 0, _dir * 0.78), parent=_g)
for _lx, _lz in ((-6, -3), (6, -3), (-6, -4), (6, -4)):
    _cyl12('v12_lamp_basket', 0.34, 0.2, 0.24, _WOOD12,
           (_lx + (0.42 if _lx < 0 else -0.42), 2.18, _lz), seg=14)
    for _k in range(6):
        _sphere12('v12_lamp_flower', R12.uniform(0.07, 0.12),
                  R12.choice(FLOWER_MATS + [_CORE8]),
                  (_lx + (0.42 if _lx < 0 else -0.42) +
                   R12.uniform(-0.24, 0.24),
                   R12.uniform(2.34, 2.52), _lz + R12.uniform(-0.2, 0.2)))

# A few asymmetric existing-model clusters at camera edges.
crate_stack(-4.95, 5.95, 2)
barrel_group(5.85, 6.15, 2)
sack(4.65, 5.75, 0.7)
sack(-4.35, 6.35, 2.1)
place('wooden_bucket_01', ST, (4.35, 0, 3.15), (0, 0.7, 0), 0.92,
      'v12_edge_props')
place('metal_toolbox', ST, (-4.25, 0, 2.85), (0, -0.5, 0), 0.95,
      'v12_edge_props')
place('vintage_suitcase', ST, (6.15, 0, 2.35), (0, 1.15, 0), 0.92,
      'v12_edge_props')
books(ST, 5.55, 0.05, 5.35, 6, 0.72)

# ================= 2B. COBBLE VARIATION + EDGE WEAR =======================
# Individual curb stones with gaps and uneven heights/rotations.
for _z, _x0, _x1 in ((7.38, -8.4, 8.4), (-10.82, -12.4, 12.4)):
    _x = _x0
    while _x < _x1:
        _w = R12.uniform(0.58, 0.92)
        if R12.random() > 0.08:
            _box12('v12_curb_stone', (_w, R12.uniform(0.13, 0.2), 0.3),
                   _STONE12, (_x + _w / 2, 0.085, _z),
                   (0, R12.uniform(-0.025, 0.025), R12.uniform(-0.012, 0.012)))
        _x += _w + R12.uniform(0.015, 0.07)

# Drain grates and manhole covers.
for _x, _z, _ry in ((2.95, 6.25, 0.12), (-4.15, -0.42, -0.2),
                    (5.9, -7.6, 0.35)):
    _g = grp('v12_drain', (_x, 0, _z), (0, _ry, 0), parent=ST)
    _box12('v12_drain_base', (0.92, 0.035, 0.58), _DARK12,
           (0, 0.025, 0), parent=_g)
    for _k in range(7):
        _box12('v12_drain_bar', (0.055, 0.045, 0.5), _IRON12,
               (-0.36 + _k * 0.12, 0.045, 0), parent=_g)
for _x, _z in ((-3.45, 5.82), (4.45, 0.18), (-6.1, -7.9)):
    _cyl12('v12_manhole', 0.43, 0.43, 0.032, _IRON12,
           (_x, 0.026, _z), seg=24)
    _o = obj('v12_manhole_ring', g_torus(0.31, 0.018, 28, 6), _DARK12,
             (_x, 0.048, _z), (P2, 0, 0), parent=ST, ink=0)
    _bump12('v12_manhole_ring')
    for _a in (0, 1.05, 2.09):
        _box12('v12_manhole_spoke', (0.68, 0.025, 0.045), _DARK12,
               (_x, 0.05, _z), (0, _a, 0))

# Irregular stone patches / broken slabs / worn lighter paths. These are
# flush paved detail only -- no grass, no dirt lawn, no damp mirror patches.
_patch_mats12 = [
    mat_pbr_tint('stone_tiles', '#b8a888', uv_scale=1.0),
    mat_pbr_tint('stone_tiles', '#8f8678', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#c2b096', uv_scale=1.0),
    mat_pbr_tint('cobblestone_01', '#7d7468', uv_scale=1.0),
]
_patch_n12 = 0
while _patch_n12 < 105:
    _x, _z = R12.uniform(-8.6, 8.6), R12.uniform(-9.6, 7.4)
    if near_actor(_x, _z, 0.95) or in_tower(_x, _z):
        continue
    _o = _box12('v12_cobble_patch', (0.52, 0.026, 0.36),
                R12.choice(_patch_mats12), (_x, 0.018, _z),
                (0, R12.uniform(0, 6.28), 0), share='v12_cobble_patch')
    _o.scale = (R12.uniform(0.65, 1.9), 1.0, R12.uniform(0.65, 1.65))
    _patch_n12 += 1
for _k in range(34):
    _x = -7.5 + _k * 0.46 + R12.uniform(-0.12, 0.12)
    _z = -9.9 + R12.uniform(-0.18, 0.18)
    _box12('v12_facade_wear', (R12.uniform(0.28, 0.5), 0.022, 0.24),
           R12.choice(_patch_mats12), (_x, 0.02, _z),
           (0, R12.uniform(-0.2, 0.2), 0))

# Small camera-visible scatter: pebbles, leaves, paper, tile shards, caps.
_scatter_n12 = 0
while _scatter_n12 < 175:
    _x, _z = R12.uniform(-8.8, 8.8), R12.uniform(-9.8, 7.6)
    if near_actor(_x, _z, 0.82) or in_tower(_x, _z):
        continue
    _kind = R12.random()
    if _kind < 0.42:
        _o = _sphere12('v12_pebble', 0.075, _STONE12, (_x, 0.035, _z),
                       scale=(R12.uniform(0.7, 1.5), 0.42,
                              R12.uniform(0.7, 1.3)), share='v12_pebble')
    elif _kind < 0.68:
        _mi = R12.randrange(len(LEAF_MATS))
        _o = _plane12('v12_fallen_leaf', (0.11, 0.075), LEAF_MATS[_mi],
                      (_x, 0.032, _z), (-P2, 0, R12.uniform(0, 6.28)),
                      share='v12_leaf%d' % _mi)
        _o.scale = (R12.uniform(0.8, 1.6), R12.uniform(0.8, 1.5), 1)
    elif _kind < 0.84:
        _o = _plane12('v12_paper_scrap', (0.2, 0.28), _CREAM12,
                      (_x, 0.03, _z), (-P2, 0, R12.uniform(0, 6.28)),
                      share='v12_paper')
        _o.scale = (R12.uniform(0.65, 1.25), R12.uniform(0.65, 1.2), 1)
    elif _kind < 0.95:
        _o = _box12('v12_tile_shard', (0.2, 0.025, 0.14), _TERRA12,
                    (_x, 0.032, _z), (0, R12.uniform(0, 6.28), 0),
                    share='v12_tile_shard')
        _o.scale = (R12.uniform(0.7, 1.5), 1, R12.uniform(0.7, 1.4))
    else:
        _o = _cyl12('v12_bottle_cap', 0.035, 0.035, 0.018,
                    R12.choice(_POSTER12), (_x, 0.032, _z), seg=10,
                    share='v12_cap')
    _scatter_n12 += 1
print('e12: camera-facing density + cobble wear added; scatter', _scatter_n12)

# ================= 3. KIARA HILL + RICHER SUNSET SKY ======================
try:
    _thr6.inputs[1].default_value = 1.75    # right-side slope (v10: 1.30)
    _thr6.inputs[2].default_value = 0.54    # base threshold (v10: 0.44)
    _hmap6.inputs['From Max'].default_value = 0.26
    _hmix6.inputs[1].default_value = hexc('#f0a04e')  # warm horizon
    _hmix6.inputs[2].default_value = hexc('#b7c8d8')  # less pale upper haze
    print('e12: horizon haze strengthened again (thr 0.54+1.75r)')
except Exception as _e:
    print('e12 WARN haze strengthen failed:', _e)

# Camera-ray sunset gradient + subtle cloud bands. Inserted between the
# existing haze/HDRI mix and the camera/lighting final mix, so scene
# lighting still comes from the untouched HDRI path. Luminance protection
# keeps the bright sun disc itself out of the gradient.
try:
    _wnt12 = W.node_tree
    _old_links12 = list(_finalmix6.inputs[2].links)
    for _ln in _old_links12:
        _wnt12.links.remove(_ln)
    _elev12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _elev12.interpolation_type = 'SMOOTHSTEP'
    _elev12.inputs['From Min'].default_value = 0.08
    _elev12.inputs['From Max'].default_value = 0.62
    _elev12.inputs['To Min'].default_value = 0.0
    _elev12.inputs['To Max'].default_value = 1.0
    _wnt12.links.new(_neg6.outputs[0], _elev12.inputs['Value'])
    _grad12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _grad12.inputs[1].default_value = hexc('#e58a45')
    _grad12.inputs[2].default_value = hexc('#6f8fb4')
    _wnt12.links.new(_elev12.outputs['Result'], _grad12.inputs[0])
    # Direction-space noise, stretched vertically in direction space so it
    # reads as broad horizontal sunset cloud bands, not vertical streaks.
    _cmap12 = _wnt12.nodes.new('ShaderNodeMapping')
    _cmap12.inputs['Scale'].default_value = (1.35, 5.2, 1.35)
    _wnt12.links.new(_geo6.outputs['Incoming'], _cmap12.inputs['Vector'])
    _cnoise12 = _wnt12.nodes.new('ShaderNodeTexNoise')
    _cnoise12.inputs['Scale'].default_value = 1.65
    _cnoise12.inputs['Detail'].default_value = 3.2
    _cnoise12.inputs['Roughness'].default_value = 0.68
    _wnt12.links.new(_cmap12.outputs['Vector'], _cnoise12.inputs['Vector'])
    _cramp12 = _wnt12.nodes.new('ShaderNodeValToRGB')
    _cramp12.color_ramp.elements[0].position = 0.32
    _cramp12.color_ramp.elements[0].color = (0.9, 0.92, 0.98, 1)
    _cramp12.color_ramp.elements[1].position = 0.72
    _cramp12.color_ramp.elements[1].color = (1.08, 1.03, 0.96, 1)
    _wnt12.links.new(_cnoise12.outputs['Fac'], _cramp12.inputs['Fac'])
    _cmul12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _cmul12.blend_type = 'MULTIPLY'
    _cmul12.inputs['Fac'].default_value = 1.0
    _wnt12.links.new(_grad12.outputs['Color'], _cmul12.inputs['Color1'])
    _wnt12.links.new(_cramp12.outputs['Color'], _cmul12.inputs['Color2'])
    # Mix amount rises with elevation; bright-disc luminance suppresses it.
    _amt12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _amt12.interpolation_type = 'SMOOTHSTEP'
    _amt12.inputs['From Min'].default_value = 0.08
    _amt12.inputs['From Max'].default_value = 0.62
    _amt12.inputs['To Min'].default_value = 0.18
    _amt12.inputs['To Max'].default_value = 0.45
    _wnt12.links.new(_neg6.outputs[0], _amt12.inputs['Value'])
    _lum12 = _wnt12.nodes.new('ShaderNodeRGBToBW')
    _wnt12.links.new(_cammix6.outputs[0], _lum12.inputs['Color'])
    _protect12 = _wnt12.nodes.new('ShaderNodeMapRange')
    _protect12.interpolation_type = 'SMOOTHSTEP'
    _protect12.inputs['From Min'].default_value = 1.05
    _protect12.inputs['From Max'].default_value = 2.7
    _protect12.inputs['To Min'].default_value = 1.0
    _protect12.inputs['To Max'].default_value = 0.0
    _wnt12.links.new(_lum12.outputs['Val'], _protect12.inputs['Value'])
    _fac12 = _wnt12.nodes.new('ShaderNodeMath')
    _fac12.operation = 'MULTIPLY'
    _wnt12.links.new(_amt12.outputs['Result'], _fac12.inputs[0])
    _wnt12.links.new(_protect12.outputs['Result'], _fac12.inputs[1])
    _sky12 = _wnt12.nodes.new('ShaderNodeMixRGB')
    _wnt12.links.new(_fac12.outputs[0], _sky12.inputs[0])
    _wnt12.links.new(_cammix6.outputs[0], _sky12.inputs[1])
    _wnt12.links.new(_cmul12.outputs['Color'], _sky12.inputs[2])
    _wnt12.links.new(_sky12.outputs[0], _finalmix6.inputs[2])
    print('e12: camera-ray sunset gradient + cloud bands armed (disc protected)')
except Exception as _e:
    print('e12 WARN sunset sky gradient failed:', _e)
    try:
        if not _finalmix6.inputs[2].links:
            W.node_tree.links.new(_cammix6.outputs[0], _finalmix6.inputs[2])
    except Exception:
        pass

# ================= 4. WARMTH TRIM (hold sat/val) =========================
_orig12_apply = apply_shot_light

def apply_shot_light(sid):
    """v11 rig + v12 small warmth trim and richer sunset sky."""
    _orig12_apply(sid)
    try:
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.62
            _SKY_HS['sunset'].inputs['Value'].default_value = 1.0
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.48
            _SKY_HS['day'].inputs['Value'].default_value = 1.0
        if sid == 'hero':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.54
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.955, 1.0, 1.02, 1.0)
                _CB10.inputs[6].default_value = (0.985, 1.0, 1.015, 1.0)
            fill.data.color = (1.0, 0.86, 0.70)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 22.0
        elif sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.53
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.0, 1.0, 0.97, 1.0)
                _CB10.inputs[6].default_value = (1.008, 1.0, 0.995, 1.0)
            fill.data.color = (1.0, 0.80, 0.60)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 34.0
        else:
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.46
                _GRADE7['hs'].inputs['Value'].default_value = 1.15
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.945, 1.0, 1.065, 1.0)
                _CB10.inputs[6].default_value = (0.972, 1.0, 1.03, 1.0)
    except Exception as _e:
        print('e12 WARN per-shot warmth trim failed:', _e)

_tot12_objs = sum(1 for _o in S.objects if _o.type == 'MESH')
print('e12 DONE: density/detail variety, mesh objects=', _tot12_objs,
      'added=', sum(E12_COUNTS.values()), E12_COUNTS)
sys.stdout.flush()
