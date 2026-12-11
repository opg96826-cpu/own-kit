#!/usr/bin/env python3
"""Downscale own-kit asset textures in place to fit the 6 GB VM / Kaggle T4.
Blender loads every image as a 32-bit float buffer (a 2k RGBA texture = ~67 MB
in RAM), and 42 imported Poly Haven models x 3-6 textures each OOMs the VM.
- models/*/textures/*.jpg -> max 512 px (background props, far from camera)
- textures/*.jpg (shared PBR ground/facade) -> max 1024 px (cobble fills the frame)
- HDRIs untouched (only 2, sky quality matters).
Re-runnable: skips files already at/below the limit. Run again after the asset
manifest lands, before any full render.
Usage: python3 scripts/downscale_textures.py [--dry-run]
"""
import os, sys
from PIL import Image

BASE = os.path.join(os.path.dirname(__file__), '..', 'assets')
DRY = '--dry-run' in sys.argv

def downscale(path, max_px):
    im = Image.open(path)
    w, h = im.size
    if max(w, h) <= max_px:
        return None
    s = max_px / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    im = im.resize((nw, nh), Image.LANCZOS)
    if DRY:
        return (w, h, nw, nh)
    im.save(path, quality=88, optimize=True)
    return (w, h, nw, nh)

done, saved = 0, 0
for root, _, files in os.walk(BASE):
    rel = os.path.relpath(root, BASE)
    if rel.startswith('models'):
        limit = 512
    elif rel == 'textures':
        limit = 1024
    else:
        continue
    for f in files:
        if not f.lower().endswith(('.jpg', '.jpeg')):
            continue
        p = os.path.join(root, f)
        before = os.path.getsize(p)
        r = downscale(p, limit)
        if r:
            after = os.path.getsize(p) if not DRY else before
            done += 1
            saved += before - after
            print(f"{p}: {r[0]}x{r[1]} -> {r[2]}x{r[3]}  ({before // 1024}KB -> {after // 1024}KB)")
print(f"downscaled {done} files, saved ~{saved // 1024 // 1024} MB" + (" (dry run)" if DRY else ""))
