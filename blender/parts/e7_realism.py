# Own-kit part e7: V7 WARMTH + SKYLINE round (Dec 12, user chose option 2:
# skip Cesium real-Paris tiles, run warmth + skyline instead).
# Runs after e6 (Paris skyline, mansards, balconies, horizon haze) and
# before e_cards_cam / f_drive.
#
# V6 VERDICT: 7.1/10. Measured v6 sat 0.247 / val 0.500 / warmth +0.027 vs
# REF sat 0.450 / val 0.601 / warmth +0.094 (hero warmth -0.002, cheer val
# 0.421). The blue-grey skyline filled the sunset frame and cost warmth.
# Root causes seen in v6 frames: skyline roofs/walls are blue-grey flat
# slabs, facade mansards are saturated BLUE, and the hero/cheer fill light
# is blue (0.65,0.72,1.0) at 26/32 W washing the whole sunset frame cold.
#
# V7 FIXES:
#  1. WARM SKYLINE: old skyline deleted and rebuilt same layout (sun-azimuth
#     guard kept) with warm sandstone walls that catch golden light
#     (warm tint + warm self-emission, stronger on far rows = hazy bounce),
#     warm zinc-brown roofs, warm dark/lit windows.
#  2. SKYLINE TEXTURE/VARIATION: plaster PBR (object coords, ~3 m repeat)
#     + large noise blotch multiply on every wall, window frames, shutters
#     (near row), string courses at floor lines, cornice strip, roof seam
#     strips, varied tints per row. No more flat cutouts.
#  3. GREY BUSH: glTF leaf materials pushed greener/brighter (HS sat 2.0,
#     green emission 0.42) + dense opaque green leaf-card shells over every
#     hero-tree/shrub canopy (front-biased), so twigs stop showing through.
#  v7.1 (proof run 48936009999 viewed): first grade OVERSHOT badly
#  (sat 0.622 / warmth +0.214 vs REF 0.450/+0.094, mustard-orange cast).
#  Dialled back: compositor HS 1.38/1.28 -> 1.16/1.12, warm gains halved,
#  skyline tints desaturated/lightened, emission down, leaf emission down.
#  v7.2 (proof2 run 48937068842 viewed): sat 0.476 close to REF 0.450 but
#  warmth +0.142 still high, skyline walls mustard-flat (texture invisible),
#  centre bush behind actors still twiggy. HS -> 1.10/1.08, wall texture
#  saturation down + bigger/stronger noise blotches, roofs lighter,
#  centre hedge shells added behind the actors.
#  v7.3 (proof3 run 48938047052 viewed): centre hedge = giant fake green
#  wall behind the tower, REMOVED. Grade dialled a touch more (warmth
#  +0.140 vs REF +0.094, sat 0.463 vs 0.450).
#  4. GRADE TOWARD REF: hero/cheer fill recolored warm sunset bounce
#     (energy unchanged), facade slate recolored warm zinc, sky saturation
#     up (day 1.6 / sunset 1.6), exposure up a touch per segment, world PBR
#     saturation +0.15 (iron excluded), and a compositor grade
#     (Hue/Sat + warm Lift/Gamma/Gain) set per shot. Sun disc geometry,
#     hrot 210 / tilt -12, iron, arches, horizon haze: untouched.
import math as _m7

R7 = random.Random(20261212)
E7_COUNTS = {}
def _bump7(cat, n=1):
    E7_COUNTS[cat] = E7_COUNTS.get(cat, 0) + n

# ================= 1+2. WARM TEXTURED SKYLINE (rebuild, same layout) ============
for _g in [o for o in list(S.objects) if o.name.startswith('skyline')]:
    _delete_hierarchy(_g)
print('e7: old blue-grey skyline deleted')

