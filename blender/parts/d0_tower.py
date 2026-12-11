# Materials
IRON = mat_pbr('rusty_painted_metal', uv_scale=2.0, metallic=0.75, rough_mul=0.9)
STONE = mat_pbr('stone_tiles', uv_scale=3.0, metallic=0.0, rough_mul=1.0)

# Beam helper
def beam(p1, p2, t, mat, parent, name='beam'):
    p1, p2 = Vector(p1), Vector(p2)
    v = p2 - p1
    L = v.length
    if L < 1e-5:
        return None
    d = v.normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    mid = (p1 + p2) * 0.5
    bm = g_box(t, L, t)
    return obj(name, bm, [mat], loc=mid, rot=q.to_euler('ZYX'), parent=parent, ink=0)

# Tower profile
def leg_hw(u):
    return 3.03 + (1.45 - 3.03) * (u * u * (3.0 - 2.0 * u))

# Legs builder
def build_legs(parent):
    signs = [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)]
    for sx, sz in signs:
        levels = []
        for i in range(5):
            u = i / 4.0
            hw = leg_hw(u)
            cx = sx * hw
            cy = u * 2.77
            cz = sz * hw
            s = 0.75 - 0.35 * u
            hs = s * 0.5
            levels.append([
                Vector((cx - hs, cy, cz - hs)),
                Vector((cx + hs, cy, cz - hs)),
                Vector((cx + hs, cy, cz + hs)),
                Vector((cx - hs, cy, cz + hs))
            ])
        for lvl in range(5):
            for k in range(4):
                beam(levels[lvl][k], levels[lvl][(k + 1) % 4], 0.07, IRON, parent, 'leg_ring')
        for seg in range(4):
            l0 = levels[seg]
            l1 = levels[seg + 1]
            for k in range(4):
                beam(l0[k], l1[k], 0.09, IRON, parent, 'leg_post')
                kn = (k + 1) % 4
                if seg % 2 == 0:
                    beam(l0[k], l1[kn], 0.07, IRON, parent, 'leg_brace')
                else:
                    beam(l0[kn], l1[k], 0.07, IRON, parent, 'leg_brace')

# Arches builder
def build_arches(parent):
    hw = leg_hw(0.0)
    base_corners = [
        Vector((hw, 0.0, hw)),
        Vector((-hw, 0.0, hw)),
        Vector((-hw, 0.0, -hw)),
        Vector((hw, 0.0, -hw))
    ]
    up = Vector((0.0, 1.35, 0.0))
    for i in range(4):
        pa = base_corners[i]
        pb = base_corners[(i + 1) % 4]
        mid = (pa + pb) * 0.5
        span = (pb - pa) * 0.5
        pts = []
        for j in range(9):
            theta = math.pi * j / 8.0
            pt = mid - span * math.cos(theta) + up * math.sin(theta)
            pts.append(pt)
        bm = g_tube(pts, 0.28, 12)
        obj('arch', bm, [IRON], parent=parent)

# Footings builder
def build_footings(parent):
    hw = leg_hw(0.0)
    signs = [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)]
    for sx, sz in signs:
        bm = g_box(1.0, 0.35, 1.0)
        loc = Vector((sx * hw, 0.17, sz * hw))
        obj('footing', bm, [STONE], loc=loc, parent=parent)
TOWER_GROUP = None
FLAG = None

DECK = mat_toon('#4a382a', 0.85)
RED = mat_toon('#d9433a', 0.6)
KIOSK = mat_toon('#7a5a3a', 0.8)

def platform(parent, y, hw):
    w = 2*hw + 0.3
    slab = obj('slab', g_box(w, 0.22, w), [DECK], loc=(0, y - 0.11, 0), parent=parent, ink=0)
    hw_off = hw + 0.15
    c = [(hw_off, y, hw_off), (-hw_off, y, hw_off), (-hw_off, y, -hw_off), (hw_off, y, -hw_off)]
    for i in range(4):
        beam(c[i], c[(i+1)%4], 0.08, IRON, parent, 'edge')
    ct = [(hw_off, y+0.55, hw_off), (-hw_off, y+0.55, hw_off), (-hw_off, y+0.55, -hw_off), (hw_off, y+0.55, -hw_off)]
    for i in range(4):
        beam(ct[i], ct[(i+1)%4], 0.04, IRON, parent, 'top_rail')
    for i in range(4):
        beam(c[i], (c[i][0], y+0.55, c[i][2]), 0.04, IRON, parent, 'post_c')
    m = [(0, y, hw_off), (0, y, -hw_off), (-hw_off, y, 0), (hw_off, y, 0)]
    for i in range(4):
        beam(m[i], (m[i][0], y+0.55, m[i][2]), 0.04, IRON, parent, 'post_m')

def build_platforms(parent):
    platform(parent, 2.77, 1.45)
    platform(parent, 5.58, 0.85)
    platform(parent, 13.38, 0.45)
    k1 = obj('kiosk1', g_box(0.5, 0.4, 0.5), [KIOSK], loc=(0.8, 2.97, 0.8), parent=parent, ink=0)
    k2 = obj('kiosk2', g_box(0.5, 0.4, 0.5), [KIOSK], loc=(-0.8, 2.97, -0.8), parent=parent, ink=0)

