"""Pipeline perbaikan aset stickman: assets_src/ (mentah dari Gemini) -> assets/ (siap mesin).

Jalankan:  python3 asset_pipeline/build_assets.py

Yang dikerjakan:
  1. Bolongan putih tertutup (sela lengan-badan, sela kaki, dll) dijadikan transparan
     berdasarkan seed di gap_config.json, plus garis putih tipis (<=3 px) otomatis.
  2. Halo putih 1 px di tepi garis dibuang, tepi dihaluskan (anti-alias).
  3. Pose: skala kepala disamakan (190 px) dan kaki ditapakkan di lantai y=926.
  4. Frame animasi: skala disamakan dengan pose, posisi dikunci per animasi
     (kepala / kaki / kursi / pusat massa) supaya tidak goyang, lantai y=926.
  5. Master tokoh pendukung diskalakan sesuai tinggi di lineup (skala pemeran).
  6. Gambar mentah baru yang masih berlatar putih / hijau otomatis dibuang latarnya.
Hasil ukuran & transformasi dicatat di asset_pipeline/build_log.json (dipakai build_manifest.py).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imgops as O  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "assets_src"
OUT = REPO / "assets"
CFG = json.loads((Path(__file__).resolve().parent / "gap_config.json").read_text())

CANVAS = 1080
GROUND_Y = 926          # baris piksel paling bawah kaki
CENTER_X = 540
HEAD_W = 190            # lebar dalam kepala Stiko di skala pose
STIKO_H = 718           # tinggi Stiko berdiri (ujung kepala s/d telapak), piksel
SRC_FRAME_GROUND = 979  # lantai di frame animasi mentah
AIRBORNE_POSES = {"pose_13_lompat_senang", "pose_17_tersandung", "pose_23_kaget"}

# Tinggi di karakter_lineup_semua.png (diukur): dipakai untuk skala pemeran.
LINEUP_H = {"pakbos": 739, "emak": 665, "stiko": 649, "mira": 623, "bimo": 586, "adik": 420}

ANIMS = {
    # scale: mix = kompromi kepala & tinggi, head = samakan kepala, expr = samakan ke ekspresi_01
    # anchor: titik yang dikunci di x=540 tiap frame
    "anim_01_jalan":         dict(scale="mix",  anchor="head"),
    "anim_02_lari":          dict(scale="head", anchor="head"),
    "anim_03_lompat":        dict(scale="head", anchor="com"),
    "anim_04_melambai":      dict(scale="mix",  anchor="feet"),
    "anim_05_bicara_gestur": dict(scale="mix",  anchor="feet"),
    "anim_06_tinju":         dict(scale="mix",  anchor="feet"),
    "anim_07_jatuh":         dict(scale="head", anchor="bbox", ground_frames=[1, 5]),
    "anim_08_duduk":         dict(scale="mix",  anchor="chair"),
    "anim_09_mulut":         dict(scale="expr", anchor="expr"),
    "anim_10_kedip":         dict(scale="expr", anchor="expr"),
}

SUPPORT = ("emak", "bimo", "pakbos", "adik", "mira")
CAST = {}   # diisi build_characters: skala master tiap tokoh + ukuran wajah acuan

log = {"conventions": dict(canvas=CANVAS, ground_y=GROUND_Y, center_x=CENTER_X, head_w=HEAD_W, stiko_h=STIKO_H),
       "assets": {}, "warnings": []}


def warn(msg):
    log["warnings"].append(msg)
    print("  ! " + msg)


# ---------------------------------------------------------------- pembersihan

def strip_raw_background(a, rel):
    """Gambar mentah tanpa transparansi: buang latar putih / hijau yang nyambung ke tepi."""
    if a[..., 3].min() < 255:
        return a
    corners = np.array([a[0, 0, :3], a[0, -1, :3], a[-1, 0, :3], a[-1, -1, :3]]).astype(int)
    if (corners.min(axis=1) > 235).all():
        warn(f"{rel}: latar putih dibuang otomatis")
        return O.remove_white_background(a)
    g = corners[:, 1]
    if ((g > 150) & (g > corners[:, 0] * 1.6) & (g > corners[:, 2] * 1.6)).all():
        warn(f"{rel}: latar hijau dibuang otomatis")
        return O.remove_green_background(a)
    return a


def fill_gaps(a, rel):
    a = a.copy()
    wm = O.white_mask(a)
    n = 0
    for g in CFG["files"].get(rel, []):
        region = O.fill_from_seed(wm, g["seed"])
        area = int(region.sum())
        if area == 0 or not (0.6 * g["area"] <= area <= 1.6 * g["area"]):
            warn(f"{rel}: bolongan di seed {g['seed']} luasnya {area} (review {g['area']}), dilewati")
            continue
        a[region, 3] = 0
        n += 1
    # garis putih tipis panjang (sisa tepi) dibersihkan otomatis
    for c in O.label_components(O.white_mask(a), min_area=100):
        x0, y0, x1, y1 = c["bbox"]
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if min(w, h) <= 3 and max(w, h) >= 40:
            a[c["ys"], c["xs"], 3] = 0
            n += 1
    return a, n


def remove_wall(a, spec):
    """pose_40: buang tembok abu-abu + garis tepinya, sisakan jari yang memegang tepi tembok."""
    a = a.copy()
    rgb = a[..., :3].astype(int)
    wr, wg, wb = spec["wall_rgb"]
    wall = (np.abs(rgb[..., 0] - wr) < 10) & (np.abs(rgb[..., 1] - wg) < 10) & (np.abs(rgb[..., 2] - wb) < 10)
    H, W = wall.shape
    xs = np.arange(W)[None, :].repeat(H, 0)
    ys = np.arange(H)[:, None].repeat(W, 1)
    x0, x1 = spec["edge_x0"], spec["edge_x1"]
    r0, r1 = spec["keep_rows"]
    hand_rows = (ys >= r0) & (ys <= r1)
    dark = O.luma(rgb.astype(np.float32)) < 70
    kill = (wall & (xs < x1)) | ((xs < x0) & ~(hand_rows & dark)) | ((xs >= x0) & (xs <= x1) & ~hand_rows)
    a[kill, 3] = 0
    return a


def clean(a):
    """Tepi: gambar beralpha biner -> buang halo + anti-alias; gambar beralpha halus -> buang halo saja."""
    al = a[..., 3]
    vis = (al > 0).sum()
    soft = ((al > 0) & (al < 255)).sum() / max(vis, 1)
    return O.defringe_soft(a) if soft > 0.01 else O.clean_edges(a)


# ---------------------------------------------------------------- ukuran & posisi

def head_of(a):
    h = O.find_head(O.label_components(O.white_mask(a), min_area=2000))
    if not h:
        return None
    x0, y0, x1, y1 = h["bbox"]
    return dict(x0=x0, y0=y0, x1=x1, y1=y1, w=x1 - x0 + 1, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2)


def face_size(a):
    """Ukuran wajah/kepala putih paling atas (dipakai untuk tokoh pendukung yang kepalanya tidak bulat)."""
    comps = O.label_components(O.white_mask(a), min_area=1500)
    if not comps:
        return None
    c = min(comps, key=lambda c: c["bbox"][1])
    x0, y0, x1, y1 = c["bbox"]
    return max(x1 - x0 + 1, y1 - y0 + 1)


def feet_x(a, band=40):
    bb = O.bbox_of(a, 128)
    al = a[bb[3] - band:bb[3] + 1, :, 3] > 128
    xs = np.where(al)[1]
    return float(xs.mean())


def com_x(a):
    xs = np.where(a[..., 3] > 128)[1]
    return float(xs.mean())


def chair_xy(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    brown = (a[..., 3] > 128) & (r > 110) & (r > g + 25) & (g > b + 15) & (b < 120)
    ys, xs = np.where(brown)
    return float(xs.mean()), float(ys.mean())


def transform(a, s, ax, ay, tx, ty, size=(CANVAS, CANVAS)):
    """Skala s di sekitar titik (ax, ay) sumber, lalu titik itu ditaruh di (tx, ty) kanvas."""
    im = Image.fromarray(a, "RGBA")
    if abs(s - 1) > 1e-3:
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    ox, oy = round(tx - ax * s), round(ty - ay * s)
    return paste(np.array(im), ox, oy, size)


def head_only(a, head):
    """Sisakan kepala saja (lingkaran garis luar kepala) supaya bisa ditumpuk di atas ekspresi/pose."""
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - head["cx"], yy - head["cy"])
    R = head["w"] / 2 + 0.075 * head["w"] + 3
    k = np.clip(R - d, 0, 1)
    a = a.copy()
    a[..., 3] = (a[..., 3] * k).astype(np.uint8)
    return a


def paste(src, ox, oy, size=(CANVAS, CANVAS)):
    W, H = size
    out = np.zeros((H, W, 4), np.uint8)
    sx0, sy0 = max(0, -ox), max(0, -oy)
    dx0, dy0 = max(0, ox), max(0, oy)
    w = min(src.shape[1] - sx0, W - dx0)
    h = min(src.shape[0] - sy0, H - dy0)
    if w > 0 and h > 0:
        out[dy0:dy0 + h, dx0:dx0 + w] = src[sy0:sy0 + h, sx0:sx0 + w]
    return out


def save(a, path, rel, **meta):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a, "RGBA").save(path, optimize=True)
    key = str(path.relative_to(OUT))
    bb = O.bbox_of(a, 128)
    meta.update(src=rel, bbox=bb)
    log["assets"][key] = meta
    if bb and (bb[0] <= 0 or bb[2] >= a.shape[1] - 1 or bb[1] <= 0) and not meta.get("edge_ok"):
        warn(f"{key}: konten menyentuh tepi kanvas {bb}")


def load(rel):
    a = O.load_rgba(SRC / rel)
    return strip_raw_background(a, rel)


# ---------------------------------------------------------------- per kategori

def build_poses():
    print("pose ...")
    for p in sorted((SRC / "02_pose").glob("*.png")):
        rel = str(p.relative_to(SRC))
        a, ngap = fill_gaps(load(rel), rel)
        special = CFG.get("special", {}).get(rel, {})
        if "remove_wall" in special:
            a = remove_wall(a, special["remove_wall"])
        m = re.match(r"pose_(%s)_\d+_" % "|".join(SUPPORT), p.stem)
        tokoh = m.group(1) if m else "stiko"
        s = 1.0
        if tokoh == "stiko":
            head = head_of(a)
            if head and 120 < head["w"] < 320 and abs(head["w"] - HEAD_W) > 5:
                s = HEAD_W / head["w"]
        else:  # samakan ukuran wajah dengan master tokoh itu (sudah skala pemeran)
            ref, fs = CAST[tokoh], face_size(a)
            s = ref["scale"]
            if ref["face"] and fs:
                s2 = ref["face"] / fs
                if abs(s2 / ref["scale"] - 1) < 0.35:
                    s = s2
                else:
                    warn(f"{rel}: ukuran wajah aneh, pakai skala master {ref['scale']:.2f}")
        a = clean(a)
        bb = O.bbox_of(a, 128)
        cx = (bb[0] + bb[2]) / 2
        grounded = p.stem not in AIRBORNE_POSES
        # skala di sekitar titik tengah-bawah; posisi x pose dipertahankan
        out = transform(a, s, cx, bb[3], cx, GROUND_Y if grounded else bb[3])
        h2 = head_of(out)
        save(out, OUT / "pose" / p.name, rel, tokoh=tokoh, gaps_cleared=ngap, scale=round(s, 3), grounded=grounded,
             src_bottom=bb[3], head=h2, edge_ok="remove_wall" in special,
             cut_edge_x=(special["remove_wall"]["edge_x1"] if "remove_wall" in special else None))


def build_expressions():
    print("ekspresi ...")
    for p in sorted((SRC / "03_ekspresi").glob("*.png")):
        rel = str(p.relative_to(SRC))
        a, ngap = fill_gaps(load(rel), rel)
        a = clean(a)
        save(a, OUT / "ekspresi" / p.name, rel, gaps_cleared=ngap, head=head_of(a), edge_ok=True)


def build_props_effects():
    for sub, dst in (("05_props", "props"), ("05_efek", "efek")):
        print(dst, "...")
        for p in sorted((SRC / sub).glob("*.png")):
            rel = str(p.relative_to(SRC))
            a, ngap = fill_gaps(load(rel), rel)
            a = clean(a)
            save(a, OUT / dst / p.name, rel, gaps_cleared=ngap, edge_ok=True)


def build_characters():
    print("karakter ...")
    for p in sorted((SRC / "01_karakter").glob("*.png")):
        rel = str(p.relative_to(SRC))
        a, ngap = fill_gaps(load(rel), rel)
        a = clean(a)
        name = p.stem.replace("karakter_", "").replace("_master", "")
        if p.stem.endswith("_master"):
            bb = O.bbox_of(a, 128)
            h = bb[3] - bb[1] + 1
            target = STIKO_H * LINEUP_H[name] / LINEUP_H["stiko"]
            s = 1.0 if name == "stiko" else target / h
            cx = (bb[0] + bb[2]) / 2
            out = transform(a, s, cx, bb[3], CENTER_X, GROUND_Y)
            CAST[name] = dict(scale=s, face=face_size(out))
            save(out, OUT / "karakter" / p.name, rel, scale=round(s, 3), height_px=round(h * s),
                 cast_ratio=round(LINEUP_H[name] / LINEUP_H["stiko"], 3), head=head_of(out))
        else:  # lineup & turnaround: referensi, ukuran tetap
            save(a, OUT / "karakter" / p.name, rel, reference=True, edge_ok=True)


def build_animations():
    print("animasi ...")
    e01 = head_of(O.load_rgba(SRC / "03_ekspresi" / "ekspresi_01_netral.png"))
    for slug, spec in ANIMS.items():
        files = sorted((SRC / "06_frames" / slug).glob("frame_*.png"))
        rels = [str(f.relative_to(SRC)) for f in files]
        frames = []
        for rel in rels:
            a, ngap = fill_gaps(load(rel), rel)
            frames.append(clean(a))
        heads = [head_of(a) for a in frames]
        good = [h for h in heads if h and 120 < h["w"] < 600]
        hw = float(np.median([h["w"] for h in good]))
        if spec["scale"] == "expr":
            s = e01["w"] / hw
        elif spec["scale"] == "head":
            s = HEAD_W / hw
        else:
            top = min(h["y0"] for h in good) - 0.068 * hw   # tepi luar kepala
            stand_h = SRC_FRAME_GROUND - top + 1
            s = float(np.sqrt((HEAD_W / hw) * (STIKO_H / stand_h)))
        outs = []
        for i, (a, h) in enumerate(zip(frames, heads), start=1):
            bb = O.bbox_of(a, 128)
            if spec["anchor"] == "expr":
                hh = h if h and abs(h["w"] - hw) < 8 else None
                ax, ay = (hh["cx"], hh["cy"]) if hh else (CANVAS / 2, CANVAS / 2)
                out = head_only(transform(a, s, ax, ay, e01["cx"], e01["cy"]), e01)
                outs.append((out, dict(anchor=[round(ax), round(ay)], overlay_head=True)))
                continue
            if spec["anchor"] == "head":
                ax = h["cx"] if h else (bb[0] + bb[2]) / 2
            elif spec["anchor"] == "feet":
                ax = feet_x(a)
            elif spec["anchor"] == "com":
                ax = com_x(a)
            elif spec["anchor"] == "chair":
                ax = chair_xy(a)[0]
            else:
                ax = CANVAS / 2
            ay = SRC_FRAME_GROUND
            if i in spec.get("ground_frames", []):
                ay = bb[3]
            out = transform(a, s, ax, ay, CENTER_X, GROUND_Y)
            ob = O.bbox_of(out, 128)
            if ob and ob[1] < 2:  # puncak lompatan jangan terpotong
                shift = 2 - ob[1]
                out = paste(out, 0, shift)
            outs.append((out, dict(anchor=[round(ax), ay])))
        for (out, meta), rel, f in zip(outs, rels, files):
            save(out, OUT / "anim" / slug / f.name, rel, scale=round(s, 3), head=head_of(out),
                 edge_ok=spec["anchor"] == "expr", **meta)


def main():
    build_characters()
    build_poses()
    build_expressions()
    build_props_effects()
    build_animations()
    (Path(__file__).resolve().parent / "build_log.json").write_text(json.dumps(log, indent=1, default=float))
    print(f"selesai: {len(log['assets'])} file, {len(log['warnings'])} peringatan")


if __name__ == "__main__":
    main()
