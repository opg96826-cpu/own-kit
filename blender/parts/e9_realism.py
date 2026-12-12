# v9: hero/cheer warmth nudge (v8 measured hero +0.018 / cheer +0.023 vs REF +0.094,
# overall +0.074). Per-sid compositor gain + HS sat, applied in apply_shot_light wrapper
# (called every frame by f_drive). Day shots keep v8 grade exactly (no regression).
# Shot structure/camera/character/captions live in web/story.js + web/toon.js +
# data/captions.ass (8 shots, hard cuts); sid remains light mood only.
_orig9_apply = apply_shot_light
_CB9 = None
try:
    for _node in S.compositing_node_group.nodes:
        if _node.bl_idname == 'CompositorNodeColorBalance':
            _CB9 = _node
            break
except Exception as _e:
    print('e9 WARN no color balance node:', _e)

def apply_shot_light(sid):
    _orig9_apply(sid)
    try:
        if sid in ('hero', 'cheer'):
            if 'hs' in _GRADE7:
                _GRADE7['hs'].inputs['Saturation'].default_value = 1.46
            if _CB9 is not None:
                _CB9.inputs[8].default_value = (1.06, 1.0, 0.93, 1.0)   # Gain warm
                _CB9.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)  # Gamma warm
            fill.data.color = (1.0, 0.80, 0.60)
        else:
            if _CB9 is not None:
                _CB9.inputs[8].default_value = (1.02, 1.0, 0.97, 1.0)
                _CB9.inputs[6].default_value = (1.01, 1.0, 0.985, 1.0)
    except Exception as _e:
        print('e9 WARN warmth nudge failed:', _e)
print('e9: hero/cheer warmth nudge armed (HS sat 1.46, warm gain/gamma, fill 1.0/0.80/0.60)')
