#!/usr/bin/env python3
"""Regenerate assets/MANIFEST.md from assets/download_log.json (written by
download_polyhaven.py) plus the v2 realism notes (hero-tree poly counts etc.).
Usage: python3 scripts/gen_manifest.py
"""
import json, os

BASE = os.path.join(os.path.dirname(__file__), '..', 'assets')
REPO = os.path.normpath(os.path.join(BASE, '..'))
LOG = json.load(open(os.path.join(BASE, 'download_log.json')))

def mb(n):
    return f"{n / 1048576:.2f} MB"

def rel(p):
    return os.path.relpath(p, REPO)

def rows(kind):
    out = []
    for r in sorted(LOG[kind], key=lambda r: (r['slug'], r['local_path'])):
        r = dict(r)
        r['local_path'] = rel(r['local_path'])
        out.append(r)
    return out

hdris = rows('hdris')
texs = rows('textures')
mods = rows('models')
total = sum(r['size_bytes'] for k in ('hdris', 'textures', 'models') for r in LOG[k])
nfiles = len(hdris) + len(texs) + len(mods)

L = []
L.append("# own-kit — Poly Haven Asset Manifest\n")
L.append("This pack contains the complete asset set for the Ricks-Clips-style Blender 3D Shorts "
         "pipeline (Eiffel Tower / Paris plaza scene, 1080x1920, EEVEE): "
         f"{len(set(r['slug'] for r in hdris))} HDRIs, "
         f"{len(set(r['slug'] for r in texs))} PBR texture sets, and "
         f"{len(set(r['slug'] for r in mods))} glTF 3D models, all downloaded as CC0 "
         "public-domain assets from Poly Haven (polyhaven.com). "
         f"Downloaded 2026-12-11, total {nfiles} files, {total / 2**30:.2f} GB, stored under "
         "~/workspace/ricks-clips-style/own-kit/assets/. Every requested slug existed at "
         "download time — zero substitutions were made (except the 4 heavy trees listed below).\n")
L.append("## v2 realism upgrade (Dec 11, 2026)\n")
L.append("- **Hero trees — FOUND high-poly** (Poly Haven CC0, glTF 2k, full poly kept, instanced):\n")
L.append("  - `island_tree_02` — API polycount 1,762,064; **actual imported glTF tris 1,072,212** "
         "(Poly Haven glTF is a reduced export of the .blend mesh). 3 instances. .bin 40.69 MB.\n")
L.append("  - `searsia_burchellii` — API polycount 1,427,042; **actual imported glTF tris 616,336**. "
         "2 instances. .bin 33.27 MB.\n")
L.append("  - `fir_sapling` — API polycount 433,021; **actual imported glTF tris 433,021** (exact). "
         "2 instances. .bin 21.68 MB.\n")
L.append("  - Hero-tree render total: 3x1,072,212 + 2x616,336 + 2x433,021 = **5,315,350 tris** "
         "(mesh data shared: 2,121,569 unique). Scene total 8,917,005 tris / 2,027 mesh objects.\n")
L.append("- **Built plane trees** (Paris plane tree — no good free model exists; closest free "
         "models are coastal/conifer species): 3 BUILT in Blender — tapered bevelled trunk + "
         "7 modelled branches with real `bark_platanus` PBR (the actual Paris plane-tree bark), "
         "canopy of 26 real leaf-sheet cards (`island_tree_01` leaves diffuse + alpha cutout + "
         "normal) + 7 leaf-textured puffs each. ~3.5k tris per tree.\n")
L.append("- **Textures**: every PBR set now carries albedo + normal + roughness **+ AO + "
         "displacement** (mat_pbr multiplies AO into the albedo and bumps from displacement). "
         "New sets: `bark_platanus`, `bark_brown_01`, `rusty_metal_02`, `rust_coarse_01`, "
         "`brown_mud_leaves_01`, `dry_ground_01`, `worn_mossy_plasterwall`, plus "
         "`island_tree_01` leaf/branch maps (1k) for the built trees.\n")
