# Own-kit part e_cards_cam_v37: PUSH TO 9.9 round 14.
# Lighting/camera/pacing 9.7 -> 9.9 micro-push. Pacing/camera beats
# in web/story.js (2nd punch beat hook/aerial/diagram/cheer; frames.json
# fov patched to match). Here: rim x1.02, festoon glow x1.06, plaza
# lamp row at sightline edges (world detail). Grade EXACT untouched.
# Captions timing EXACT untouched. No new assets. Type, 6 shots,
# push-in, paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep
# foliage, puffy clouds, layered costumes, crowd rows held.

E37_COUNTS = {}

# ---- 1. LIGHTING micro: rim + festoon glow ----
try:
    for _sid37 in list(_RIM_SHOT25):
        _s37, _c37 = _RIM_SHOT25[_sid37]
        _RIM_SHOT25[_sid37] = (min(1.38, _s37 * 1.02), _c37)
    E37_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e37: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e37 WARN rim failed:', _e)
try:
    _bsdf37 = _bulb25.node_tree.nodes['Principled BSDF']
    _bsdf37.inputs['Emission Strength'].default_value *= 1.06
    print('e37: festoon glow up')
except Exception as _e:
    print('e37 WARN glow failed:', _e)

# ---- 2. WORLD detail: plaza lamp row, sightline edges ----
try:
    _iron37 = mat_fade('#33383e'); set_alpha(_iron37, 0.97)
    _globe37 = mat_fade('#ffe2b0'); set_alpha(_globe37, 0.97)
    try:
        _g37 = _globe37.node_tree.nodes['Principled BSDF']
        _g37.inputs['Emission Color'].default_value = (1.0, 0.78, 0.45, 1.0)
        _g37.inputs['Emission Strength'].default_value = 0.9
    except Exception as _e:
        print('e37 WARN globe emit failed:', _e)
    for _lx, _lz in ((-6.4, -3.6), (6.6, -3.4), (-5.2, 3.9), (5.4, 4.1)):
        _cyl12('v37_lamp_post', 0.04, 0.06, 2.9, _iron37, (_lx, 1.45, _lz))
        _cyl12('v37_lamp_cap', 0.02, 0.19, 0.15, _iron37, (_lx, 3.10, _lz))
        _sphere12('v37_lamp_globe', 0.14, _globe37, (_lx, 2.95, _lz))
        _cyl12('v37_lamp_base', 0.12, 0.16, 0.32, _iron37, (_lx, 0.16, _lz))
        E37_COUNTS['lamp'] = E37_COUNTS.get('lamp', 0) + 1
    print('e37: lamp row', E37_COUNTS)
except Exception as _e:
    print('e37 WARN lamps failed:', _e)

print('e37 DONE: push to 9.9 r14', E37_COUNTS)
sys.stdout.flush()
