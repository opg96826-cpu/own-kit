# Own-kit part e_cards_cam_v14: 50K MEASURED CORRECTIONS grade (Dec 12, 2026).
# Bar: REFERENCE-50K-SPEC.md (58,072 frames) overrides Gemini spec.
#  1. WARMTH PER SEGMENT: day ~+0.06 (bright-day cluster median +0.058),
#     warm/sunset ~+0.20 (warm cluster median +0.197). v12/v13 graded the
#     whole video to +0.097: day too warm (hook +0.113, wide +0.096),
#     sunset too cool (hero +0.117, cheer +0.054). Corpus mean +0.026,
#     43.8% of frames cool — stop targeting +0.094 globally.
#  2. SATURATION +0.02: build 0.433 -> corpus mean 0.457 (HS sat +0.05).
#     Value hold: build 0.587 vs measured mean 0.582 (HS value -0.01).
#  3. SHADOW FLOOR LIFTED: measured p10 luminance median 0.19, never
#     crushed (Gemini 8-12% too dark). Colour-balance lift raised, slate
#     tint in day, warm tint at sunset (bottom-top warmth split +0.056).
# Proof 48989227358 overshot (day -0.04/-0.10, hero +0.34, cheer +0.46,
# sat 0.541): values below are the dialled-back v14.1 grade.
# Pacing/camera/framing corrections live in web/story.js (6 shots, push-only).
# No new assets. World/bloom/mist/AgX Medium High Contrast untouched.

_orig14_apply = apply_shot_light

def apply_shot_light(sid):
    """v13 rig + 50K per-segment warmth / sat / shadow-lift grade."""
    _orig14_apply(sid)
    try:
        if 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.02
            _GRADE7['hs'].inputs['Value'].default_value -= 0.03
        if _CB10 is not None:
            if sid in ('hook', 'wide'):          # day -> warmth ~+0.06
                _CB10.inputs[8].default_value = (0.965, 1.0, 1.035, 1.0)   # gain cool
                _CB10.inputs[6].default_value = (0.98, 1.0, 1.02, 1.0)   # gamma cool
                _CB10.inputs[4].default_value = (0.99, 1.0, 1.04, 1.0)  # slate lift
            elif sid == 'heat':                  # golden -> warmth ~+0.15
                _CB10.inputs[8].default_value = (0.985, 1.0, 1.02, 1.0)
                _CB10.inputs[6].default_value = (0.99, 1.0, 1.01, 1.0)
                _CB10.inputs[4].default_value = (1.02, 1.0, 1.02, 1.0)
            elif sid == 'hero':                  # sunset -> warmth ~+0.20
                _CB10.inputs[8].default_value = (1.0, 1.0, 0.97, 1.0)   # gain warm
                _CB10.inputs[6].default_value = (1.01, 1.0, 0.99, 1.0)   # gamma warm
                _CB10.inputs[4].default_value = (1.02, 1.0, 0.98, 1.0)   # warm lift
                fill.data.color = (1.0, 0.82, 0.62)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 26.0
            elif sid == 'cheer':                 # sunset -> warmth ~+0.20 (was +0.054)
                _CB10.inputs[8].default_value = (1.015, 1.0, 0.955, 1.0)
                _CB10.inputs[6].default_value = (1.015, 1.0, 0.985, 1.0)
                _CB10.inputs[4].default_value = (1.03, 1.0, 0.97, 1.0)
                fill.data.color = (1.0, 0.78, 0.56)
                if _BOUNCE10 is not None:
                    _BOUNCE10.data.energy = 34.0
    except Exception as _e:
        print('e14 WARN 50K grade failed:', _e)

print('e14 DONE: per-segment warmth day+0.06/sunset+0.20, HS sat +0.05, shadow lift')
sys.stdout.flush()
