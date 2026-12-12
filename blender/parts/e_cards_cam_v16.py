# Own-kit part e_cards_cam_v16: COSTUME DETAIL support (Dec 12, 2026).
# Costume detail itself lives in web/toon.js (OUTFIT tee/vest/dress/hoodie
# overrides: plackets, buttons, pockets, belts, stitch, folds, patterns,
# shoe detail) + muted cast palette in web/story.js + re-exported cards.
# This part carries the two render-side calibrations:
#  1. IN-RENDER SATURATION: card emission + compositor HS (sat ~1.4) made
#     green/magenta costumes read brighter/more saturated in render than
#     drawn. Insert a HueSaturation node (sat 0.80) between card texture
#     and emission so rendered costume colour matches the drawn muted
#     values. White heads/ink are near-neutral -> face luminance held.
#  2. SUNSET WARMTH NUDGE: v15 hero +0.172 / cheer +0.151 vs warm cluster
#     ~+0.20 (v14 cheer +0.273 was mustard -- stay well under). Small CB
#     gain/fill/bounce step up on hero+cheer only; HS sat/val untouched
#     (batch 0.454/0.593 vs corpus 0.457/0.582 already on bar).
# No new assets. World/bloom/mist/AgX Medium High Contrast untouched.

_orig16_card_mat = card_mat

def card_mat(i):
    m = _orig16_card_mat(i)
    try:
        nt = m.node_tree
        tex = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage')
        emi = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission')
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.80
        hs.inputs['Value'].default_value = 1.0
        for lk in list(nt.links):
            if lk.from_node == tex and lk.to_node == emi:
                nt.links.remove(lk)
        nt.links.new(tex.outputs['Color'], hs.inputs['Color'])
        nt.links.new(hs.outputs['Color'], emi.inputs[0])
    except Exception as _e:
        print('e16 WARN card saturation calibration failed:', _e)
    return m

_orig16_apply = apply_shot_light

def apply_shot_light(sid):
    """v15 rig + small sunset warmth nudge toward warm cluster +0.20."""
    _orig16_apply(sid)
    try:
        if sid == 'cheer':      # +0.151 -> ~+0.19, far under v14 +0.273
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.045, 1.0, 0.958, 1.0)
                _CB10.inputs[6].default_value = (0.995, 1.0, 1.005, 1.0)
            fill.data.color = (1.0, 0.76, 0.53)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 36.0
        elif sid == 'hero':     # +0.172 -> ~+0.20, sun disc kept
            if _CB10 is not None:
                _CB10.inputs[8].default_value = (1.03, 1.0, 0.972, 1.0)
                _CB10.inputs[6].default_value = (0.994, 1.0, 1.006, 1.0)
            fill.data.color = (1.0, 0.80, 0.59)
            if _BOUNCE10 is not None:
                _BOUNCE10.data.energy = 29.0
    except Exception as _e:
        print('e16 WARN warmth nudge failed:', _e)

print('e16 DONE: card saturation 0.80 calibration, sunset warmth nudge')
sys.stdout.flush()
