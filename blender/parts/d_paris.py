# Set Plaza Setup
SETS = {}
SET_X = {}
SET_LOOK = {}
SET_X['plaza'] = 0
ST = grp('set_plaza', (0, 0, 0))
SETS['plaza'] = ST
SET_LOOK['plaza'] = ('#c9b8b0', 0.5, 2.2, (1.0, 0.94, 0.85))

# Image Material Helper
def mat_img(path, emit=0.25):
    m = bpy.data.materials.new(name='mat_img')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage')
    if os.path.exists(path):
        tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = emit
    return m

# Ground Elements
obj('plaza_ground', g_plane(80, 80), mat_pbr('cobblestone_01', uv_scale=24.0), (0, 0, 0), (-P2, 0, 0), ST, ink=0)
obj('dirt', g_plane(14, 10), mat_pbr('park_dirt', uv_scale=6.0), (0.5, 0.02, 3.5), (-P2, 0, 0), ST, ink=0)
obj('grass_1', g_plane(20, 12), mat_pbr('grass_ground', uv_scale=6.0), (-16, 0.01, 6), (-P2, 0, 0), ST, ink=0)
obj('grass_2', g_plane(20, 12), mat_pbr('grass_ground', uv_scale=6.0), (16, 0.01, -2), (-P2, 0, 0), ST, ink=0)
obj('pavement', g_plane(30, 3), mat_pbr('stone_tiles', uv_scale=8.0), (0, 0.015, -8.5), (-P2, 0, 0), ST, ink=0)

# Building Helper
PLASTER = ['white_plaster_rough_01', 'yellow_plaster', 'grey_plaster', 'brick_wall_02', 'yellow_plaster', 'white_plaster_rough_01']

def building(parent, x, z, w, h, rot_y, plaster, has_balcony=False):
    bg = grp('bldg', (x, 0, z), rot=(0, rot_y, 0), parent=parent)
    obj('facade_wall', g_box(w, h, 3.0), mat_pbr(plaster, uv_scale=2.0), (0, h / 2, 0), parent=bg, ink=0)
    obj('facade_base', g_box(w, 1.2, 0.15), mat_pbr('stone_tiles', uv_scale=2.0), (0, 0.6, 1.55), parent=bg, ink=0)
    obj('door', g_box(0.9, 1.8, 0.1), mat_toon('#5a3420', 0.7), (-w / 4, 0.9, 1.53), parent=bg, ink=0)
    for floor in [1, 2]:
        y = 1.9 + floor * 1.9
        if y < h - 0.8:
            for wx in (-w / 4, w / 4):
                obj('win_frame', g_box(0.8, 1.0, 0.1), mat_toon('#3a2e26', 0.7), (wx, y, 1.52), parent=bg, ink=0)
                obj('win_glass', g_box(0.6, 0.8, 0.05), mat_toon('#ffe9a8', 0.3, 0.3, '#ffe9a8', 0.5), (wx, y, 1.56), parent=bg, ink=0)
                obj('win_shut_l', g_box(0.25, 0.9, 0.04), mat_toon('#2e4a3a', 0.8), (wx - 0.55, y, 1.53), parent=bg, ink=0)
                obj('win_shut_r', g_box(0.25, 0.9, 0.04), mat_toon('#2e4a3a', 0.8), (wx + 0.55, y, 1.53), parent=bg, ink=0)
    obj('roof', g_box(w + 0.4, 0.25, 3.4), mat_pbr('clay_roof_tiles', uv_scale=2.0), (0, h + 0.35, 0), (0.5, 0, 0), parent=bg, ink=0)
    obj('chim1', g_box(0.35, 0.9, 0.35), mat_pbr('brick_wall_02', uv_scale=1.0), (-1.0, h + 0.9, -0.5), parent=bg, ink=0)
    obj('chim2', g_box(0.35, 0.9, 0.35), mat_pbr('brick_wall_02', uv_scale=1.0), (1.0, h + 0.9, 0.5), parent=bg, ink=0)
    if has_balcony:
        obj('balc', g_box(1.6, 0.12, 0.6), mat_toon('#3a2e26', 0.8), (w / 4, 2.9, 1.7), parent=bg, ink=0)
        obj('balc_post1', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4 - 0.7, 3.3, 1.95), parent=bg, ink=0)
        obj('balc_post2', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4, 3.3, 1.95), parent=bg, ink=0)
        obj('balc_post3', g_box(0.04, 0.7, 0.04), mat_toon('#3a2e26', 0.8), (w / 4 + 0.7, 3.3, 1.95), parent=bg, ink=0)
    return bg

