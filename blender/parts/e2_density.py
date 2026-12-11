# Own-kit part e2: DENSITY + REALISM rebuild (Dec 11, user order: "ultra realistic 3D World",
# "hundreds of props in one scene", "studio level lighting").
# Runs after d_paris (ST, PROPS, BIRDS, CLOUDS, apply_shot_light exist) and before f_drive
# (the render loop). Layers on top of the v1 scene: instanced prop clusters, facade
# dressing, ground scatter, better trees/clouds, tower detail, and a studio lighting rig
# (key / fill / rim + visible sun disc + lamp lights) with per-shot exposure.
# Rule throughout: density serves realism. Nothing flat/cartoonish on a big surface.
import json as _json

DR = random.Random(20261211)
def R2(a, b): return DR.uniform(a, b)
def RC(seq): return seq[DR.randrange(len(seq))]

COUNTS = {}
def bump(cat, n=1):
    COUNTS[cat] = COUNTS.get(cat, 0) + n

ACTOR_SPOTS = [(0.8, 2.5), (-0.5, 3.3), (2.0, 3.1), (0.1, 4.1)]
def near_actor(x, z, r=1.1):
    return any((x - ax) ** 2 + (z - az) ** 2 < r * r for ax, az in ACTOR_SPOTS)
def in_tower(x, z):
    return abs(x) < 3.6 and -9.5 < z < -2.5

# ---- PBR material with a colour tint (texture x tint, real grain + real colour) ----
def mat_pbr_tint(slug, tint, uv_scale=1.0, metallic=0.0, rough_mul=1.0):
    key = ('pbrt', slug, tint, uv_scale, metallic, rough_mul)
    if key in MATS: return MATS[key]
    diff = _find_tex(slug, 'diff')
    if not diff:
        m = mat_toon(tint, 0.85); MATS[key] = m; return m
    m = bpy.data.materials.new('pbt_' + slug + '_' + tint.strip('#'))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(diff, check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    mx = nt.nodes.new('ShaderNodeMixRGB')
    mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    mx.inputs[2].default_value = hexc(tint)
    mp = None
    if uv_scale != 1.0:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs['Color'], mx.inputs[1])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metallic
    nor = _find_tex(slug, 'nor')
    if nor:
        ntex = nt.nodes.new('ShaderNodeTexImage')
        ntex.image = bpy.data.images.load(nor, check_existing=True)
        ntex.image.colorspace_settings.name = 'Non-Color'
        if mp is not None: nt.links.new(mp.outputs[0], ntex.inputs[0])
        else:
            tc2 = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc2.outputs['UV'], ntex.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(ntex.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    rgh = _find_tex(slug, 'rough')
    if rgh:
        rtex = nt.nodes.new('ShaderNodeTexImage')
        rtex.image = bpy.data.images.load(rgh, check_existing=True)
        rtex.image.colorspace_settings.name = 'Non-Color'
        if mp is not None: nt.links.new(mp.outputs[0], rtex.inputs[0])
        else:
            tc3 = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc3.outputs['UV'], rtex.inputs[0])
        rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul
        nt.links.new(rtex.outputs['Color'], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.75 * rough_mul
    MATS[key] = m; return m

# ---- model instancing: import each glTF once, then linked duplicates (shared mesh data) ----
CACHE = grp('model_cache', (0, -60, 0))
MODEL_CACHE = {}
def get_model(slug):
    if slug in MODEL_CACHE: return MODEL_CACHE[slug]
    top = import_glb(slug, CACHE, loc=(0, 0, 0))
    MODEL_CACHE[slug] = top
    return top
def dup_tree(top, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    if top is None: return None
    def _copy(o, new_parent):
        c = o.copy()
        S.collection.objects.link(c)
        c.parent = new_parent
        c.hide_render = False
        for ch in o.children: _copy(ch, c)
        return c
    nt = _copy(top, parent)
    nt.location = loc; nt.rotation_euler = rot; nt.scale = (scale, scale, scale)
    return nt
def place(slug, parent, loc, rot=(0, 0, 0), scale=1.0, cat='props'):
    top = get_model(slug)
    if top is None:
        print('WARN density: model missing', slug); return None
    o = dup_tree(top, parent, loc, rot, scale)
    bump(cat)
    return o

# ---- ground scatter: shared meshes, hundreds of small real objects ----
STONE_M = mat_pbr('stone_tiles', uv_scale=1.0)
BRICK_M = mat_pbr('brick_wall_02', uv_scale=1.0)
LEAF_MATS = [mat_toon(c, 0.9) for c in ('#b5762a', '#8a5a22', '#a83a22', '#c9a13a')]
TUFT_MATS = [mat_pbr_tint('grass_ground', '#5d7a35', uv_scale=2.0),
             mat_pbr_tint('grass_ground', '#7a8a3a', uv_scale=2.0),
             mat_pbr_tint('grass_ground', '#4a6a2e', uv_scale=2.0)]
FLOWER_MATS = [mat_toon(c, 0.7) for c in ('#d9433a', '#e0b04a', '#c98ad1', '#f2ede4', '#e07a9a')]

def pebble(x, z, s=None):
    s = s or R2(0.5, 1.4)
    bm = g_sphere(0.09, 8, 6)
    bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
    o = obj('pebble', bm, STONE_M, (x, 0.03, z), (0, R2(0, 6.28), 0), parent=ST, ink=0, share='pebble')
    o.scale = (s, s, s)
    bump('scatter_pebble')

def leaf(x, z):
    mi = DR.randrange(len(LEAF_MATS))
    o = obj('leaf', g_plane(0.09, 0.06), LEAF_MATS[mi], (x, 0.025, z), (-P2, 0, R2(0, 6.28)), parent=ST, ink=0, share='leaf%d' % mi)
    o.scale = (R2(0.7, 1.5), R2(0.7, 1.5), 1.0)
    bump('scatter_leaf')

def tuft(x, z, s=None):
    s = s or R2(0.7, 1.3)
    g = grp('tuft', (x, 0, z), parent=ST)
    for _ in range(3):
        a = R2(0, 6.28); rr = R2(0, 0.06)
        obj('blade', g_cone(0.035, 0.28, 6), RC(TUFT_MATS), (math.cos(a) * rr, 0.14, math.sin(a) * rr), (R2(-0.25, 0.25), 0, R2(-0.25, 0.25)), parent=g, ink=0, share='tuftblade')
    g.scale = (s, s, s)
    bump('scatter_tuft')

def brick(x, z, s=None):
    s = s or R2(0.8, 1.3)
    o = obj('brick', g_box(0.22, 0.1, 0.11), BRICK_M, (x, 0.05, z), (0, R2(0, 6.28), 0), parent=ST, ink=0, share='brick')
    o.scale = (s, s, s)
    bump('scatter_brick')

def scatter_zone(x0, z0, x1, z1, n_peb=0, n_leaf=0, n_tuft=0, n_brick=0):
    for _ in range(n_peb):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): pebble(x, z)
    for _ in range(n_leaf):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): leaf(x, z)
    for _ in range(n_tuft):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): tuft(x, z)
    for _ in range(n_brick):
        x, z = R2(x0, x1), R2(z0, z1)
        if not in_tower(x, z): brick(x, z)

