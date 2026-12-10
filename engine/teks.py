"""Teks layar (caption) dan teks di dalam balon kata."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parent / "fonts"
FONT_TEBAL = FONTS / "Inter-Black.otf"
FONT_BALON = FONTS / "Inter-ExtraBold.otf"


@lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(str(path), size)


def lebar_teks(b, f, ekstra=0):
    """Lebar satu baris; ekstra = tambahan jarak antar kata (garis tepi tebal 'memakan' spasi)."""
    return f.getlength(b) + ekstra * b.count(" ")


def bungkus(teks, f, lebar_max, ekstra=0):
    """Pecah teks jadi baris yang muat di lebar_max (per kata, baris baru manual pakai \\n)."""
    baris = []
    for para in str(teks).split("\n"):
        kata = para.split()
        cur = ""
        for k in kata:
            coba = (cur + " " + k).strip()
            if lebar_teks(coba, f, ekstra) <= lebar_max or not cur:
                cur = coba
            else:
                baris.append(cur)
                cur = k
        baris.append(cur)
    return baris


def _gambar_baris(baris, f, isi, garis, tebal_garis, spasi=1.12, rata="tengah"):
    asc, desc = f.getmetrics()
    tinggi_baris = int((asc + desc) * spasi)
    ekstra = tebal_garis
    lebar = int(max(lebar_teks(b, f, ekstra) for b in baris)) + 2 * tebal_garis + 8
    tinggi = tinggi_baris * len(baris) + 2 * tebal_garis + 8
    im = Image.new("RGBA", (lebar, tinggi), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spasi_kata = f.getlength(" ") + ekstra
    for i, b in enumerate(baris):
        w = lebar_teks(b, f, ekstra)
        x = (lebar - w) / 2 if rata == "tengah" else tebal_garis + 4
        y = tebal_garis + 4 + i * tinggi_baris
        for kata in b.split(" "):
            d.text((x, y), kata, font=f, fill=isi, stroke_width=tebal_garis, stroke_fill=garis)
            x += f.getlength(kata) + spasi_kata
    return im


GAYA_CAPTION = {
    "biasa": dict(size=76, min_size=48, isi=(255, 255, 255, 255), garis=(0, 0, 0, 255), tebal=9, max_baris=3),
    "besar": dict(size=150, min_size=80, isi=(255, 214, 0, 255), garis=(0, 0, 0, 255), tebal=13, max_baris=2),
    "kecil": dict(size=54, min_size=40, isi=(255, 255, 255, 255), garis=(0, 0, 0, 255), tebal=7, max_baris=3),
}


@lru_cache(maxsize=128)
def caption(teks, gaya="biasa", lebar_max=940):
    g = GAYA_CAPTION.get(gaya, GAYA_CAPTION["biasa"])
    size = g["size"]
    while True:
        f = font(FONT_TEBAL, size)
        baris = bungkus(teks, f, lebar_max, g["tebal"])
        if len(baris) <= g["max_baris"] or size <= g["min_size"]:
            break
        size -= 4
    im = _gambar_baris(baris, f, g["isi"], g["garis"], g["tebal"])
    # bayangan lembut supaya terbaca di latar terang
    a = np.array(im)
    sh = Image.fromarray(a).getchannel("A").point(lambda v: int(v * 0.45))
    out = Image.new("RGBA", (im.width + 10, im.height + 12), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (6, 10), sh)
    out.alpha_composite(im, (0, 0))
    return out


def ruang_dalam(balon_img):
    """Kotak area putih di dalam balon (tempat teks)."""
    a = np.array(balon_img)
    putih = (a[..., 3] > 200) & (a[..., :3].min(axis=2) > 225)
    mask = Image.fromarray((putih * 255).astype(np.uint8)).copy()  # copy: gambar dari numpy bisa read-only
    H, W = putih.shape
    ys, xs = np.where(putih)
    cx, cy = int(np.median(xs)), int(np.median(ys))
    ImageDraw.floodfill(mask, (cx, cy), 128)
    ys, xs = np.where(np.array(mask) == 128)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # ambil inti (balon bulat/oval: sudut kotak tidak terpakai)
    w, h = x1 - x0, y1 - y0
    return (x0 + 0.15 * w, y0 + 0.2 * h, x1 - 0.15 * w, y1 - 0.22 * h)


def isi_balon(balon_img, teks, warna=(20, 20, 20, 255)):
    """Balon + teks di tengah area dalamnya. Return gambar baru."""
    x0, y0, x1, y1 = ruang_dalam(balon_img)
    lebar, tinggi = x1 - x0, y1 - y0
    size = int(min(110, tinggi * 0.42))
    while size > 22:
        f = font(FONT_BALON, size)
        baris = bungkus(teks, f, lebar)
        asc, desc = f.getmetrics()
        if (asc + desc) * 1.08 * len(baris) <= tinggi and max(f.getlength(b) for b in baris) <= lebar:
            break
        size -= 3
    f = font(FONT_BALON, size)
    baris = bungkus(teks, f, lebar)
    im = _gambar_baris(baris, f, warna, (0, 0, 0, 0), 0, spasi=1.08)
    out = balon_img.copy()
    out.alpha_composite(im, (int(x0 + (lebar - im.width) / 2), int(y0 + (tinggi - im.height) / 2)))
    return out


KUNING = (255, 214, 0, 255)  # #FFD600, kata yang ditandai **kata** di narasi


@lru_cache(maxsize=256)
def subtitle(kata, ukuran=84, kapital=False, lebar_max=960, aktif=-1, warna_kotak=None):
    """Subtitle gaya Shorts: kata putih bergaris hitam tebal, kata sorotan kuning.
    kata: tuple (teks, sorot). Kalau kepanjangan dipecah jadi 2 baris, ukuran dikecilkan kalau perlu.
    aktif: indeks kata yang sedang diucapkan, diberi kotak warna_kotak di belakangnya."""
    kata = [((t.upper() if kapital else t), s) for t, s in kata]
    size = ukuran
    while True:
        f = font(FONT_TEBAL, size)
        tebal = max(6, round(size * 0.13))
        spasi = f.getlength(" ") + tebal
        baris, cur, w = [], [], 0.0
        for t, s in kata:
            lw = f.getlength(t)
            if cur and w + spasi + lw > lebar_max:
                baris.append(cur)
                cur, w = [], 0.0
            w = w + (spasi if cur else 0) + lw
            cur.append((t, s, lw))
        baris.append(cur)
        if len(baris) <= 2 or size <= 48:
            break
        size -= 6
    asc, desc = f.getmetrics()
    tb = int((asc + desc) * 1.05)
    lebar_b = [sum(x[2] for x in b) + spasi * (len(b) - 1) for b in baris]
    M = 12  # ruang untuk kotak kata aktif
    Wd = int(max(lebar_b)) + 2 * tebal + 8 + 2 * M
    Hd = tb * len(baris) + 2 * tebal + 8 + 2 * M
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 0
    for i, (b, lb) in enumerate(zip(baris, lebar_b)):
        x = (Wd - lb) / 2
        y = tebal + 4 + M + i * tb
        for t, s, lw in b:
            if k == aktif and warna_kotak:
                x0, y0, x1, y1 = d.textbbox((x, y), t, font=f, stroke_width=tebal)
                d.rounded_rectangle((x0 - 6, y0 - 2, x1 + 6, y1 + 2), radius=int(size * 0.22), fill=warna_kotak,
                                    outline=(0, 0, 0, 255), width=max(3, tebal // 2))
            d.text((x, y), t, font=f, fill=KUNING if s else (255, 255, 255, 255), stroke_width=tebal,
                   stroke_fill=(0, 0, 0, 255))
            x += lw + spasi
            k += 1
    sh = im.getchannel("A").point(lambda v: int(v * 0.5))
    out = Image.new("RGBA", (Wd + 8, Hd + 10), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (5, 8), sh)
    out.alpha_composite(im, (0, 0))
    return out
