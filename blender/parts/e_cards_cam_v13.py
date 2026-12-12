# Own-kit part e_cards_cam_v13: V13 CHARACTER/CAMERA/PACING round (Dec 12, 2026).
# Runs after e_cards_cam (card_mat defined) and before f_drive.
# The character/camera/pacing work itself lives in web/story.js + web/toon.js
# (9 shots, stepped gesture arcs, expression swaps <=0.8s, kinetic macro zooms,
# group framing audited by scripts/audit_v13.mjs) and data/cards + frames.json.
# This part only carries the two render-side nudges:
#  1. FACE LUMINANCE: card emission 2^-0.45 -> 2^-0.32 (+9.5%) so white heads
#     stay >=65% luminance in sunset shots (day measured 0.81 on v12 frames),
#     face +15% over backdrop per spec. Characters only; world grade untouched.
#  2. COLOUR: compositor HS saturation +0.03 / value +0.01 on top of the v12
#     per-shot values (v12 measured sat 0.434 / val 0.588 / warmth +0.097 vs
#     REF 0.450 / 0.601 / +0.094 — tiny sat/val nudge up, warmth held).
# No new assets. World/lighting/AgX/bloom/mist untouched (no regression).

_orig13_card_mat = card_mat

def card_mat(i):
    m = _orig13_card_mat(i)
    try:
        for _n in m.node_tree.nodes:
            if _n.bl_idname == 'ShaderNodeEmission':
                _n.inputs[1].default_value = 2 ** -0.32
    except Exception as _e:
        print('e13 WARN card emission failed:', _e)
    return m

_orig13_apply = apply_shot_light

def apply_shot_light(sid):
    """v12 rig + small HS sat/val nudge toward REF."""
    _orig13_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.03
            _GRADE7['hs'].inputs['Value'].default_value += 0.01
    except Exception as _e:
        print('e13 WARN grade nudge failed:', _e)

print('e13 DONE: card emission 2^-0.32, HS sat +0.03 / value +0.01')
sys.stdout.flush()