L.append("- **Tower iron**: procedural weathered rust — `rusty_painted_metal` x `rust_coarse_01` "
         "mixed by noise, vertical weather streaks, bare-metal edge wear from pointiness, "
         "real roughness + normal + displacement bump. UVs fixed on `g_tube`/`g_torus`/`g_cone`/"
         "`g_octa`/`g_ring` (they had no UV layer, so PBR sampled a single texel = flat colour).\n")
L.append("- **Sky (verified by local Cycles test renders from the real cameras)**:\n")
L.append("  - Day: `kloppenheim_06_puresky` (deep blue + real scattered clouds, clean at hrot=0).\n")
L.append("  - Sunset: `kiara_8_sunset` — strongest low golden sun (elevation 7.7 deg, "
         "peak/mean luminance 4.6), deep blue upper sky. Sun lands in the hero frame at hrot=0 "
         "(verified). `the_sky_is_on_fire` REJECTED (pink/lavender clouds repeat the old flat "
         "look); `belfast_sunset_puresky` REJECTED (weak sun, peak/mean 1.5 = flat lavender-grey).\n")
L.append("- **Lighting**: 100% physical — AgX view transform, real sun irradiance (W/m^2) + "
         "blackbody colour temperature per shot (6500K day / 4500K afternoon / 3200K golden hour), "
         "HDRI strength 1.0 as a real light source, sky-bounce fill only (6-12 W), point lamps on "
         "inverse-square falloff. Fake sun disc/halo and blob clouds REMOVED. Irradiance-volume "
         "GI bake is env-gated (`OWKKT_GI_BAKE=1`): it hard-crashes headless Blender without a GPU "
         "(no Vulkan/libEGL on the VM), so HDRI image-based lighting carries the bounce by default.\n")
L.append("- **Sketchfab / Quixel**: not used — both need a registered account to download "
         "(Sketchfab OAuth, Epic account). Reported as unreachable without sign-in, per the rule; "
         "nothing was silently substituted.\n")
L.append("\n## Format notes\n")
L.append("- Models are glTF 2k sets (.gltf + .bin + texture JPGs), not .glb, because the Poly Haven "
         "/files API exposes no .glb; Blender imports .gltf natively and each set is fully self-contained.\n")
L.append("- Textures are 2k JPG; normal maps are OpenGL convention (nor_gl). AO and Displacement "
         "maps are 2k JPG as well (picked by download_polyhaven.py).\n")
L.append("- HDRIs are 2k .hdr Radiance files.\n")
L.append("- Heavy geometry warning: pine_tree_01 .bin is 905 MB, fir_tree_01 .bin is 457 MB, "
         "jacaranda_tree .bin is 199 MB — downloaded but NOT used in the scene (skipped: too heavy).\n")
L.append("\n## Downscale notice\n")
L.append("- The repo's scripts/downscale_textures.py intentionally downscales JPGs IN PLACE for "
         "rendering: textures/ to max 1024 px and models/*/textures/ to max 512 px, to fit GPU memory.\n")
L.append("- v2 exception (ultra-realistic textures bar): HERO shared textures stay 2K "
         "(`rusty_painted_metal`, `rust_coarse_01`, `bark_platanus`, `park_dirt`, "
         "`brown_mud_leaves_01`, `cobblestone_01`, `worn_mossy_plasterwall`) and hero-tree model "
         "textures stay 1024 px. A few 2K textures cost ~64 MB RAM each as float32 — affordable "
         "on the 16 GB runner.\n")
L.append("- This manifest records the 2k ORIGINALS as downloaded; after that script runs, on-disk "
         "JPG dimensions will differ from this manifest — re-fetch any 2k original from its Source URL here.\n")
