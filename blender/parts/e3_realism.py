# Own-kit part e3: REALISM v2 (Dec 11) — high-poly trees, weathered iron, physical light, real sky.
# Runs after e2_density (ST, TOWER_GROUP, IRON, CLOUDS, BIRDS, SHOT_RIG, SUN_DISC_G,
# apply_shot_light, get_model/dup_tree, LAMP_LIGHTS, NIGHTGLASS/DAYGLASS exist) and
# before e_cards_cam / f_drive (the render loop).
# User bars (Dec 11 16:15-16:26 IST):
#  - best models only, HIGH POLY (detail in geometry; counts reported, never silently swapped)
#  - ultra-realistic PBR everywhere + ultra-realistic sky (real HDRI clouds, visible sun)
#  - 100% physical lighting: real sun intensity + colour temperature per time of day,
#    inverse-square falloff, real shadows, true GI bounce (irradiance volume, baked),
#    correct exposure, HDRI as a real light source. NO fake glow cards, NO flat ambient wash.
#  - perfect shading (soft graded shadows, clean highlight rolloff, rich mid-tones) +
#    ultra-premium feel ("does this look like a premium studio production, or a render?")
import math as _m

# ---- HDRI picks (VERIFIED Dec 11 by local Cycles sky-test from the real cameras) ----
# DAY = kloppenheim_06_puresky: deep blue + real scattered clouds, clean at hrot=0
#   (wide test render: blue sky, real cumulus, no streaks under AgX).
# SUNSET = kiara_8_sunset: strongest low golden sun (el 7.7 deg, peak/mean 4.6),
#   deep blue upper sky + golden horizon = warm/cool temperature contrast.
#   the_sky_is_on_fire REJECTED (pink/lavender clouds = repeats the old flat look);
#   belfast REJECTED (weak sun peak/mean 1.5 = flat lavender-grey).
#   Sky-test: hrot=0 puts kiara's sun IN the hero frame (upper right, real size);
#   hrot=180 looks at desert hills (wrong azimuth).
DAY_HDRI = 'kloppenheim_06_puresky'
SUNSET_HDRI = 'kiara_8_sunset'
SUNSET_ROT = 0

R3 = random.Random(20261211)

def _delete_hierarchy(o):
    for ch in list(o.children):
        _delete_hierarchy(ch)
    try:
        bpy.data.objects.remove(o, do_unlink=True)
    except Exception:
        pass

# ================= A. REMOVE FAKES: blob clouds + fake sun disc =================
# Cartoon sphere-clouds and the emission sun-disc/halo are banned by the physics order:
# the sky is the real HDRI now (clouds + sun come from it, lit by it).
for _c in list(CLOUDS):
    try:
        _delete_hierarchy(_c['g'])
    except Exception:
        pass
CLOUDS.clear()
try:
    _delete_hierarchy(SUN_DISC_G)
    print('e3: fake sun disc/halo removed (HDRI sun is the real sun now)')
except Exception as _e:
    print('e3: sun disc already gone:', _e)
print('e3: blob clouds removed (HDRI sky carries real clouds now)')

# ================= B. OLD TREES OUT (olive-blob spheres) =================
_old = [o for o in list(S.objects) if o.name.startswith('tree') and o.type == 'EMPTY' and o.parent == ST]
for _t in _old:
    _delete_hierarchy(_t)
print('e3: removed', len(_old), 'old procedural trees')

