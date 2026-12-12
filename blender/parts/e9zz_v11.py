# Own-kit part e9zz: V11 SURFACE RELIEF + COLOUR BALANCE (Dec 12, 2026).
# v10 8.3/10. Measured sat 0.430/val 0.603/warmth +0.130 vs REF
# 0.450/0.601/+0.094. Hero warmth +0.159 over, day never cooled
# (hook +0.147/wide +0.126/heat +0.181), cheer +0.083 close (hold).
# 1. RELIEF: procedural grain/grime/streak shader injection (multiply +
#    bump) on mansard, sky-mansard, facade-wall and skyline-body mats;
#    real vertical standing-seam geometry on near mansards; bevelled
#    edges (edge-wear light catch) on roof/facade/skyline boxes.
# 2. DAY COOLING: day gain/gamma cooled, day HS sat up (sat nudge).
# 3. HERO TRIM: hero-only gain/gamma/fill/bounce down; cheer = v10 exact.
# No new assets. Mist/bloom/AgX/shots untouched (mist doubles render
# time -- full-run cost flagged in COMPARE.md).

def _relief11(mat, kind):
    """Multiply existing base colour by procedural relief + bump."""
    if not mat or not mat.use_nodes or mat.get('v11_relief'):
        return 0
    nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        return 0
    mat['v11_relief'] = 1
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # --- large blotch + fine grain ---
    mp = nt.nodes.new('ShaderNodeMapping')
    s = 2.2 if kind == 'roof' else 1.4
    mp.inputs['Scale'].default_value = (s, s, s)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 5.0
    nz.inputs['Roughness'].default_value = 0.75
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    lo = 0.62 if kind == 'roof' else 0.72
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (lo, lo * 0.97, lo * 0.94, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.10, 1.08, 1.04, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    # --- seam / streak pattern ---
    mp2 = nt.nodes.new('ShaderNodeMapping')
    if kind == 'roof':
        # zinc/tile courses: brick mortar lines in object space
        mp2.inputs['Scale'].default_value = (1.6, 1.6, 1.6)
        pat = nt.nodes.new('ShaderNodeTexBrick')
        pat.inputs['Color1'].default_value = (1.04, 1.02, 1.0, 1)
        pat.inputs['Color2'].default_value = (0.88, 0.86, 0.84, 1)
        pat.inputs['Mortar'].default_value = (0.45, 0.43, 0.42, 1)
        pat.inputs['Scale'].default_value = 2.0
        pat.inputs['Mortar Size'].default_value = 0.012
        pat.inputs['Brick Width'].default_value = 0.55
        pat.inputs['Row Height'].default_value = 0.32
        pat_out = pat.outputs['Color']
    else:
        # vertical grime streaks: fast in X, slow in Y (Y-up local)
        mp2.inputs['Scale'].default_value = (7.0, 0.45, 7.0)
        pat = nt.nodes.new('ShaderNodeTexNoise')
        pat.inputs['Scale'].default_value = 2.0
        pat.inputs['Detail'].default_value = 4.0
        r2 = nt.nodes.new('ShaderNodeValToRGB')
        r2.color_ramp.elements[0].position = 0.35
        r2.color_ramp.elements[0].color = (0.78, 0.75, 0.72, 1)
        r2.color_ramp.elements[1].position = 0.65
        r2.color_ramp.elements[1].color = (1.03, 1.02, 1.0, 1)
        nt.links.new(pat.outputs['Fac'], r2.inputs['Fac'])
        pat_out = r2.outputs['Color']
    nt.links.new(tc.outputs['Object'], mp2.inputs['Vector'])
    nt.links.new(mp2.outputs['Vector'], pat.inputs['Vector'])
    # --- combine: base * blotch * pattern ---
    mix1 = nt.nodes.new('ShaderNodeMixRGB'); mix1.blend_type = 'MULTIPLY'
    mix1.inputs['Fac'].default_value = 1.0
    bc = b.inputs['Base Color']
    if bc.links:
        src = bc.links[0].from_socket
        nt.links.remove(bc.links[0])
        nt.links.new(src, mix1.inputs['Color1'])
    else:
        mix1.inputs['Color1'].default_value = tuple(bc.default_value)
    nt.links.new(ramp.outputs['Color'], mix1.inputs['Color2'])
    mix2 = nt.nodes.new('ShaderNodeMixRGB'); mix2.blend_type = 'MULTIPLY'
    mix2.inputs['Fac'].default_value = 1.0
    nt.links.new(mix1.outputs['Color'], mix2.inputs['Color1'])
    nt.links.new(pat_out, mix2.inputs['Color2'])
    nt.links.new(mix2.outputs['Color'], bc)
    # --- bump from noise (+pattern on roofs) ---
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.55 if kind == 'roof' else 0.4
    bump.inputs['Distance'].default_value = 0.03
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    if b.inputs['Normal'].links:
        nt.links.new(b.inputs['Normal'].links[0].from_socket,
                     bump.inputs['Normal'])
        nt.links.remove(b.inputs['Normal'].links[0])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # roughness variation kills flat CG specular
    if not b.inputs['Roughness'].links:
        rr = nt.nodes.new('ShaderNodeMapRange')
        rr.inputs['From Min'].default_value = 0.2
        rr.inputs['From Max'].default_value = 0.8
        rr.inputs['To Min'].default_value = 0.55
        rr.inputs['To Max'].default_value = 0.95
        nt.links.new(nz.outputs['Fac'], rr.inputs['Value'])
        nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    return 1

try:
    _roof_mats, _wall_mats = set(), set()
    for _o in S.objects:
        if _o.type != 'MESH':
            continue
        _n = _o.name
        if _n.startswith(('mansard_f', 'mansard_b', 'sky_mansard',
                          'dormer6_cap')):
            _roof_mats.update(m for m in _o.data.materials if m)
        elif _n.startswith(('facade_wall', 'sky_body')):
            _wall_mats.update(m for m in _o.data.materials if m)
    _nr = sum(_relief11(m, 'roof') for m in _roof_mats)
    _nw = sum(_relief11(m, 'wall') for m in _wall_mats)
    print('e11: relief injected roof mats', _nr, 'wall mats', _nw)
except Exception as _e:
    print('e11 WARN relief injection failed:', _e)

# Real vertical standing seams on near mansard front slopes.
try:
    from mathutils import Euler as _Euler11
    _seam_mat = mat_toon('#4a3a2e', 0.7)
    _nseam = 0
    for _o in list(S.objects):
        if not _o.name.startswith('mansard_f') or _o.type != 'MESH':
            continue
        _w, _len = _o.dimensions.x, _o.dimensions.y
        _rot = _Euler11(_o.rotation_euler, 'ZYX').to_matrix()
        _count = max(4, int(_w / 0.55))
        for _i in range(_count + 1):
            _dx = -_w / 2 + _w * _i / _count
            _off = _rot @ Vector((_dx, 0, 0.085))
            obj('mansard_vseam', g_box(0.04, _len * 0.97, 0.045), _seam_mat,
                tuple(Vector(_o.location) + _off),
                tuple(_o.rotation_euler), parent=_o.parent, ink=0)
            _nseam += 1
    print('e11: vertical standing seams added', _nseam)
except Exception as _e:
    print('e11 WARN standing seams failed:', _e)

# Edge wear: small bevels catch light on roof/facade/skyline boxes.
try:
    _nb = 0
    for _o in S.objects:
        if _o.type == 'MESH' and _o.name.startswith(
                ('mansard_f', 'mansard_b', 'facade_wall', 'sky_body',
                 'sky_mansard')):
            _md = _o.modifiers.new('v11_bevel', 'BEVEL')
            _md.width = 0.025
            _md.segments = 2
            _md.limit_method = 'ANGLE'
            _nb += 1
    print('e11: bevel edge-wear on', _nb, 'objects')
except Exception as _e:
    print('e11 WARN bevel failed:', _e)

# ================= GRADE: day cooling + hero trim + sat nudge ============
_orig11_apply = apply_shot_light
def apply_shot_light(sid):
    """v10 rig + v11 colour balance. Cheer held at v10 values."""
    _orig11_apply(sid)
    try:
        if sid == 'hero':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.52
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.0, 1.0, 0.975, 1.0)
                _CB10.inputs[6].default_value = (1.005, 1.0, 0.99, 1.0)
            fill.data.color = (1.0, 0.80, 0.60)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 32.0
        elif sid == 'cheer':
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.52
            # gain/gamma/fill/bounce: v10 values, re-asserted (hold)
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.955, 1.0)
                _CB10.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)
            fill.data.color = (1.0, 0.76, 0.54)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 40.0
        else:  # day shots: cool toward REF, sat nudge
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.43
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (0.985, 1.0, 1.02, 1.0)
                _CB10.inputs[6].default_value = (0.99, 1.0, 1.01, 1.0)
    except Exception as _e:
        print('e11 WARN per-shot grade failed:', _e)
print('e11 DONE: relief + seams + bevel + day cooling + hero trim')
sys.stdout.flush()
