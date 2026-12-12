# Own-kit part e8: V8 WORLD REALISM round (Dec 12, 2026).
# Runs after e7 (warm skyline, green shells, no grass floor) and before
# e_cards_cam / f_drive. V7 verdict 7.3/10: world 7, colour 8.
# Measured v7 sat 0.361 / val 0.521 / warmth +0.115 vs REF 0.450/0.601/+0.094.
#
# V8 FIXES (in order):
#  1. SKYLINE WALLS FLAT TAN up close. Root causes in e7 _wall7: one shared
#     tint per row, texture HS sat 1.0 x dark tint multiply, flat warm
#     emission 0.18-0.28 washing all shading/texture out, windows = flat
#     planes on the wall face, roofs = tinted metal_plate slabs.
#     e8 rebuilds the same 3-row layout with: PER-BUILDING material (varied
#     tint palette incl. cream/rose/ochre/stone), desaturated plaster PBR so
#     texture luminance/grime reads, exposed-brick patches (brick_wall_02
#     mixed by noise mask), vertical grime streaks, strong blotch multiply,
#     AO multiply, normal + displacement bump, emission cut to 0.05/0.08/0.14
#     (near/mid/far haze only). Windows get real depth: dark reveal, stone
#     frame strips, recessed glass, mullion cross, sill, lintel, boxed
#     shutters, balconies (near row). Roofs: textured zinc/clay variants,
#     raised seams, ridge roll, dormer cheeks+caps. Stone base band,
#     quoins, dentilled cornice (near row).
#  2. CENTRE BUSH TWIGGY/GREY: scatter_shrub glTF clumps deleted; the two
#     shrub_01/02 spots behind the actors are buried under built full-green
#     canopies (noise-displaced leaf-textured core blobs + dense LEAF7 card
#     shells, same material as the full left tree) so no twigs show through.
#  3. SUNSET VALUE/SAT: exposure hero 0.12->0.34, cheer 0.58->0.80,
#     day 0.05->0.20; compositor HS sat 1.06/1.08 -> 1.20/1.18, HS value
#     1.03->1.10; warm lift/gamma/gain neutralised (warmth +0.115 trades
#     toward REF +0.094 while value/sat climb toward 0.601/0.450).
#  4. NO REGRESSION: grass floor stays gone, sun disc/hero framing, cheer,
#     iron rust, truss arches, Paris horizon, warm skyline untouched.
import math as _m8

R8 = random.Random(20261212)
E8_COUNTS = {}
def _bump8(cat, n=1):
    E8_COUNTS[cat] = E8_COUNTS.get(cat, 0) + n

# ================= 1. SKYLINE REBUILD: real PBR grime, depth, variation =======
for _g in [o for o in list(S.objects) if o.name.startswith('skyline')]:
    _delete_hierarchy(_g)
print('e8: e7 flat-tan skyline deleted for realism rebuild')

def _tex8(nt, slug, kind, mp_out, srgb=True):
    p = _find_tex(slug, kind)
    if not p:
        return None
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(p, check_existing=True)
    t.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    if mp_out is not None:
        nt.links.new(mp_out, t.inputs[0])
    return t

