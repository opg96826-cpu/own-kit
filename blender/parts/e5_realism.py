# Own-kit part e5: V5 FIX ROUND (Dec 11, user order: "Can you push it to 9?").
# Runs after e4_realism (PHYS_RIG, apply_shot_light v4, LEAF_M, plane trees,
# IRON v4, HDRI_NODES, MAP_NODE, mullions, cobble_fg exist) and before
# e_cards_cam / f_drive.
#
# V4 VERDICT (GitHub run 48822662223, 15 frames viewed, REF-only ~6.6/10):
#  character 7, world 5, lighting 7, colour 6, camera 7, captions 8, pacing 6.
#  Measured colour (v4 15 frames): sat 0.208 vs REF 0.455 (HALF), val 0.529 vs
#  0.601, warmth +0.048 vs +0.094; hero sat 0.179 / warmth +0.013 (pale grey
#  sunset); cheer val 0.422 (dark). Saturation is the biggest colour gap.
#
# V5 FIXES (each maps to a v4 gap):
#  1. SUN DISC: ray geometry measured — kiara sun elev 3.6 deg; from the hero
#     camera (y 2.79) the ray hits the tower at ~4.27 m, i.e. ON the mid ring
#     beam (4.17 m), so the disc is split/occluded by the ring at rot 218.
#     FIX: lift hero/cheer cameras +0.7 m (pos AND look, view dir unchanged) so
#     the ray clears the ring into open lattice (~4.97 m), AND sweep hrot on
#     GitHub (OWKKT_HROT env; 210/214/218/222) until the disc sits in a lattice
#     gap. Facades block the disc at every other azimuth (ray crosses the
#     facade row at 4.71 m < facade tops 4.8-7 m), so the tower gap is the only
#     opening — rot 200 (x=13%) is behind facades, not tried.
#     PROOF RESULT (runs 48830161297-48830199313): the disc MOVES with hrot as
#     predicted (glow left at 210, centre 218, right gold strip at 222) but NO
#     crisp disc appears at any rotation — only diffuse glow. The 3.6-deg sun
#     is always half-clipped by a facade roof or lattice member; the v4 Cycles
#     sweep measured the disc in an EMPTY sky and never checked occlusion.
#     FIX 2: tilt the HDRI itself (OWKKT_TILT env, MAP_NODE rotation.x) to lift
#     the sun's apparent elevation clear of the roofs (~+12 deg puts it ~15
#     deg up, well above the 4.8-7 m facades). Rotating an HDRI to place the sun
#     is standard practice; the sun stays a real HDRI sun, and the sun lamp is
#     re-aimed to match once the winning tilt sign is proven on a real frame.
#     The horizon tilt this causes is invisible: the horizon is occluded by
#     facades/tower in every hero/cheer frame.
#     PROOF RESULT 2 (runs 48832531791/48832539184): tilt +12 pushes the sun
#     BELOW the horizon (dull grey sky, no glow); tilt -12 LIFTS it — rich
#     golden sky, bright glow behind the upper tower. PROOF RESULT 3 (runs
#     48834058154/48834066638): hrot 210 + tilt -12 puts a CRISP bright
#     sun disc in open sky at upper-left (x~15%, y~28%); hrot 225 + tilt -12
#     also works (upper-right). WINNER BAKED IN BELOW: hrot 210, tilt -12,
#     sun lamp re-aimed to elevation 20 deg to match the visible sun.
#  2. CHEER EXPOSURE: fill 10 -> 26 hero / 32 cheer, cheer exposure 0.1 -> 0.45,
#     sun 2.6 -> 3.0, HDRI strength 1.1 hero / 1.2 cheer, lamp lights 30 -> 60 W
#     with cutoff 12 m. Characters are emissive cards: fill cannot blow them out.
#  3. ARCHES: the 0.28-radius smooth tube is deleted and rebuilt as a real
#     in-plane lattice truss per side: two 0.08 chords (on the curve + 0.35
#     toward the arch interior), cross struts at every sample point, alternating
#     X diagonals, rivet spheres on the outer chord. (v5.1 fix: the first
#     rebuild offset the rails along the FACE NORMAL, so they overlapped from
#     the front camera and still read as one fat band — the separation must be
#     IN the arch plane to read face-on.)
#  4. FACADES: modelled sills under all 18 windows, string courses at floor
#     lines, louvre bars on shutters, fold bars + scalloped valance on awnings,
#     and a SECOND stronger plaster blotch pass (bigger blotches, wider ramp
#     0.62->1.28) + brick facade included.
#  5. GROUND: cobblestone extended into the mid-field (z -1..4, joining the e4
#     foreground plaza), 3 dark damp patches with low roughness, +73 scatter
#     (leaves/pebbles/tufts/bricks) placed ABOVE the new cobble level.
#  6. TREES: +20 bigger leaf cards per built plane tree (outer ellipsoid) +
#     crossed-card canopy clusters (volume without the black-sphere bug), and a
#     generic saturation boost on grass/leaf-tint materials (the grey-silver
#     bush is grass_ground-based: LEAF_GREEN / leaf2 blobs).
#  7. DENSITY: +~120 belonging props — crate stacks, barrel groups, sacks,
#     planters, benches, a hand cart, firewood stacks, 2 laundry lines with
#     coloured cloth (very Paris, adds colour the scene lacks).
#  8. COLOUR: saturation is the gap (0.208 vs 0.455). Generic Hue/Sat boost on
#     plaster/dirt/cobble/stone/brick/roof/grass/bark PBR materials + a
#     per-shot sky saturation node on the HDRI (day 1.2, sunset 1.35) rewired
#     in apply_shot_light (the wrapper re-links env->Background every frame,
#     so the HS node must be re-inserted there, not at build time).
#  IRON IS NOT TOUCHED (v4 rust red-orange is proven; no regression risk).
import math as _m5

