# Own-kit part e_cards_cam_v41: PUSH TO 9.9 round 18.
# Camera/captions/pacing micro: 3rd punch beat per shot (story.js
# PUNCH3 + frames.json fov -0.6 smooth 6f at f44/98/165/206/306,
# push-in only, centred), caption visual polish (outline 9->10,
# shadow alpha &H73->&H66; timing/words/position EXACT untouched),
# hex aperture blades for bokeh polish. Grade EXACT untouched.
# No new assets. Type, 6 shots, paved plaza NO grass, sun disc,
# AgX, CAFE/HOTEL, deep foliage, puffy clouds, layered costumes,
# crowd rows, dust motes, festoon bulbs held.

E41_COUNTS = {}

# ---- CAMERA micro: hex bokeh aperture blades ----
try:
    camd.dof.aperture_blades = 6
    E41_COUNTS['aperture_blades'] = 6
    print('e41: aperture blades', E41_COUNTS)
except Exception as _e:
    print('e41 WARN aperture failed:', _e)

print('e41 DONE: push to 9.9 r18', E41_COUNTS)
sys.stdout.flush()
