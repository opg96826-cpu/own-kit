# Own-kit part e6: V6 WORLD-FIRST fix round (Dec 12, user: "Yes i want" —
# facades with real depth, greener canopies, Paris horizon not desert hills).
# Runs after e5 (sun winner hrot210/tilt-12, cheer lift, truss arches, sills,
# laundry, sky-sat wrapper) and before e_cards_cam / f_drive.
#
# V5 VERDICT: 7.0/10, world 6 — clean CG diorama. Kiara hills dominate hero/
# cheer sky, facade roofs are flat brown slabs, walls flat at distance,
# foreground tree grey-silver twigs.
#
# V6 FIXES:
#  1. PARIS HORIZON: 3 rows of distant Haussmann blocks (mansard roofs,
#     chimneys, dormers, lit windows, dome + spire silhouettes) behind the
#     facade row, taller on the right where hills peak, lower at the sun
#     azimuth (x~-12 at z=-32) so the proven sun disc is never blocked.
#     PLUS a camera-ray-only horizon haze in the world shader: below ~11.5deg
#     elevation the CAMERA sees a warm gradient instead of kiara's hills;
#     HDRI lighting and the sun disc (elev ~15deg) are untouched.
#  2. FACADE DEPTH: zinc mansard roofs replace flat clay slabs (steep front
#     slope + ridge + dormers + seam strips), deep stone window reveals
#     (jambs/lintel/keystone), projecting balconies with railings on upper
#     floors, deep dentilled cornices, pilasters + quoins, cafe sign bands,
#     curtains. Keeps v5 sills/awnings/laundry/flowers.
#  3. TREES: leaf materials pushed greener (HS sat 1.85 + faint green
#     emission lift), +70 bigger cards per plane tree, 3 new framing plane
#     trees, green card clusters over the grey island/searsia canopies.
#  4. COLOUR: day sky sat 1.2->1.45, sunset 1.35->1.4, world PBR HS +0.12.
#     IRON untouched; sun/exposure/cheer values untouched (no regression).
import math as _m6

R6 = random.Random(20261212)
E6_COUNTS = {}
def _bump6(cat, n=1):
    E6_COUNTS[cat] = E6_COUNTS.get(cat, 0) + n

STONE6 = mat_pbr('stone_tiles', uv_scale=1.0)
DARK6 = mat_toon('#2c2620', 0.75)
SLATE6 = mat_toon('#66707a', 0.85)
SLATE6B = mat_toon('#68727e', 0.85)
TERRA6 = mat_pbr('brick_wall_02', uv_scale=1.0)
CREAM6 = mat_toon('#e8dcc4', 0.9)

# ================= 1a. PARIS SKYLINE (3 rows + dome + spire) =====================
# Hazy silhouette materials: slight self-emission so backlit sunset rows read
# as hazy city, not black cutouts. Near row warmer, far rows bluer/lighter.
def _haze_mat(col, emit_s=0.22):
    return mat_toon(col, 0.92, 0.1, col, emit_s)

_SKY_NEAR = [_haze_mat(c) for c in ('#8d7c68', '#7e7264', '#96836c', '#776e66')]
_SKY_MID = [_haze_mat(c, 0.26) for c in ('#7d7a72', '#6f7680', '#877a6c', '#757b84')]
_SKY_FAR = [_haze_mat(c, 0.3) for c in ('#8b929c', '#7e8894', '#948d84')]
_SKY_ROOF = _haze_mat('#626c76', 0.18)
_SKY_ROOF2 = _haze_mat('#606a76', 0.18)
_WIN_LIT = mat_emit('#ffca7a', 1.6)
_WIN_DARK = mat_toon('#4a5563', 0.6)

