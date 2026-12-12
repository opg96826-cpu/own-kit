#!/usr/bin/env python3
"""Measured colour stats for own-kit frames vs REF (same method every round):
downscale 135x240, mean RGB, HSV saturation/value, warmth = R-B.
Usage: python3 scripts/colour_stats.py notes/gh-frames-15-v7 [more dirs...]"""
import colorsys, glob, json, os, sys
from collections import defaultdict
from PIL import Image

def stats(paths):
    rs = gs = bs = ss = vs = n = 0
    for p in paths:
        im = Image.open(p).convert('RGB').resize((135, 240))
        for r, g, b in im.getdata():
            rs += r / 255; gs += g / 255; bs += b / 255
            _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            ss += s; vs += v; n += 1
    return (f"RGB({rs/n:.3f},{gs/n:.3f},{bs/n:.3f}) sat {ss/n:.3f} "
            f"val {vs/n:.3f} warmth {rs/n-bs/n:+.3f}")

here = os.path.dirname(os.path.abspath(__file__))
fj = json.load(open(os.path.join(here, '..', 'data', 'frames.json')))
sid = {f['f']: f['sid'] for f in fj}
for d in sys.argv[1:]:
    paths = sorted(glob.glob(os.path.join(d, '*.jpg')))
    print(d, len(paths), 'frames')
    print('  overall', stats(paths))
    segs = defaultdict(list)
    for p in paths:
        base = os.path.basename(p)
        if base.startswith('f') and base[1:5].isdigit():
            segs[sid[int(base[1:5])]].append(p)
    for k in ('hook', 'wide', 'heat', 'hero', 'cheer'):
        if k in segs:
            print(f'  {k:6s}', stats(segs[k]))