# dirt plaza (the big empty patch in the rejected frames) — heaviest scatter
scatter_zone(-6, -1, 7, 8, n_peb=70, n_leaf=40, n_tuft=15, n_brick=15)
# grass verges
scatter_zone(-14, 0, -6, 8, n_peb=10, n_leaf=20, n_tuft=25)
scatter_zone(6, -6, 14, 4, n_peb=10, n_leaf=20, n_tuft=25)
# cobble in front of the facades + pavement strip
scatter_zone(-13, -11, 13, -7, n_peb=30, n_leaf=10, n_brick=12)
# centre walkway (light — actors stand here)
scatter_zone(-4, -2, 4, 8, n_peb=20, n_leaf=15)
# model shrubs / rocks / grass clumps on the verges
for _ in range(6):
    place(RC(('shrub_02', 'shrub_02', 'shrub_01')), ST, (R2(-14, -6) if DR.random() < 0.5 else R2(6, 14), 0, R2(-5, 7)), (0, R2(0, 6.28), 0), R2(0.8, 1.3), 'scatter_shrub')
for _ in range(8):
    place('rock_07', ST, (R2(-13, 13), 0, R2(-10, 7)), (0, R2(0, 6.28), 0), R2(0.3, 0.8), 'scatter_rock')
for _ in range(12):
    place('grass_medium_01', ST, (R2(-14, -6) if DR.random() < 0.5 else R2(6, 14), 0, R2(-5, 7)), (0, R2(0, 6.28), 0), R2(0.7, 1.2), 'scatter_grass')
# wheel ruts leading to the tower (two dark strips in the dirt)
for dz in (-0.55, 0.55):
    obj('rut', g_box(9.0, 0.012, 0.35), mat_toon('#6a5138', 0.95), (0.5, 0.035, 3.5 + dz), parent=ST, ink=0, share='rut')
    bump('scatter_rut')

# ---- prop clusters: construction zone, market row, street, foreground ----
def crate_stack(x, z, n=3):
    for i in range(n):
        slug = RC(('wooden_crate_01', 'wooden_crate_02', 'old_military_crate'))
        place(slug, ST, (x + R2(-0.15, 0.15), i * 0.55, z + R2(-0.15, 0.15)), (0, R2(0, 6.28), 0), R2(0.85, 1.05), 'cluster_crates')

def barrel_group(x, z, n=3):
    for _ in range(n):
        slug = RC(('Barrel_01', 'Barrel_02', 'barrel_03', 'wine_barrel_01'))
        place(slug, ST, (x + R2(-0.5, 0.5), 0, z + R2(-0.5, 0.5)), (0, R2(0, 6.28), 0), R2(0.9, 1.1), 'cluster_barrels')

