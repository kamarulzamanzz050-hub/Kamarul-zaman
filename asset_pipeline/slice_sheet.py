"""Potong sprite sheet Gemini (frame berjejer ke samping) jadi frame terpisah di assets_src/06_frames/.

Pakai:
  python3 asset_pipeline/slice_sheet.py <sheet.png> <nama_animasi> [jumlah_frame]
  contoh: python3 asset_pipeline/slice_sheet.py ~/Downloads/anim_04_melambai.png anim_04_melambai 4

Frame lama di folder itu diganti. Tiap frame ditaruh di kanvas 1080x1080 dengan
telapak di y=979 (sama seperti frame mentah lain), lalu jalankan build_assets.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import imgops as O  # noqa: E402

SRC = HERE.parent / "assets_src"
CANVAS, GROUND, STAND_H = 1080, 979, 879


def segments(alpha_cols, min_gap=12, min_width=40):
    segs, start, gap = [], None, 0
    for x, filled in enumerate(alpha_cols):
        if filled:
            if start is None:
                start = x
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                segs.append((start, x - gap))
                start, gap = None, 0
    if start is not None:
        segs.append((start, len(alpha_cols) - 1 - gap))
    return [s for s in segs if s[1] - s[0] + 1 >= min_width]


def main(sheet_path, slug, expected=None):
    a = O.load_rgba(sheet_path)
    if a[..., 3].min() == 255:
        a = O.remove_white_background(a)
    solid = a[..., 3] > 128
    segs = segments(solid.sum(axis=0) > 2)
    if expected and len(segs) != int(expected):
        raise SystemExit(f"Ketemu {len(segs)} frame, harusnya {expected}. Cek sheet-nya (frame nempel?).")
    boxes = []
    for x0, x1 in segs:
        ys = np.where(solid[:, x0:x1 + 1].any(axis=1))[0]
        boxes.append((x0, int(ys[0]), x1, int(ys[-1])))
    base = max(b[3] for b in boxes)           # garis tanah bersama
    top = min(b[1] for b in boxes)
    s = STAND_H / (base - top + 1)
    out_dir = SRC / "06_frames" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.png"):
        old.unlink()
    for i, (x0, y0, x1, y1) in enumerate(boxes, 1):
        crop = Image.fromarray(a[:, x0:x1 + 1])        # tinggi penuh supaya posisi vertikal tetap
        crop = crop.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))), Image.LANCZOS)
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        ox = round(CANVAS / 2 - crop.width / 2)
        oy = round(GROUND - base * s)
        canvas.alpha_composite(crop, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
        canvas.save(out_dir / f"frame_{i:02d}.png")
    print(f"{len(boxes)} frame -> {out_dir.relative_to(HERE.parent)} (skala {s:.2f})")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:4])