# ================= C. HERO TREES — FOUND high-poly Poly Haven CC0 =================
# Poly counts (from api.polyhaven.com/info, verified Dec 11):
#   island_tree_02: 1,762,064 polys, 8.5 m — coastal tree, dense wind-sculpted canopy
#   searsia_burchellii: 1,427,042 polys, 8.4 m — broadleaf shrub-tree
#   fir_sapling: 433,021 polys, 2.7 m — small conifer accent
# Imported ONCE each (shared mesh data), instanced via linked duplicates.
# No decimation: full poly kept (see final report for the counts).
HERO_TREES = [
    ('island_tree_02', (-9, -6), 1.00, 0.4),
    ('island_tree_02', (11, 3), 0.90, 2.1),
    ('island_tree_02', (-12, -9), 1.05, 4.0),
    ('searsia_burchellii', (9.5, -7), 1.00, 1.2),
    ('searsia_burchellii', (-13.5, 5.5), 0.95, 3.3),
    ('fir_sapling', (-11, 2), 1.6, 0.0),
    ('fir_sapling', (13.5, 6.0), 1.4, 0.8),
]
TREE_POLY = {'island_tree_02': 1762064, 'searsia_burchellii': 1427042, 'fir_sapling': 433021}
_hero_tris = 0
for _slug, (_x, _z), _sc, _rot in HERO_TREES:
    _top = get_model(_slug)
    if _top is None:
        print('e3 WARN: hero tree missing:', _slug)
        continue
    _o = dup_tree(_top, ST, loc=(_x, 0, _z), rot=(0, _rot, 0), scale=_sc)
    if _o is not None:
        _hero_tris += TREE_POLY.get(_slug, 0)
        print('e3: hero tree', _slug, 'at', (_x, _z), 'scale', _sc, '->',
              f"{TREE_POLY.get(_slug, 0):,} polys")
print(f'e3: hero trees total in render: {_hero_tris:,} tris (mesh data shared: '
      f'{sum(TREE_POLY.values()):,} unique)')

# ================= D. BUILT PLANE TREES (Paris plane tree — no good free model exists) ==
# Closest free models are coastal/conifer species; a Paris plane tree (Platanus) is
# BUILT: real bark_platanus PBR (the actual Paris plane-tree bark) on a tapered,
# bevelled trunk + modelled branches, canopy of REAL leaf-sheet cards
# (island_tree_01 leaves diffuse + alpha cutout + normal) + leaf-textured puffs.
def _leaf_mat():
    key = 'leaf_real'
    if key in MATS:
        return MATS[key]
    diff = _find_tex('island_tree_01_leaves', 'diff')
    m = bpy.data.materials.new('leaf_real'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(diff, check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], t.inputs[0])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        nor = _find_tex('island_tree_01_leaves', 'nor')
        if nor:
            ntex = nt.nodes.new('ShaderNodeTexImage'); ntex.image = bpy.data.images.load(nor, check_existing=True)
            ntex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(tc.outputs['UV'], ntex.inputs[0])
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(ntex.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        alp = _find_tex('island_tree_01_leaves', 'alpha')
        if alp:
            atex = nt.nodes.new('ShaderNodeTexImage'); atex.image = bpy.data.images.load(alp, check_existing=True)
            atex.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(tc.outputs['UV'], atex.inputs[0])
            nt.links.new(atex.outputs['Color'], b.inputs['Alpha'])
    else:
        b.inputs['Base Color'].default_value = hexc('#4a7a2e')
    b.inputs['Roughness'].default_value = 0.85
    try:
        b.inputs['Subsurface Weight'].default_value = 0.25
        b.inputs['Subsurface Color'].default_value = hexc('#7fae4a')
    except Exception:
        pass
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    m.use_backface_culling = False
    MATS[key] = m
    return m

LEAF_M = _leaf_mat()
BARK_M = mat_pbr('bark_platanus', uv_scale=1.5)
LEAF_PUFF_M = mat_pbr('island_tree_01_leaves', uv_scale=1.0)

def build_plane_tree(parent, x, z, h=7.0, seed=0):
    """BUILT Paris plane tree: bevelled trunk + modelled branches + leaf-card canopy.
    ~3.5k tris (trunk 400 + branches 800 + cards 100 + puffs 2.2k)."""
    rnd = random.Random(7100 + seed)
    g = grp('plane_tree', (x, 0, z), parent=parent)
    trunk_h = h * 0.42
    obj('trunk', g_cyl(0.13, 0.24, trunk_h, 12), BARK_M, (0, trunk_h / 2, 0), parent=g, ink=0)
    # branches: tapered cylinders, quaternion-aimed outward/up
    for i in range(7):
        a = i / 7 * 6.283 + rnd.uniform(-0.35, 0.35)
        lean = rnd.uniform(0.45, 0.95)
        blen = rnd.uniform(1.1, 2.0)
        d = Vector((math.sin(lean) * math.cos(a), math.cos(lean), math.sin(lean) * math.sin(a)))
        o = obj('branch', g_cyl(0.025, 0.085, blen, 8), BARK_M,
                (d.x * blen / 2, trunk_h + d.y * blen / 2 - 0.15, d.z * blen / 2), parent=g, ink=0)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
    # canopy: real leaf-sheet cards (alpha cutout) in an ellipsoid cloud
    cx, cy, cz = 0, trunk_h + h * 0.26, 0
    for i in range(26):
        th = rnd.uniform(0, 6.283); ph = rnd.uniform(0, 3.1416)
        rr = rnd.uniform(0.55, 1.0)
        px = cx + math.sin(ph) * math.cos(th) * 1.7 * rr
        py = cy + math.cos(ph) * 1.05 * rr
        pz = cz + math.sin(ph) * math.sin(th) * 1.7 * rr
        s = rnd.uniform(0.45, 0.8)
        o = obj('leafcard', g_plane(0.55, 0.42), LEAF_M, (px, py, pz),
                (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)),
                parent=g, ink=0, shadow=True)
        o.scale = (s, s, s)
    # leaf-textured puffs for volume behind the cards
    for i in range(7):
        th = rnd.uniform(0, 6.283); ph = rnd.uniform(0.4, 2.7)
        rr = rnd.uniform(0.3, 0.85)
        px = cx + math.sin(ph) * math.cos(th) * 1.4 * rr
        py = cy + math.cos(ph) * 0.9 * rr
        pz = cz + math.sin(ph) * math.sin(th) * 1.4 * rr
        obj('leafpuff', g_sphere(rnd.uniform(0.45, 0.75), 10, 8), LEAF_PUFF_M,
            (px, py, pz), parent=g, ink=0, smooth=True)
    return g