R5 = random.Random(20261211)
E5_COUNTS = {}
def _bump5(cat, n=1):
    E5_COUNTS[cat] = E5_COUNTS.get(cat, 0) + n

# ================= 0. HROT / TILT (GitHub sun sweep WINNER baked in) ===============
# Winner (proven on real GitHub EEVEE frames, runs 48834058154/48834066638):
# hrot 210 + tilt -12 = crisp sun disc in open sky, upper-left. Env overrides
# still work for further sweeps; empty env = baked winner.
_HROT_DEF = 210.0
_TILT_DEF = -12.0
_HROT_ENV = os.environ.get('OWKKT_HROT', '').strip()
if _HROT_ENV:
    try:
        _hv = float(_HROT_ENV)
        PHYS_RIG['hero']['hrot'] = _hv
        PHYS_RIG['cheer']['hrot'] = _hv
        print(f'e5: OWKKT_HROT override: hero/cheer hrot={_hv}')
    except Exception as _e:
        print('e5 WARN bad OWKKT_HROT:', _HROT_ENV, _e)
else:
    PHYS_RIG['hero']['hrot'] = _HROT_DEF
    PHYS_RIG['cheer']['hrot'] = _HROT_DEF
_TILT = _TILT_DEF
try:
    _env_tilt = os.environ.get('OWKKT_TILT', '').strip()
    if _env_tilt:
        _TILT = float(_env_tilt)
except Exception as _e:
    print('e5 WARN bad OWKKT_TILT:', _e)
print(f'e5: sunset hrot={PHYS_RIG["hero"]["hrot"]} tilt={_TILT} (winner baked in)')

# ================= 1+2+8b. SUN / CHEER / SKY-SAT: wrap apply_shot_light ===========
_orig5_apply = apply_shot_light
_SKY_HS = {}

def _sky_sat(sid):
    """Insert a Hue/Saturation node between the HDRI env node and Background.
    apply_shot_light re-links env->Background on every frame, so this must run
    per frame (after orig), not once at build time."""
    try:
        bgn = W.node_tree.nodes['Background']
        links = list(bgn.inputs['Color'].links)
        if not links:
            return
        src_node = links[0].from_node
        if src_node.bl_idname == 'ShaderNodeHueSaturation':
            return  # already rewired this frame
        key = 'sunset' if (getattr(src_node, 'image', None) and 'kiara' in src_node.image.name) else 'day'
        hs = _SKY_HS.get(key)
        if hs is None:
            hs = W.node_tree.nodes.new('ShaderNodeHueSaturation')
            hs.name = 'hs_sky_' + key
            hs.inputs['Saturation'].default_value = 1.35 if key == 'sunset' else 1.2
            hs.inputs['Value'].default_value = 1.0
            _SKY_HS[key] = hs
        W.node_tree.links.remove(links[0])
        W.node_tree.links.new(src_node.outputs['Color'], hs.inputs['Color'])
        W.node_tree.links.new(hs.outputs['Color'], bgn.inputs['Color'])
    except Exception as _e:
        print('e5 WARN sky-sat rewire failed:', _e)

