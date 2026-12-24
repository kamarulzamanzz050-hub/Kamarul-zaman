"""Teks & subtitle."""
from functools import lru_cache
from pathlib import Path
import skia

FONT = Path(__file__).parent / "font"
_tf = {}


@lru_cache(None)
def font(uk, berat=800):
    if berat not in _tf:
        _tf[berat] = skia.Typeface.MakeFromFile(str(FONT / f"Baloo2-{berat}.ttf"))
    f = skia.Font(_tf[berat], uk); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True)
    return f


def _c(h):
    if isinstance(h, int):
        return h
    h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def tulis(c, s, x, y, uk, w, lebar=None, berat=800):
    if not s:
        return
    f = font(uk, berat); lb = f.measureText(s)
    if lebar and lb > lebar:
        uk = int(uk * lebar / lb); f = font(uk, berat); lb = f.measureText(s)
    c.drawString(s, x - lb / 2, y, f, skia.Paint(AntiAlias=True, Color=_c(w)))


BESAR = 1.17                      # kata kunci sedikit lebih besar daripada kata lain


def _bersih(k):
    return k.strip(".,!?…\"'()").lower()


def susun(teks, uk, lebar, kunci=()):
    """Pecah jadi baris seimbang. Kembalikan (baris[], ukuran) -- maksimal 2 baris, ukuran mengecil bila perlu."""
    kata = teks.split()
    while True:
        spasi = font(uk).measureText(" "); lk = [font(int(uk * BESAR) if _bersih(k) in kunci else uk).measureText(k) for k in kata]
        def pj(a, b): return sum(lk[a:b]) + spasi * (b - a - 1)
        if pj(0, len(kata)) <= lebar:
            return [kata], uk
        calon = [(max(pj(0, i), pj(i, len(kata))), i) for i in range(1, len(kata))]
        if calon and min(calon)[0] <= lebar:
            i = min(calon)[1]; return [kata[:i], kata[i:]], uk
        if uk <= 40:
            i = min(calon)[1] if calon else 1; return [b for b in (kata[:i], kata[i:]) if b], uk
        uk -= 4


def subtitle(c, teks, umur, y, uk=88, sorot=(), warna_sorot="#FFC71F", lebar=930, cx=540):
    """Subtitle satu frasa: putih bergaris gelap, kata kunci kuning dan lebih besar, muncul dengan 'pop'. y = tengah baris PERTAMA."""
    hs = {_bersih(k) for s in sorot for k in s.split()}; baris, uk = susun(teks, uk, lebar, hs)
    u = min(1, max(0, umur) / .13); z = .72 + .28 * (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)
    c.save(); c.translate(cx, y); c.scale(z, z); sp = font(uk).measureText(" ")
    for lapis in (0, 1):                                  # garis semua kata dulu, baru isi: garis tidak memotong huruf tetangga
        for i, b in enumerate(baris):
            fs = [(font(int(uk * BESAR)), int(uk * BESAR), True) if _bersih(k) in hs else (font(uk), uk, False) for k in b]
            x = -(sum(f.measureText(k) for k, (f, _, _) in zip(b, fs)) + sp * (len(b) - 1)) / 2; yy = i * uk * 1.1 + uk * .32
            for k, (f, uu, kunci) in zip(b, fs):
                if lapis == 0:
                    for dy in (7, 0):
                        c.drawString(k, x, yy + dy, f, skia.Paint(AntiAlias=True, Color=skia.Color(26, 18, 22), Style=skia.Paint.kStroke_Style, StrokeWidth=uu * (.28 if kunci else .24), StrokeJoin=skia.Paint.kRound_Join))
                else:
                    c.drawString(k, x, yy, f, skia.Paint(AntiAlias=True, Color=_c(warna_sorot if kunci else "#FFFFFF")))
                x += f.measureText(k) + sp
    c.restore()
