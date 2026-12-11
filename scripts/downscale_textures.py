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

# v2 realism upgrade: HERO surfaces keep full 2K (ultra-realistic textures bar) —
# a few 2K textures cost ~64 MB RAM each as float32, affordable on the 16 GB runner.
# Everything else stays 1024 (shared) / 512 (props). Hero trees keep 1024 textures.
HERO_2K = {'rusty_painted_metal', 'rust_coarse_01', 'bark_platanus', 'park_dirt',
           'brown_mud_leaves_01', 'cobblestone_01', 'worn_mossy_plasterwall'}
HERO_MODELS_1K = {'island_tree_02', 'searsia_burchellii', 'fir_sapling'}

def limit_for(path):
    rel = os.path.relpath(path, BASE)
    parts = rel.split(os.sep)
    if parts[0] == 'models':
        return 1024 if len(parts) > 1 and parts[1] in HERO_MODELS_1K else 512
    if parts[0] == 'textures':
        # flat layout: textures/{slug}_diff_2k.jpg — match by slug prefix
        for h in HERO_2K:
            if parts[1].startswith(h):
                return 2048
        return 1024
    return None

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
        limit = limit_for(p) or limit
        before = os.path.getsize(p)
        r = downscale(p, limit)
        if r:
            after = os.path.getsize(p) if not DRY else before
            done += 1
            saved += before - after
            print(f"{p}: {r[0]}x{r[1]} -> {r[2]}x{r[3]}  ({before // 1024}KB -> {after // 1024}KB)")
print(f"downscaled {done} files, saved ~{saved // 1024 // 1024} MB" + (" (dry run)" if DRY else ""))
