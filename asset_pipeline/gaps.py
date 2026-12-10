"""Alat bantu bolongan putih (sela lengan-badan, sela kaki) untuk gambar baru.

1) Lihat kandidat bolongan (gambar bernomor ditulis ke asset_pipeline/_review/):
     python3 asset_pipeline/gaps.py review                      # semua gambar yang belum direview
     python3 asset_pipeline/gaps.py review 02_pose/pose_45_tidur_selimut.png
2) Catat nomor yang memang bolongan (bukan wajah, perut Bimo, halaman buku, layar HP, dll):
     python3 asset_pipeline/gaps.py add 02_pose/pose_45_tidur_selimut.png 2 3
   Gambar yang sudah dicek dan tidak punya bolongan:
     python3 asset_pipeline/gaps.py add 02_pose/pose_50_memanjat.png
3) Jalankan build_assets.py lagi.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import imgops as O  # noqa: E402

SRC = HERE.parent / "assets_src"
CFG_PATH = HERE / "gap_config.json"
REVIEW = HERE / "_review"
TARGET_DIRS = ["01_karakter", "02_pose", "03_ekspresi", "06_frames"]
COLORS = [(255, 0, 200), (0, 200, 255), (255, 140, 0), (0, 220, 90), (255, 60, 60), (150, 90, 255),
          (255, 230, 0), (0, 255, 200)]


def load_cfg():
    cfg = json.loads(CFG_PATH.read_text())
    cfg.setdefault("reviewed", [])
    return cfg


def components(rel):
    a = O.load_rgba(SRC / rel)
    if a[..., 3].min() == 255:  # gambar mentah latar putih
        a = O.remove_white_background(a)
    comps = sorted(O.label_components(O.white_mask(a), min_area=200), key=lambda c: (c["bbox"][1], c["bbox"][0]))
    return a, comps


def review(rels):
    cfg = load_cfg()
    if not rels:
        done = set(cfg["files"]) | set(cfg["reviewed"])
        rels = [str(p.relative_to(SRC)) for d in TARGET_DIRS for p in sorted((SRC / d).rglob("*.png"))]
        rels = [r for r in rels if r not in done]
    REVIEW.mkdir(exist_ok=True)
    font = ImageFont.load_default(size=30)
    n = 0
    for rel in rels:
        a, comps = components(rel)
        if not comps:
            continue
        vis = a.copy()
        for i, c in enumerate(comps):
            vis[c["ys"], c["xs"], :3] = COLORS[i % len(COLORS)]
        bg = Image.new("RGBA", (a.shape[1] * 2 + 20, a.shape[0]), (43, 47, 58, 255))
        bg.alpha_composite(Image.fromarray(a), (0, 0))
        bg.alpha_composite(Image.fromarray(vis), (a.shape[1] + 20, 0))
        d = ImageDraw.Draw(bg)
        for i, c in enumerate(comps):
            x, y = c["seed"]
            x += a.shape[1] + 20
            d.rectangle([x, y, x + 44, y + 36], fill=(0, 0, 0))
            d.text((x + 6, y + 2), str(i), fill=(255, 255, 255), font=font)
        out = REVIEW / (rel.replace("/", "__"))
        bg.convert("RGB").save(out)
        print(f"{rel}: {len(comps)} area putih -> {out.relative_to(HERE.parent)}")
        n += 1
    print(f"{n} gambar perlu dicek" if n else "Tidak ada gambar baru yang perlu dicek.")


def add(rel, ids):
    cfg = load_cfg()
    _, comps = components(rel)
    entries = []
    for i in ids:
        c = comps[int(i)]
        entries.append({"seed": c["seed"], "area": c["area"], "bbox": c["bbox"]})
    if entries:
        cfg["files"][rel] = entries
    if rel not in cfg["reviewed"]:
        cfg["reviewed"].append(rel)
    CFG_PATH.write_text(json.dumps(cfg, indent=1))
    print(f"{rel}: {len(entries)} bolongan dicatat")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("review", "add"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "review":
        review(sys.argv[2:])
    else:
        add(sys.argv[2], sys.argv[3:])