for _bx, _bz, _bh, _bs in ((-16, -12, 7.5, 1), (16, -10, 7.0, 2), (2, -16, 8.0, 3)):
    build_plane_tree(ST, _bx, _bz, _bh, _bs)
print('e3: 3 BUILT plane trees placed (far background, bark_platanus + real leaf cards)')

# ================= E. TOWER IRON — procedural weathered rust =================
# Rebuild IRON in place (all tower objects share it): rusty_painted_metal base,
# rust_coarse_01 patches driven by noise, vertical weather streaks, bare-metal
# edge wear from pointiness, real roughness + normal + displacement bump.
def _rebuild_iron():
    m = IRON; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    def _img(slug, kind, cs):
        p = _find_tex(slug, kind)
        if not p:
            return None
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p, check_existing=True)
        t.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs[0], t.inputs[0])
        return t
    d1 = _img('rusty_painted_metal', 'diff', 'sRGB')
    d2 = _img('rust_coarse_01', 'diff', 'sRGB')
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 2.5; nse.inputs['Detail'].default_value = 2.5
    nse.inputs['Roughness'].default_value = 0.7
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'
    if d1 and d2:
        nt.links.new(d1.outputs['Color'], mx.inputs[1])
        nt.links.new(d2.outputs['Color'], mx.inputs[2])
        nt.links.new(nse.outputs['Fac'], mx.inputs[0])
        base = mx.outputs[0]
    elif d1:
        base = d1.outputs['Color']
    else:
        base = None
    # vertical weather streaks: noise stretched along V, dark rust, 35% mix
    mp2 = nt.nodes.new('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (1.5, 9.0, 1.5)
    nt.links.new(tc.outputs['UV'], mp2.inputs[0])
    nse2 = nt.nodes.new('ShaderNodeTexNoise')
    nse2.inputs['Scale'].default_value = 3.0; nse2.inputs['Detail'].default_value = 2.0
    nt.links.new(mp2.outputs[0], nse2.inputs['Vector'])
    ramp2 = nt.nodes.new('ShaderNodeValToRGB')
    ramp2.color_ramp.elements[0].position = 0.45; ramp2.color_ramp.elements[0].color = (0.16, 0.07, 0.04, 1)
    ramp2.color_ramp.elements[1].position = 0.75; ramp2.color_ramp.elements[1].color = (0.55, 0.28, 0.16, 1)
    nt.links.new(nse2.outputs['Fac'], ramp2.inputs[0])
    mx2 = nt.nodes.new('ShaderNodeMixRGB'); mx2.blend_type = 'MIX'; mx2.inputs[0].default_value = 0.35
    if base is not None:
        nt.links.new(base, mx2.inputs[1])
    nt.links.new(ramp2.outputs['Color'], mx2.inputs[2])
    # edge wear: pointiness -> bare metal on sharp edges
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    ramp3 = nt.nodes.new('ShaderNodeValToRGB')
    ramp3.color_ramp.elements[0].position = 0.25; ramp3.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp3.color_ramp.elements[1].position = 0.6; ramp3.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(geo.outputs['Pointiness'], ramp3.inputs[0])
    mx3 = nt.nodes.new('ShaderNodeMixRGB'); mx3.blend_type = 'MIX'
    nt.links.new(mx2.outputs[0], mx3.inputs[1])
    mx3.inputs[2].default_value = (0.52, 0.48, 0.44, 1.0)  # worn bare iron
    nt.links.new(ramp3.outputs['Color'], mx3.inputs[0])
    nt.links.new(mx3.outputs[0], b.inputs['Base Color'])
    # metallic: 0.55 base, 0.9 on worn edges (Math nodes: 0.55 + wear * 0.35)
    _mm = nt.nodes.new('ShaderNodeMath'); _mm.operation = 'MULTIPLY'
    _mm.inputs[1].default_value = 0.35
    nt.links.new(ramp3.outputs['Color'], _mm.inputs[0])
    _ma = nt.nodes.new('ShaderNodeMath'); _ma.operation = 'ADD'
    _ma.inputs[1].default_value = 0.55
    nt.links.new(_mm.outputs[0], _ma.inputs[0])
    nt.links.new(_ma.outputs[0], b.inputs['Metallic'])
    # roughness from the rust map
    r1 = _img('rusty_painted_metal', 'rough', 'Non-Color')
    if r1:
        rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = 0.9
        nt.links.new(r1.outputs['Color'], rm.inputs[0])
        nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.8
    # normal + displacement bump
    n1 = _img('rusty_painted_metal', 'nor', 'Non-Color')
    nm = None
    if n1:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(n1.outputs['Color'], nm.inputs['Color'])
    dp = _img('rust_coarse_01', 'disp', 'Non-Color')
    if dp:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.4
        try: bp.inputs['Distance'].default_value = 0.03
        except Exception: pass
        nt.links.new(dp.outputs['Color'], bp.inputs['Height'])
        if nm is not None:
            nt.links.new(nm.outputs['Normal'], bp.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    elif nm is not None:
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
    print('e3: IRON rebuilt — weathered rust (2 rust maps + streaks + edge wear + bump)')

_rebuild_iron()

# ================= F. FACADES — aged plaster + base grime =================
def _add_grime(mat, strength=0.7):
    """Multiply a vertical grime gradient (dark at the base) into Base Color."""
    if mat is None or not mat.use_nodes:
        return
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.5, 0.48, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.4; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = strength
    nt.links.new(src, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])

for _slug in ('white_plaster_rough_01', 'yellow_plaster', 'grey_plaster'):
    _add_grime(mat_pbr(_slug, uv_scale=2.0), 0.7)
_aged = mat_pbr('worn_mossy_plasterwall', uv_scale=2.0)
_add_grime(_aged, 0.6)
_walls = [o for o in S.objects if o.name.startswith('facade_wall')]
for _i, _w in enumerate(_walls):
    if _i in (1, 4) and _w.data and _w.data.materials:
        _w.data.materials[0] = _aged
print('e3: facades — 2 of', len(_walls), 'walls swapped to aged mossy plaster + grime on all')

# ================= G. GROUND — dirt is real dirt + leaf litter =================
def _mix_ground(base_slug, mix_slug):
    """Noise-mix of two full PBR sets (diff/nor/rough each mixed by the same noise)."""
    m = bpy.data.materials.new('ground_' + base_slug + '_' + mix_slug)
    m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (6.0, 6.0, 6.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 1.6; nse.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    for kind, inp, cs in (('diff', 'Base Color', 'sRGB'), ('nor', 'Normal', 'Non-Color'),
                          ('rough', 'Roughness', 'Non-Color')):
        p1 = _find_tex(base_slug, kind); p2 = _find_tex(mix_slug, kind)
        if not p1 and not p2:
            continue
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'
        nt.links.new(nse.outputs['Fac'], mx.inputs[0])
        for j, p in ((1, p1), (2, p2)):
            if p:
                t = nt.nodes.new('ShaderNodeTexImage')
                t.image = bpy.data.images.load(p, check_existing=True)
                t.image.colorspace_settings.name = cs
                nt.links.new(mp.outputs[0], t.inputs[0])
                nt.links.new(t.outputs['Color'], mx.inputs[j])
        if kind == 'nor':
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(mx.outputs[0], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        elif kind == 'rough':
            rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'
            rm.inputs[1].default_value = 1.0
            nt.links.new(mx.outputs[0], rm.inputs[0])
            nt.links.new(rm.outputs[0], b.inputs['Roughness'])
        else:
            nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return m

_dirt_m = _mix_ground('park_dirt', 'brown_mud_leaves_01')
for _o in S.objects:
    if _o.name == 'dirt' and _o.data and _o.data.materials:
        _o.data.materials[0] = _dirt_m
print('e3: dirt ground = park_dirt x brown_mud_leaves_01 noise-mix (no flat tan expanses)')
# extra leaf litter on the dirt patch (real leaf cards, autumn tints)
for _i in range(60):
    _x = R3.uniform(-6, 7); _z = R3.uniform(-1, 8)
    if near_actor(_x, _z, 1.2):
        continue
    _mi = R3.randrange(len(LEAF_MATS))
    o = obj('leaflit', g_plane(0.09, 0.06), LEAF_MATS[_mi], (_x, 0.03, _z),
            (-P2, 0, R3.uniform(0, 6.28)), parent=ST, ink=0, share='leaflit%d' % _mi)

# ================= H. PHYSICAL LIGHTING (100% real-life physics) =================
# AgX: filmic highlight rolloff — no clipped whites, no crushed blacks (premium shades).
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'None'
# EEVEE: soft shadow pool up for smoother shadow gradients
try:
    S.eevee.shadow_pool_size = 2048
except Exception:
    pass
try:
    S.eevee.use_shadow_jitter = True
except Exception:
    pass

def _add_hdri(key, slug):
    p = _hdri_path(slug)
    if not p:
        print('e3 WARN: hdri missing', slug)
        return
    img = bpy.data.images.load(p, check_existing=True)
    img.colorspace_settings.name = 'Linear Rec.709'
    t = W.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = img
    W.node_tree.links.new(MAP_NODE.outputs['Vector'], t.inputs['Vector'])
    HDRI_NODES[key] = t
    print('e3: HDRI', key, '=', slug)

_add_hdri('day', DAY_HDRI)
_add_hdri('sunset', SUNSET_HDRI)

# Physical rig. Sun energy is irradiance (W/m^2): bright day ~4-5, low golden sun ~2.5.
# Colour = blackbody temperature: day 6500K, afternoon 4500K, golden hour 3200K.
# Sun angle: real sun is 0.53 deg (0.009 rad); we use 0.05-0.12 rad — hazy-sky soft
# shadows, still a real sun disc, not a point. Fill = SKY BOUNCE only (large soft
# area light, 6-12 W — the light the sky itself throws back), never a flat wash.
# Rim = sky/edge light. Point lamps: Blender physical inverse-square falloff (default).
PHYS_RIG = {
    'hook': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(55, -35, 4.5, (1.0, 0.96, 0.90), 0.05),
                 rim=(35, 140, 1.5, (0.75, 0.85, 1.0)),
                 fene=12, fcol=(0.85, 0.90, 1.0), expo=0.0, lamps=False),
    'wide': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(55, -35, 4.5, (1.0, 0.96, 0.90), 0.05),
                 rim=(35, 140, 1.5, (0.75, 0.85, 1.0)),
                 fene=12, fcol=(0.85, 0.90, 1.0), expo=0.0, lamps=False),
    'heat': dict(hdri='day', hstr=1.0, hrot=0,
                 sun=(35, 25, 3.8, (1.0, 0.85, 0.62), 0.08),
                 rim=(30, 150, 1.2, (1.0, 0.82, 0.60)),
                 fene=10, fcol=(0.80, 0.86, 1.0), expo=0.0, lamps=False),
    'hero': dict(hdri='sunset', hstr=1.0, hrot=SUNSET_ROT,
                 sun=(8, -10, 2.6, (1.0, 0.62, 0.30), 0.12),
                 rim=(15, 160, 1.8, (1.0, 0.68, 0.38)),
                 fene=6, fcol=(0.65, 0.72, 1.0), expo=0.1, lamps=True),
    'cheer': dict(hdri='sunset', hstr=1.0, hrot=SUNSET_ROT,
                  sun=(8, -10, 2.6, (1.0, 0.62, 0.30), 0.12),
                  rim=(15, 160, 1.8, (1.0, 0.68, 0.38)),
                  fene=6, fcol=(0.65, 0.72, 1.0), expo=0.1, lamps=True),
}

def apply_shot_light(sid):
    """OVERRIDES e2's studio rig: 100% physical light, no fake cards, no flat wash."""
    R = PHYS_RIG.get(sid, PHYS_RIG['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if R['hdri'] in HDRI_NODES:
        nt.links.new(HDRI_NODES[R['hdri']].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = R['hstr']  # HDRI as a REAL light source (1.0)
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(R['hrot']))
    sun.rotation_euler = (math.radians(R['sun'][0]), 0, math.radians(R['sun'][1]))
    sun.data.energy = R['sun'][2]; sun.data.color = R['sun'][3]; sun.data.angle = R['sun'][4]
    rim.rotation_euler = (math.radians(R['rim'][0]), 0, math.radians(R['rim'][1]))
    rim.data.energy = R['rim'][2]; rim.data.color = R['rim'][3]
    fill.data.energy = R['fene']; fill.data.color = R['fcol']
    try:
        fill.data.size = 8.0  # big soft source = soft graded shadows
    except Exception:
        pass
    S.view_settings.exposure = R['expo']
    for _ll in LAMP_LIGHTS:
        _ll.hide_render = not R['lamps']
    _gm = NIGHTGLASS if sid in ('hero', 'cheer') else DAYGLASS
    for _o in WIN_GLASS_OBJS:
        if _o.data and _o.data.materials:
            _o.data.materials[0] = _gm

# ================= I. TRUE GI BOUNCE — irradiance volume, baked for this job's shot ====
# One job = one frame = one shot in the 15-frame batch, so bake with that shot's
# light. (For multi-frame full runs the first frame's shot is used; bounce error
# across a shot change is small and the HDRI ambient still carries the scene.)
# GATED: the bake hard-crashes headless Blender where EEVEE has no GPU
# (VM: no Vulkan/libEGL -> SIGABRT inside lightprobe_cache_bake, prints lost).
# Default OFF — HDRI image-based lighting is the real bounce source. Enable on a
# GPU runner only via OWKKT_GI_BAKE=1, one test frame first.
GI_BAKED = False
if os.environ.get('OWKKT_GI_BAKE', '0') != '1':
    print('e3: GI bake OFF (OWKKT_GI_BAKE!=1) — HDRI IBL carries the bounce')
else:
    try:
        _probe = bpy.data.lightprobes.new('plaza_probe', 'VOLUME')  # irradiance volume
        _po = bpy.data.objects.new('plaza_probe', _probe)
        S.collection.objects.link(_po)
        _po.location = (0, 5, -3)
        _po.scale = (16, 6, 16)
        _probe.resolution_x = 8
        _probe.resolution_y = 4
        _probe.resolution_z = 8
        _first_sid = 'hook'
        try:
            _ff = FR[0] if FR else 0
            _first_sid = next(f['sid'] for f in FRAMES if f['f'] == _ff)
        except Exception:
            pass
        apply_shot_light(_first_sid)
        bpy.ops.object.lightprobe_cache_bake()
        GI_BAKED = True
        print('e3: GI irradiance volume BAKED for shot', _first_sid, '(true bounce light)')
    except Exception as _e:
        print('e3: GI bake skipped (HDRI ambient carries bounce instead):', _e)

# ================= J. SCENE TOTALS =================
_tot_tris = 0
_tot_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot_tris += len(_o.data.polygons)
            _tot_objs += 1
        except Exception:
            pass
print(f'e3 DONE: mesh objects={_tot_objs} total tris={_tot_tris:,} '
      f'(hero trees {_hero_tris:,}) GI_baked={GI_BAKED} view_transform=AgX')