def build_mid(parent):
    p1_c = [(1.45, 2.77, 1.45), (1.45, 2.77, -1.45), (-1.45, 2.77, 1.45), (-1.45, 2.77, -1.45)]
    p2_c = [(0.85, 5.58, 0.85), (0.85, 5.58, -0.85), (-0.85, 5.58, 0.85), (-0.85, 5.58, -0.85)]
    for i in range(4):
        beam(p1_c[i], p2_c[i], 0.12, IRON, parent, 'mid_post')
    levels = []
    for u in [0, 0.5, 1]:
        h = 2.77 + (5.58 - 2.77) * u
        hw = 1.45 - (1.45 - 0.85) * u
        levels.append((h, hw))
        beam((hw, h, -hw), (hw, h, hw), 0.08, IRON, parent, 'ring_xp')
        beam((-hw, h, -hw), (-hw, h, hw), 0.08, IRON, parent, 'ring_xn')
        beam((-hw, h, hw), (hw, h, hw), 0.08, IRON, parent, 'ring_zp')
        beam((-hw, h, -hw), (hw, h, -hw), 0.08, IRON, parent, 'ring_zn')
    for seg in range(2):
        h0, hw0 = levels[seg]
        h1, hw1 = levels[seg + 1]
        c0 = [(hw0, h0, hw0), (-hw0, h0, hw0), (-hw0, h0, -hw0), (hw0, h0, -hw0)]
        c1 = [(hw1, h1, hw1), (-hw1, h1, hw1), (-hw1, h1, -hw1), (hw1, h1, -hw1)]
        for j in range(4):
            if seg % 2 == 0:
                beam(c0[j], c1[(j + 1) % 4], 0.07, IRON, parent, 'mdiag')
            else:
                beam(c0[(j + 1) % 4], c1[j], 0.07, IRON, parent, 'mdiag')

def build_upper(parent):
    p2_c = [(0.85, 5.58, 0.85), (0.85, 5.58, -0.85), (-0.85, 5.58, 0.85), (-0.85, 5.58, -0.85)]
    p3_c = [(0.30, 13.38, 0.30), (0.30, 13.38, -0.30), (-0.30, 13.38, 0.30), (-0.30, 13.38, -0.30)]
    for i in range(4):
        beam(p2_c[i], p3_c[i], 0.10, IRON, parent, 'upper_post')
    levels = []
    for i in range(6):
        u = i / 5.0
        h = 5.58 + (13.38 - 5.58) * u
        hw = 0.85 - (0.85 - 0.30) * u
        levels.append((h, hw))
        beam((hw, h, -hw), (hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, -hw), (-hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, hw), (hw, h, hw), 0.07, IRON, parent, 'ring')
        beam((-hw, h, -hw), (hw, h, -hw), 0.07, IRON, parent, 'ring')
    for seg in range(5):
        h0, hw0 = levels[seg]
        h1, hw1 = levels[seg + 1]
        c0 = [(hw0, h0, hw0), (-hw0, h0, hw0), (-hw0, h0, -hw0), (hw0, h0, -hw0)]
        c1 = [(hw1, h1, hw1), (-hw1, h1, hw1), (-hw1, h1, -hw1), (hw1, h1, -hw1)]
        for j in range(4):
            if seg % 2 == 0:
                beam(c0[j], c1[(j + 1) % 4], 0.06, IRON, parent, 'udiag')
            else:
                beam(c0[(j + 1) % 4], c1[j], 0.06, IRON, parent, 'udiag')

def build_spire(parent):
    global FLAG
    sp_corners = [(0.30, 13.38, 0.30), (0.30, 13.38, -0.30), (-0.30, 13.38, 0.30), (-0.30, 13.38, -0.30)]
    sp_top = (0, 14.6, 0)
    for c in sp_corners:
        beam(c, sp_top, 0.08, IRON, parent, 'spire_beam')
    obj('antenna', g_cyl(0.02, 0.05, 1.4, 8), [IRON], loc=(0, 15.3, 0), parent=parent, ink=0)
    obj('tip', g_sphere(0.06), [IRON], loc=(0, 16.0, 0), parent=parent, ink=0)
    obj('flagpole', g_cyl(0.02, 0.02, 1.0, 6), [IRON], loc=(0.18, 15.1, 0), parent=parent, ink=0)
    FLAG = obj('flag', g_plane(0.9, 0.55), [RED], loc=(0.63, 15.35, 0), parent=parent, ink=0)

def build_tower(parent):
    global TOWER_GROUP, FLAG
    TOWER = grp('tower', (0,0,0), parent=parent)
    TOWER_GROUP = TOWER
    build_footings(TOWER)
    build_legs(TOWER)
    build_arches(TOWER)
    build_platforms(TOWER)
    build_mid(TOWER)
    build_upper(TOWER)
    build_spire(TOWER)
    return TOWER
