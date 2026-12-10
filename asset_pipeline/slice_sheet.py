"""Potong sprite sheet Gemini (frame berjejer ke samping) jadi frame terpisah di assets_src/06_frames/.

Pakai:
  python3 asset_pipeline/slice_sheet.py --semua
      potong SEMUA sheet di assets_src/06_sheets/ yang belum punya frame. Jumlah frame diambil
      dari paket prompt (06_frame_animasi + 12_animasi_*). Tambah --paksa untuk memotong ulang
      sheet yang frame-nya sudah ada (misalnya setelah sheet di-generate ulang).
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


def pisah_komponen(a, expected):
    """Cadangan kalau frame bertumpuk di kolom yang sama (kaki lari melewati frame sebelah):
    pisah per komponen tersambung. Return list mask per frame (kiri->kanan) atau None."""
    solid = a[..., 3] > 128
    comps = sorted(O.label_components(solid, min_area=30), key=lambda c: -c["area"])
    if len(comps) < expected:
        return None
    big = comps[:expected]
    if big[-1]["area"] < 0.15 * big[0]["area"]:   # dua tokoh benar-benar nempel
        return None
    big.sort(key=lambda c: c["bbox"][0] + c["bbox"][2])
    masks = [np.zeros(solid.shape, bool) for _ in big]
    for m, c in zip(masks, big):
        m[c["ys"], c["xs"]] = True
    pusat = [(c["bbox"][0] + c["bbox"][2]) / 2 for c in big]
    for c in comps[expected:]:                      # serpihan (garis gerak, tetes keringat) ke tokoh terdekat
        cx, cy = c["xs"].mean(), c["ys"].mean()
        dalam = [i for i, b in enumerate(big) if b["bbox"][0] <= cx <= b["bbox"][2] and b["bbox"][1] <= cy <= b["bbox"][3]]
        cand = dalam or range(len(big))
        j = min(cand, key=lambda i: abs(pusat[i] - cx))
        masks[j][c["ys"], c["xs"]] = True
    soft = a[..., 3] > 0
    out = []
    for m in masks:                                 # ikutkan tepi anti-alias (alpha tipis) di sekitar tokoh
        g = m.copy()
        for _ in range(2):
            g[1:] |= g[:-1]; g[:-1] |= g[1:]; g[:, 1:] |= g[:, :-1]; g[:, :-1] |= g[:, 1:]
        out.append(g & soft)
    return out


def main(sheet_path, slug, expected=None):
    a = O.load_rgba(sheet_path)
    if a[..., 3].min() == 255:
        a = O.remove_white_background(a)
    solid = a[..., 3] > 128
    segs = segments(solid.sum(axis=0) > 2)
    figs = [(None, x0, x1) for x0, x1 in segs]
    if expected and len(segs) != int(expected):
        masks = pisah_komponen(a, int(expected))
        if masks is None:
            raise SystemExit(f"Ketemu {len(segs)} frame, harusnya {expected}. Cek sheet-nya (frame nempel?).")
        figs = []
        for m in masks:
            xs = np.where(m.any(axis=0))[0]
            figs.append((m, int(xs[0]), int(xs[-1])))
        print(f"  ({slug}: frame bertumpuk, dipisah per komponen)")
    boxes = []
    for m, x0, x1 in figs:
        sel = (m if m is not None else solid)[:, x0:x1 + 1] & solid[:, x0:x1 + 1]
        ys = np.where(sel.any(axis=1))[0]
        boxes.append((x0, int(ys[0]), x1, int(ys[-1])))
    base = max(b[3] for b in boxes)           # garis tanah bersama
    top = min(b[1] for b in boxes)
    s = STAND_H / (base - top + 1)
    out_dir = SRC / "06_frames" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.png"):
        old.unlink()
    for i, ((m, *_), (x0, y0, x1, y1)) in enumerate(zip(figs, boxes), 1):
        part = a[:, x0:x1 + 1].copy()
        if m is not None:
            part[~m[:, x0:x1 + 1], 3] = 0
        crop = Image.fromarray(part)        # tinggi penuh supaya posisi vertikal tetap
        crop = crop.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))), Image.LANCZOS)
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        ox = round(CANVAS / 2 - crop.width / 2)
        oy = round(GROUND - base * s)
        canvas.alpha_composite(crop, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
        canvas.save(out_dir / f"frame_{i:02d}.png")
    print(f"{len(boxes)} frame -> 06_frames/{slug} (skala {s:.2f})")


def jumlah_frame():
    """nama sheet -> jumlah frame, dari data paket prompt."""
    sys.path.insert(0, str(HERE.parent / "prompt_pack"))
    import data as D
    import data_animasi as DA
    t = {f"anim_{i:02d}_{a[0]}": len(a[4]) for i, a in enumerate(D.ANIMATIONS, 1)}
    t.update({sh["nama"]: len(sh["frames"]) for sh in DA.daftar_sheet()})
    return t


def semua(paksa=False):
    tabel = jumlah_frame()
    hasil = {"dipotong": [], "dilewati": [], "gagal": [], "tidak_dikenal": []}
    for sheet in sorted((SRC / "06_sheets").glob("*.png")):
        nama = sheet.stem
        if nama not in tabel:
            hasil["tidak_dikenal"].append(nama)
            continue
        frames = sorted((SRC / "06_frames" / nama).glob("frame_*.png"))
        if frames and not paksa:  # frame yang sudah ada tidak ditimpa (pakai --paksa untuk potong ulang)
            hasil["dilewati"].append(nama)
            continue
        try:
            main(sheet, nama, tabel[nama])
            hasil["dipotong"].append(nama)
        except SystemExit as e:
            print(f"  ! {nama}: {e}")
            hasil["gagal"].append(nama)
    print(f"dipotong {len(hasil['dipotong'])}, dilewati (sudah ada) {len(hasil['dilewati'])}, "
          f"gagal {len(hasil['gagal'])}")
    if hasil["tidak_dikenal"]:
        print("  nama tidak dikenal (cek 'Simpan sebagai'):", ", ".join(hasil["tidak_dikenal"]))
    return hasil


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--semua":
        semua(paksa="--paksa" in sys.argv)
        sys.exit(0)
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:4])
