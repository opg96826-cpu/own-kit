# Own-kit part e_cards_cam_v25: PUSH TO 9.9 round 2 (user order Dec 13).
# v24 blockers attacked:
#  1. tower toy-red in day -> weathered brown-grey iron (desat+val+
#     tint on IRON, darker clone on braces/arch = lattice depth,
#     metallic down so it stops reading as painted plastic);
#  2. character light integration -> sun-side rim band in card shader
#     (alpha minus offset-alpha), per-shot rim colour/strength,
#     stronger contact shadows;
#  3. foliage cores bright/uniform -> every leaf material desaturated,
#     value + emission cut, deep-core clones cut further;
#  4. fg branch lollipop blobs in wide -> deleted;
#  5. batch sat 0.440 -> corpus 0.457: grade HS lift compensating
#     tower/foliage desat (cheer near-exact, tiny lift only);
#  6. sightline life: pigeons, festoon string lights (sunset glow),
#     extra cafe parasol in hero/cheer sightline.
# No new assets. Character type, 6 shots, push-in, captions, paved
# plaza NO grass, sun disc, AgX, CAFE/HOTEL held.

import math as _m25
R25 = random.Random(20261225)
E25_COUNTS = {}

def _bump25(cat, n=1):
    E25_COUNTS[cat] = E25_COUNTS.get(cat, 0) + n

# ================= 1. TOWER IRON: TOY-RED -> WEATHERED IRON ==========
def _iron25(mat, sat, val, tint):
    """Insert HueSat + multiply tint into a PBR base-colour chain."""
    nt = mat.node_tree
    b = nt.nodes['Principled BSDF']
    src = None
    for lk in list(nt.links):
        if lk.to_node == b and lk.to_socket == b.inputs['Base Color']:
            src = lk.from_socket
            nt.links.remove(lk)
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    hs.inputs['Value'].default_value = val
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1.0
    mix.inputs['Color2'].default_value = tint
    if src is not None:
        nt.links.new(src, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], mix.inputs['Color1'])
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.35
    try:
        b.inputs['Roughness'].default_value = 0.82
    except Exception:
        pass
    return mat

try:
    _iron25(IRON, 0.46, 0.84, (0.88, 0.76, 0.65, 1.0))  # v25.1 proof: too pale lavender
    _IRON_DARK25 = IRON.copy()
    _IRON_DARK25.name = 'iron25_dark'
    # darken the clone's inserted HS value further (braces/arch depth)
    for _n in _IRON_DARK25.node_tree.nodes:
        if _n.bl_idname == 'ShaderNodeHueSaturation':
            _n.inputs['Value'].default_value = 0.60
            _n.inputs['Saturation'].default_value = 0.28
    _dark_n25 = 0
    for _o in S.objects:
        if _o.name.startswith(('leg_brace', 'arch')) and _o.data \
                and hasattr(_o.data, 'materials') and _o.data.materials:
            _o.data.materials[0] = _IRON_DARK25
            _dark_n25 += 1
    print('e25: tower iron weathered, dark braces/arch', _dark_n25)
except Exception as _e:
    print('e25 WARN tower iron failed:', _e)

# ================= 2. FOLIAGE: DEEPER, LESS NEON =====================
_leaf_n25 = 0
for _m in bpy.data.materials:
    if 'leaf' not in _m.name.lower() or not _m.use_nodes:
        continue
    try:
        _deep = ('deep' in _m.name or 'shade' in _m.name)
        for _n in _m.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeHueSaturation':
                _n.inputs['Saturation'].default_value *= 0.70
                _n.inputs['Value'].default_value *= 0.80 if _deep else 0.88
        _b = _m.node_tree.nodes.get('Principled BSDF')
        if _b is not None:
            _b.inputs['Emission Strength'].default_value *= \
                0.40 if _deep else 0.55
        _leaf_n25 += 1
    except Exception as _e:
        print('e25 WARN leaf', _m.name, _e)
