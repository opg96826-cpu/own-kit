# Own-kit part e_cards_cam_v21: POLISH round.
# v20 measured: batch sat 0.448/val 0.595 (corpus 0.457/0.582),
# hook +0.058, hero +0.197, cheer +0.199/sat 0.478 (cluster-exact).
# Named targets only:
#  1. sun-glow centre pale/washed -> richer warm glow falloff in the
#     sunset sky gradient/cloud ramp, sun disc protection untouched;
#  2. HOTEL hanging sign only a fragment (x=6.4, tree + frame edge)
#     -> shift into hero/heat sightline, raised above tree line;
#     CAFE readable, untouched;
#  3. batch sat tiny lift outside cheer (+0.025 grade saturation on
#     hook/wide/heat/hero; cheer exact, untouched);
#  4. character grounding: card contact-shadow core a touch stronger
#     (pose/expression/costume/ink polish lives in web/toon.js +
#     web/story.js, cards re-exported).
# No new assets. 6 shots, push-in, captions, paved plaza NO grass,
# sun disc, bloom, AgX Medium High Contrast all held.

E21_COUNTS = {}

def _bump21(cat, n=1):
    E21_COUNTS[cat] = E21_COUNTS.get(cat, 0) + n

# ================= 1. RICHER WARM SUN-GLOW FALLOFF =====================
# Horizon band + lit-cloud colour deepened toward saturated amber so
# the glow around the disc reads warm instead of washed white-pink.
# Zenith (v19 deep blue) and v12 disc luminance protection held.
try:
    _grad12.inputs[1].default_value = hexc('#f08a3c')   # warm horizon
    _hmix6.inputs[1].default_value = hexc('#e87f36')    # warm haze band
    _cramp12.color_ramp.elements[1].color = (1.30, 1.05, 0.82, 1)
    print('e21: warm sun-glow falloff richer (disc protected)')
except Exception as _e:
    print('e21 WARN sun-glow failed:', _e)

# ================= 2. HOTEL SIGN INTO SIGHTLINE =======================
# v20 HOTEL board at x=6.4/y=4.35: fragment at hero right edge,
# "HO" behind tree in heat. Shift the whole assembly left + up.
_moved21 = 0
for _o in list(S.objects):
    if not _o.name.startswith(('v20_hang_sign', 'v20_sign_')):
        continue
    if _o.location.x < 5.5:
        continue
    _o.location.x -= 1.3
    _o.location.y += 0.35
    _moved21 += 1
    _bump21('hotel_moved')
print('e21: HOTEL sign assembly shifted into sightline', _moved21)

# ================= 3. CARD GROUNDING ==================================
try:
    set_alpha(_card_shadow20, 0.42)
    set_alpha(_card_core20, 0.38)
    print('e21: card contact shadows strengthened')
except Exception as _e:
    print('e21 WARN card shadow failed:', _e)

# ================= 4. SAT LIFT OUTSIDE CHEER ==========================
# Batch sat 0.448 -> corpus 0.457. +0.025 grade saturation on every
# segment except cheer (0.478/+0.199 cluster-exact, do not touch).
# v17 wrapper sets per-segment values each call, so += is exact.
_orig21_apply = apply_shot_light

def apply_shot_light(sid):
    """v20 rig + tiny saturation lift outside cheer."""
    _orig21_apply(sid)
    try:
        if sid != 'cheer' and 'hs' in _GRADE7:
            _GRADE7['hs'].inputs['Saturation'].default_value += 0.025
    except Exception as _e:
        print('e21 WARN sat lift failed:', _e)

print('e21 DONE: polish', E21_COUNTS)
sys.stdout.flush()