def sack(x, z, ry=0.0):
    o = obj('sack', g_rbox(0.55, 0.28, 0.35, 0.08, 2), mat_pbr('grey_plaster', uv_scale=1.0), (x, 0.14, z), (0, ry, 0), parent=ST, ink=0, share='sack')
    bump('cluster_sacks')

def scaffold(x, z, w=2.4, h=3.2, ry=0.0):
    g = grp('scaffold', (x, 0, z), (0, ry, 0), parent=ST)
    pole_m = mat_pbr('metal_plate', uv_scale=1.0)
    plank_m = mat_pbr('brown_planks_03', uv_scale=1.0)
    for sx in (-w / 2, w / 2):
        for sz in (-0.45, 0.45):
            obj('pole', g_cyl(0.045, 0.045, h, 8), pole_m, (sx, h / 2, sz), parent=g, ink=0, share='scaff_pole')
    for lvl in (1.1, 2.2, 3.1):
        obj('plank', g_box(w + 0.2, 0.05, 0.55), plank_m, (0, lvl, 0), parent=g, ink=0, share='scaff_plank')
        beam((-w / 2, lvl - 0.55, -0.45), (w / 2, lvl, 0.45), 0.03, pole_m, g, 'scaff_brace')
        beam((-w / 2, lvl, 0.45), (w / 2, lvl - 0.55, -0.45), 0.03, pole_m, g, 'scaff_brace')
    bump('cluster_scaffold', 12)

def stall(x, z, ry=0.0):
    g = grp('stall', (x, 0, z), (0, ry, 0), parent=ST)
    post_m = mat_pbr('brown_planks_03', uv_scale=1.0)
    for sx in (-1.1, 1.1):
        for sz in (-0.5, 0.5):
            obj('post', g_box(0.08, 2.2, 0.08), post_m, (sx, 1.1, sz), parent=g, ink=0, share='stall_post')
    obj('counter', g_box(2.4, 0.85, 0.7), post_m, (0, 0.43, 0.1), parent=g, ink=0, share='stall_counter')
    obj('awn', g_plane(2.6, 1.1), mat_toon('#a83a2c', 0.9), (0, 2.35, -0.15), (-0.5, 0, 0), parent=g, ink=0, share='stall_awn')
    obj('valance', g_box(2.6, 0.18, 0.03), mat_toon('#8e2f24', 0.9), (0, 1.95, 0.38), parent=g, ink=0, share='stall_valance')
    # goods on the counter: baskets of fruit + bread + flowers
    for bx in (-0.7, 0.0, 0.7):
        place('wicker_basket_01', g, (bx, 0.86, 0.1), (0, R2(0, 6.28), 0), 0.8, 'cluster_market')
        for _ in range(5):
            fx = bx + R2(-0.14, 0.14); fz = 0.1 + R2(-0.12, 0.12)
            obj('fruit', g_sphere(0.055, 8, 6), RC(FLOWER_MATS), (fx, 1.02, fz), parent=g, ink=0, share='fruit')
            bump('cluster_market')
    for lx in (-0.35, 0.35):
        o = obj('loaf', g_sphere(0.16, 10, 8), mat_pbr_tint('brown_planks_03', '#c98a4a', uv_scale=1.0), (lx, 0.93, -0.15), parent=g, ink=0, share='loaf')
        o.scale = (1.4, 0.6, 0.8)
        bump('cluster_market')
    bump('cluster_stall', 8)

# construction zone around the tower base (fits the build story)
scaffold(4.4, -8.2, 2.4, 3.2, 0.0)
scaffold(-4.4, -8.4, 2.4, 2.6, 0.3)
scaffold(4.6, -3.6, 2.0, 2.4, 1.57)
for sx, sz in ((3.8, -9.5), (-3.6, -9.3), (5.2, -5.0)):
    for i in range(5):
        obj('timber', g_box(1.8, 0.09, 0.22), mat_pbr('brown_planks_03', uv_scale=1.0), (sx + R2(-0.1, 0.1), 0.06 + i * 0.1, sz + R2(-0.1, 0.1)), (0, R2(-0.1, 0.1), 0), parent=ST, ink=0, share='timber')
    bump('cluster_timber', 5)
for sx, sz in ((-4.0, -8.5), (3.4, -9.6), (-5.0, -4.0)):
    sack(sx, sz, R2(0, 6.28)); sack(sx + 0.4, sz + 0.2, R2(0, 6.28))