print('e25: leaf materials deepened', _leaf_n25)

# ================= 3. REMOVE FG BRANCH LOLLIPOPS =====================
_rm25 = 0
for _o in list(S.objects):
    if _o.name.startswith(('v24_fg_branch', 'v24_fg_leaf')):
        bpy.data.objects.remove(_o, do_unlink=True)
        _rm25 += 1
print('e25: fg branch objects removed', _rm25)

# ================= 4. CARD RIM LIGHT + SHADOWS =======================
_RIM25 = []   # (strength math node, rim colour mix node)
_orig25_card_mat = card_mat

def card_mat(i):
    m = _orig25_card_mat(i)
    try:
        nt = m.node_tree
        emi = next(n for n in nt.nodes
                   if n.bl_idname == 'ShaderNodeEmission')
        img = nt.nodes['IMG']
        src = None
        for lk in list(nt.links):
            if lk.to_node == emi and lk.to_socket == emi.inputs[0]:
                src = lk.from_socket
                nt.links.remove(lk)
        # offset-alpha sample (sun upper-left: rim on left/top edge)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Location'].default_value = (-0.007, 0.005, 0.0)
        rim_img = nt.nodes.new('ShaderNodeTexImage')
        rim_img.name = 'RIMIMG'
        rim_img.interpolation = 'Linear'
        nt.links.new(tc.outputs['UV'], mp.inputs[0])
        nt.links.new(mp.outputs[0], rim_img.inputs[0])
        sub = nt.nodes.new('ShaderNodeMath')
        sub.operation = 'SUBTRACT'
        sub.use_clamp = True
        nt.links.new(img.outputs['Alpha'], sub.inputs[0])
        nt.links.new(rim_img.outputs['Alpha'], sub.inputs[1])
        gain = nt.nodes.new('ShaderNodeMath')
        gain.operation = 'MULTIPLY'
        gain.use_clamp = True
        gain.inputs[1].default_value = 0.4
        nt.links.new(sub.outputs[0], gain.inputs[0])
        col = nt.nodes.new('ShaderNodeMixRGB')
        col.inputs['Color1'].default_value = (0.0, 0.0, 0.0, 1.0)
        col.inputs['Color2'].default_value = (1.0, 0.9, 0.75, 1.0)
        nt.links.new(gain.outputs[0], col.inputs['Fac'])
        add = nt.nodes.new('ShaderNodeMixRGB')
        add.blend_type = 'ADD'
        add.inputs['Fac'].default_value = 1.0
        if src is not None:
            nt.links.new(src, add.inputs['Color1'])
        nt.links.new(col.outputs['Color'], add.inputs['Color2'])
        nt.links.new(add.outputs['Color'], emi.inputs[0])
        _RIM25.append((gain, col))
    except Exception as _e:
        print('e25 WARN card rim failed:', _e)
    return m

try:
    set_alpha(_card_shadow20, 0.48)
    set_alpha(_card_core20, 0.44)
    print('e25: card contact shadows strengthened')
except Exception as _e:
    print('e25 WARN card shadow failed:', _e)

# per-shot rim: sunset strong amber from sun side, day soft cool
_RIM_SHOT25 = {
    'hook':    (0.35, (0.85, 0.92, 1.0, 1.0)),
    'wide':    (0.30, (0.85, 0.92, 1.0, 1.0)),
    'heat':    (0.45, (1.0, 0.88, 0.66, 1.0)),
    'diagram': (0.20, (0.9, 0.94, 1.0, 1.0)),
    'hero':    (0.90, (1.0, 0.72, 0.42, 1.0)),
    'cheer':   (0.95, (1.0, 0.70, 0.40, 1.0)),
}

_orig25_apply = apply_shot_light

