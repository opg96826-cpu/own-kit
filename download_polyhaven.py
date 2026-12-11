#!/usr/bin/env python3
"""Poly Haven CC0 downloader for own-kit (Ricks-Clips-style Blender kit).
Verifies each slug via /info, downloads via /files URLs, verifies size/md5.
Models: API exposes .gltf (+ .bin + texture includes), NOT .glb -> download
the 2k glTF set (Blender imports .gltf natively). Recorded as substitution.
"""
import json, os, sys, hashlib, time, urllib.request, urllib.error

BASE = os.environ.get("OWNKIT_ASSETS", os.path.expanduser("~/workspace/ricks-clips-style/own-kit/assets"))
UA = {"User-Agent": "own-kit-builder/1.0"}
API = "https://api.polyhaven.com"
# Proxy only when explicitly requested (this VM's egress proxy). On Kaggle
# (direct internet) leave it unset so downloads go direct.
if os.environ.get("USE_HATCH_PROXY") == "1":
    os.environ["https_proxy"] = "http://hatch-egress-proxy:3128"
    os.environ["http_proxy"] = "http://hatch-egress-proxy:3128"

HDRIS = ["kloppenheim_06_puresky", "belfast_sunset_puresky",
         "citrus_orchard_puresky", "autumn_field_puresky", "venice_sunset",
         "the_sky_is_on_fire", "kiara_8_sunset"]
# Photogrammetry trees are 7M polys / 170-640 MB each — unusable in a 6 GB VM
# and wasteful on Kaggle; the scene builds procedural low-poly trees instead.
SKIP_MODELS = {"fir_tree_01", "pine_tree_01", "jacaranda_tree", "quiver_tree_01"}
TEXTURES = ["cobblestone_01", "white_plaster_rough_01", "yellow_plaster",
            "grey_plaster", "clay_roof_tiles", "rusty_painted_metal",
            "metal_plate", "park_dirt", "grass_ground", "brown_planks_03",
            "brick_wall_02", "stone_tiles",
            # v2 realism upgrade (Dec 11): bark for built plane trees, extra rust
            # variation for the tower, dirt/leaf-litter ground, aged plaster.
            "bark_platanus", "bark_brown_01", "rusty_metal_02", "rust_coarse_01",
            "brown_mud_leaves_01", "dry_ground_01", "worn_mossy_plasterwall"]
MODELS = ["Barrel_01", "Barrel_02", "wooden_crate_01", "wooden_crate_02",
          "street_lamp_01", "street_lamp_02", "painted_wooden_bench",
          "fir_tree_01", "pine_tree_01", "shrub_01", "shrub_02", "rock_07",
          "boulder_01", "modular_urban_apartments_facade", "wooden_ladder",
          "metal_toolbox", "vintage_suitcase", "wicker_basket_01",
          "planter_box_01", "potted_plant_02", "old_military_crate",
          "wine_barrel_01", "hand_truck", "concrete_road_barrier",
          "jacaranda_tree", "quiver_tree_01", "grass_medium_01", "old_tyre",
          "measuring_tape_01", "wooden_bucket_01", "barrel_03",
          # v2 realism upgrade (Dec 11): HIGH-POLY hero trees, full poly kept.
          # island_tree_02 1,762,064 polys / searsia_burchellii 1,427,042 /
          # fir_sapling 433,021 (verified via /info). Instanced, never per-shot.
          "island_tree_02", "searsia_burchellii", "fir_sapling"]

LOG = {"hdris": [], "textures": [], "models": [],
       "substitutions": [], "failures": []}