# Row Facades
b_xs = [-11, -7, -3, 1.5, 6, 10.5]
b_ws = [4.2, 3.8, 4.0, 4.4, 3.9, 4.1]
b_hs = [5.2, 6.4, 4.8, 7.0, 5.6, 6.1]
for i in range(6):
    balc = (i == 1 or i == 4)
    building(ST, b_xs[i], -13, b_ws[i], b_hs[i], 0, PLASTER[i % 6], balc)

# Side Facades
building(ST, -14, -2, 4.2, 5.5, P2, PLASTER[2])
building(ST, 14, -2, 4.2, 5.5, -P2, PLASTER[3])

# Signs
SIGN_DIR = os.path.join(ASSETS, 'signs')
sign15 = obj('sign15', g_plane(3.2, 0.8), mat_img(os.path.join(SIGN_DIR, 'sign_15cm.png'), 0.35), (0, 3.2, -4.35), (0, 0, 0), ST, ink=0)
sign1889 = obj('sign1889', g_plane(1.4, 0.7), mat_img(os.path.join(SIGN_DIR, 'sign_1889.png'), 0.3), (3.9, 1.0, -2.0), (0, -0.3, 0), ST, ink=0)
obj('sign1889_leg1', g_cyl(0.03, 0.03, 0.8, 6), mat_toon('#2c2a33', 0.6), (3.4, 0.4, -2.0), parent=ST, ink=0)
obj('sign1889_leg2', g_cyl(0.03, 0.03, 0.8, 6), mat_toon('#2c2a33', 0.6), (4.4, 0.4, -2.0), parent=ST, ink=0)
obj('paris_post', g_cyl(0.04, 0.04, 2.2, 8), mat_toon('#2c2a33', 0.6), (4.6, 1.1, 1.0), parent=ST, ink=0)
signparis = obj('signparis', g_plane(1.1, 0.55), mat_img(os.path.join(SIGN_DIR, 'sign_paris.png'), 0.3), (4.6, 2.3, 1.0), (0, 0, 0), ST, ink=0)

# Thermometer
THERMO = grp('thermo', (-1.7, 0, 1.6), parent=ST)
obj('thermo_body', g_box(0.4, 2.2, 0.18), mat_toon('#f2ede4', 0.5), (0, 1.1, 0), parent=THERMO, ink=0)
THERMO_FILL_G = grp('thermo_fill_g', (0, 0.15, 0.1), parent=THERMO)
obj('thermo_fill', g_box(0.16, 1.7, 0.06), mat_toon('#d9433a', 0.4), (0, 0.85, 0), parent=THERMO_FILL_G, ink=0)
obj('thermo_bulb', g_sphere(0.16), mat_toon('#d9433a', 0.4), (0, 0.12, 0.1), parent=THERMO, ink=0, smooth=True)
for k in range(6):
    obj('thermo_tick', g_box(0.1, 0.03, 0.02), mat_toon('#2c2a33', 0.6), (0.12, 0.4 + k * 0.28, 0.1), parent=THERMO, ink=0)

# Globals
BIRDS = []
CLOUDS = []