def apply_shot_light(sid):
    """e4's rig + v5 cheer lift + sky saturation (last def wins; f_drive calls this)."""
    _orig5_apply(sid)
    if sid == 'hero':
        fill.data.energy = 26.0
        S.view_settings.exposure = 0.0
        sun.data.energy = 3.0
        W.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.1
    elif sid == 'cheer':
        fill.data.energy = 32.0
        S.view_settings.exposure = 0.45
        sun.data.energy = 3.0
        W.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.2
    if sid in ('hero', 'cheer') and _TILT:
        # lift (or lower, sign proven on GitHub) the HDRI sun's apparent
        # elevation; day shots keep rotation (0,0,hrot). Sun lamp re-aimed to
        # match the visible sun: elevation 8 - _TILT (20 deg at tilt -12),
        # i.e. rotation (82 + _TILT, 0, 190), keeping e4's azimuth 100 deg.
        MAP_NODE.inputs['Rotation'].default_value = (
            math.radians(_TILT), 0, math.radians(PHYS_RIG[sid]['hrot']))
        sun.rotation_euler = (math.radians(82 + _TILT), 0, math.radians(190))
    _sky_sat(sid)

# lamp lights: brighter, longer reach (facade bases in hero/cheer)
for _lo in LAMP_LIGHTS:
    try:
        _lo.data.energy = 60.0
        _lo.data.cutoff_distance = 12.0
    except Exception:
        pass
print('e5: cheer/hero lift set (fill 26/32, cheer expo 0.45, sun 3.0, lamps 60W)')

# ================= 1b. CAMERA LIFT: hero/cheer +0.7 m ==============================
# FRAMES (from data/frames.json) is already loaded; f_drive reads it later.
# Raising pos AND look by the same amount keeps the view direction: the sun ray
# at the tower rises 2.79->3.5 camera height => ~4.27->4.97 m at the tower,
# clearing the 4.17 m mid ring into open lattice.
_LIFT = 0.7
_lift_n = 0
for _fr in FRAMES:
    if _fr.get('sid') in ('hero', 'cheer'):
        _fr['cam']['pos'][1] += _LIFT
        _fr['cam']['look'][1] += _LIFT
        _lift_n += 1
print(f'e5: camera lift +{_LIFT} m applied to {_lift_n} hero/cheer frames')

# ================= 3. ARCHES: smooth tube -> lattice girder =======================
# Delete ONLY the d0 tube arches (named exactly 'arch' / 'arch.001' ...).
# e2's 'arch_lintel' / 'arch_diag' braces are separate objects and STAY.
_arch_old = [o for o in list(S.objects)
             if o.parent == TOWER_GROUP and (o.name == 'arch' or o.name.startswith('arch.'))]
for _o in _arch_old:
    try:
        bpy.data.objects.remove(_o, do_unlink=True)
    except Exception:
        pass
print('e5: deleted', len(_arch_old), 'smooth tube arches')

_hw0 = leg_hw(0.0)
_base = [Vector((_hw0, 0.0, _hw0)), Vector((-_hw0, 0.0, _hw0)),
         Vector((-_hw0, 0.0, -_hw0)), Vector((_hw0, 0.0, -_hw0))]