def _skyline_block(x, z, w, h, mats, roof_mat, windows=False, seed=0):
    rnd = random.Random(9000 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = rnd.choice(mats)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # mansard: steep front slope + ridge cap
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m6.hypot(mh, 2.2)
    ang = _m6.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_box(w + 0.35, 0.18, 1.6), roof_mat,
        (0, h + mh + 0.05, -0.9), parent=g, ink=0)
    # dormer bumps on the slope
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.55, 0.8, 0.5), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        obj('sky_dormer_win', g_plane(0.34, 0.5), _WIN_DARK,
            (dx, h + mh * 0.38, 1.82), parent=g, ink=0, share='skydormwin')
        obj('sky_dormer_cap', g_box(0.7, 0.1, 0.65), roof_mat,
            (dx, h + mh * 0.38 + 0.45, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump6('skyline_dormer', 2)
    # chimneys with terracotta pots
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.5, 1.1, 0.5), body,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.13, 0.16, 0.4, 8), TERRA6,
            (cx, h + mh + 1.15, -0.9), parent=g, ink=0, share='skypot')
        _bump6('skyline_chimney', 2)
    # window grid on the front face (near row reads as a real city at sunset)
    if windows:
        cols = max(4, int(w / 1.15))
        rows = max(4, int(h / 1.55))
        for r in range(rows):
            wy = 1.3 + r * 1.55
            if wy > h - 0.7:
                break
            for c in range(cols):
                wx = -w / 2 + w * (c + 0.5) / cols
                lit = rnd.random() < 0.3
                obj('sky_win', g_plane(0.42, 0.68),
                    _WIN_LIT if lit else _WIN_DARK,
                    (wx, wy, 2.03), parent=g, ink=0,
                    share='skywin_lit' if lit else 'skywin_dark')
                _bump6('skyline_window')
    _bump6('skyline_block', 3)
    return g

