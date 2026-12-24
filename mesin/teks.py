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


def susun(teks, uk, lebar):
    """Pecah jadi baris seimbang. Kembalikan (baris[], ukuran) -- maksimal 2 baris, ukuran mengecil bila perlu."""
    kata = teks.split()
    while True:
        f = font(uk); spasi = f.measureText(" ")
        lk = [f.measureText(k) for k in kata]
        def pj(a, b): return sum(lk[a:b]) + spasi * (b - a - 1)
        if pj(0, len(kata)) <= lebar:
            return [kata], uk
        calon = [(max(pj(0, i), pj(i, len(kata))), i) for i in range(1, len(kata))]
        if calon and min(calon)[0] <= lebar:
            i = min(calon)[1]; return [kata[:i], kata[i:]], uk
        if uk <= 40:
            i = min(calon)[1] if calon else 1; return [b for b in (kata[:i], kata[i:]) if b], uk
        uk -= 4


def subtitle(c, teks, umur, y, uk=88, sorot=(), warna_sorot="#FFD25A", lebar=900, cx=540):
    """Subtitle besar satu frasa: isi putih, garis tebal gelap, kata sorot kuning, muncul dengan 'pop'."""
    baris, uk = susun(teks, uk, lebar); f = font(uk)
    u = min(1, max(0, umur) / .13); z = .72 + .28 * (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)
    tinggi = uk * 1.02
    c.save(); c.translate(cx, y); c.scale(z, z)
    y0 = -(len(baris) - 1) * tinggi / 2 + uk * .32
    bersih = lambda k: k.strip(".,!?…\"'()").lower()
    hs = {bersih(k) for s in sorot for k in s.split()}
    for i, b in enumerate(baris):
        sp = f.measureText(" "); lb = sum(f.measureText(k) for k in b) + sp * (len(b) - 1); x = -lb / 2
        for lapis in (0, 1):
            xx = x
            for k in b:
                yy = y0 + i * tinggi
                if lapis == 0:
                    for dy in (7, 0):
                        c.drawString(k, xx, yy + dy, f, skia.Paint(AntiAlias=True, Color=skia.Color(32, 24, 28), Style=skia.Paint.kStroke_Style,
                                                                   StrokeWidth=uk * .24, StrokeJoin=skia.Paint.kRound_Join))
                else:
                    c.drawString(k, xx, yy, f, skia.Paint(AntiAlias=True, Color=_c(warna_sorot if bersih(k) in hs else "#FFFFFF")))
                xx += f.measureText(k) + sp
    c.restore()