# Tower Placement
TP = grp('tower_pos', (0, 0, -6), parent=ST)
build_tower(TP)
# Props
PROPS = [
    ('Barrel_01', (-4.5, 0, -1), (0, 0, 0), 1.0),
    ('Barrel_02', (-4.9, 0, -0.2), (0, 0.7, 0), 1.0),
    ('wine_barrel_01', (4.8, 0, -1.5), (0, 0.4, 0), 1.0),
    ('barrel_03', (5.3, 0, -0.6), (0, 0, 0), 1.0),
    ('wooden_crate_01', (-5.5, 0, 1.5), (0, 0.3, 0), 1.0),
    ('wooden_crate_02', (-5.5, 0.55, 1.5), (0, 0.9, 0), 0.9),
    ('old_military_crate', (5.8, 0, 1.2), (0, 0.2, 0), 1.0),
    ('wooden_crate_01', (3.5, 0, -3.5), (0, 0.5, 0), 1.0),
    ('street_lamp_01', (-6, 0, -3), (0, 0, 0), 1.0),
    ('street_lamp_01', (6, 0, -3), (0, 0, 0), 1.0),
    ('street_lamp_02', (-6, 0, -4), (0, 0, 0), 1.0),
    ('street_lamp_02', (6, 0, -4), (0, 0, 0), 1.0),
    ('painted_wooden_bench', (-3.5, 0, 5.5), (0, 0.4, 0), 1.0),
    ('painted_wooden_bench', (3.8, 0, 5.2), (0, -0.3, 0), 1.0),
    ('painted_wooden_bench', (-7, 0, -6), (0, 1.2, 0), 1.0),
    ('shrub_01', (-7.5, 0, -8), (0, 0, 0), 1.0),
    ('shrub_02', (7.5, 0, -8.5), (0, 0, 0), 1.0),
    ('shrub_02', (-8.5, 0, 5.0), (0, 0, 0), 1.0),
    ('rock_07', (-8, 0, 4), (0, 0, 0), 1.0),
    ('boulder_01', (8.5, 0, 5), (0, 0, 0), 1.0),
    ('hand_truck', (-3.2, 0, -2.5), (0, 0.8, 0), 1.0),
    ('wooden_ladder', (2.6, 0, -3.4), (0.35, 0, 0.15), 1.0),
    ('metal_toolbox', (-2.8, 0, -1.8), (0, 0, 0), 1.0),
    ('vintage_suitcase', (3.2, 0, 0.5), (0, 0.6, 0), 1.0),
    ('wicker_basket_01', (-1.5, 0, 5.8), (0, 0, 0), 1.0),
    ('planter_box_01', (2.8, 0, 5.6), (0, 0, 0), 1.0),
    ('planter_box_01', (-4.2, 0, 5.9), (0, 0.3, 0), 1.0),
    ('potted_plant_02', (5.5, 0, 4.8), (0, 0, 0), 1.0),
    ('potted_plant_02', (-5.8, 0, 4.6), (0, 0, 0), 1.0),
    ('old_tyre', (6.5, 0, -2.8), (0, 0, 0), 1.0),
    ('wooden_bucket_01', (1.8, 0, 1.2), (0, 0, 0), 1.0),
    ('concrete_road_barrier', (-8.5, 0, 6.5), (0, 0, 0), 1.0),
    ('concrete_road_barrier', (8.5, 0, 6.5), (0, 0, 0), 1.0),
    ('grass_medium_01', (-6, 0, 7.5), (0, 0, 0), 1.0),
    ('grass_medium_01', (6.5, 0, 7.0), (0, 0, 0), 1.0),
    ('grass_medium_01', (-10, 0, -3), (0, 0, 0), 1.0),
    ('measuring_tape_01', (-5.5, 1.12, 1.5), (0, 0, 0), 0.5),
]
for slug, loc, rot, sc in PROPS:
    import_glb(slug, ST, loc=loc, rot=rot, scale=sc)

# Procedural trees (Poly Haven photogrammetry trees are 7M polys each — unusable;
# these read the same at plaza distance for ~2k tris)
def build_tree(parent, x, z, h=4.5, seed=0):
    rnd = random.Random(seed)
    g = grp('tree', (x, 0, z), parent=parent)
    trunk_h = h * 0.45
    obj('trunk', g_cyl(0.10, 0.16, trunk_h, 8), mat_toon('#6a4428', 0.9), (0, trunk_h / 2, 0), parent=g, ink=0)
    leaf = mat_pbr('grass_ground', uv_scale=2.0)
    for i in range(4):
        r = h * (0.28 - i * 0.02)
        a = rnd.uniform(0, 6.28)
        rr = rnd.uniform(0, h * 0.12)
        cx, cy, cz = math.cos(a) * rr, trunk_h + h * 0.18 + i * h * 0.10, math.sin(a) * rr
        obj('leaf', g_sphere(r, 12, 8), leaf, (cx, cy, cz), parent=g, ink=0, smooth=True)
    return g

build_tree(ST, -9, -6, 5.0, 1)
build_tree(ST, 9.5, -7, 5.5, 2)
build_tree(ST, -11, 2, 4.2, 3)
build_tree(ST, 11, 3, 4.6, 4)
build_tree(ST, -12, -9, 5.8, 5)

# Birds
BIRD_MAT = mat_toon('#2c2a33', 0.7)
for i in range(5):
    g = grp('bird', (-16, 9 + i * 0.7, -14 - i * 1.5), parent=ST)
    wl = obj('wing_l', g_plane(0.35, 0.12), BIRD_MAT, (-0.18, 0, 0), (0, 0, 0.4), parent=g, ink=0, shadow=False)
    wr = obj('wing_r', g_plane(0.35, 0.12), BIRD_MAT, (0.18, 0, 0), (0, 0, -0.4), parent=g, ink=0, shadow=False)
    BIRDS.append({'g': g, 'wl': wl, 'wr': wr, 'ph': i * 1.3, 'y': 9 + i * 0.7, 'z': -14 - i * 1.5, 'sp': 0.045 + i * 0.006})

