# own-kit

A Ricks-Clips-style 3D shorts pipeline built in Blender. Produces vertical (1080x1920) 30fps animated shorts with a locked stickman cast, a procedural Paris scene, word-synced captions, and Kokoro voiceover — all rendered via EEVEE and assembled with ffmpeg.

---

## Overview

own-kit is an end-to-end pipeline for generating 3D animated shorts. It takes a story script, generates voiceover audio, derives word timings, builds a Blender scene with a procedural Eiffel Tower and Paris facades, renders 315 frames on a Kaggle T4 GPU, and assembles the final MP4.

The current proof video covers the topic **"Why the Eiffel Tower grows every summer"** — 10 seconds, 1080x1920, 30fps, 315 frames, scored REF-only against the same 40 reference frames.

---

## Pipeline stages

1. **Story script** → `story.js` defines the narrative and character actions.
2. **Voiceover** → Kokoro VO generates speech audio (never ElevenLabs).
3. **Word timings** → Whisper extracts word-level timestamps from the VO.
4. **Captions** → Lilita One font, word-synced to the Whisper timings.
5. **Scene build** → Blender world with procedural Eiffel Tower lattice, Paris facades, cobblestone plaza, props, birds, clouds, and a thermometer prop.
6. **Character cards** → 2D stickman cards (199 total, 960x1600 RGBA webp) exported from `story.js` via `export.mjs` + Playwright.
7. **Render** → EEVEE render, either locally (lavapipe) or on Kaggle T4.
8. **Assemble** → ffmpeg combines rendered frames into the final MP4.

---

## Directory layout

```
~/workspace/ricks-clips-style/own-kit/
├── blender/
│   ├── build.py              # Joins parts/*.py into scene.py
│   ├── parts/                # a_lib, a_pbr, b_props, c_fx, d0_tower, d_paris, e_cards_cam, f_drive
│   └── scene.py              # Built scene (generated — edit parts/, not this)
├── web/                      # story.js, export.html, export_page.js (card export via Playwright)
├── data/                     # frames.json, cards/*.webp (199), voice_tight.wav, captions.ass, words.json
├── scripts/
│   ├── render_all.sh         # Render: [frames e.g. 0,150,280 or 0-314] [scale] [samples]
│   ├── assemble.sh           # Assemble MP4 from frames/: [out.mp4]
│   └── downscale_textures.py # Textures to 1024px, model textures to 512px (fits 6 GB VM / T4)
├── kaggle_notebook.ipynb     # Kaggle T4 render notebook (test 3 frames, then full 315)
├── download_polyhaven.py     # Downloads Poly Haven CC0 assets into assets/
├── export.mjs                # Browser export: story.js -> data/frames.json + data/cards/
└── assets/                   # HDRIs, PBR textures, glTF models + MANIFEST.md (1.6 GB after downscale)
```

---

## Quickstart

### Local test (3 frames)

```bash
cd ~/workspace/ricks-clips-style/own-kit

# Build the scene
python3 blender/build.py scene.py

# Render 3 test frames at half res, 16 samples
bash scripts/render_all.sh 3 0.5 16

# Assemble a test video
bash scripts/assemble.sh test.mp4
```

### Full render (Kaggle T4)

1. Upload `kaggle_notebook.ipynb` to Kaggle with a T4 GPU.
2. Run the notebook — it will test 3 frames first, then render the full 315.
3. Download the rendered frames and assemble locally:

```bash
bash scripts/assemble.sh final.mp4
```

### Assets

```bash
# Download Poly Haven assets (use HATCH_PROXY=1 on this VM)
USE_HATCH_PROXY=1 python3 download_polyhaven.py

# Downscale textures (models to 512px, shared textures to 1024px)
python3 scripts/downscale_textures.py
```

> Blender loads images as float32; 2K textures OOM the 6GB VM. Downscaling is required.

---

## Lighting

Lighting is set per shot:

| Shot | HDRI | Sun | Fill |
|------|------|-----|------|
| Day | kloppenheim | yes | yes |
| Sunset | belfast (rot 180) | yes | yes |

**Venice Sunset HDRI was tested and rejected** — rot 0 gives a blue sky, rot 180 shows a building wall. The **belfast sunset at rot 180** is the sunset look (lavender dusk).

---

## Known limits

- **Poly Haven photogrammetry trees are unusable** — 7M polys / 170–905MB each. Not used; procedural low-poly trees are used instead.
- **Local rendering is slow** — lavapipe EEVEE runs ~110–160s/frame at half res. Full 315 frames takes 9–14h locally. Use Kaggle.
- **VRAM constraints** — 2K textures OOM the 6GB VM; downscaling is mandatory.

---

## Next video checklist

- [ ] Write new story in `story.js`
- [ ] Generate Kokoro VO
- [ ] Run Whisper for word timings
- [ ] Export character cards via `export.mjs`
- [ ] Update `scene.py` for new shots/props
- [ ] Test 3 frames locally
- [ ] Full render on Kaggle T4
- [ ] Assemble final MP4
- [ ] Score REF-only vs 40 reference frames