place('wooden_ladder', ST, (2.4, 0, -3.4), (0.3, 0, 0.2), 1.0, 'cluster_construction')
place('hand_truck', ST, (-3.2, 0, -2.5), (0, 0.8, 0), 1.0, 'cluster_construction')
place('metal_toolbox', ST, (-2.8, 0, -1.8), (0, 0, 0), 1.0, 'cluster_construction')
place('measuring_tape_01', ST, (-5.5, 1.12, 1.5), (0, 0, 0), 0.5, 'cluster_construction')
crate_stack(5.6, -2.2, 3); crate_stack(-5.8, -2.0, 2); barrel_group(4.9, -1.2, 3)
# rope coils (torus) by the tower legs
for rx, rz in ((3.2, -3.0), (-3.4, -3.2)):
    obj('rope', g_torus(0.28, 0.07, 24, 8), mat_pbr('brown_planks_03', uv_scale=1.0), (rx, 0.08, rz), (0, 0, 0), parent=ST, ink=0, share='rope')
    bump('cluster_construction')

# market row along the facade base
for mx in (-8.0, 0.0, 8.0):
    stall(mx, -10.2, 0.0)
    crate_stack(mx - 2.2, -10.4, 2); crate_stack(mx + 2.2, -10.3, 3)
    sack(mx - 1.6, -9.6, R2(0, 6.28)); sack(mx + 1.7, -9.7, R2(0, 6.28))
    place('planter_box_01', ST, (mx - 2.8, 0, -9.8), (0, R2(0, 6.28), 0), 1.0, 'cluster_market')

# street clutter
place('street_lamp_01', ST, (-9, 0, 2), (0, 0, 0), 1.0, 'cluster_street')
place('street_lamp_01', ST, (9, 0, 2), (0, 0, 0), 1.0, 'cluster_street')
place('hand_truck', ST, (7.5, 0, -5.5), (0, 2.2, 0), 1.0, 'cluster_street')
place('wooden_ladder', ST, (-12.2, 0, -11.0), (0.15, 0, 0.1), 1.0, 'cluster_street')
place('wooden_ladder', ST, (12.2, 0, -11.0), (-0.15, 0, -0.1), 1.0, 'cluster_street')
place('vintage_suitcase', ST, (3.2, 0, 0.5), (0, 0.6, 0), 1.0, 'cluster_street')
place('vintage_suitcase', ST, (-2.2, 0, 6.2), (0, 2.4, 0), 1.0, 'cluster_street')
place('metal_toolbox', ST, (6.8, 0, 1.5), (0, 1.1, 0), 1.0, 'cluster_street')
for tx in (-6.5, 6.5):
    for i in range(3):
        place('old_tyre', ST, (tx, i * 0.18, -2.8), (0, R2(0, 6.28), 0), 1.0, 'cluster_street')
