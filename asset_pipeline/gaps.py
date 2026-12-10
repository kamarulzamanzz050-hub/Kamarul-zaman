"""Alat bantu bolongan putih (sela lengan-badan, sela kaki) untuk gambar baru.

1) Lihat kandidat bolongan (gambar bernomor ditulis ke asset_pipeline/_review/):
     python3 asset_pipeline/gaps.py review                      # semua gambar yang belum direview
     python3 asset_pipeline/gaps.py review 02_pose/pose_45_tidur_selimut.png
2) Catat nomor yang memang bolongan (bukan wajah, perut Bimo, halaman buku, layar HP, dll):
     python3 asset_pipeline/gaps.py add 02_pose/pose_45_tidur_selimut.png 2 3
   Gambar yang sudah dicek dan tidak punya bolongan:
     python3 asset_pipeline/gaps.py add 02_pose/pose_50_memanjat.png
3) Jalankan build_assets.py lagi.

Frame animasi v2.0 (banyak sekali) dideteksi otomatis dulu, lalu dicek lewat gambar ringkasan:
     python3 asset_pipeline/gaps.py otomatis            # frame 06_frames/ yang belum pernah dicek
     python3 asset_pipeline/gaps.py otomatis anim_mira  # hanya folder yang namanya diawali ini
   Hasil per animasi di asset_pipeline/_review/otomatis/<animasi>.png:
   ungu = dijadikan transparan, biru muda = putih yang dibiarkan (bukan wajah). Kalau ada yang salah,
   betulkan per frame pakai `review` + `add` seperti di atas.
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


TOKOH_BADAN_PUTIH = {"bimo"}      # badan putih asli (bukan bolongan)


def _tokoh(rel):
    nama = Path(rel).parent.name           # anim_mira_04_lari / anim_12_kaget
    bag = nama.split("_")
    return "stiko" if bag[1].isdigit() else bag[1]


def _lubang(m):
    """piksel bukan-m yang tertutup m (lubang: mata, mulut di dalam wajah)."""
    pad = np.pad(~m, 1, constant_values=True).astype(np.uint8) * 255
    im = Image.fromarray(pad)
    ImageDraw.floodfill(im, (0, 0), 128)
    return np.array(im)[1:-1, 1:-1] == 255


def _lebar(m, r):
    g = m.copy()
    for _ in range(r):
        g[1:] |= g[:-1]; g[:-1] |= g[1:]; g[:, 1:] |= g[:, :-1]; g[:, :-1] |= g[:, 1:]
    return g


def tebal_garis(gelap):
    """Perkiraan tebal garis hitam (px): berapa kali dikikis sampai 80% piksel gelap hilang."""
    g = gelap.copy()
    n0 = g.sum()
    for i in range(1, 40):
        g[1:] &= g[:-1]; g[:-1] &= g[1:]; g[:, 1:] &= g[:, :-1]; g[:, :-1] &= g[:, 1:]
        if g.sum() < 0.2 * n0:
            return 2 * i
    return 80


def klasifikasi(a, tokoh):
    """Bagi komponen putih jadi: wajah, simpan (putih asli), bolongan (jadi transparan)."""
    comps = O.label_components(O.white_mask(a), min_area=150)
    gelap = (a[..., 3] > 200) & (O.luma(a[..., :3].astype(np.float32)) < 90)
    bening = a[..., 3] < 40
    H, W = gelap.shape
    jangkau = tebal_garis(gelap) + 18      # cincin harus melewati garis tebal di sebelah bolongan
    for c in comps:
        x0, y0, x1, y1 = c["bbox"]
        m = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
        m[c["ys"] - y0, c["xs"] - x0] = True
        lub = _lubang(m)
        g = gelap[y0:y1 + 1, x0:x1 + 1]
        c["fitur"] = 0
        if lub.any():   # hanya lubang kecil (mata, mulut) yang dihitung, bukan tangan yang dikelilingi
            for h in O.label_components(lub, min_area=8):
                if h["area"] <= 0.12 * c["area"]:
                    c["fitur"] += int(g[h["ys"], h["xs"]].sum())
        c["cx"], c["cy"] = float(c["xs"].mean()), float(c["ys"].mean())
    calon = [c for c in comps if c["fitur"] >= max(30, 0.003 * c["area"]) and c["area"] >= 1500]
    wajah, lingkar = [], []
    if calon:
        besar = max(c["area"] for c in calon)
        utama = min((c for c in calon if c["area"] >= 0.3 * besar), key=lambda c: c["cy"])
        x0, y0, x1, y1 = utama["bbox"]
        lingkar.append(((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 * 1.08))
        wajah = [utama]
    luas_wajah = max([c["area"] for c in wajah], default=0)
    hasil = []
    for c in comps:
        if c in wajah:
            hasil.append(("wajah", c)); continue
        if any(np.hypot(c["cx"] - x, c["cy"] - y) < r for x, y, r in lingkar):
            hasil.append(("wajah", c)); continue      # gigi, putih mata, sela rambut
        bulat = c["round"] > 0.8 and 0.7 < c["aspect"] < 1.4
        if bulat and not wajah and c["area"] >= 6000:
            hasil.append(("simpan", c)); continue     # kepala dari belakang
        if tokoh in TOKOH_BADAN_PUTIH and c["area"] >= 0.5 * max(luas_wajah, 4000):
            hasil.append(("simpan", c)); continue     # perut Bimo
        x0, y0, x1, y1 = c["bbox"]
        pad = jangkau + 4
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W - 1, x1 + pad), min(H - 1, y1 + pad)
        m = np.zeros((Y1 - Y0 + 1, X1 - X0 + 1), bool)
        m[c["ys"] - Y0, c["xs"] - X0] = True
        cincin = _lebar(m, jangkau) & ~_lebar(m, 3)
        frac = (cincin & bening[Y0:Y1 + 1, X0:X1 + 1]).sum() / max(1, cincin.sum())
        c["bening"] = round(float(frac), 3)
        hasil.append(("bolongan" if frac >= 0.12 else "simpan", c))
    return hasil


def _satu(rel):
    a = O.load_rgba(SRC / rel)
    return rel, a, klasifikasi(a, _tokoh(rel))


def otomatis(awalan="", ulang=False):
    from multiprocessing import Pool
    cfg = load_cfg()
    done = set(cfg["files"]) | set(cfg["reviewed"])
    folders = sorted(d for d in (SRC / "06_frames").iterdir() if d.is_dir() and d.name.startswith(awalan or "anim_"))
    out_dir = REVIEW / "otomatis"
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for d in folders:
        rels = [str(p.relative_to(SRC)) for p in sorted(d.glob("frame_*.png"))]
        rels = [r for r in rels if ulang or r not in done]
        if not rels:
            continue
        with Pool(4) as pool:
            res = pool.map(_satu, rels)
        tiles = []
        for rel, a, hasil in res:
            ent = [{"seed": c["seed"], "area": c["area"], "bbox": c["bbox"]} for k, c in hasil if k == "bolongan"]
            if ent:
                cfg["files"][rel] = ent
            else:
                cfg["files"].pop(rel, None)
            if rel not in cfg["reviewed"]:
                cfg["reviewed"].append(rel)
            total += len(ent)
            vis = a.copy()
            for k, c in hasil:
                if k == "bolongan":
                    vis[c["ys"], c["xs"]] = (230, 0, 200, 255)
                elif k == "simpan":
                    vis[c["ys"], c["xs"]] = (90, 220, 255, 255)
            t = Image.new("RGBA", vis.shape[1::-1], (70, 80, 95, 255))
            t.alpha_composite(Image.fromarray(vis))
            tiles.append(t.convert("RGB").resize((270, 270)))
        strip = Image.new("RGB", (270 * len(tiles), 270))
        for i, t in enumerate(tiles):
            strip.paste(t, (270 * i, 0))
        strip.save(out_dir / f"{d.name}.png")
    CFG_PATH.write_text(json.dumps(cfg, indent=1))
    print(f"{len(folders)} folder dicek, {total} bolongan dicatat -> {out_dir.relative_to(HERE.parent)}")


def add(rel, ids):
    cfg = load_cfg()
    _, comps = components(rel)
    entries = []
    for i in ids:
        c = comps[int(i)]
        entries.append({"seed": c["seed"], "area": c["area"], "bbox": c["bbox"]})
    if entries:
        cfg["files"][rel] = entries
    else:
        cfg["files"].pop(rel, None)   # dicek: tidak ada bolongan
    if rel not in cfg["reviewed"]:
        cfg["reviewed"].append(rel)
    CFG_PATH.write_text(json.dumps(cfg, indent=1))
    print(f"{rel}: {len(entries)} bolongan dicatat")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "otomatis":
        args = [x for x in sys.argv[2:] if not x.startswith("--")]
        otomatis(args[0] if args else "", ulang="--ulang" in sys.argv)
        sys.exit(0)
    if len(sys.argv) < 2 or sys.argv[1] not in ("review", "add"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "review":
        review(sys.argv[2:])
    else:
        add(sys.argv[2], sys.argv[3:])