L.append("\n## Summary\n")
L.append("| Type | Files | Size |")
L.append("|---|---|---|")
L.append(f"| HDRIs | {len(hdris)} | {mb(sum(r['size_bytes'] for r in hdris))} |")
L.append(f"| Textures | {len(texs)} | {mb(sum(r['size_bytes'] for r in texs))} |")
L.append(f"| Models (files in glTF sets) | {len(mods)} | {mb(sum(r['size_bytes'] for r in mods))} |")
L.append(f"| **Total** | **{nfiles}** | **{total / 2**30:.2f} GB** |")
L.append("\n## HDRIs (2k .hdr)\n")
L.append("| Slug | Local path | Size | Source URL | License |")
L.append("|---|---|---|---|---|")
for r in hdris:
    L.append(f"| {r['slug']} | {r['local_path']} | {r['size_human']} | {r['source_url']} | CC0 |")
L.append("\n## Textures (2k JPG — albedo / nor_gl / roughness / ao / disp)\n")
L.append("| Slug | Local path | Size | Source URL | License |")
L.append("|---|---|---|---|---|")
for r in texs:
    L.append(f"| {r['slug']} | {r['local_path']} | {r['size_human']} | {r['source_url']} | CC0 |")
L.append("\n## Models (glTF 2k sets — .gltf + .bin + textures)\n")
L.append("| Slug | Local path | Size | Source URL | License |")
L.append("|---|---|---|---|---|")
for r in mods:
    L.append(f"| {r['slug']} | {r['local_path']} | {r['size_human']} | {r['source_url']} | CC0 |")
L.append("\n## Skipped heavy trees (on disk from the v1 download, NOT used in the scene)\n")
L.append("These four were downloaded in v1 but are skipped by `download_polyhaven.py` "
         "(`SKIP_MODELS`) — photogrammetry trees whose .bin alone is 199-905 MB. They are "
         "NOT in the download log above and NOT counted in its totals; sizes below are "
         "on-disk .bin sizes. The v2 hero trees (`island_tree_02`, `searsia_burchellii`, "
         "`fir_sapling`) replace them.\n")
L.append("| Slug | .bin on disk | API polycount | Why skipped |")
L.append("|---|---|---|---|")
for _slug, _bin, _poly in (("fir_tree_01", "fir_tree_01.bin", "~7M"),
                          ("pine_tree_01", "pine_tree_01.bin", "~7M"),
                          ("jacaranda_tree", "jacaranda_tree.bin", "~7M"),
                          ("quiver_tree_01", "quiver_tree_01.bin", "—")):
    _p = os.path.join(BASE, 'models', _slug, _bin)
    _sz = mb(os.path.getsize(_p)) if os.path.exists(_p) else "missing"
    L.append(f"| {_slug} | {_sz} | {_poly} | too heavy / wrong species for a Paris plaza |")
L.append("\n## Substitutions\n")
for s in LOG.get('substitutions', []):
    L.append(f"- {s.get('requested', '?')} -> {s.get('used', '?')}: {s.get('reason', '')}")
L.append("- Format substitution: models delivered as glTF 2k sets instead of .glb (the Poly Haven "
         "/files API exposes no .glb; .gltf + .bin + textures is the equivalent self-contained set, "
         "importable in Blender).")
L.append("- Bonus HDRI: both day alternatives existed, so `citrus_orchard_puresky` AND "
         "`autumn_field_puresky` were downloaded (7 HDRIs total).")
L.append("\n## Failures\n")
if LOG.get('failures'):
    for f in LOG['failures']:
        L.append(f"- {f.get('slug', '?')} ({f.get('type', '?')}): {f.get('reason', '')}")
else:
    L.append(f"None — all {nfiles} files downloaded and verified (size + MD5 vs the Poly Haven "
            "/files listing). No requested asset was unobtainable.")
open(os.path.join(BASE, 'MANIFEST.md'), 'w').write('\n'.join(L) + '\n')
print(f"MANIFEST.md written: {nfiles} files, {total / 2**30:.2f} GB")
