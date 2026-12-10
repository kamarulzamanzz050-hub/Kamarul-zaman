"""Operasi gambar bersama untuk pipeline aset stickman (tanpa scipy)."""
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

WHITE_MIN = 215      # piksel dianggap "putih" kalau R,G,B semua > nilai ini
ALPHA_SOLID = 200


def load_rgba(path):
    return np.array(Image.open(path).convert("RGBA"))


def white_mask(a):
    return (a[..., 3] > ALPHA_SOLID) & (a[..., :3].min(axis=2) > WHITE_MIN)


def label_components(mask, min_area=200):
    """Komponen terhubung 4-arah. Return list dict: area, bbox, seed (x,y), pixels (ys,xs)."""
    H, W = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    comps = []
    ys0, xs0 = np.where(mask)
    for y0, x0 in zip(ys0, xs0):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        py, px = [], []
        while q:
            y, x = q.popleft()
            py.append(y)
            px.append(x)
            if y + 1 < H and mask[y + 1, x] and not seen[y + 1, x]:
                seen[y + 1, x] = True; q.append((y + 1, x))
            if y > 0 and mask[y - 1, x] and not seen[y - 1, x]:
                seen[y - 1, x] = True; q.append((y - 1, x))
            if x + 1 < W and mask[y, x + 1] and not seen[y, x + 1]:
                seen[y, x + 1] = True; q.append((y, x + 1))
            if x > 0 and mask[y, x - 1] and not seen[y, x - 1]:
                seen[y, x - 1] = True; q.append((y, x - 1))
        if len(py) < min_area:
            continue
        py, px = np.array(py), np.array(px)
        x0b, x1b, y0b, y1b = int(px.min()), int(px.max()), int(py.min()), int(py.max())
        w, h = x1b - x0b + 1, y1b - y0b + 1
        comps.append(dict(
            area=int(len(py)), bbox=[x0b, y0b, x1b, y1b], seed=[int(x0), int(y0)],
            round=round(len(py) / (np.pi * w * h / 4), 2), aspect=round(w / h, 2),
            ys=py, xs=px,
        ))
    return comps


def find_head(comps, top_frac_limit=None):
    """Kepala = komponen putih terbesar yang bulat."""
    heads = [c for c in comps if 0.8 < c["aspect"] < 1.25 and c["round"] > 0.85 and c["area"] > 3000]
    return max(heads, key=lambda c: c["area"]) if heads else None


def wajah(a, min_frac=0.25, min_area=300):
    """Wajah = bidang putih paling atas yang cukup besar (>= min_frac x bidang putih terbesar).
    Berlaku untuk semua tokoh: kepala bulat Stiko/Adik, wajah di bawah topi Bimo, wajah oval di dalam
    hijab Emak/Mira, dahi di atas kacamata Pak Bos. Ukuran yang stabil antar frame: tinggi (h)."""
    comps = label_components(white_mask(a), min_area=min_area)
    if not comps:
        return None
    besar = max(c["area"] for c in comps)
    c = min((c for c in comps if c["area"] >= min_frac * besar), key=lambda c: c["bbox"][1])
    x0, y0, x1, y1 = c["bbox"]
    area = c["area"]
    # wajah terbelah garis kacamata / kumis: gabung bidang di bawahnya yang selebar & sejajar
    for d in sorted(comps, key=lambda d: d["bbox"][1]):
        if d is c or d["area"] < 0.05 * besar:
            continue
        bx0, by0, bx1, by1 = d["bbox"]
        w0 = x1 - x0 + 1
        if (by0 >= y0 and by0 - y1 <= 0.25 * w0 and bx1 - bx0 + 1 >= 0.5 * w0
                and min(x1, bx1) - max(x0, bx0) > 0.6 * min(w0, bx1 - bx0 + 1)
                and max(y1, by1) - y0 + 1 <= 1.3 * (max(x1, bx1) - min(x0, bx0) + 1)):
            x0, y0, x1, y1 = min(x0, bx0), y0, max(x1, bx1), max(y1, by1)
            area += d["area"]
    return dict(cx=round((x0 + x1) / 2, 1), cy=round((y0 + y1) / 2, 1), w=x1 - x0 + 1, h=y1 - y0 + 1,
                area=area)


def fill_from_seed(mask, seed):
    """Region 4-arah pada mask yang memuat seed (x,y). Return mask boolean."""
    x, y = seed
    out = np.zeros_like(mask, dtype=bool)
    if not mask[y, x]:
        return out
    H, W = mask.shape
    q = deque([(y, x)])
    out[y, x] = True
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
            if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True
                q.append((ny, nx))
    return out