place('concrete_road_barrier', ST, (-10, 0, 7), (0, 0.4, 0), 1.0, 'cluster_street')
place('concrete_road_barrier', ST, (10, 0, 7), (0, -0.4, 0), 1.0, 'cluster_street')
place('wooden_bucket_01', ST, (1.8, 0, 1.2), (0, 0, 0), 1.0, 'cluster_street')
place('wooden_bucket_01', ST, (-1.9, 0, 5.9), (0, 0, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (5.5, 0, 4.8), (0, 0, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (-5.8, 0, 4.6), (0, 0, 0), 1.0, 'cluster_street')
barrel_group(-7.2, 3.5, 2); barrel_group(7.4, -6.0, 2)
crate_stack(-8.8, -5.5, 3); crate_stack(8.6, 3.2, 2)
# books dropped in a pile beside a bench (small colour detail)
books(ST, -3.5, 0.05, 6.4, 6, 0.7)

# foreground framing (bottom of the close-up frames was empty dirt)
crate_stack(-7.0, 6.5, 3); barrel_group(-6.2, 7.2, 2); sack(-7.8, 7.0, 0.5)
crate_stack(7.0, 6.8, 2); barrel_group(6.2, 7.4, 2); sack(7.8, 7.1, 1.2)
place('planter_box_01', ST, (-5.4, 0, 7.6), (0, 0.5, 0), 1.0, 'cluster_foreground')
place('planter_box_01', ST, (5.4, 0, 7.8), (0, -0.4, 0), 1.0, 'cluster_foreground')
for fx in (-3.5, -2.2, 3.0, 4.2):
    tuft(fx, 7.6, R2(0.9, 1.4))
    pebble(fx + R2(-0.4, 0.4), 7.9, R2(0.8, 1.5))

# ---- facade dressing: the flat boxes get depth ----
B_XS = [-11, -7, -3, 1.5, 6, 10.5]
B_WS = [4.2, 3.8, 4.0, 4.4, 3.9, 4.1]
B_HS = [5.2, 6.4, 4.8, 7.0, 5.6, 6.1]
FRONT_Z = -11.5
LEAF_GREEN = mat_pbr_tint('grass_ground', '#4a6a2e', uv_scale=2.0)
LEAF_GREEN2 = mat_pbr_tint('grass_ground', '#6a7a35', uv_scale=2.0)
POSTER_MATS = [mat_toon(c, 0.85) for c in ('#e8dcc0', '#a83a2c', '#2a4f9c', '#c9a13a')]

def dress_facade(i):
    x, w, h = B_XS[i], B_WS[i], B_HS[i]
    obj('cornice', g_box(w + 0.15, 0.14, 0.12), mat_pbr('stone_tiles', uv_scale=1.0), (x, h - 0.08, FRONT_Z + 0.02), parent=ST, ink=0, share='cornice')
    obj('plinth', g_box(w, 0.5, 0.1), mat_pbr('stone_tiles', uv_scale=1.0), (x, 0.25, FRONT_Z + 0.03), parent=ST, ink=0, share='plinth')
    obj('pipe', g_cyl(0.05, 0.05, h, 8), mat_toon('#3a3a40', 0.7), (x - w / 2 + 0.18, h / 2, FRONT_Z + 0.06), parent=ST, ink=0, share='pipe')
    obj('pipe2', g_cyl(0.05, 0.05, h, 8), mat_toon('#3a3a40', 0.7), (x + w / 2 - 0.18, h / 2, FRONT_Z + 0.06), parent=ST, ink=0, share='pipe')
    obj('step', g_box(1.3, 0.12, 0.55), mat_pbr('stone_tiles', uv_scale=1.0), (x - w / 4, 0.06, FRONT_Z + 0.35), parent=ST, ink=0, share='step')
    if i in (0, 2, 4):
        obj('wallamp', g_box(0.12, 0.2, 0.1), mat_emit('#ffc46a', 2.0), (x - w / 4 + 0.75, 2.2, FRONT_Z + 0.06), parent=ST, ink=0, share='wallamp')
    py = R2(1.5, 2.3); px = x + R2(-w / 3, w / 3)
    obj('poster_frame', g_box(0.56, 0.76, 0.02), mat_toon('#2c2a33', 0.7), (px, py, FRONT_Z + 0.04), parent=ST, ink=0, share='poster_frame')
    obj('poster', g_plane(0.5, 0.7), RC(POSTER_MATS), (px, py, FRONT_Z + 0.055), parent=ST, ink=0, share='poster')
    for floor in (1, 2):
        y = 1.9 + floor * 1.9
        if y >= h - 0.8: continue
        for wx in (-w / 4, w / 4):
            ax = x + wx
            obj('fbox', g_box(0.95, 0.2, 0.24), mat_pbr('brown_planks_03', uv_scale=1.0), (ax, y - 0.56, FRONT_Z + 0.14), parent=ST, ink=0, share='fbox')
            for k in range(5):
                fx = ax - 0.36 + k * 0.18
                obj('flower', g_sphere(0.07, 8, 6), RC(FLOWER_MATS), (fx, y - 0.42, FRONT_Z + 0.14), parent=ST, ink=0, share='flower')
            bump('facade_flowers', 6)
    bump('facade_dress', 6)
    if i in (1, 4):
        ax = x - w / 4
        obj('fawn', g_plane(1.3, 0.9), mat_toon('#2a4f6e', 0.9), (ax, 3.3, FRONT_Z + 0.35), (-0.6, 0, 0), parent=ST, ink=0, share='fawn')
        bump('facade_awning')
    if i in (1, 3):
        obj('dormer', g_box(0.9, 0.9, 0.9), mat_pbr(PLASTER[i % 6], uv_scale=1.0), (x + 0.6, h + 0.55, -13.2), parent=ST, ink=0, share='dormer')
        obj('dormer_roof', g_box(1.1, 0.12, 1.1), mat_pbr('clay_roof_tiles', uv_scale=1.0), (x + 0.6, h + 1.05, -13.2), (0.4, 0, 0), parent=ST, ink=0, share='dormer_roof')
        bump('facade_dormer', 2)
    for cx, cz in ((x - 1.0, -13.5), (x + 1.0, -12.5)):
        obj('chimpot', g_cyl(0.09, 0.11, 0.28, 8), mat_pbr('brick_wall_02', uv_scale=1.0), (cx, h + 1.45, cz), parent=ST, ink=0, share='chimpot')
    bump('facade_chimney', 2)
    if i == 2:
        obj('bay', g_box(1.5, 2.4, 0.45), mat_pbr(PLASTER[2], uv_scale=1.0), (x, 1.2, FRONT_Z + 0.2), parent=ST, ink=0, share='bay')
        obj('bay_roof', g_box(1.7, 0.1, 0.6), mat_pbr('clay_roof_tiles', uv_scale=1.0), (x, 2.45, FRONT_Z + 0.2), parent=ST, ink=0, share='bay_roof')
        bump('facade_bay', 2)

for i in range(6):
    dress_facade(i)

# side facades (fronts face +/-X; windows at z=-3.05/-0.95, y=3.8)
for sx, fx in ((-1, -12.5), (1, 12.5)):
    off = 0.14 if sx < 0 else -0.14
    for wz in (-3.05, -0.95):
        obj('fbox_s', g_box(0.24, 0.2, 0.95), mat_pbr('brown_planks_03', uv_scale=1.0), (fx + off, 3.24, wz), parent=ST, ink=0, share='fbox_s')
        for k in range(5):
            fz = wz - 0.36 + k * 0.18
            obj('flower_s', g_sphere(0.07, 8, 6), RC(FLOWER_MATS), (fx + off, 3.38, fz), parent=ST, ink=0, share='flower_s')
        bump('facade_flowers', 6)
    obj('pipe_s', g_cyl(0.05, 0.05, 5.5, 8), mat_toon('#3a3a40', 0.7), (fx + off * 0.4, 2.75, -4.0), parent=ST, ink=0, share='pipe_s')
    obj('plinth_s', g_box(0.1, 0.5, 4.2), mat_pbr('stone_tiles', uv_scale=1.0), (fx + off * 0.2, 0.25, -2), parent=ST, ink=0, share='plinth_s')
    obj('cornice_s', g_box(0.12, 0.14, 4.35), mat_pbr('stone_tiles', uv_scale=1.0), (fx + off * 0.15, 5.42, -2), parent=ST, ink=0, share='cornice_s')
    bump('facade_side', 3)

# construction rigging cables: facade chimneys -> tower platforms
def rigging(x1, y1, z1, x2, y2, z2):
    pts = []
    for j in range(6):
        u = j / 5.0
        pts.append((x1 + (x2 - x1) * u, y1 + (y2 - y1) * u - 0.5 * math.sin(math.pi * u), z1 + (z2 - z1) * u))
    obj('rig', g_tube(pts, 0.025, 6), mat_toon('#1c1a18', 0.8), parent=ST, ink=0, share='rig')
    bump('facade_rig')
rigging(-11, 5.0, -11.4, -2.5, 6.5, -6.8)
rigging(10.5, 5.8, -11.4, 2.5, 7.5, -6.8)

# ---- trees: de-lollipop the canopies (irregular blobs + wood trunks) ----
def enhance_tree(g):
    for ch in list(g.children):
        if ch.name.startswith('leaf'):
            ch.scale = (R2(0.7, 1.15), R2(0.7, 1.15), R2(0.7, 1.15))
            ch.location = (ch.location.x + R2(-0.2, 0.2), ch.location.y + R2(-0.15, 0.15), ch.location.z + R2(-0.2, 0.2))
        elif ch.name.startswith('trunk'):
            if ch.data and ch.data.materials: ch.data.materials[0] = mat_pbr('brown_planks_03', uv_scale=1.0)
    for _ in range(4):
        a = R2(0, 6.28); rr = R2(0.3, 1.1)
        s = R2(0.5, 1.0)
        bm = g_sphere(s, 12, 8)
        bmesh.ops.scale(bm, vec=(1.0, 0.7, 1.0), verts=bm.verts)
        obj('leaf2', bm, RC((LEAF_GREEN, LEAF_GREEN2)), (math.cos(a) * rr, R2(3.2, 4.6), math.sin(a) * rr), parent=g, ink=0, share='leaf2', smooth=True)
    bump('tree_enhance', 4)

for _o in list(S.objects):
    if _o.name.startswith('tree'):
        enhance_tree(_o)
for _tx, _tz, _th, _sd in ((-13.5, 5.5, 4.6, 11), (13.5, 6.0, 4.4, 12)):
    _nt = build_tree(ST, _tx, _tz, _th, _sd)
    enhance_tree(_nt)

# ---- clouds: flatten + more of them; birds: 4 more ----
for c in CLOUDS:
    for ch in c['g'].children:
        ch.scale = (1.0, 0.5, 1.0)
for i in range(4):
    g = grp('cloud', (-18 + i * 9, 12 + (i % 3), -26 - (i % 2) * 3), parent=ST)
    for dx, s in ((0, 1.2), (1.1, 0.85), (-1.0, 0.7), (0.4, 0.6)):
        bm = g_sphere(s, 12, 8)
        bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
        obj('puff', bm, CLOUD_MAT, (dx, 0.1, 0), parent=g, ink=0, smooth=True, shadow=False, share='cloudpuff')
    CLOUDS.append({'g': g, 'x0': -18 + i * 9, 'y': 12 + (i % 3), 'z': -26 - (i % 2) * 3, 'sp': 0.006 + i * 0.002})
    bump('clouds', 4)
for i in range(4):
    g = grp('bird', (-14 + i * 3, 10 + i * 0.6, -16 - i * 2), parent=ST)
    wl = obj('wing_l', g_plane(0.35, 0.12), BIRD_MAT, (-0.18, 0, 0), (0, 0, 0.4), parent=g, ink=0, shadow=False)
    wr = obj('wing_r', g_plane(0.35, 0.12), BIRD_MAT, (0.18, 0, 0), (0, 0, -0.4), parent=g, ink=0, shadow=False)
    BIRDS.append({'g': g, 'wl': wl, 'wr': wr, 'ph': 5 + i * 1.1, 'y': 10 + i * 0.6, 'z': -16 - i * 2, 'sp': 0.05 + i * 0.005})
    bump('birds')

# ---- tower detail: rivets, deck planks, kiosk glass, arch braces ----
try:
    IRON.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.55
except Exception:
    pass
def rivet(x, y, z):
    obj('rivet', g_sphere(0.055, 8, 6), IRON, (x, y, z), parent=TOWER_GROUP, ink=0, share='rivet', smooth=True)
    bump('tower_rivets')
for u in (0.0, 0.25, 0.5, 0.75, 1.0):
    hw = leg_hw(u); y = u * 2.77
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, y, sz * hw)
for h, hw in ((2.77, 1.45), (4.17, 1.15), (5.58, 0.85)):
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, h, sz * hw)
for i in range(6):
    u = i / 5.0; h = 5.58 + (13.38 - 5.58) * u; hw = 0.85 - (0.85 - 0.30) * u
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(sx * hw, h, sz * hw)
for pz in (-1.2, -0.6, 0.0, 0.6, 1.2):
    obj('deckplank', g_box(2.9, 0.03, 0.5), mat_pbr('brown_planks_03', uv_scale=1.0), (0, 2.79, pz), parent=TOWER_GROUP, ink=0, share='deckplank')
    bump('tower_deck', 1)
