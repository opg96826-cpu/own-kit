# Own-kit part e_cards_cam_v24: PUSH TO 9.9 (user order Dec 13).
# Character transform lives in web/toon.js + web/story.js (wider
# flatter bean head, ref-bold ink, smaller lower face, stronger body
# form shading, plain dark feet, hat fit). This part closes the
# integration gap: character cards were flat emission, unlit by the
# scene — now tinted per shot so sunset warms them and day cools
# them, like the reference characters sitting in their world.
# Plus depth/atmosphere: foreground framing silhouettes at frame
# edges + midground haze cards (very low alpha) for aerial depth.
# Grade values untouched (tint is on cards only, measured after).
# No new assets. 6 shots, push-in, captions, sun disc, AgX held.

import math as _m24
R24 = random.Random(20261224)
E24_COUNTS = {}

def _bump24(cat, n=1):
    E24_COUNTS[cat] = E24_COUNTS.get(cat, 0) + n

# ================= 1. CARD LIGHT INTEGRATION =========================
_CARD_TINTS24 = []

_orig24_card_mat = card_mat

def card_mat(i):
    m = _orig24_card_mat(i)
    try:
        nt = m.node_tree
        emi = next(n for n in nt.nodes
                   if n.bl_idname == 'ShaderNodeEmission')
        src = None
        for lk in list(nt.links):
            if lk.to_node == emi and lk.to_socket == emi.inputs[0]:
                src = lk.from_socket
                nt.links.remove(lk)
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.name = 'CARD_TINT24'
        mix.inputs['Fac'].default_value = 1.0
        mix.inputs['Color2'].default_value = (1.0, 1.0, 1.0, 1.0)
        if src is not None:
            nt.links.new(src, mix.inputs['Color1'])
        nt.links.new(mix.outputs['Color'], emi.inputs[0])
        _CARD_TINTS24.append(mix)
    except Exception as _e:
        print('e24 WARN card tint failed:', _e)
    return m

_orig24_apply = apply_shot_light

# per-shot card tint: sunset shots warm the characters into the
# scene; day shots stay neutral-cool. Values kept small so the
# measured segment warmth (hero/cheer ~+0.20) does not overshoot.
_TINT24 = {
    'hook': (0.99, 1.0, 1.03, 1.0),
    'wide': (0.99, 1.0, 1.02, 1.0),
    'heat': (1.02, 0.99, 0.96, 1.0),
    'diagram': (1.0, 1.0, 1.0, 1.0),
    'hero': (1.07, 0.96, 0.86, 1.0),
    'cheer': (1.08, 0.95, 0.84, 1.0),
}

def apply_shot_light(sid):
    """v23 rig + per-shot character-card light tint."""
    _orig24_apply(sid)
    try:
        tint = _TINT24.get(sid, (1.0, 1.0, 1.0, 1.0))
        for mix in _CARD_TINTS24:
            mix.inputs['Color2'].default_value = tint
    except Exception as _e:
        print('e24 WARN card tint apply failed:', _e)

print('e24: card light integration armed')

# ================= 2. DEPTH / ATMOSPHERE =============================
# Foreground framing: dark out-of-focus-feel silhouettes at extreme
# frame edges (branch + hanging sign edge + bollard tops) so shots
# have fg/mg/bg layers like the reference, without occluding actors.
_dark24 = mat_toon('#2c2620', 0.9)
_leaf24 = mat_toon('#33502e', 0.95)

# overhanging branch top-left / top-right corners (hook/cheer cams)
for _sx, _sz in ((-5.4, 7.8), (5.7, 7.6)):  # v24.1 proof: hero blob -> higher/further/smaller
    _beam12((_sx - 1.6, 4.7, _sz), (_sx + 0.6, 4.3, _sz - 0.3), 0.05,
            _dark24, name='v24_fg_branch')
    for _k in range(10):
        _sphere12('v24_fg_leaf', R24.uniform(0.1, 0.18), _leaf24,
                  (_sx + R24.uniform(-1.5, 0.7),
                   R24.uniform(4.15, 4.75),
                   _sz + R24.uniform(-0.4, 0.25)),
                  scale=(1.25, 0.75, 1.0))
    _bump24('fg_branch', 11)

# midground haze veils behind actors, in front of facades:
# very low alpha warm/cool planes = aerial perspective depth.
for _hz, _hc, _ha in ((-4.6, '#e8d8c0', 0.016), (-7.8, '#d8d0c4', 0.024)):  # v24.1 proof: 0.05/0.07 washed facades, sat 0.456->0.428
    _m = mat_fade(_hc)
    set_alpha(_m, _ha)
    _o = _plane12('v24_haze', (26, 7.5), _m, (0, 2.6, _hz))
    try:
        _o.visible_shadow = False
    except Exception:
        pass
    _bump24('haze_veil')

# distant birds: tiny dark chevrons in day sky band (reference life)
for _k in range(9):
    _bx = R24.uniform(-9, 9)
    _by = R24.uniform(6.2, 8.4)
    _bz = R24.uniform(-13.5, -12.5)
    _w = R24.uniform(0.16, 0.3)
    _beam12((_bx - _w, _by, _bz), (_bx, _by + _w * 0.45, _bz), 0.018,
            _dark24, name='v24_bird')
    _beam12((_bx, _by + _w * 0.45, _bz), (_bx + _w, _by, _bz), 0.018,
            _dark24, name='v24_bird')
    _bump24('bird', 2)

print('e24 DONE: push to 9.9', E24_COUNTS)
sys.stdout.flush()