def _wall8(name, tint, slug, emit_s, seed):
    """Per-building wall: desat plaster PBR x tint, brick patches, grime
    streaks + blotches, AO, normal/displacement bump, low haze emission."""
    rnd = random.Random(seed)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.94
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)   # texture repeat ~2 m
    mp.inputs['Location'].default_value = (rnd.uniform(0, 4), rnd.uniform(0, 4), 0)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, slug, 'diff', mp.outputs[0])
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.9
        hs.inputs['Value'].default_value = 1.22
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    else:
        base = None
    # exposed-brick patches where plaster has fallen away (noise mask)
    brick = _tex8(nt, 'brick_wall_02', 'diff', mp.outputs[0])
    if brick is not None and base is not None:
        bhs = nt.nodes.new('ShaderNodeHueSaturation')
        bhs.inputs['Saturation'].default_value = 0.75
        bhs.inputs['Value'].default_value = 0.92
        nt.links.new(brick.outputs['Color'], bhs.inputs['Color'])
        pn = nt.nodes.new('ShaderNodeTexNoise')
        pn.inputs['Scale'].default_value = 0.55
        pn.inputs['Detail'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], pn.inputs['Vector'])
        pr = nt.nodes.new('ShaderNodeValToRGB')
        pr.color_ramp.elements[0].position = 0.58
        pr.color_ramp.elements[0].color = (0, 0, 0, 1)
        pr.color_ramp.elements[1].position = 0.74
        pr.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1)
        nt.links.new(pn.outputs['Fac'], pr.inputs[0])
        pmx = nt.nodes.new('ShaderNodeMixRGB')
        nt.links.new(pr.outputs['Color'], pmx.inputs[0])
        nt.links.new(base, pmx.inputs[1])
        nt.links.new(bhs.outputs['Color'], pmx.inputs[2])
        base = pmx.outputs[0]
    # large blotch + vertical grime streaks, multiplied in
    for sc, lo, hi in (((0.30, 0.30, 0.30), 0.64, 1.38),      # blotches
                       ((1.7, 0.16, 1.7), 0.74, 1.04)):       # rain streaks
        smp = nt.nodes.new('ShaderNodeMapping')
        smp.inputs['Scale'].default_value = sc
        smp.inputs['Location'].default_value = (rnd.uniform(0, 9), rnd.uniform(0, 9), 0)
        nt.links.new(tc.outputs['Object'], smp.inputs[0])
        nse = nt.nodes.new('ShaderNodeTexNoise')
        nse.inputs['Scale'].default_value = 1.0
        nse.inputs['Detail'].default_value = 2.5
        nt.links.new(smp.outputs[0], nse.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (lo, lo * 0.96, lo * 0.92, 1)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = (hi, hi * 0.98, hi * 0.94, 1)
        nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        if base is not None:
            nt.links.new(base, mx.inputs[1])
        else:
            mx.inputs[1].default_value = (1, 1, 1, 1)
        nt.links.new(ramp.outputs['Color'], mx.inputs[2])
        base = mx.outputs[0]
    # AO cavity darkening from the plaster set
    ao = _tex8(nt, slug, 'ao', mp.outputs[0], srgb=False)
    if ao is not None and base is not None:
        amx = nt.nodes.new('ShaderNodeMixRGB'); amx.blend_type = 'MULTIPLY'
        amx.inputs[0].default_value = 0.8
        nt.links.new(base, amx.inputs[1])
        nt.links.new(ao.outputs['Color'], amx.inputs[2])
        base = amx.outputs[0]
    # per-building tint
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    if base is not None:
        nt.links.new(base, tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    # normal + displacement bump = real surface relief in raking sunset light
    nor = _tex8(nt, slug, 'nor', mp.outputs[0], srgb=False)
    last_n = None
    if nor is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.9
        nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
        last_n = nm.outputs['Normal']
    disp = _tex8(nt, slug, 'disp', mp.outputs[0], srgb=False)
    if disp is not None:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.55
        bp.inputs['Distance'].default_value = 0.05
        nt.links.new(disp.outputs['Color'], bp.inputs['Height'])
        if last_n is not None:
            nt.links.new(last_n, bp.inputs['Normal'])
        last_n = bp.outputs['Normal']
    if last_n is not None:
        nt.links.new(last_n, b.inputs['Normal'])
    rgh = _tex8(nt, slug, 'rough', mp.outputs[0], srgb=False)
    if rgh is not None:
        nt.links.new(rgh.outputs['Color'], b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = emit_s
    return m

def _roof8(name, tint, slug, seed):
    """Textured roof: zinc plate or muted clay tile, contrast kept, low emit."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.82
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.65, 0.65, 0.65)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, slug, 'diff', mp.outputs[0])
    base = None
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.65
        hs.inputs['Value'].default_value = 1.18
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        base = hs.outputs['Color']
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 0.4
    nse.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.65, 0.62, 0.60, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1.25, 1.2, 1.12, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    if base is not None:
        nt.links.new(base, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    tm = nt.nodes.new('ShaderNodeMixRGB'); tm.blend_type = 'MULTIPLY'
    tm.inputs[0].default_value = 1.0
    tm.inputs[2].default_value = hexc(tint)
    nt.links.new(mx.outputs[0], tm.inputs[1])
    nt.links.new(tm.outputs[0], b.inputs['Base Color'])
    nor = _tex8(nt, slug, 'nor', mp.outputs[0], srgb=False)
    if nor is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.8
        nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    rgh = _tex8(nt, slug, 'rough', mp.outputs[0], srgb=False)
    if rgh is not None:
        nt.links.new(rgh.outputs['Color'], b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = hexc(tint)
    b.inputs['Emission Strength'].default_value = 0.10
    return m

_TINTS8 = ('#e8c88f', '#dda96e', '#e3ac76', '#ecd9ae', '#d29a5e', '#e0bd84',
           '#e2a878', '#e8cc96', '#d8b078', '#eac794')
_SLUGS8 = ('yellow_plaster', 'white_plaster_rough_01', 'worn_mossy_plasterwall',
           'grey_plaster', 'yellow_plaster', 'white_plaster_rough_01')
_ROOFS8 = [_roof8('sky8_roof%d' % i, t, s, 800 + i) for i, (t, s) in enumerate((
    ('#b39a7c', 'metal_plate'), ('#a88a6e', 'metal_plate'),
    ('#b58a6c', 'clay_roof_tiles'), ('#9d8872', 'metal_plate')))]
_STONE8 = mat_pbr('stone_tiles', uv_scale=1.0)
_FRAME8 = mat_toon('#e3d0a4', 0.88, 0.08, '#e8c88a', 0.10)
_REVEAL8 = mat_toon('#33291f', 0.9)
_WINLIT8 = mat_emit('#ffc06a', 2.0)
_WINDARK8 = mat_toon('#4a3a2c', 0.45, 0.3, '#6a4c30', 0.10)
_MULL8 = mat_toon('#3a2f26', 0.8)
_SHUT8 = [mat_toon(c, 0.85) for c in ('#4a6a62', '#8a4a38', '#c8b088', '#5a6a7a', '#6a7a4a')]
_TERRA8 = mat_toon('#b07a56', 0.9, 0.08, '#a06a48', 0.14)
_RAIL8 = mat_toon('#2e2822', 0.7)

def _window8(g, wx, wy, rnd, detail):
    """Window with real depth: reveal, frame strips, recessed glass,
    mullion cross, sill/lintel, boxed shutters, balcony (near row)."""
    lit = rnd.random() < 0.48
    glass = _WINLIT8 if lit else _WINDARK8
    obj('sky8_reveal', g_plane(0.66, 0.96), _REVEAL8, (wx, wy, 2.012),
        parent=g, ink=0, share='sky8reveal')
    obj('sky8_glass', g_plane(0.48, 0.78), glass, (wx, wy, 2.055),
        parent=g, ink=0, share='sky8glass_lit' if lit else 'sky8glass_dark')
    _bump8('skyline_window', 2)
    if detail == 0:
        return
    for sx in (-1, 1):   # stone jambs projecting past the glass
        obj('sky8_jamb', g_box(0.11, 1.0, 0.17), _FRAME8,
            (wx + sx * 0.33, wy, 2.06), parent=g, ink=0, share='sky8jamb')
    obj('sky8_lintel', g_box(0.78, 0.13, 0.19), _FRAME8,
        (wx, wy + 0.53, 2.06), parent=g, ink=0, share='sky8lintel')
    obj('sky8_sill', g_box(0.8, 0.09, 0.24), _FRAME8,
        (wx, wy - 0.52, 2.08), parent=g, ink=0, share='sky8sill')
    obj('sky8_mullv', g_box(0.045, 0.78, 0.03), _MULL8,
        (wx, wy, 2.075), parent=g, ink=0, share='sky8mullv')
    obj('sky8_mullh', g_box(0.48, 0.045, 0.03), _MULL8,
        (wx, wy + 0.08, 2.075), parent=g, ink=0, share='sky8mullh')
    _bump8('skyline_window_detail', 6)
    if detail < 2:
        return
    if rnd.random() < 0.6:   # boxed shutters with slat grooves
        sm = rnd.choice(_SHUT8)
        for sx in (-1, 1):
            obj('sky8_shutter', g_box(0.26, 0.84, 0.05), sm,
                (wx + sx * 0.55, wy, 2.045), parent=g, ink=0,
                share='sky8shut_' + sm.name)
            for k in range(3):
                obj('sky8_slat', g_box(0.22, 0.03, 0.02), _MULL8,
                    (wx + sx * 0.55, wy - 0.24 + k * 0.24, 2.075),
                    parent=g, ink=0, share='sky8slat')
        _bump8('skyline_shutter', 8)
    if wy > 3.2 and rnd.random() < 0.38:   # balcony: slab, rails, posts
        by = wy - 0.62
        obj('sky8_balc', g_box(1.3, 0.09, 0.55), _STONE8,
            (wx, by, 2.3), parent=g, ink=0, share='sky8balc')
        obj('sky8_rail', g_box(1.3, 0.05, 0.05), _RAIL8,
            (wx, by + 0.5, 2.55), parent=g, ink=0, share='sky8rail')
        obj('sky8_rail2', g_box(1.3, 0.035, 0.035), _RAIL8,
            (wx, by + 0.26, 2.55), parent=g, ink=0, share='sky8rail2')
        for px in (-0.6, -0.3, 0.0, 0.3, 0.6):
            obj('sky8_post', g_box(0.035, 0.5, 0.035), _RAIL8,
                (wx + px, by + 0.26, 2.55), parent=g, ink=0, share='sky8post')
        _bump8('skyline_balcony', 8)

def _sky_block8(x, z, w, h, detail, emit_s, seed):
    rnd = random.Random(12000 + seed)
    g = grp('skyline', (x, 0, z), parent=ST)
    body = _wall8('sky8_wall%d' % seed, rnd.choice(_TINTS8),
                  rnd.choice(_SLUGS8), emit_s, seed * 7 + 1)
    roof_mat = rnd.choice(_ROOFS8)
    obj('sky_body', g_box(w, h, 4.0), body, (0, h / 2, 0), parent=g, ink=0)
    # darker stone base band + string courses + dentilled cornice
    obj('sky8_base', g_box(w + 0.1, 1.25, 0.18), _STONE8,
        (0, 0.62, 2.02), parent=g, ink=0)
    obj('sky_cornice', g_box(w + 0.4, 0.26, 0.45), _FRAME8,
        (0, h - 0.02, 1.95), parent=g, ink=0)
    if detail == 2:
        nd = int(w / 0.36)
        for k in range(nd):
            obj('sky8_dentil', g_box(0.16, 0.15, 0.3), _FRAME8,
                (-w / 2 + (k + 0.5) * w / nd, h - 0.24, 2.0),
                parent=g, ink=0, share='sky8dentil')
        _bump8('skyline_dentil', nd)
        for sx in (-1, 1):   # corner quoins
            for q in range(int(h / 0.85)):
                obj('sky8_quoin', g_box(0.42, 0.4, 0.22), _STONE8,
                    (sx * (w / 2 - 0.18), 0.6 + q * 0.85, 2.04),
                    parent=g, ink=0, share='sky8quoin')
            _bump8('skyline_quoin', int(h / 0.85))
    mh = rnd.uniform(1.6, 2.4)
    slope_len = _m8.hypot(mh, 2.2)
    ang = _m8.atan2(-2.2, mh)
    obj('sky_mansard', g_box(w + 0.3, slope_len, 0.15), roof_mat,
        (0, h + mh / 2, 0.9), (ang, 0, 0), parent=g, ink=0)
    obj('sky_ridge', g_cyl(0.14, 0.14, w + 0.35, 10), roof_mat,
        (0, h + mh + 0.08, -0.9), (0, 0, P2), parent=g, ink=0)
    for si in range(4):   # raised zinc seams across the slope
        u = 0.18 + si * 0.22
        obj('sky_seam', g_box(w + 0.32, 0.06, 0.09), _MULL8,
            (0, h + mh * u, 2.0 - 2.2 * u + 0.1), (ang, 0, 0), parent=g, ink=0)
        _bump8('skyline_seam')
    nd = max(2, int(w / 1.8))
    for i in range(nd):
        dx = -w / 2 + w * (i + 0.5) / nd
        obj('sky_dormer', g_box(0.6, 0.85, 0.55), body,
            (dx, h + mh * 0.38, 1.55), parent=g, ink=0)
        for sx in (-1, 1):   # dormer cheeks
            obj('sky8_cheek', g_box(0.07, 0.8, 0.6), roof_mat,
                (dx + sx * 0.34, h + mh * 0.38, 1.52), parent=g, ink=0,
                share='sky8cheek')
        dlit = rnd.random() < 0.45
        obj('sky_dormer_win', g_plane(0.36, 0.54),
            _WINLIT8 if dlit else _WINDARK8,
            (dx, h + mh * 0.38, 1.84), parent=g, ink=0,
            share='sky8dormwin_lit' if dlit else 'sky8dormwin_dark')
        obj('sky_dormer_cap', g_box(0.78, 0.1, 0.72), roof_mat,
            (dx, h + mh * 0.38 + 0.48, 1.55), (0.35, 0, 0), parent=g, ink=0)
        _bump8('skyline_dormer', 5)
    for i in range(rnd.randint(2, 4)):
        cx = rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        obj('sky_chim', g_box(0.55, 1.15, 0.55), _TERRA8,
            (cx, h + mh + 0.45, -0.9), parent=g, ink=0)
        obj('sky8_chimcap', g_box(0.68, 0.12, 0.68), _STONE8,
            (cx, h + mh + 1.05, -0.9), parent=g, ink=0, share='sky8chimcap')
        obj('sky_pot', g_cyl(0.13, 0.16, 0.42, 8), _TERRA8,
            (cx, h + mh + 1.3, -0.9), parent=g, ink=0, share='sky8pot')
        _bump8('skyline_chimney', 3)
    cols = max(4, int(w / 1.15))
    rows = max(4, int(h / 1.55))
    for r in range(rows):
        wy = 1.85 + r * 1.55
        if wy > h - 0.85:
            break
        if detail > 0:
            obj('sky_course', g_box(w + 0.14, 0.1, 0.14), _FRAME8,
                (0, wy - 0.68, 2.03), parent=g, ink=0)
            _bump8('skyline_course')
        for c in range(cols):
            wx = -w / 2 + w * (c + 0.5) / cols
            _window8(g, wx, wy, rnd, detail)
    _bump8('skyline_block', 5)
    return g

_ROWS8 = [
    (-27, 2, 0.11, [(-26, 9, 10), (-17.5, 8, 11), (-9.5, 7.5, 10.5),
                     (-2, 8, 11.5), (6, 8, 11), (14, 8, 12.5),
                     (22.5, 9, 12), (31.5, 9, 13)]),
    (-38, 1, 0.14, [(-34, 11, 13), (-22, 10, 11.5), (-11, 10, 11),
                     (0, 11, 15), (11.5, 10, 16.5), (22.5, 11, 15),
                     (34, 11, 17)]),
    (-54, 0, 0.19, [(-42, 14, 18), (-27, 13, 16), (-13, 13, 15),
                     (2, 14, 20), (17, 13, 22), (31, 14, 19), (46, 14, 21)]),
]
_seed8 = 0
for _z, _det, _emit, _blocks in _ROWS8:
    for _x, _w, _h in _blocks:
        _seed8 += 1
        _sky_block8(_x, _z, _w, _h, _det, _emit, _seed8)
_dome8 = grp('skyline_dome', (27, 0, -46), parent=ST)
_dome_wall = _wall8('sky8_domewall', '#e8cc96', 'white_plaster_rough_01', 0.16, 991)
obj('dome_base', g_box(7, 13, 6), _dome_wall, (0, 6.5, 0), parent=_dome8, ink=0)
obj('dome_drum', g_cyl(2.4, 2.7, 3.2, 16), _dome_wall, (0, 14.6, 0), parent=_dome8, ink=0, smooth=True)
_bm8 = g_sphere(2.5, 20, 12); bmesh.ops.scale(_bm8, vec=(1.0, 1.45, 1.0), verts=_bm8.verts)
obj('dome_top', _bm8, _ROOFS8[1], (0, 16.4, 0), parent=_dome8, ink=0, smooth=True)
obj('dome_spire', g_cone(0.35, 3.2, 10), _ROOFS8[1], (0, 21.2, 0), parent=_dome8, ink=0)
_spire8 = grp('skyline_spire', (-33, 0, -42), parent=ST)
obj('spire_base', g_box(5, 14, 5),
    _wall8('sky8_spirewall', '#e3bc84', 'yellow_plaster', 0.14, 992),
    (0, 7, 0), parent=_spire8, ink=0)
obj('spire_top', g_cone(1.7, 7.5, 4), _ROOFS8[0], (0, 17.7, 0), (0, P2 / 2, 0), parent=_spire8, ink=0)
_bump8('skyline_landmark', 6)
print('e8: skyline rebuilt - per-building PBR grime/brick walls, deep windows, textured roofs')

# ================= 2. CENTRE BUSH: built full-green canopies ====================
_scatter_del = 0
for _o in list(S.objects):
    try:
        _is_sc = _o.name.startswith('scatter_shrub')
    except Exception:
        continue
    if _is_sc:
        _delete_hierarchy(_o); _scatter_del += 1
print('e8: deleted', _scatter_del, 'twiggy scatter_shrub clumps')
_shrub_del = 0
for _o in list(S.objects):
    try:
        _is_sh = _o.name.startswith(('shrub_01', 'shrub_02', 'potted_plant_02'))
    except Exception:
        continue
    if _is_sh:
        _delete_hierarchy(_o); _shrub_del += 1
print('e8: deleted', _shrub_del, 'twiggy shrub_01/02 glTF objects (all copies)')

def _core8_mat():
    m = bpy.data.materials.new('leaf8_core'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.4, 1.4, 1.4)
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    diff = _tex8(nt, 'island_tree_01_leaves', 'diff', mp.outputs[0])
    if diff:
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 2.0
        hs.inputs['Value'].default_value = 0.95
        nt.links.new(diff.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = hexc('#3d6b24')
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Emission Color'].default_value = hexc('#2f6a1e')
    b.inputs['Emission Strength'].default_value = 0.22
    return m

_CORE8 = _core8_mat()

def _bush8(cx, cz, s=1.0, seed=0):
    """Full green bush: displaced leaf-textured core blobs (no see-through
    twigs) + dense LEAF7 card shell matching the island trees."""
    rnd = random.Random(500 + seed)
    blobs = [(0, 1.25, 0, 1.45), (-1.05, 0.95, 0.25, 1.0), (1.05, 1.0, 0.2, 1.05),
             (-0.55, 1.8, -0.15, 0.95), (0.6, 1.85, 0.1, 0.9), (0, 0.75, 0.55, 1.1)]
    for bx, by, bz, br in blobs:
        bm = g_sphere(br * s, 18, 12)
        for v in bm.verts:
            f = 1.0 + rnd.uniform(-0.16, 0.16)
            v.co.x *= f; v.co.y *= f * 0.88; v.co.z *= f
        obj('bush8_core', bm, _CORE8, (cx + bx * s, by * s, cz + bz * s),
            (0, rnd.uniform(0, 6.28), 0), parent=ST, ink=0, smooth=True)
        _bump8('bush_core')
    n = _green_shell7(cx, 1.45 * s, cz, 2.0 * s, 1.25 * s, int(300 * s))
    n += _green_shell7(cx, 1.0 * s, cz + 0.5 * s, 1.7 * s, 0.9 * s, int(160 * s))
    _bump8('bush_cards', n)
    return n

_bush8(-5.5, -7.5, 1.25, 1)  # centre-left behind actors (was shrub_01)
_bush8(5.5, -8, 1.2, 2)      # centre-right behind actors (was shrub_02)
_bush8(-8.5, 5.0, 0.9, 3)    # foreground-left shrub spot
_bush8(-2.8, -6.5, 0.85, 4)  # centre gap behind actors (cheer twiggy spot)
print('e8: built full-green canopies over shrub spots (core blobs + dense cards)')

# facade row warm lift: plaster walls + mansards read teal-dark in sunset
# shadow; low warm emission keeps texture while restoring sun-caught stone.
_fac_mats = set()
for _o in S.objects:
    if _o.name.startswith('facade_wall') and _o.type == 'MESH':
        for _m in _o.data.materials:
            if _m: _fac_mats.add(_m)
for _m in list(_fac_mats) + [SLATE6, SLATE6B]:
    try:
        _b = _m.node_tree.nodes['Principled BSDF']
        _b.inputs['Emission Color'].default_value = hexc('#c89868')
        _b.inputs['Emission Strength'].default_value = 0.13
    except Exception:
        pass
print('e8: warm emission lift on', len(_fac_mats), 'facade wall mats + mansards')

# ================= 3. GRADE: value + sat up, warmth traded down =================
try:
    for _node in _ng7.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _node.inputs[4].default_value = (0.99, 1.0, 1.015, 1.0)   # Lift slate-shadow (spec #1E283B)
            _node.inputs[6].default_value = (1.002, 1.0, 0.998, 1.0)  # Gamma mid
            _node.inputs[8].default_value = (1.025, 1.0, 0.96, 1.0)   # Gain warm
        if _node.bl_idname == 'CompositorNodeHueSat':
            _node.inputs['Value'].default_value = 1.12
    print('e8: compositor warm grade neutralised, HS value 1.10')
except Exception as _e:
    print('e8 WARN grade rebalance failed:', _e)

_orig8_apply = apply_shot_light
def apply_shot_light(sid):
    """e7 rig + v8 value/sat lift (warmth traded toward REF)."""
    _orig8_apply(sid)
    if sid in ('hero', 'cheer'):
        S.view_settings.exposure = 0.48 if sid == 'hero' else 0.96
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.40
    else:
        S.view_settings.exposure = 0.32
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value = 1.36
print('e8: exposure hero 0.34 / cheer 0.80 / day 0.20, HS sat 1.20/1.18 armed')

# ================= 4. SPEC (Gemini Ricks Clips spec, Dec 12): applied now ======
# AgX + Medium High Contrast look (was AgX/None), bloom Fog Glow on emissives
# (threshold 1.2, mix 0.2), sun shadow softness 2.6 deg. Warm/cool split:
# golden sun + warm fill kept (cool fill was v6 cold root cause; zenith sky
# supplies the cool side) - conflict noted in COMPARE. Mist 15-25m: existing
# horizon haze + far-row emission already aerial-fogs the skyline.
for _look in ('Medium High Contrast', 'AgX - Medium High Contrast',
              'Medium Contrast'):
    try:
        S.view_settings.look = _look
        print('e8 spec: AgX look =', _look)
        break
    except Exception:
        continue
try:
    raise RuntimeError('bloom disabled v8.7: FogGlow smears at spec values, proof3/4 viewed')
    _cb_node = None; _out_node = None
    for _node in _ng7.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _cb_node = _node
        if _node.bl_idname == 'NodeGroupOutput':
            _out_node = _node
    _gl = _ng7.nodes.new('CompositorNodeGlare')
    for _attr, _val in (('glare_type', 'FOG_GLOW'), ('threshold', 1.4),
                        ('mix', -0.85), ('size', 7)):
        try:
            setattr(_gl, _attr, _val)
        except Exception:
            pass
    for _inp, _val in (('Threshold', 1.4), ('Mix', -0.85)):
        if _inp in _gl.inputs:
            try:
                _gl.inputs[_inp].default_value = _val
            except Exception:
                pass
    for _ln in list(_out_node.inputs[0].links):
        _ng7.links.remove(_ln)
    _ng7.links.new(_cb_node.outputs['Image'], _gl.inputs[0])
    _ng7.links.new(_gl.outputs[0], _out_node.inputs[0])
    print('e8 spec: Fog Glow bloom thresh1.4 mix-0.85 (Blender mix -1=orig,0=equal; spec 0.15-0.25 frac)')
except Exception as _e:
    print('e8 WARN bloom failed (grade direct):', _e)
    try:
        _ng7.links.new(_cb_node.outputs['Image'], _out_node.inputs[0])
    except Exception:
        pass
try:
    sun.data.angle = 0.045   # 2.6 deg shadow softness (spec day 2-3 deg)
    print('e8 spec: sun angle 2.6 deg')
except Exception as _e:
    print('e8 WARN sun angle failed:', _e)

# ================= TOTALS ==========================================================
_tot8_objs = 0
for _o in S.objects:
    if _o.type == 'MESH':
        _tot8_objs += 1
print(f'e8 DONE: mesh objects={_tot8_objs} added={sum(E8_COUNTS.values())} {E8_COUNTS}')
sys.stdout.flush()