def _wall7(name, tint, slug, emit_s):
    """Warm plaster wall: PBR texture (object coords) x noise blotch x tint,
    warm self-emission so backlit rows read as sun-caught stone, not slabs."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.3, 0.3, 0.3)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _find_tex(slug, 'diff')
    base = None
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs[0], t.inputs[0])
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 1.0
        hs.inputs['Value'].default_value = 1.12
        nt.links.new(t.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    # large-scale blotch variation (reads at skyline distance)
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 0.32
    nse.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.60, 0.56, 0.52, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.28, 1.18, 1.05, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    if base is not None:
        nt.links.new(base, mx.inputs[1])
    else:
        mx.inputs[1].default_value = (1, 1, 1, 1)
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    nt.links.new(mx.outputs[0], tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = emit_s
    return m

_NEAR7 = [_wall7('sky7_near%d' % i, c, s, 0.18) for i, (c, s) in enumerate((
    ('#dcb98f', 'yellow_plaster'), ('#d0ab7e', 'white_plaster_rough_01'),
    ('#e2c096', 'yellow_plaster'), ('#c7a075', 'worn_mossy_plasterwall')))]
_MID7 = [_wall7('sky7_mid%d' % i, c, s, 0.22) for i, (c, s) in enumerate((
    ('#dab98f', 'yellow_plaster'), ('#cfae84', 'white_plaster_rough_01'),
    ('#e0c098', 'yellow_plaster')))]
_FAR7 = [_wall7('sky7_far%d' % i, c, s, 0.28) for i, (c, s) in enumerate((
    ('#e2c49c', 'yellow_plaster'), ('#d8ba92', 'white_plaster_rough_01'),
    ('#e8cba4', 'yellow_plaster')))]
_ROOF7 = _wall7('sky7_roof', '#b8a088', 'metal_plate', 0.10)
_ROOF7B = _wall7('sky7_roofb', '#ac9478', 'metal_plate', 0.10)
_FRAME7 = mat_toon('#e8d2a0', 0.85, 0.1, '#e8c88a', 0.22)
_WINLIT7 = mat_emit('#ffc06a', 2.2)
_WINDARK7 = mat_toon('#5a4636', 0.55, 0.25, '#7a5a3a', 0.12)
_SHUT7 = [mat_toon(c, 0.85) for c in ('#4a6a62', '#8a4a38', '#c8b088', '#5a6a7a')]
_TERRA7 = mat_pbr('brick_wall_02', uv_scale=1.0)

def _sky_block7(x, z, w, h, mats, roof_mat, windows, seed):
    rnd = random.Random(9100 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = rnd.choice(mats)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # cornice strip under the mansard + string courses at floor lines
    obj('sky_cornice', g_box(w + 0.35, 0.22, 0.35), _FRAME7,
        (0, h - 0.05, 1.95), parent=g, ink=0)
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m7.hypot(mh, 2.2)
    ang = _m7.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_box(w + 0.35, 0.18, 1.6), roof_mat,
        (0, h + mh + 0.05, -0.9), parent=g, ink=0)
    for si in range(3):  # zinc seam strips across the slope
        u = 0.25 + si * 0.25
        obj('sky_seam', g_box(w + 0.32, 0.05, 0.06), _WINDARK7,
            (0, h + mh * u, 2.0 - 2.2 * u + 0.09), (ang, 0, 0), parent=g, ink=0)
        _bump7('skyline_seam')
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.55, 0.8, 0.5), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        _dlit = rnd.random() < 0.45
        obj('sky_dormer_win', g_plane(0.34, 0.5),
            _WINLIT7 if _dlit else _WINDARK7,
            (dx, h + mh * 0.38, 1.82), parent=g, ink=0,
            share='sky7dormwin_lit' if _dlit else 'sky7dormwin_dark')
        obj('sky_dormer_cap', g_box(0.7, 0.1, 0.65), roof_mat,
            (dx, h + mh * 0.38 + 0.45, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump7('skyline_dormer', 2)
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.5, 1.1, 0.5), body,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky_pot', g_cyl(0.13, 0.16, 0.4, 8), _TERRA7,
            (cx, h + mh + 1.15, -0.9), parent=g, ink=0, share='sky7pot')
        _bump7('skyline_chimney', 2)
    if windows:
        cols = max(4, int(w / 1.15))
        rows = max(4, int(h / 1.55))
        near = (z > -30)
        for r in range(rows):
            wy = 1.3 + r * 1.55
            if wy > h - 0.7:
                break
            obj('sky_course', g_box(w + 0.12, 0.09, 0.1), _FRAME7,
                (0, wy - 0.62, 2.02), parent=g, ink=0)
            _bump7('skyline_course')
            for c in range(cols):
                wx = -w / 2 + w * (c + 0.5) / cols
                lit = rnd.random() < (0.5 if near else 0.45)
                obj('sky_winframe', g_plane(0.62, 0.92), _FRAME7,
                    (wx, wy, 2.015), parent=g, ink=0, share='sky7winframe')
                obj('sky_win', g_plane(0.48, 0.78),
                    _WINLIT7 if lit else _WINDARK7,
                    (wx, wy, 2.03), parent=g, ink=0,
                    share='sky7win_lit' if lit else 'sky7win_dark')
                _bump7('skyline_window', 2)
                if near and rnd.random() < 0.55:
                    sm = rnd.choice(_SHUT7)
                    for sx in (-1, 1):
                        obj('sky_shutter', g_plane(0.24, 0.78), sm,
                            (wx + sx * 0.46, wy, 2.02), parent=g, ink=0,
                            share='sky7shut_' + sm.name)
                    _bump7('skyline_shutter', 2)
    _bump7('skyline_block', 4)
    return g

_ROWS7 = [
    (-27, _NEAR7, _ROOF7, True, [
        (-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5), (-2, 8, 11.5),
        (6, 8, 11), (14, 8, 12.5), (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, _MID7, _ROOF7B, True, [
        (-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11), (0, 11, 15),
        (11.5, 10, 16.5), (22.5, 11, 15), (34, 11, 17)]),
    (-54, _FAR7, _ROOF7B, False, [
        (-42, 14, 18), (-27, 13, 16), (-13, 13, 15), (2, 14, 20),
        (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed7 = 0
for _z, _mats, _roof, _wins, _blocks in _ROWS7:
    for _x, _w, _h in _blocks:
        _seed7 += 1
        _sky_block7(_x, _z, _w, _h, _mats, _roof, _wins, _seed7)
_dome7 = grp('skyline_dome', (27, 0, -46), parent=ST)
obj('dome_base', g_box(7, 13, 6), _FAR7[0], (0, 6.5, 0), parent=_dome7, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _FAR7[1], (0, 14.6, 0), parent=_dome7, ink=0, smooth=True)
_bm7 = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm7, vec=(1.0, 1.45, 1.0), verts=_bm7.verts)
obj('dome_top', _bm7, _ROOF7B, (0, 16.4, 0), parent=_dome7, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _ROOF7B, (0, 21.2, 0), parent=_dome7, ink=0)
_spire7 = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5), _MID7[1], (0, 7, 0), parent=_spire7, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _ROOF7, (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire7, ink=0)
_bump7('skyline_landmark', 6)
print('e7: warm textured skyline rebuilt (22 blocks + dome/spire, frames/shutters/courses)')

# facade mansard slate: saturated blue -> warm zinc (same materials, in place)
for _mat, _col in ((SLATE6, '#967c64'), (SLATE6B, '#8d7460')):
    try:
        _b = _mat.node_tree.nodes['Principled BSDF']
        _b.inputs['Base Color'].default_value = hexc(_col)
        _b.inputs['Emission Color'].default_value = hexc('#a87f58')
        _b.inputs['Emission Strength'].default_value = 0.10
    except Exception as _e:
        print('e7 WARN slate recolor failed:', _e)
print('e7: facade mansards recolored warm zinc')

# ================= 3. GREY BUSH: greener leaf mats + dense green shells =========
_leaf7_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'leaf' not in _nm and 'leaves' not in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _node.inputs['Saturation'].default_value = 2.0
            _node.inputs['Value'].default_value = 1.22
    _b = _mat.node_tree.nodes.get('Principled BSDF')
    if _b is not None:
        try:
            _b.inputs['Emission Color'].default_value = hexc('#356b20')
            _b.inputs['Emission Strength'].default_value = 0.32
        except Exception:
            pass
    _leaf7_n += 1
print('e7: leaf materials pushed greener/brighter:', _leaf7_n)

def _leaf7_mat():
    """Opaque-ish saturated green leaf card (real leaf texture + alpha)."""
    m = bpy.data.materials.new('leaf7_green'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    diff = _find_tex('island_tree_01_leaves', 'diff')
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 2.1
        hs.inputs['Value'].default_value = 1.22
        nt.links.new(t.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
        alp = _find_tex('island_tree_01_leaves', 'alpha')
        if alp:
            atex = nt.nodes.new('ShaderNodeTexImage')
            atex.image = bpy.data.images.load(alp, check_existing=True)
            atex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(atex.outputs['Color'], b.inputs['Alpha'])
    else:
        b.inputs['Base Color'].default_value = hexc('#4a7a2e')
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Emission Color'].default_value = hexc('#2f6a1e')
    b.inputs['Emission Strength'].default_value = 0.30
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    m.use_backface_culling = False
    return m

LEAF7 = _leaf7_mat()

def _green_shell7(cx, cy, cz, rx, ry, n):
    cnt = 0
    for _i in range(n):
        _th = R7.uniform(0, 6.283); _ph = R7.uniform(0, 3.1416)
        _rr = R7.uniform(0.5, 1.05)
        _px = cx + _m7.sin(_ph) * _m7.cos(_th) * rx * _rr
        _py = cy + _m7.cos(_ph) * ry * _rr
        _pz = cz + _m7.sin(_ph) * _m7.sin(_th) * rx * _rr * 0.8 + 0.45  # front-biased
        _s = R7.uniform(1.3, 2.1)
        _o = obj('leafcard7', g_plane(0.95, 0.72), LEAF7, (_px, _py, _pz),
                 (R7.uniform(0, 6.28), R7.uniform(0, 6.28), R7.uniform(0, 6.28)),
                 parent=ST, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        cnt += 1
    return cnt

_gn7 = 0
_gn7 += _green_shell7(-9, 2.2, -6, 2.7, 1.7, 170)     # island foreground bush
_gn7 += _green_shell7(9.5, 2.5, -7, 2.4, 1.6, 130)    # searsia right
_gn7 += _green_shell7(-7.5, 1.4, -8, 1.9, 1.1, 90)    # shrub_01 behind actors
_gn7 += _green_shell7(7.5, 1.4, -8.5, 1.9, 1.1, 70)   # shrub_02
_gn7 += _green_shell7(11, 2.6, 3, 2.1, 1.4, 70)       # island right-mid
_gn7 += _green_shell7(-12, 3.2, -9, 2.3, 1.5, 70)     # island far left
_gn7 += _green_shell7(-13.5, 2.6, 5.5, 2.1, 1.4, 50)  # searsia left
print('e7: +', _gn7, 'dense green shell cards over grey canopies')
_bump7('trees', _gn7)

# ================= 4a. WORLD PBR SATURATION +0.15 (iron/leaf excluded) =========
_sat7_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm or 'leaf' in _nm or 'sky7' in _nm:
        continue
    if not _mat.use_nodes:
        continue
    for _node in _mat.node_tree.nodes:
        if _node.bl_idname == 'ShaderNodeHueSaturation':
            _cur = _node.inputs['Saturation'].default_value
            _node.inputs['Saturation'].default_value = min(1.85, _cur + 0.15)
            _sat7_n += 1
print('e7: saturation +0.15 on', _sat7_n, 'world materials (iron/leaf/skyline excluded)')

# ================= 4b. COMPOSITOR GRADE (Blender 5.3 node group) ================
_GRADE7 = {}
try:
    _ng7 = bpy.data.node_groups.new('grade7', 'CompositorNodeTree')
    _ng7.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    _rl7 = _ng7.nodes.new('CompositorNodeRLayers')
    _hs7 = _ng7.nodes.new('CompositorNodeHueSat')
    _hs7.inputs['Saturation'].default_value = 1.14
    _hs7.inputs['Value'].default_value = 1.03
    _cb7 = _ng7.nodes.new('CompositorNodeColorBalance')
    _cb7.inputs[4].default_value = (1.008, 1.0, 0.99, 1.0)    # Lift warm
    _cb7.inputs[6].default_value = (1.01, 1.0, 0.985, 1.0)    # Gamma warm
    _cb7.inputs[8].default_value = (1.02, 1.0, 0.97, 1.0)    # Gain warm
    _out7 = _ng7.nodes.new('NodeGroupOutput')
    _ng7.links.new(_rl7.outputs['Image'], _hs7.inputs['Image'])
    _ng7.links.new(_hs7.outputs['Image'], _cb7.inputs['Image'])
    _ng7.links.new(_cb7.outputs['Image'], _out7.inputs[0])
    S.compositing_node_group = _ng7
    _GRADE7['hs'] = _hs7
    print('e7: compositor grade armed (HS sat + warm lift/gamma/gain)')
except Exception as _e:
    print('e7 WARN compositor grade failed (rendering ungraded):', _e)

# ================= 4c. WARM FILL + SKY SAT + EXPOSURE per shot ==================
_orig7_apply = apply_shot_light
def apply_shot_light(sid):
    """e6 rig + v7 warmth: warm bounce fill, sky sat, exposure, grade sat."""
    _orig7_apply(sid)
    try:
        if 'day' in _SKY_HS:
            _SKY_HS['day'].inputs['Saturation'].default_value = 1.5
        if 'sunset' in _SKY_HS:
            _SKY_HS['sunset'].inputs['Saturation'].default_value = 1.5
    except Exception:
        pass
    if sid in ('hero', 'cheer'):
        fill.data.color = (1.0, 0.85, 0.68)   # warm sunset bounce, was blue
        sun.data.color = (1.0, 0.58, 0.28)
        S.view_settings.exposure = 0.12 if sid == 'hero' else 0.58
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.06
    else:
        fill.data.color = (1.0, 0.92, 0.80)   # warm daylight bounce, was blue
        S.view_settings.exposure = 0.05
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.08
print('e7: warm fill + sky sat 1.6 + exposure/grade per shot armed')


# ================= 5. GROUND: NO GRASS FLOOR (user feedback Dec 12 ~11:32) ======
# "too much grass on the floor It looks unrealistic" — plaza must read as
# paved Paris cobblestone. Removed: the two 20x12 m grass_ground lawn planes,
# the centre dirt plane (cobble plaza_ground already runs underneath), all
# ~79 cone tufts (237 dark-green spikes scattered on the cobbles), and all
# grass_medium_01 model clumps. Kept: a dozen tiny weed tufts only at the
# facade base / plaza edges, scale 0.45, where weeds between cobbles belong.
_grass_del = 0
for _o in list(S.objects):
    try:
        _n = _o.name.lower()
    except Exception:
        continue  # already deleted with its parent hierarchy
    if _n.startswith(('grass_1', 'grass_2', 'grass_medium')) or _n == 'dirt' or _n.startswith('dirt.'):
        _delete_hierarchy(_o); _grass_del += 1
_tuft_del = 0
for _o in list(S.objects):
    try:
        _is_tuft = _o.name.startswith('tuft')
    except Exception:
        continue
    if _is_tuft:
        _delete_hierarchy(_o); _tuft_del += 1
print('e7: grass floor removed:', _grass_del, 'lawn/dirt/clump objects,',
      _tuft_del, 'tuft groups')
_bump7('grass_removed', _grass_del + _tuft_del)
for _wx in (-11, -8.5, -5, -1.5, 2.5, 5.5, 9, 12):
    tuft(_wx + R7.uniform(-0.4, 0.4), -10.7, 0.45)   # facade-base weeds only
for _wx, _wz in ((-13.5, 2), (-13.5, 6), (13.5, 0), (13.5, 5)):
    tuft(_wx, _wz, 0.45)                             # plaza-edge weeds only
print('e7: 12 tiny edge weeds kept (facade base + plaza edges), plaza is cobble')

# ================= TOTALS ==========================================================
_tot7_tris = 0
_tot7_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot7_tris += len(_o.data.polygons)
            _tot7_objs += 1
        except Exception:
            pass
print(f'e7 DONE: mesh objects={_tot7_objs} total tris={_tot7_tris:,} '
      f'added={sum(E7_COUNTS.values())} {E7_COUNTS}')
sys.stdout.flush()