def luma(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _min3(m):
    return np.array(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3))) > 127


def gauss(arr, sigma):
    """Blur Gaussian terpisah (float32) tanpa scipy."""
    r = max(1, int(np.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32)
    k /= k.sum()
    out = np.pad(arr.astype(np.float32), r, mode="edge")
    out = sum(k[i] * out[:, i:i + out.shape[1] - 2 * r] for i in range(2 * r + 1))
    out = sum(k[i] * out[i:i + out.shape[0] - 2 * r, :] for i in range(2 * r + 1))
    return out


def clean_edges(a, aa_radius=0.7):
    """Buang halo terang 1px di tepi garis gelap, lalu haluskan tepi (anti-alias).

    a: array RGBA uint8. Return array RGBA uint8 baru.
    """
    a = a.copy()
    solid = a[..., 3] >= 128
    rgb = a[..., :3].astype(np.float32)
    L = luma(rgb)
    # piksel tepi = solid tapi punya tetangga transparan
    inner = _min3(solid)
    edge = solid & ~inner
    # luma minimum tetangga 3x3 (hanya piksel solid)
    Lm = np.where(solid, L, 255).astype(np.uint8)
    Lmin = np.array(Image.fromarray(Lm).filter(ImageFilter.MinFilter(3))).astype(np.float32)
    fringe = edge & (L > 110) & (Lmin < 70) & (L - Lmin > 70)
    solid = solid & ~fringe
    # premultiplied blur (float, numpy) supaya warna tepi tidak kecampur putih
    alpha = solid.astype(np.float32)
    A = gauss(alpha, aa_radius)
    out_rgb = rgb.copy()
    halo = (A > 0.004) & ~solid | (solid & (A < 0.999))
    for c in range(3):
        P = gauss(rgb[..., c] * alpha, aa_radius)
        col = np.where(A > 1e-4, P / np.maximum(A, 1e-4), 0)
        out_rgb[..., c] = np.where(halo, col, rgb[..., c])
    # alpha akhir: interior tetap 255, tepi halus
    new_alpha = np.where(solid & (A >= 0.5), np.maximum(A, 0.5), A)
    new_alpha = np.where(inner & solid, 1.0, new_alpha)
    a[..., :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    a[..., 3] = np.clip(new_alpha * 255 + 0.5, 0, 255).astype(np.uint8)
    a[a[..., 3] == 0, :3] = 0
    return a


def remove_white_background(a, tol=235):
    """Untuk gambar mentah latar putih: buat transparan semua putih yang terhubung ke tepi gambar."""
    near_white = a[..., :3].min(axis=2) > tol
    H, W = near_white.shape
    outside = np.zeros_like(near_white)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if near_white[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if near_white[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
            if 0 <= ny < H and 0 <= nx < W and near_white[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))
    a = a.copy()
    a[outside, 3] = 0
    return a


def bbox_of(a, thr=16):
    ys, xs = np.where(a[..., 3] > thr)
    if not len(ys):
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def defringe_soft(a):
    """Untuk gambar yang tepinya sudah halus (alpha bertingkat): warna halo terang di tepi
    garis gelap diganti warna garis, alpha tidak diubah."""
    a = a.copy()
    al = a[..., 3]
    rgb = a[..., :3].astype(np.float32)
    L = luma(rgb)
    solid = al > 128
    near_clear = ~_min3(al > 8)
    edge = (al > 0) & ((al < 250) | near_clear)
    Lm = np.where(solid, L, 255).astype(np.uint8)
    Lmin = np.array(Image.fromarray(Lm).filter(ImageFilter.MinFilter(5))).astype(np.float32)
    fringe = edge & (L > 110) & (Lmin < 70) & (L - Lmin > 70)
    for c in range(3):
        a[..., c] = np.where(fringe, Lmin, a[..., c]).astype(np.uint8)
    return a


def remove_green_background(a, tol=1.6):
    """Untuk gambar mentah latar hijau (green screen): buang hijau yang nyambung ke tepi + kurangi tumpahan hijau."""
    rgb = a[..., :3].astype(np.int32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green = (g > 120) & (g > r * tol) & (g > b * tol)
    H, W = green.shape
    outside = np.zeros_like(green)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if green[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if green[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
            if 0 <= ny < H and 0 <= nx < W and green[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))
    a = a.copy()
    a[outside, 3] = 0
    # despill: hijau berlebih di piksel sisa dibatasi ke max(R, B)
    spill = (~outside) & (g > np.maximum(r, b))
    a[..., 1] = np.where(spill, np.maximum(r, b), g).astype(np.uint8)
    return a