for kx, kz in ((0.8, 0.8), (-0.8, -0.8)):
    obj('kiosk_win', g_box(0.3, 0.2, 0.03), mat_toon('#2e3a44', 0.15, 0.6), (kx, 3.05, kz + 0.26), parent=TOWER_GROUP, ink=0, share='kiosk_win')
    bump('tower_kiosk', 1)
_hw0 = leg_hw(0.0)
for _i in range(4):
    _pa = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))][_i]
    _pb = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))][(_i + 1) % 4]
    _mid = (_pa + _pb) * 0.5
    beam((_pa.x, 0.9, _pa.z), (_pb.x, 0.9, _pb.z), 0.06, IRON, TOWER_GROUP, 'arch_lintel')
    beam((_pa.x, 0.9, _pa.z), (_mid.x, 1.35, _mid.z), 0.05, IRON, TOWER_GROUP, 'arch_diag')
    beam((_pb.x, 0.9, _pb.z), (_mid.x, 1.35, _mid.z), 0.05, IRON, TOWER_GROUP, 'arch_diag')
    bump('tower_arch', 3)

# ---- studio lighting rig: key / fill / rim + visible sun + lamp lights ----
# Glass: day = dark reflective blue-grey (real glass, not glowing yellow);
# evening = warm lit windows. Shutters/doors: real wood PBR, not flat green slabs.
def _glass_mat(name, base, metallic, rough, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(base)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = hexc(emit)
        b.inputs['Emission Strength'].default_value = emit_s
    return m
DAYGLASS = _glass_mat('dayglass', '#3a4753', 0.5, 0.12)
NIGHTGLASS = _glass_mat('nightglass', '#6a5232', 0.1, 0.4, '#ffc46a', 1.4)
WIN_GLASS_OBJS = [o for o in S.objects if o.name.startswith('win_glass')]
for _o in WIN_GLASS_OBJS:
    if _o.data and _o.data.materials: _o.data.materials[0] = DAYGLASS
WOOD_M = mat_pbr('brown_planks_03', uv_scale=1.0)
for _o in S.objects:
    if _o.name.startswith('win_shut') or _o.name.startswith('door'):
        if _o.data and _o.data.materials: _o.data.materials[0] = WOOD_M

# visible sun disc + halo (hero / cheer only — toggled per shot)
def _halo_mat():
    m = bpy.data.materials.new('sun_halo'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (-0.5, -0.5, 0.0)
    mp.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
    nt.links.new(gr.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], b.inputs['Alpha'])
    b.inputs['Emission Color'].default_value = hexc('#ff9a3c')
    b.inputs['Emission Strength'].default_value = 1.6
    b.inputs['Base Color'].default_value = hexc('#ff9a3c')
    b.inputs['Roughness'].default_value = 1.0
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
SUN_DISC_G = grp('sun_disc', (-6, 4.5, -60), parent=ST)
obj('disc_core', g_circle(1.7, 48), mat_emit('#ffb347', 6.0), (0, 0, 0), parent=SUN_DISC_G, ink=0, shadow=False)
obj('disc_halo', g_circle(6.0, 48), _halo_mat(), (0, 0, 0), parent=SUN_DISC_G, ink=0, shadow=False)
SUN_DISC_G.hide_render = True

# lamp point lights (evening only — warm pools of light, no shadows for cost)
LAMP_LIGHTS = []
for _lx, _lz in ((-6, -3), (6, -3), (-6, -4), (6, -4)):
    _ld = bpy.data.lights.new('lamp_pt', 'POINT')
    _ld.energy = 30; _ld.color = (1.0, 0.78, 0.5); _ld.shadow_soft_size = 0.4
    try: _ld.use_shadow = False
    except Exception: pass
    try: _ld.cutoff_distance = 8.0
    except Exception: pass
    _lo = bpy.data.objects.new('lamp_pt', _ld); S.collection.objects.link(_lo)
    _lo.parent = ST; _lo.location = (_lx, 2.4, _lz)
    LAMP_LIGHTS.append(_lo)

# rim / back light (separates subjects from background — studio standard)
rim = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'SUN'))
S.collection.objects.link(rim)
rim.data.energy = 1.2; rim.data.color = (0.72, 0.83, 1.0); rim.data.angle = 0.35
try: rim.data.use_shadow = False
except Exception: pass