_up = Vector((0.0, 1.35, 0.0))
_arch_n = 0
for _i in range(4):
    _pa = _base[_i]
    _pb = _base[(_i + 1) % 4]
    _mid = (_pa + _pb) * 0.5
    _span = (_pb - _pa) * 0.5
    _out = Vector((_mid.x, 0, _mid.z))
    _out.normalize()
    _pts = []
    for _j in range(9):
        _th = math.pi * _j / 8.0
        _pts.append(_mid - _span * math.cos(_th) + _up * math.sin(_th))
    _outer = [p + _out * 0.18 for p in _pts]
    _inner = [p - _out * 0.18 for p in _pts]
    # IN-PLANE truss (the fix that matters): the two chords must be separated
    # WITHIN the arch plane (toward the arch interior), not along the face
    # normal (toward the camera) — the old offset overlapped from the front and
    # still read as one fat band. Chord 2 = pts shifted 0.35 along the in-plane
    # normal (down at the apex, toward centre at the springings).
    _chord2 = []
    for _j in range(9):
        _tan = (Vector(_pts[min(_j + 1, 8)]) - Vector(_pts[max(_j - 1, 0)])).normalized()
        _nin = _out.cross(_tan)
        if _nin.length < 1e-6:
            _nin = Vector((0, -1, 0))
        _nin.normalize()
        # _out x tangent points DOWN at the apex for the front arch; if it
        # points up, flip it (interior of the arch is always downward here).
        if _nin.y > 0:
            _nin = -_nin
        _chord2.append(Vector(_pts[_j]) + _nin * 0.35)
    # two chords: outer (on the curve) + inner (0.35 toward the interior)
    obj('arch_rail_o', g_tube(_pts, 0.08, 8), [IRON], parent=TOWER_GROUP, ink=0)
    obj('arch_rail_i', g_tube(_chord2, 0.08, 8), [IRON], parent=TOWER_GROUP, ink=0)
    _arch_n += 2
    for _j in range(9):
        # cross strut between the chords at every sample point (in-plane)
        beam(Vector(_pts[_j]), _chord2[_j], 0.06, IRON, TOWER_GROUP, 'arch_strut')
        _arch_n += 1
        # rivet on the outer face of the outer chord
        obj('arch_rivet', g_sphere(0.04, 8, 6), IRON,
            Vector(_pts[_j]) + _out * 0.09, parent=TOWER_GROUP, ink=0,
            share='archrivet', smooth=True)
        _arch_n += 1
    for _j in range(8):
        # alternating X diagonals between the chords (in-plane, visible face-on)
        if _j % 2 == 0:
            beam(Vector(_pts[_j]), _chord2[_j + 1], 0.05, IRON, TOWER_GROUP, 'arch_x')
        else:
            beam(_chord2[_j], Vector(_pts[_j + 1]), 0.05, IRON, TOWER_GROUP, 'arch_x')
        _arch_n += 1
print('e5: lattice arches rebuilt:', _arch_n, 'objects (2 rails + struts + X + rivets per side)')
_bump5('arch_lattice', _arch_n)