def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def download(url, dest, expected_size=None, expected_md5=None):
    """Download once; return (ok, reason). Skips files already on disk verified."""
    if os.path.exists(dest) and expected_size and os.path.getsize(dest) == expected_size:
        if not expected_md5 or md5_of(dest) == expected_md5:
            return True, f"already on disk, verified {expected_size} bytes"
    last_err = None
    for attempt in (1, 2):
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            sz = os.path.getsize(dest)
            if sz == 0:
                raise ValueError("0-byte file")
            if expected_size and abs(sz - expected_size) > max(1024, expected_size // 100):
                raise ValueError(f"size mismatch got={sz} expected={expected_size}")
            if expected_md5 and md5_of(dest) != expected_md5:
                raise ValueError("md5 mismatch")
            return True, f"ok {sz} bytes"
        except Exception as e:
            last_err = e
            print(f"  attempt {attempt} failed {os.path.basename(dest)}: {e}", flush=True)
            if os.path.exists(dest):
                os.remove(dest)
            time.sleep(3)
    return False, f"failed after 2 attempts: {last_err}"

def check_info(slug):
    try:
        info = get_json(f"{API}/info/{slug}")
        return info
    except urllib.error.HTTPError as e:
        return None
    except Exception as e:
        print(f"  info error {slug}: {e}", flush=True)
        return None

def search_alt(query):
    """Return first search hit slug, or None."""
    try:
        res = get_json(f"{API}/search?q={urllib.request.quote(query)}")
        if res:
            return res[0]
    except Exception as e:
        print(f"  search error {query}: {e}", flush=True)
    return None

def pick_res(entry, res="2k"):
    """entry is dict res->fmt->fileinfo; prefer res then 1k, fmt jpg then png."""
    if res in entry:
        for fmt in ("jpg", "png", "exr"):
            if fmt in entry[res]:
                return entry[res][fmt]
    for r in ("1k", "4k"):
        if r in entry:
            for fmt in ("jpg", "png"):
                if fmt in entry[r]:
                    return entry[r][fmt]
    return None

def record(kind, slug, local, size, url, note=""):
    LOG[kind].append({"slug": slug, "type": kind, "local_path": local,
                      "size_bytes": size, "size_human": f"{size/1048576:.2f} MB",
                      "source_url": url, "license": "CC0", "note": note})

# ---------------- HDRIs ----------------
for slug in HDRIS:
    info = check_info(slug)
    if info is None:
        print(f"HDRI MISSING: {slug}", flush=True)
        LOG["failures"].append({"slug": slug, "type": "hdri",
                                "reason": "slug not found on Poly Haven (/info 404)"})
        continue
    files = get_json(f"{API}/files/{slug}")
    hdri = files.get("hdri", {})
    # HDRI layout is res -> {"hdr": {...}, "exr": {...}} (NOT res -> fmt)
    entry, chosen_res = None, None
    for r in ("2k", "1k", "4k"):
        if r in hdri and "hdr" in hdri[r]:
            entry, chosen_res = hdri[r]["hdr"], r
            break
    if not entry:
        print(f"HDRI no {chosen_res} hdr: {slug}", flush=True)
        LOG["failures"].append({"slug": slug, "type": "hdri",
                                "reason": "no 2k .hdr in /files listing"})
        continue
    dest = os.path.join(BASE, "hdris", f"{slug}_{chosen_res}.hdr")
    print(f"HDRI {slug} -> {dest} ({entry['size']/1048576:.1f} MB)", flush=True)
    ok, msg = download(entry["url"], dest, entry.get("size"), entry.get("md5"))
    if ok:
        record("hdris", slug, dest, os.path.getsize(dest), entry["url"])
    else:
        LOG["failures"].append({"slug": slug, "type": "hdri", "reason": msg})

# ---------------- Textures ----------------
for slug in TEXTURES:
    info = check_info(slug)
    use_slug = slug
    if info is None:
        # try _01 suffix variant, then search
        alt = None
        cand = slug if slug.endswith("_01") else slug + "_01"
        if check_info(cand) is not None:
            alt = cand
        else:
            hit = search_alt(slug.replace("_", " "))
            if hit:
                alt = hit
        if alt:
            print(f"TEXTURE SUB: {slug} -> {alt}", flush=True)
            LOG["substitutions"].append({"requested": slug, "used": alt,
                                         "reason": "requested slug not found; closest existing asset"})
            use_slug, info = alt, check_info(alt)
        else:
            print(f"TEXTURE MISSING: {slug}", flush=True)
            LOG["failures"].append({"slug": slug, "type": "texture",
                                    "reason": "slug not found; no close alternative in search"})
            continue
    files = get_json(f"{API}/files/{use_slug}")
    # maps: albedo=Diffuse, normal=nor_gl (else nor_dx), roughness=Rough,
    # AO + Displacement (v2: real cavity darkening + surface relief on every PBR).
    wanted = [("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("nor_dx", "nor_dx"),
              ("Rough", "rough"), ("AO", "ao"), ("Displacement", "disp")]
    got_any = False
    for key, tag in wanted:
        if key not in files:
            continue
        # skip nor_dx if we already got nor_gl
        if key == "nor_dx" and any("nor_gl" in r.get("local_path", "") for r in LOG["textures"] if r["slug"] == use_slug):
            continue
        entry = pick_res(files[key])
        if not entry:
            continue
        ext = entry["url"].split(".")[-1].split("?")[0]
        fname = f"{use_slug}_{tag}_2k.{ext}"
        dest = os.path.join(BASE, "textures", fname)
        print(f"TEX {use_slug} {tag} -> {fname} ({entry['size']/1048576:.2f} MB)", flush=True)
        ok, msg = download(entry["url"], dest, entry.get("size"), entry.get("md5"))
        if ok:
            record("textures", use_slug, dest, os.path.getsize(dest), entry["url"],
                   f"map={tag}" + (f" (sub for {slug})" if use_slug != slug else ""))
            got_any = True
        else:
            LOG["failures"].append({"slug": use_slug, "type": "texture",
                                    "reason": f"{tag} map: {msg}"})
    if not got_any:
        LOG["failures"].append({"slug": use_slug, "type": "texture",
                                "reason": "no usable 2k maps in /files listing"})

# ---------------- Leaf textures (from island_tree_01, 1k) ----------------
# The tree itself is 3.7M polys (unusable) but its leaf-sheet textures are
# perfect for our BUILT plane trees: real leaf diffuse + alpha cutout + normal.
# These are NOT in TEXTURES (not a standalone texture asset) so fetch directly.
try:
    _lf = get_json(f"{API}/files/island_tree_01")
    for _key, _tag, _fmt in [("leaves_diff", "leaves_diff", "jpg"),
                             ("leaves_alpha", "leaves_alpha", "png"),
                             ("leaves_nor_gl", "leaves_nor_gl", "jpg"),
                             ("branches_diff", "branches_diff", "png")]:
        _entry = _lf.get(_key, {}).get("1k", {}).get(_fmt)
        if not _entry:
            print(f"LEAF no {_key} 1k {_fmt}", flush=True)
            LOG["failures"].append({"slug": "island_tree_01", "type": "texture",
                                    "reason": f"leaf map {_key} missing"})
            continue
        _fname = f"island_tree_01_{_tag}_1k.{_fmt}"
        _dest = os.path.join(BASE, "textures", _fname)
        print(f"LEAF {_tag} -> {_fname} ({_entry['size']/1048576:.2f} MB)", flush=True)
        _ok, _msg = download(_entry["url"], _dest, _entry.get("size"), _entry.get("md5"))
        if _ok:
            record("textures", "island_tree_01", _dest, os.path.getsize(_dest),
                   _entry["url"], f"leaf map={_tag} (tree itself 3.7M polys, unusable)")
        else:
            LOG["failures"].append({"slug": "island_tree_01", "type": "texture",
                                    "reason": f"leaf {_tag}: {_msg}"})
except Exception as _e:
    print(f"LEAF fetch failed: {_e}", flush=True)
    LOG["failures"].append({"slug": "island_tree_01", "type": "texture",
                            "reason": f"leaf fetch: {_e}"})

# ---------------- Models (glTF 2k set) ----------------
for slug in MODELS:
    if slug in SKIP_MODELS:
        print(f"MODEL SKIP (too heavy, procedural trees used instead): {slug}", flush=True)
        LOG["substitutions"].append({"requested": slug, "used": "procedural build_tree()",
                                     "reason": "photogrammetry tree 7M polys / 170-640 MB; unusable"})
        continue
    info = check_info(slug)
    use_slug = slug
    if info is None:
        alt = None
        cand = slug if slug.endswith("_01") else slug + "_01"
        if check_info(cand) is not None:
            alt = cand
        else:
            hit = search_alt(slug.replace("_", " "))
            if hit:
                alt = hit
        if alt:
            print(f"MODEL SUB: {slug} -> {alt}", flush=True)
            LOG["substitutions"].append({"requested": slug, "used": alt,
                                         "reason": "requested slug not found; closest existing asset"})
            use_slug = alt
        else:
            print(f"MODEL MISSING: {slug}", flush=True)
            LOG["failures"].append({"slug": slug, "type": "model",
                                    "reason": "slug not found; no close alternative in search"})
            continue
    files = get_json(f"{API}/files/{use_slug}")
    gltf = files.get("gltf", {})
    entry = None
    chosen_res = None
    for r in ("2k", "1k", "4k"):
        if r in gltf and "gltf" in gltf[r]:
            entry, chosen_res = gltf[r]["gltf"], r
            break
    if not entry:
        print(f"MODEL no gltf: {use_slug}", flush=True)
        LOG["failures"].append({"slug": use_slug, "type": "model",
                                "reason": "no glTF entry in /files listing"})
        continue
    mdir = os.path.join(BASE, "models", use_slug)
    os.makedirs(mdir, exist_ok=True)
    items = [(os.path.basename(entry["url"]), entry)]
    for inc_name, inc in (entry.get("include") or {}).items():
        items.append((inc_name, inc))
    print(f"MODEL {use_slug} gltf {chosen_res} ({len(items)} files)", flush=True)
    n_ok = 0
    for name, inc in items:
        dest = os.path.join(mdir, name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        ok, msg = download(inc["url"], dest, inc.get("size"), inc.get("md5"))
        if ok:
            record("models", use_slug, dest, os.path.getsize(dest), inc["url"],
                   f"gltf {chosen_res} set" + (f" (sub for {slug})" if use_slug != slug else ""))
            n_ok += 1
        else:
            LOG["failures"].append({"slug": use_slug, "type": "model",
                                    "reason": f"file {name}: {msg}"})
    print(f"  {use_slug}: {n_ok}/{len(items)} files ok", flush=True)

log_path = os.path.join(BASE, "download_log.json")
with open(log_path, "w") as f:
    json.dump(LOG, f, indent=1)
total = sum(r["size_bytes"] for k in ("hdris", "textures", "models") for r in LOG[k])
n = sum(len(LOG[k]) for k in ("hdris", "textures", "models"))
print(f"DONE files={n} total_bytes={total} ({total/1073741824:.2f} GB) "
      f"subs={len(LOG['substitutions'])} failures={len(LOG['failures'])}", flush=True)