def apply_shot_light(sid):
    """v24 rig + card rim per shot + sat compensation lift."""
    _orig25_apply(sid)
    try:
        _str, _col = _RIM_SHOT25.get(sid, (0.35, (1.0, 0.9, 0.75, 1.0)))
        for _gain, _mix in _RIM25:
            _gain.inputs[1].default_value = _str
            _mix.inputs['Color2'].default_value = _col
        # sat: tower/foliage desat + white heads pulled batch to
        # 0.440 vs corpus 0.457; lift grade outside cheer, cheer
        # (0.465 vs cluster 0.470) gets a touch only.
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += \
                0.10 if sid == 'cheer' else 0.17  # v25.2 batch sat 0.430 vs corpus 0.457
    except Exception as _e:
        print('e25 WARN rim/sat apply failed:', _e)

print('e25: card rim + sat compensation armed')

# ================= 5. SIGHTLINE LIFE =================================
_dark25 = mat_toon('#33291f', 0.85)
_pigeon25 = mat_toon('#7d8494', 0.9)
_pigeon25b = mat_toon('#5d6474', 0.9)
_beak25 = mat_toon('#c96a3a', 0.8)

# pigeons pecking on the plaza (foreground life, clear of actors)
for _px, _pz, _ry in ((-3.4, 4.6, 0.6), (-3.05, 4.85, -0.4),
                      (3.6, 4.4, 2.4), (4.0, 4.75, 1.8),
                      (-4.6, 3.4, 1.1), (5.2, 3.2, -2.2)):
    _pm = _pigeon25 if R25.random() < 0.6 else _pigeon25b
    _sphere12('v25_pigeon', 0.085, _pm, (_px, 0.10, _pz),
              scale=(1.35, 0.95, 0.9))
    _hx = _px + 0.11 * _m25.cos(_ry)
    _hz = _pz - 0.11 * _m25.sin(_ry)
    _sphere12('v25_pigeon_head', 0.045, _pm, (_hx, 0.17, _hz))
    _sphere12('v25_pigeon_beak', 0.018, _beak25,
              (_hx + 0.05 * _m25.cos(_ry), 0.165,
               _hz - 0.05 * _m25.sin(_ry)))
    _beam12((_px - 0.10 * _m25.cos(_ry), 0.11,
             _pz + 0.10 * _m25.sin(_ry)),
            (_px - 0.20 * _m25.cos(_ry), 0.16,
             _pz + 0.20 * _m25.sin(_ry)), 0.03, _pm,
            name='v25_pigeon_tail')
    _bump25('pigeon', 4)

# festoon string lights across the plaza backdrop (sunset glow dots,
# subtle in day): two catenary spans, warm emissive bulbs
_bulb25 = mat_toon('#ffd9a0', 0.4, emit='#ffb35c', emit_s=1.6)
_wire25 = mat_toon('#241f1a', 0.9)
for _x0, _x1, _y0, _z in ((-7.5, 7.5, 5.6, -6.2), (-6.5, 6.5, 6.3, -9.0)):
    _prev = None
    for _k in range(25):
        _t = _k / 24.0
        _x = _x0 + (_x1 - _x0) * _t
        _y = _y0 - 0.85 * 4 * _t * (1 - _t)   # catenary sag
        if _prev is not None:
            _beam12(_prev, (_x, _y, _z), 0.012, _wire25,
                    name='v25_festoon_wire')
        if _k % 2 == 0:
            _sphere12('v25_festoon_bulb', 0.045, _bulb25,
                      (_x, _y - 0.07, _z), scale=(0.85, 1.15, 0.85))
            _bump25('festoon_bulb')
        _prev = (_x, _y, _z)
    _bump25('festoon_span')

# extra cafe parasol right sightline (hero/cheer), striped cream/rust
try:
    _cafe12(7.6, -4.6, -0.5, parasol=True)
    _bump25('cafe_parasol')
except Exception as _e:
    print('e25 WARN cafe parasol failed:', _e)

print('e25 DONE: push to 9.9 round 2', E25_COUNTS)
sys.stdout.flush()