# ================= 8a. SATURATION BOOST on world PBR materials ====================
def _boost_sat_any(mat, sat=1.3, val=1.08):
    """Insert Hue/Saturation between whatever feeds Base Color and the BSDF.
    Skips materials whose Base Color is already fed by a HueSaturation node
    (e4-boosted leaf mats) so boosts never stack blindly. IRON excluded by name."""
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    if src.node.bl_idname == 'ShaderNodeHueSaturation':
        return False
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    hs.inputs['Value'].default_value = val
    nt.links.new(src, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    return True

_SAT_RULES = [
    ('plaster', 1.35, 1.08),
    ('park_dirt', 1.3, 1.05),
    ('brown_mud', 1.3, 1.05),
    ('dry_ground', 1.3, 1.05),
    ('cobblestone', 1.25, 1.05),
    ('stone_tiles', 1.25, 1.05),
    ('brick_wall', 1.3, 1.05),
    ('clay_roof', 1.3, 1.05),
    ('grass_ground', 1.45, 1.1),
    ('bark_', 1.2, 1.05),
    ('brown_planks', 1.25, 1.05),
    ('metal_plate', 1.2, 1.05),
]
_sat_n = 0
for _mat in list(bpy.data.materials):
    _nm = _mat.name.lower()
    if 'iron' in _nm or 'rust' in _nm:
        continue  # IRON untouched (v4 rust red-orange is proven)
    for _sub, _s, _v in _SAT_RULES:
        if _sub in _nm:
            if _boost_sat_any(_mat, _s, _v):
                _sat_n += 1
            break
# the e3 dirt noise-mix material carries both slugs in its name
for _mat in list(bpy.data.materials):
    if _mat.name.startswith('ground_park_dirt'):
        if _boost_sat_any(_mat, 1.3, 1.05):
            _sat_n += 1
print('e5: saturation boost on', _sat_n, 'world PBR materials (iron untouched)')

# ================= 4. FACADES: sills, courses, louvres, awnings, blotch ==========
_SILL_M = mat_toon('#3a2e26', 0.7)
_sill_n = 0
for _w in [o for o in list(S.objects) if o.name.startswith('win_glass')]:
    _lx, _ly, _lz = _w.location
    obj('win_sill', g_box(0.95, 0.08, 0.14), _SILL_M,
        (_lx, _ly - 0.52, _lz + 0.02), parent=_w.parent, ink=0, share='winsill')
    _sill_n += 1
print('e5: window sills added on', _sill_n, 'windows')

_COURSE_M = mat_pbr('stone_tiles', uv_scale=1.0)
_course_n = 0
for _i in range(6):
    _x, _w, _h = B_XS[_i], B_WS[_i], B_HS[_i]
    obj('course', g_box(_w + 0.12, 0.1, 0.12), _COURSE_M,
        (_x, 2.85, FRONT_Z + 0.02), parent=ST, ink=0, share='course')
    _course_n += 1
    if _h >= 6.0:
        obj('course2', g_box(_w + 0.12, 0.1, 0.12), _COURSE_M,
            (_x, 4.75, FRONT_Z + 0.02), parent=ST, ink=0, share='course')
        _course_n += 1
print('e5: string courses added:', _course_n)

_louv_n = 0
for _s in [o for o in list(S.objects) if o.name.startswith('win_shut')]:
    _lx, _ly, _lz = _s.location
    for _dy in (-0.22, 0.22):
        obj('shut_bar', g_box(0.25, 0.03, 0.02), _SILL_M,
            (_lx, _ly + _dy, _lz + 0.03), parent=_s.parent, ink=0, share='shutbar')
        _louv_n += 1
print('e5: shutter louvre bars added:', _louv_n)

# awnings: fold bars across the slope + scalloped valance on the front edge
_fold_n = 0
for _f in [o for o in list(S.objects) if o.name.startswith('fawn')]:
    for _dy in (-0.25, 0.0, 0.25):
        obj('awn_fold', g_cyl(0.025, 0.025, 1.3, 6), mat_toon('#24384a', 0.9),
            (0, _dy, 0.03), (0, 0, P2), parent=_f, ink=0, share='awnfold')
        _fold_n += 1
    for _k in range(7):
        obj('awn_scal', g_sphere(0.055, 8, 6), mat_toon('#1d2f42', 0.9),
            (-0.6 + _k * 0.2, -0.46, 0.02), parent=_f, ink=0,
            share='awnscal', smooth=True)
        _fold_n += 1
print('e5: awning folds + scallops added:', _fold_n)

# SECOND plaster blotch pass: bigger blotches, wider contrast ramp (0.62 -> 1.28).
# e4's _add_blotch is still in scope (same concatenated file); call it again with
# stronger params via a local copy (e4's version hardcodes its ramp).
def _add_blotch2(mat, strength=0.6):
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].links:
        return False
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.4, 1.4, 1.4)  # bigger blotches than e4
    nt.links.new(tc.outputs['Generated'], mp.inputs[0])
    nse = nt.nodes.new('ShaderNodeTexNoise')
    nse.inputs['Scale'].default_value = 1.2; nse.inputs['Detail'].default_value = 2.5
    nt.links.new(mp.outputs[0], nse.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (0.62, 0.60, 0.56, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.28, 1.26, 1.20, 1)
    nt.links.new(nse.outputs['Fac'], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = strength
    nt.links.new(src, mx.inputs[1])
    nt.links.new(ramp.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return True

_blotch2_n = 0
for _slug in ('white_plaster_rough_01', 'yellow_plaster', 'grey_plaster',
              'worn_mossy_plasterwall', 'brick_wall_02'):
    if _add_blotch2(mat_pbr(_slug, uv_scale=2.0), 0.6):
        _blotch2_n += 1
print('e5: stronger plaster blotch (2nd pass) on', _blotch2_n, 'materials')
_bump5('facade', _sill_n + _course_n + _louv_n + _fold_n)

# ================= 5. GROUND: cobble the mid-field + damp + scatter ==============
obj('cobble_mid', g_plane(16, 5), mat_pbr('cobblestone_01', uv_scale=10.0),
    (0.5, 0.03, 1.5), (-P2, 0, 0), parent=ST, ink=0)
print('e5: mid-field cobblestone added (16x5m, z -1..4, joins foreground plaza)')
_bump5('ground_cobble', 1)

_DAMP_M = mat_toon('#33291f', 0.55, 0.05)
for _dx, _dz, _sx, _sz, _ry in ((3.5, 1.0, 1.6, 1.0, 0.4),
                                (-4.0, 6.5, 1.9, 1.2, 1.1),
                                (6.0, 3.5, 1.3, 0.9, 2.2)):
    _o = obj('damp', g_circle(1.0, 24), _DAMP_M, (_dx, 0.055, _dz),
             (-P2, 0, _ry), parent=ST, ink=0, share='damp')
    _o.scale = (_sx, _sz, 1.0)
    _bump5('ground_damp', 1)
print('e5: 3 damp patches added (dark, low roughness, where lamps/light justify)')

# scatter ABOVE the new cobble level (e2's leaf/pebble sit at dirt level 0.025)
def _leaf_mid(x, z):
    mi = R5.randrange(len(LEAF_MATS))
    o = obj('leaf', g_plane(0.09, 0.06), LEAF_MATS[mi], (x, 0.045, z),
            (-P2, 0, R5.uniform(0, 6.28)), parent=ST, ink=0, share='leaf%d' % mi)
    o.scale = (R5.uniform(0.7, 1.5), R5.uniform(0.7, 1.5), 1.0)
    _bump5('scatter_leaf')

def _pebble_mid(x, z):
    s = R5.uniform(0.5, 1.4)
    bm = g_sphere(0.09, 8, 6)
    bmesh.ops.scale(bm, vec=(1.0, 0.45, 1.0), verts=bm.verts)
    o = obj('pebble', bm, STONE_M, (x, 0.06, z), (0, R5.uniform(0, 6.28), 0),
            parent=ST, ink=0, share='pebble')
    o.scale = (s, s, s)
    _bump5('scatter_pebble')

for _ in range(40):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not near_actor(_x, _z, 1.2) and not in_tower(_x, _z):
        _leaf_mid(_x, _z)
for _ in range(15):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        _pebble_mid(_x, _z)
for _ in range(10):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        tuft(_x, _z)
        _bump5('scatter_tuft')
for _ in range(8):
    _x, _z = R5.uniform(-6, 7), R5.uniform(-1, 4)
    if not in_tower(_x, _z):
        brick(_x, _z)
        _bump5('scatter_brick')
print('e5: mid-field scatter added (40 leaves, 15 pebbles, 10 tufts, 8 bricks)')

# ================= 6. TREES: denser canopies, crossed clusters ====================
_card5_n = 0
for _g in [o for o in list(S.objects) if o.name.startswith('plane_tree') and o.type == 'EMPTY']:
    for _i in range(20):
        _th = R5.uniform(0, 6.283); _ph = R5.uniform(0, 3.1416)
        _rr = R5.uniform(0.75, 1.15)  # outer ellipsoid: fills the sparse edges
        _px = math.sin(_ph) * math.cos(_th) * 1.7 * _rr
        _py = 5.0 + math.cos(_ph) * 1.05 * _rr
        _pz = math.sin(_ph) * math.sin(_th) * 1.7 * _rr
        _s = R5.uniform(1.0, 1.5)  # bigger than e4's 0.9-1.3
        _o = obj('leafcard3', g_plane(0.55, 0.42), LEAF_M, (_px, _py, _pz),
                 (R5.uniform(0, 6.28), R5.uniform(0, 6.28), R5.uniform(0, 6.28)),
                 parent=_g, ink=0, shadow=True)
        _o.scale = (_s, _s, _s)
        _card5_n += 1
    # crossed-card clusters: real volume, no black-sphere bug (leaf puffs banned)
    for _i in range(4):
        _th = R5.uniform(0, 6.283); _rr = R5.uniform(0.5, 0.9)
        _cx = math.cos(_th) * 1.2 * _rr
        _cy = 5.0 + R5.uniform(-0.6, 0.7)
        _cz = math.sin(_th) * 1.2 * _rr
        _ry = R5.uniform(0, 6.28)
        for _rot in ((_ry, 0, 0), (_ry + P2, 0, 0)):
            _o = obj('leafx', g_plane(0.9, 0.7), LEAF_M, (_cx, _cy, _cz),
                     _rot, parent=_g, ink=0, shadow=True)
            _card5_n += 1
print('e5: +', _card5_n, 'leaf cards / crossed clusters on built plane trees')
_bump5('trees', _card5_n)

# ================= 7. DENSITY: belonging props only ===============================
crate_stack(-9.5, -6.5, 3); crate_stack(9.5, -6.0, 3)
crate_stack(-11.5, 3.0, 2); crate_stack(11.8, 0.5, 2)
barrel_group(-8.0, -5.0, 3); barrel_group(8.2, -7.5, 2)
for _sx, _sz in ((-6.5, -9.4), (6.8, -9.5), (-9.0, -9.7), (9.2, -9.6),
                 (-2.0, -9.8), (2.5, -9.7)):
    sack(_sx, _sz, R5.uniform(0, 6.28))
place('planter_box_01', ST, (-9.8, 0, -9.6), (0, 0.7, 0), 1.0, 'cluster_market')
place('planter_box_01', ST, (9.8, 0, -9.7), (0, 2.2, 0), 1.0, 'cluster_market')
place('planter_box_01', ST, (-12.0, 0, 5.5), (0, 1.1, 0), 1.0, 'cluster_market')
place('potted_plant_02', ST, (-9.5, 0, 6.8), (0, 0.4, 0), 1.0, 'cluster_street')
place('potted_plant_02', ST, (9.6, 0, 6.9), (0, 1.9, 0), 1.0, 'cluster_street')
place('painted_wooden_bench', ST, (-10.5, 0, -5.5), (0, 1.57, 0), 1.0, 'cluster_street')
place('painted_wooden_bench', ST, (10.5, 0, -5.5), (0, -1.57, 0), 1.0, 'cluster_street')
# hand cart: crate bed + 2 wheels + handles (belongs by the market row)
_cart = grp('cart', (8.5, 0, 4.5), (0, 0.6, 0), parent=ST)
obj('cart_bed', g_box(1.1, 0.12, 0.7), mat_pbr('brown_planks_03', uv_scale=1.0),
    (0, 0.55, 0), parent=_cart, ink=0, share='cartbed')
obj('cart_crate', g_box(0.8, 0.5, 0.55), mat_pbr('brown_planks_03', uv_scale=1.0),
    (0, 0.86, 0), parent=_cart, ink=0, share='cartcrate')
for _sx in (-1, 1):
    obj('cart_wheel', g_torus(0.28, 0.06, 24, 8), mat_toon('#1a1418', 0.8),
        (_sx * 0.55, 0.28, 0.1), (0, P2, 0), parent=_cart, ink=0,
        share='cartwheel', smooth=True)
    beam((0, 0.55, 0.35), (_sx * 0.15, 0.15, 1.15), 0.04,
         mat_pbr('brown_planks_03', uv_scale=1.0), _cart, 'cart_handle')
_bump5('cart', 6)
# firewood stacks (2 x 6 logs)
for _fx, _fz in ((-5.2, -9.0), (5.4, -9.2)):
    for _i in range(6):
        _row, _col = divmod(_i, 3)
        obj('log', g_cyl(0.07, 0.07, 1.1, 8),
            mat_pbr('bark_brown_01', uv_scale=1.0),
            (_fx + (_col - 1) * 0.16, 0.08 + _row * 0.15, _fz),
            (0, 0, P2), parent=ST, ink=0, share='log')
        _bump5('firewood', 1)
# laundry lines between facades (colour the scene lacks) + cloth
_CLOTH = [mat_toon(c, 0.85) for c in ('#e8e4da', '#c96a5a', '#7a9cc6', '#e0b04a', '#8aa86a')]
for _x0, _x1 in ((-10.5, -7.5), (6.5, 10.0)):
    _y0 = 4.6
    beam((_x0, _y0, -11.2), (_x1, _y0, -11.2), 0.02, mat_toon('#1c1a18', 0.8), ST, 'washline')
    _bump5('laundry', 1)
    for _k in range(5):
        _cx = _x0 + (_x1 - _x0) * (_k + 0.5) / 5.0
        obj('cloth', g_plane(0.45, 0.55), _CLOTH[(_k + (0 if _x0 < 0 else 2)) % 5],
            (_cx, _y0 - 0.3, -11.2), (R5.uniform(-0.08, 0.08), 0, R5.uniform(-0.1, 0.1)),
            parent=ST, ink=0)  # NO share: each cloth has its own colour material
        _bump5('laundry', 1)
print('e5: density added (crates/barrels/sacks/planters/benches/cart/firewood/laundry)')

# ================= TOTALS ==========================================================
_tot5_tris = 0
_tot5_objs = 0
for _o in S.objects:
    if _o.type == 'MESH' and _o.data:
        try:
            _tot5_tris += len(_o.data.polygons)
            _tot5_objs += 1
        except Exception:
            pass
print(f'e5 DONE: mesh objects={_tot5_objs} total tris={_tot5_tris:,} '
      f'added={sum(E5_COUNTS.values())} {E5_COUNTS}')
sys.stdout.flush()
