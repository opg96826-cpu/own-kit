# Own-kit part e_cards_cam_v33: PUSH TO 9.9 round 10 (camera/pacing).
# Framing audit vs 50K head centroid x0.50/y0.42: MS heads sat high+left,
# cheer low+large -> story.js look/fov recentered, punch beats earlier
# (heat 128, hero 218, cheer 278). Grade + captions EXACT untouched.
# Character micro: rim nudge. No new assets. Type, 6 shots, push-in,
# paved plaza NO grass, sun disc, AgX, CAFE/HOTEL, deep foliage held.

E33_COUNTS = {}
try:
    for _sid33 in list(_RIM_SHOT25):
        _s33, _c33 = _RIM_SHOT25[_sid33]
        _RIM_SHOT25[_sid33] = (min(1.34, _s33 * 1.02), _c33)
    E33_COUNTS['rim'] = len(_RIM_SHOT25)
    print('e33: rim', {k: round(v[0], 2) for k, v in _RIM_SHOT25.items()})
except Exception as _e:
    print('e33 WARN rim failed:', _e)

print('e33 DONE: push to 9.9 r10', E33_COUNTS)
sys.stdout.flush()