# Per-shot studio rig. Targets (REF measured, COMPARE.md): overall warmth +0.094,
# sat 0.455, val 0.601, blue 0.428; A +0.038 / B +0.128 / C +0.108.
# The REF secret: warm key + COOL fill/sky in the same frame (temperature contrast),
# not one uniform warm grade. Val was low (0.545) and blue missing (0.339) — the dim
# cool fill + lower HDRI + higher exposure fix both.
SHOT_RIG = {
    'hook': dict(hdri='day', hstr=0.55, hrot=0,
                 sun=(52, 0, -40), sene=4.2, scol=(1.0, 0.96, 0.88), sang=0.06,
                 rim=(35, 0, 140), rene=1.3, rcol=(0.72, 0.83, 1.0),
                 fene=70, fcol=(0.80, 0.87, 1.0), expo=0.62, disc=False, lamps=False),
    'wide': dict(hdri='day', hstr=0.55, hrot=0,
                 sun=(52, 0, -40), sene=4.2, scol=(1.0, 0.96, 0.88), sang=0.06,
                 rim=(35, 0, 140), rene=1.3, rcol=(0.72, 0.83, 1.0),
                 fene=85, fcol=(0.80, 0.87, 1.0), expo=0.62, disc=False, lamps=False),
    'heat': dict(hdri='day', hstr=0.45, hrot=0,
                 sun=(26, 0, 35), sene=3.4, scol=(1.0, 0.78, 0.45), sang=0.12,
                 rim=(30, 0, 150), rene=1.1, rcol=(1.0, 0.80, 0.55),
                 fene=55, fcol=(0.78, 0.85, 1.0), expo=0.55, disc=False, lamps=False),
    'hero': dict(hdri='sunset', hstr=0.9, hrot=180,
                 sun=(68, 0, -12), sene=2.8, scol=(1.0, 0.62, 0.30), sang=0.25,
                 rim=(55, 0, 160), rene=1.8, rcol=(1.0, 0.68, 0.38),
                 fene=45, fcol=(0.62, 0.70, 1.0), expo=0.50, disc=True, lamps=True),
    'cheer': dict(hdri='sunset', hstr=0.9, hrot=180,
                  sun=(68, 0, -12), sene=3.0, scol=(1.0, 0.65, 0.34), sang=0.25,
                  rim=(55, 0, 160), rene=1.8, rcol=(1.0, 0.68, 0.38),
                  fene=55, fcol=(0.65, 0.72, 1.0), expo=0.55, disc=True, lamps=True),
}