# Row layout: (z, mats, roof, windows, [(x, w, h), ...])
# Sun azimuth guard: blocks near x=-16..-8 stay h<=12.5 (disc elev ~15deg).
_ROWS6 = [
    (-27, _SKY_NEAR, _SKY_ROOF, True, [
        (-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5), (-2, 8, 11.5),
        (6, 8, 11), (14, 8, 12.5), (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, _SKY_MID, _SKY_ROOF2, True, [
        (-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11), (0, 11, 15),
        (11.5, 10, 16.5), (22.5, 11, 15), (34, 11, 17)]),
    (-54, _SKY_FAR, _SKY_ROOF2, False, [
        (-42, 14, 18), (-27, 13, 16), (-13, 13, 15), (2, 14, 20),
        (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed6 = 0
for _z, _mats, _roof, _wins, _blocks in _ROWS6:
    for _x, _w, _h in _blocks:
        _seed6 += 1
        _skyline_block(_x, _z, _w, _h, _mats, _roof, _wins, _seed6)
print('e6: Paris skyline rows built (22 blocks, mansards/dormers/chimneys/windows)')

# Dome silhouette (Sacre-Coeur-like) far right + church spire far left,
# both clear of the sun azimuth.
_dome = grp('skyline_dome', (27, 0, -46), parent=ST)
obj('dome_base', g_box(7, 13, 6), _SKY_FAR[0], (0, 6.5, 0), parent=_dome, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _SKY_FAR[1], (0, 14.6, 0), parent=_dome, ink=0, smooth=True)
_bm = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm, vec=(1.0, 1.45, 1.0), verts=_bm.verts)
obj('dome_top', _bm, _SKY_ROOF2, (0, 16.4, 0), parent=_dome, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _SKY_ROOF2, (0, 21.2, 0), parent=_dome, ink=0)
_bump6('skyline_dome', 4)
_spire = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5), _SKY_MID[1], (0, 7, 0), parent=_spire, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _SKY_ROOF, (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire, ink=0)
_bump6('skyline_spire', 2)
print('e6: dome + spire silhouettes placed')

# ================= 1b. CAMERA-RAY HORIZON HAZE (world shader) ===================
# Below ~11.5deg elevation the camera sees warm haze, not kiara hills.
# Light Path Is Camera Ray keeps HDRI lighting for the scene unchanged;
# the sun disc at ~15deg elevation stays fully in the HDRI band.
_WNT = W.node_tree
_geo6 = _WNT.nodes.new('ShaderNodeNewGeometry')
_sep6 = _WNT.nodes.new('ShaderNodeSeparateXYZ')
_WNT.links.new(_geo6.outputs['Incoming'], _sep6.inputs['Vector'])
_neg6 = _WNT.nodes.new('ShaderNodeMath'); _neg6.operation = 'MULTIPLY'
_neg6.inputs[1].default_value = -1.0
_WNT.links.new(_sep6.outputs['Z'], _neg6.inputs[0])
_map6 = _WNT.nodes.new('ShaderNodeMapRange')
_map6.interpolation_type = 'SMOOTHSTEP'
_map6.inputs['From Min'].default_value = -0.01
_map6.inputs['From Max'].default_value = 0.23
_map6.inputs['To Min'].default_value = 0.0
_map6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_neg6.outputs[0], _map6.inputs['Value'])
_right6 = _WNT.nodes.new('ShaderNodeMapRange')
_right6.interpolation_type = 'SMOOTHSTEP'
_right6.inputs['From Min'].default_value = 0.15
_right6.inputs['From Max'].default_value = -0.1
_right6.inputs['To Min'].default_value = 0.0
_right6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_sep6.outputs['X'], _right6.inputs['Value'])
_thr6 = _WNT.nodes.new('ShaderNodeMath'); _thr6.operation = 'MULTIPLY_ADD'
_thr6.inputs[1].default_value = 0.55
_thr6.inputs[2].default_value = 0.23
_WNT.links.new(_right6.outputs['Result'], _thr6.inputs[0])
_WNT.links.new(_thr6.outputs[0], _map6.inputs['From Max'])
# haze gradient colour by elevation (warm horizon -> pale sky)
_hmap6 = _WNT.nodes.new('ShaderNodeMapRange')
_hmap6.interpolation_type = 'SMOOTHSTEP'
_hmap6.inputs['From Min'].default_value = -0.05
_hmap6.inputs['From Max'].default_value = 0.5
_hmap6.inputs['To Min'].default_value = 0.0
_hmap6.inputs['To Max'].default_value = 1.0
_WNT.links.new(_neg6.outputs[0], _hmap6.inputs['Value'])
_hmix6 = _WNT.nodes.new('ShaderNodeMixRGB')
_hmix6.inputs[1].default_value = hexc('#e9a55c')   # warm horizon
_hmix6.inputs[2].default_value = hexc('#cfdde6')   # pale upper haze
_WNT.links.new(_hmap6.outputs['Result'], _hmix6.inputs[0])
_cammix6 = _WNT.nodes.new('ShaderNodeMixRGB')      # haze -> HDRI by elevation
_WNT.links.new(_map6.outputs['Result'], _cammix6.inputs[0])
_WNT.links.new(_hmix6.outputs[0], _cammix6.inputs[1])
_lp6 = _WNT.nodes.new('ShaderNodeLightPath')
_finalmix6 = _WNT.nodes.new('ShaderNodeMixRGB')    # lighting HDRI vs camera view
_WNT.links.new(_lp6.outputs['Is Camera Ray'], _finalmix6.inputs[0])
_WNT.links.new(_cammix6.outputs[0], _finalmix6.inputs[2])

_orig6_apply = apply_shot_light
def apply_shot_light(sid):
    """e5 rig + horizon haze rewire (sunset shots only; day sky is clean)."""
    _orig6_apply(sid)
    # day colour push (e5 sky-sat nodes are created lazily per shot)
    try:
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.45
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.4
    except Exception:
        pass
    if sid not in ('hero', 'cheer'):
        return
    try:
        bgn = W.node_tree.nodes['Background']
        links = list(bgn.inputs['Color'].links)
        if not links:
            return
        src = links[0].from_socket
        if src.node == _finalmix6:
            return
        # HDRI feeds both the lighting path and the above-haze camera band
        for _inp in (_finalmix6.inputs[1], _cammix6.inputs[2]):
            for _ln in list(_inp.links):
                W.node_tree.links.remove(_ln)
            W.node_tree.links.new(src, _inp)
        W.node_tree.links.remove(links[0])
        W.node_tree.links.new(_finalmix6.outputs[0], bgn.inputs['Color'])
    except Exception as _e:
        print('e6 WARN horizon haze rewire failed:', _e)
print('e6: camera-ray horizon haze armed (sunset only, HDRI lighting untouched)')

# ================= 2a. MANSARD ROOFS replace flat clay slabs ====================
_bldgs6 = [o for o in list(S.objects) if o.name.startswith('bldg') and o.type == 'EMPTY']
_dims6 = [(B_WS[i], B_HS[i]) for i in range(6)] + [(4.2, 5.5), (4.2, 5.5)]
_roof_old = [o for o in list(S.objects) if o.name == 'roof' or o.name.startswith('roof.')]
for _o in _roof_old:
    try:
        bpy.data.objects.remove(_o, do_unlink=True)
    except Exception:
        pass
print('e6: deleted', len(_roof_old), 'flat clay roof slabs')
for _bi, _bg in enumerate(_bldgs6[:8]):
    _w, _h = _dims6[_bi]
    _mh = 1.35 + (_bi % 3) * 0.22          # varied mansard heights 1.35-1.79
    _slate = SLATE6 if _bi % 2 == 0 else SLATE6B
    # steep front slope: (y=h, z=1.55) -> (y=h+mh, z=-0.2)
    _flen = _m6.hypot(_mh, 1.75)
    _fang = _m6.atan2(-1.75, _mh)
    obj('mansard_f', g_box(_w + 0.35, _flen, 0.12), _slate,
        (0, _h + _mh / 2, 0.675), (_fang, 0, 0), parent=_bg, ink=0)
    # back slope: (y=h, z=-1.55) -> ridge (y=h+mh, z=-0.2)
    _blen = _m6.hypot(_mh, 1.35)
    _bang = _m6.atan2(1.35, _mh)
    obj('mansard_b', g_box(_w + 0.35, _blen, 0.12), _slate,
        (0, _h + _mh / 2, -0.875), (_bang, 0, 0), parent=_bg, ink=0)
    obj('ridge', g_box(_w + 0.4, 0.14, 0.55), DARK6,
        (0, _h + _mh + 0.04, -0.2), parent=_bg, ink=0)
    # zinc seam strips across the front slope
    for _si in range(3):
        _u = 0.25 + _si * 0.25
        obj('mansard_seam', g_box(_w + 0.36, 0.045, 0.05), DARK6,
            (0, _h + _mh * _u, 1.55 - 1.75 * _u + 0.07), (_fang, 0, 0),
            parent=_bg, ink=0)
    # dormers with lit/glass windows + caps, projecting from the slope
    for _dx in (-_w / 4, _w / 4):
        obj('dormer6', g_box(0.62, 0.85, 0.55), STONE6,
            (_dx, _h + _mh * 0.42, 1.18), parent=_bg, ink=0)
        obj('dormer6_win', g_plane(0.4, 0.58),
            mat_toon('#d9c9a4', 0.4, 0.3, '#e8cf96', 0.3),
            (_dx, _h + _mh * 0.42, 1.47), parent=_bg, ink=0)
        obj('dormer6_cap', g_box(0.78, 0.09, 0.72), _slate,
            (_dx, _h + _mh * 0.42 + 0.5, 1.18), (0.4, 0, 0), parent=_bg, ink=0)
        _bump6('mansard_dormer', 3)
    _bump6('mansard', 6)
# raise existing chimneys/chimpots to sit on the new ridge
for _o in list(S.objects):
    if _o.name.startswith('chim1') or _o.name.startswith('chim2'):
        _o.location.y += 0.85
    elif _o.name.startswith('chimpot'):
        _o.location.y += 0.55
print('e6: mansard roofs + dormers on', min(8, len(_bldgs6)), 'buildings, chimneys raised')

# ================= 2b. DEEP REVEALS + BALCONIES + CURTAINS =======================
_bal_n = 0
for _wobj in [o for o in list(S.objects) if o.name.startswith('win_glass')]:
    _lx, _ly, _lz = _wobj.location
    _par = _wobj.parent
    # stone jambs + lintel + keystone projecting 0.2 from the wall face
    for _sx in (-1, 1):
        obj('reveal_jamb', g_box(0.13, 1.22, 0.24), STONE6,
            (_lx + _sx * 0.47, _ly, _lz + 0.04), parent=_par, ink=0, share='revjamb')
    obj('reveal_lintel', g_box(1.08, 0.16, 0.26), STONE6,
        (_lx, _ly + 0.62, _lz + 0.04), parent=_par, ink=0, share='revlintel')
    obj('reveal_key', g_box(0.16, 0.26, 0.3), STONE6,
        (_lx, _ly + 0.6, _lz + 0.06), parent=_par, ink=0, share='revkey')
    _bump6('reveal', 4)
    # curtain half-panel on some windows (lived-in, colour variation)
    if R6.random() < 0.55:
        _side = -1 if R6.random() < 0.5 else 1
        obj('curtain', g_plane(0.3, 0.78),
            mat_toon(R6.choice(('#e8dcc4', '#c9d4e0', '#e0c4b8')), 0.92),
            (_lx + _side * 0.15, _ly, _lz + 0.035), parent=_par, ink=0)
        _bump6('curtain')
    # projecting balcony with railing on upper floors
    if _ly > 3.0:
        _by = _ly - 0.62
        obj('balc_slab', g_box(1.45, 0.1, 0.62), STONE6,
            (_lx, _by, _lz + 0.3), parent=_par, ink=0, share='balcslab')
        for _cx in (-0.6, 0.6):  # corbels under slab
            obj('balc_corbel', g_box(0.12, 0.22, 0.4), STONE6,
                (_lx + _cx, _by - 0.15, _lz + 0.18), parent=_par, ink=0, share='balccorb')
        # railing: top rail + balusters + side rails
        obj('balc_rail', g_box(1.45, 0.05, 0.05), DARK6,
            (_lx, _by + 0.52, _lz + 0.58), parent=_par, ink=0, share='balcrail')
        for _k in range(9):
            obj('balc_bal', g_cyl(0.016, 0.016, 0.5, 6), DARK6,
                (_lx - 0.64 + _k * 0.16, _by + 0.27, _lz + 0.58),
                parent=_par, ink=0, share='balcbal')
        for _sx in (-1, 1):
            obj('balc_side', g_box(0.05, 0.05, 0.58), DARK6,
                (_lx + _sx * 0.7, _by + 0.52, _lz + 0.3), parent=_par, ink=0, share='balcside')
        _bal_n += 1
        _bump6('balcony', 15)
print('e6: deep reveals on all windows,', _bal_n, 'projecting balconies with railings')

# ================= 2c. CORNICES / PILASTERS / QUOINS / SIGN BANDS ================
_SIGN6 = [mat_toon(c, 0.8) for c in ('#7a2e2a', '#1f4a44', '#c8b088', '#2c3e5a', '#6a3a4a', '#31543a')]
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    # deep main cornice + dentil row under it (reads at frame distance)
    obj('cornice6', g_box(_w + 0.55, 0.24, 0.6), STONE6,
        (_x, _h - 0.02, FRONT_Z + 0.18), parent=ST, ink=0)
    _nd = int(_w / 0.34)
    for _k in range(_nd):
        obj('dentil', g_box(0.15, 0.14, 0.3), STONE6,
            (_x - _w / 2 + (_k + 0.5) * _w / _nd, _h - 0.22, FRONT_Z + 0.12),
            parent=ST, ink=0, share='dentil')
    _bump6('cornice', 1 + _nd)
    # pilasters at both edges + alternating quoin blocks
    for _sx in (-1, 1):
        obj('pilaster', g_box(0.3, _h, 0.2), STONE6,
            (_x + _sx * (_w / 2 - 0.15), _h / 2, FRONT_Z + 0.06), parent=ST, ink=0)
        for _q in range(int(_h / 0.62)):
            obj('quoin', g_box(0.38, 0.3, 0.26), STONE6,
                (_x + _sx * (_w / 2 - 0.15), 0.35 + _q * 0.62, FRONT_Z + 0.09),
                parent=ST, ink=0, share='quoin')
        _bump6('pilaster', 1 + int(_h / 0.62))
    # cafe sign band above ground floor + shopfront frame depth
    obj('signband', g_box(_w * 0.72, 0.34, 0.12), _SIGN6[_i % 6],
        (_x + _w / 8, 2.58, FRONT_Z + 0.1), parent=ST, ink=0)
    obj('shop_frame', g_box(_w * 0.72 + 0.16, 0.12, 0.2), DARK6,
        (_x + _w / 8, 2.36, FRONT_Z + 0.12), parent=ST, ink=0)
    _bump6('signband', 2)
print('e6: dentilled cornices, pilasters/quoins, cafe sign bands on 6 facades')

# ================= 3. TREES: greener + denser ====================================
# 3a. push every leaf material greener: HS sat 1.85 + faint green emission
_leaf_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'leaf' not in _nm and 'leaves' not in _nm and _mat != LEAF_M:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _node.inputs['Saturation'].default_value = 1.85
            _node.inputs['Value'].default_value = 1.18
    _b = _mat.node_tree.nodes.get('Principled BSDF')
    if _b is not None:
        try:
            _b.inputs['Emission Color'].default_value = hexc('#2e5a1e')
            _b.inputs['Emission Strength'].default_value = 0.25
        except Exception:
            pass
    _leaf_n += 1
print('e6: leaf materials pushed greener:', _leaf_n)
for _mat in (LEAF_GREEN, LEAF_GREEN2):
    try:
        for _node in _mat.node_tree.nodes:
            if _node.bl_idname == 'ShaderNodeHueSaturation':
                _node.inputs['Saturation'].default_value = 1.7
    except Exception:
        pass

# 3b. new framing plane trees (in front of facade row, at frame edges)
build_plane_tree(ST, -8.2, -9.6, 6.8, 21)
build_plane_tree(ST, 8.8, -10.0, 6.4, 22)
build_plane_tree(ST, -12.8, -3.5, 6.2, 23)
for _p in [o for o in list(S.objects) if o.name.startswith('leafpuff')]:
    try:
        bpy.data.objects.remove(_p, do_unlink=True)
    except Exception:
        pass
print('e6: 3 new framing plane trees planted (leafpuff balls deleted)')

# 3c. dense bigger cards on every plane tree (old + new)
_card6_n = 0
for _g in [o for o in list(S.objects) if o.name.startswith('plane_tree') and o.type == 'EMPTY']:
    for _i in range(70):
        _th = R6.uniform(0, 6.283); _ph = R6.uniform(0, 3.1416)
        _rr = R6.uniform(0.45, 1.12)
        _px = _m6.sin(_ph) * _m6.cos(_th) * 2.05 * _rr
        _py = 5.0 + _m6.cos(_ph) * 1.3 * _rr
        _pz = _m6.sin(_ph) * _m6.sin(_th) * 2.05 * _rr
        _s = R6.uniform(1.05, 1.65)
        _o = obj('leafcard6', g_plane(0.75, 0.58), LEAF_M, (_px, _py, _pz),
                 (R6.uniform(0, 6.28), R6.uniform(0, 6.28), R6.uniform(0, 6.28)),
                 parent=_g, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        _card6_n += 1
print('e6: +', _card6_n, 'dense leaf cards on plane trees')
_bump6('trees', _card6_n)

# 3d. green clusters over the grey glTF canopies (island/searsia positions)
def _green_cluster(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R6.uniform(0, 6.283); _ph = R6.uniform(0, 3.1416)
        _rr = R6.uniform(0.55, 1.05)
        _px = cx + _m6.sin(_ph) * _m6.cos(_th) * rx * _rr
        _py = cy + _m6.cos(_ph) * ry * _rr
        _pz = cz + _m6.sin(_ph) * _m6.sin(_th) * rx * _rr
        _s = R6.uniform(1.4, 2.2)
        _o = obj('leafcard6g', g_plane(0.8, 0.62), LEAF_M, (_px, _py, _pz),
                 (R6.uniform(0, 6.28), R6.uniform(0, 6.28), R6.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_gn = 0
_gn += _green_cluster(-9, 2.3, -6, 2.6, 1.6, 95)     # island_tree_02 foreground
_gn += _green_cluster(9.5, 2.6, -7, 2.3, 1.5, 70)    # searsia right
_gn += _green_cluster(11, 2.8, 3, 2.0, 1.3, 35)      # island right-mid
_gn += _green_cluster(-12, 3.4, -9, 2.2, 1.4, 35)    # island far left
print('e6: +', _gn, 'green cards over grey glTF canopies')
_bump6('trees', _gn)

# ================= 4. COLOUR: world PBR saturation +0.12 (iron excluded) ========
_sat6_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm or 'leaf' in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _cur = _node.inputs['Saturation'].default_value
            _node.inputs['Saturation'].default_value = min(1.7, _cur + 0.12)
            _sat6_n += 1
print('e6: saturation +0.12 on', _sat6_n, 'world materials (iron/leaf excluded)')

# ================= TOTALS ==========================================================
_tot6_tris = 0
_tot6_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot6_tris += len(_o.data.polygons)
            _tot6_objs += 1
        except Exception:
            pass
print(f'e6 DONE: mesh objects={_tot6_objs} total tris={_tot6_tris:,} '
      f'added={sum(E6_COUNTS.values())} {E6_COUNTS}')
sys.stdout.flush()