# Clouds
CLOUD_MAT = mat_toon('#ffffff', 0.95)
for i in range(4):
    g = grp('cloud', (-14 + i * 7, 13 + (i % 3), -24), parent=ST)
    obj('puff1', g_sphere(1.0, 12, 8), CLOUD_MAT, (0, 0, 0), parent=g, ink=0, smooth=True, shadow=False)
    obj('puff2', g_sphere(0.7, 12, 8), CLOUD_MAT, (0.9, 0.15, 0), parent=g, ink=0, smooth=True, shadow=False)
    obj('puff3', g_sphere(0.55, 12, 8), CLOUD_MAT, (-0.85, 0.1, 0), parent=g, ink=0, smooth=True, shadow=False)
    CLOUDS.append({'g': g, 'x0': -14 + i * 7, 'y': 13 + (i % 3), 'z': -24, 'sp': 0.008 + i * 0.002})

# HDRI and Lighting
import glob as _glob2

def _hdri_path(slug):
    hits = sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*2k.hdr'))) or sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*1k.hdr'))) or sorted(_glob2.glob(os.path.join(ASSETS, 'hdris', slug + '*.hdr')))
    return hits[0] if hits else None

HDRI_NODES = {}
for key, slug in [('day', 'kloppenheim_06_puresky'), ('sunset', 'belfast_sunset_puresky')]:
    p = _hdri_path(slug)
    if p:
        img = bpy.data.images.load(p, check_existing=True)
        img.colorspace_settings.name = 'Linear Rec.709'
        t = W.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = img
        HDRI_NODES[key] = t
# One mapping node shared by both HDRIs so the sky can be rotated per shot
MAP_NODE = W.node_tree.nodes.new('ShaderNodeMapping')
MAP_NODE.inputs['Rotation'].default_value = (0, 0, 0)
TC_NODE = W.node_tree.nodes.new('ShaderNodeTexCoord')
W.node_tree.links.new(TC_NODE.outputs['Generated'], MAP_NODE.inputs['Vector'])
for _t in HDRI_NODES.values():
    W.node_tree.links.new(MAP_NODE.outputs['Vector'], _t.inputs['Vector'])

SHOT_LIGHT = {
    'hook': ('day', (38, -35), 3.0, (1.0, 0.93, 0.82), 1.0, 350, 0),
    'wide': ('day', (38, -35), 3.0, (1.0, 0.93, 0.82), 1.0, 350, 0),
    'heat': ('day', (75, 20), 2.6, (1.0, 0.82, 0.55), 0.9, 250, 0),
    'hero': ('sunset', (82, 5), 2.4, (1.0, 0.70, 0.42), 1.1, 180, 180),
    'cheer': ('sunset', (82, 5), 2.4, (1.0, 0.70, 0.42), 1.1, 180, 180),
}

def apply_shot_light(sid):
    hdri_key, sunrot, sun_e, sun_col, hdri_s, fill_e, hdri_rot = SHOT_LIGHT.get(sid, SHOT_LIGHT['hook'])
    nt = W.node_tree
    bgn = nt.nodes['Background']
    for ln in list(bgn.inputs['Color'].links):
        nt.links.remove(ln)
    if hdri_key in HDRI_NODES:
        nt.links.new(HDRI_NODES[hdri_key].outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = hdri_s
    hdri_rot = float(os.environ.get('OWNKIT_HDRI_ROT', hdri_rot))
    MAP_NODE.inputs['Rotation'].default_value = (0, 0, math.radians(hdri_rot))
    sun.rotation_euler = (math.radians(sunrot[0]), 0, math.radians(sunrot[1]))
    sun.data.energy = sun_e
    sun.data.color = sun_col
    fill.data.energy = fill_e

# Animation
def animate_sets(f, setname, grow=0.0):
    if TOWER_GROUP is not None:
        TOWER_GROUP.scale = (1.0, 1.0 + 0.05 * grow, 1.0)
    THERMO_FILL_G.scale = (1.0, 0.15 + 0.85 * grow, 1.0)
    if FLAG is not None:
        FLAG.rotation_euler = (0, 0, math.sin(f * 0.18) * 0.18)
    for b in BIRDS:
        x = -16 + ((f * b['sp'] + b['ph']) % 34)
        b['g'].location = (x, b['y'], b['z'])
        flap = math.sin(f * 0.6 + b['ph']) * 0.5
        b['wl'].rotation_euler = (0, 0, 0.4 + flap)
        b['wr'].rotation_euler = (0, 0, -0.4 - flap)
    for c in CLOUDS:
        c['g'].location = (c['x0'] + f * c['sp'], c['y'], c['z'])

# Raytracing Settings
try:
    S.eevee.use_raytracing = (os.environ.get('OWNKIT_RAY', '0') == '1')
except Exception:
    pass