def apply_shot_light(sid):
    R = SHOT_RIG.get(sid, SHOT_RIG['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if R['hdri'] in HDRI_NODES:
        nt.links.new(HDRI_NODES[R['hdri']].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = R['hstr']
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(R['hrot']))
    sun.rotation_euler = (math.radians(R['sun'][0]), 0, math.radians(R['sun'][1]))
    sun.data.energy = R['sene']; sun.data.color = R['scol']; sun.data.angle = R['sang']
    rim.rotation_euler = (math.radians(R['rim'][0]), 0, math.radians(R['rim'][1]))
    rim.data.energy = R['rene']; rim.data.color = R['rcol']
    fill.data.energy = R['fene']; fill.data.color = R['fcol']
    try: fill.data.size = 8.0
    except Exception: pass
    S.view_settings.exposure = R['expo']
    SUN_DISC_G.hide_render = not R['disc']
    for _ll in LAMP_LIGHTS: _ll.hide_render = not R['lamps']
    _gm = NIGHTGLASS if sid in ('hero', 'cheer') else DAYGLASS
    for _o in WIN_GLASS_OBJS:
        if _o.data and _o.data.materials: _o.data.materials[0] = _gm

# ---- counts ----
try:
    _notes = os.path.join(os.path.dirname(ASSETS), 'notes')
    os.makedirs(_notes, exist_ok=True)
    with open(os.path.join(_notes, 'density_counts.json'), 'w') as _f:
        _json.dump({'counts': COUNTS, 'total': sum(COUNTS.values())}, _f, indent=1)
except Exception as _e:
    print('WARN density counts write failed:', _e)
print('DENSITY total objects added:', sum(COUNTS.values()))
for _k in sorted(COUNTS): print('DENSITY ', _k, COUNTS[_k])
