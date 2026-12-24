"""Pemeran Karikatur Warga: garis tebal, warna datar, tangan-kaki mi, hidung besar.

Ciri khas gaya ini: mata cuma TITIK saat biasa, lalu MELOTOT saat lebay; rahang jatuh saat teriak.
Titik (0,0) karakter = di antara telapak kaki; y ke atas negatif. Semua angka pose/ekspresi bisa diinterpolasi.
"""
import json
import math
from pathlib import Path

import skia

from .bibir import DIAM as DIAM_BIBIR, terlihat

GARIS = skia.Color(0x2A, 0x22, 0x24)
TEBAL = 9
PEMERAN = {k: v for k, v in json.loads((Path(__file__).parent / "data/pemeran.json").read_text()).items()
           if not k.startswith("_")}


def warna(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def gelap(h, f=0.82):
    h = h.lstrip("#")
    return "#%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * f) for i in (0, 2, 4))


def isi(c):
    return skia.Paint(AntiAlias=True, Color=c if isinstance(c, int) else warna(c))


def garis(w=TEBAL, c=GARIS):
    return skia.Paint(AntiAlias=True, Color=c if isinstance(c, int) else warna(c), Style=skia.Paint.kStroke_Style,
                      StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def bentuk(c, path, w, tebal=TEBAL):
    c.drawPath(path, isi(w))
    c.drawPath(path, garis(tebal))


def oval(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def rrect(l, t, r, b, rad):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeLTRB(l, t, r, b), rad, rad)
    return p


def jalur(*cmds):
    """jalur(('moveTo',x,y),('quadTo',...),...) -> Path"""
    p = skia.Path()
    for nama, *a in cmds:
        getattr(p, nama)(*a)
    return p


# ---------- POSE ----------
# Tangan (lh = kiri layar, rh = kanan layar) boleh ditulis relatif ke: "b" bahu (piksel), "k" kepala (1 = setengah
# lebar/tinggi kepala), "w" titik tolak pinggang, "p" pinggang (1 = setengah lebar pinggang, y piksel). pose() mengubah semuanya jadi angka
# relatif bahu sesuai tubuh tiap pemeran. ls/rs = arah siku (1 keluar, -1 ke dalam).
DASAR = dict(rot=0, px=0, py=0, lean=0, hrot=0, hx=0, hy=0, lh=("b", -34, 124), rh=("b", 34, 124), ls=1, rs=1,
             lfx=0, lfy=0, rfx=0, rfy=0, hpr=0, toleh=0)
POSE = {
    "diam": {},
    "tunjuk": dict(rh=("b", 160, -14), lean=5, hrot=4),
    "tunjuk_diri": dict(rh=("p", .15, -96), hrot=-4),
    "tunjuk_atas": dict(rh=("b", 70, -150), hrot=-4, hy=-4),
    "angkat_tangan": dict(lh=("b", -86, -138), rh=("b", 86, -138), hy=-8),
    "pegang_kepala": dict(lh=("k", -1.02, -.25), rh=("k", 1.02, -.25), hy=6),
    "lipat_tangan": dict(lh=("p", .45, -92), rh=("p", -.45, -80), lean=-3),
    "tutup_muka": dict(lh=("k", -.36, .0), rh=("k", .42, .0), hrot=6, hy=12),
    "mikir": dict(rh=("k", .35, .98), lh=("p", .4, -70), hrot=-7),
    "telepon": dict(rh=("k", 1.04, .1), hrot=5),
    "teriak_telepon": dict(rh=("k", 1.04, .1), lh=("b", -110, -60), hrot=-5, lean=5),
    "lihat_hp": dict(rh=("p", .5, -112), hrot=7, hy=8),
    "mohon": dict(lh=("p", -.12, -104), rh=("p", .12, -104), lean=6, hrot=5, hy=8),
    "pasrah": dict(lh=("b", -112, 20), rh=("b", 112, 20), hrot=-6, hy=5),
    "tolak_pinggang": dict(lh=("w", -1, 0), rh=("w", 1, 0), lean=-2),
    "bisik": dict(rh=("k", .8, .55), lean=12, hrot=8, hx=10),
    "lemas": dict(lean=11, hrot=17, hy=22, hx=12, lh=("b", 6, 146), rh=("b", 34, 146)),
    "condong": dict(lean=13, hrot=-5, hx=14, lh=("b", -70, 100), rh=("b", 80, 90)),
    "mundur": dict(lean=-12, hrot=5, hx=-10, lh=("b", -120, -10), rh=("b", 110, -24)),
    "duduk": dict(py="duduk", lfx=-46, rfx=46, lh=("b", -44, 110), rh=("b", 44, 110)),
    "duduk_hp": dict(py="duduk", lfx=-46, rfx=46, lh=("b", -44, 110), rh=("p", .5, -112), hrot=7, hy=8),
    "rebahan": dict(rot=-90, hrot=58, hx=-6, lh=("b", 20, 120), rh=("b", 40, 118)),
    "rebahan_telepon": dict(rot=-90, hrot=58, hx=-6, lh=("b", 20, 120), rh=("k", 1.62, .95), hpr=62),
    "jatuh": dict(rot=84, hrot=-10, lh=("b", -110, -70), rh=("b", 110, -50), lfx=-40, rfx=50, rfy=-30),
    "toa": dict(rh=("k", .62, .86), hrot=-5, lean=-3),
    "toa_tunjuk": dict(rh=("k", .62, .86), lh=("b", -112, -92), hrot=-6, lean=4),
    "toa_pinggang": dict(rh=("k", .62, .86), lh=("w", -1, 0), hrot=-6, lean=4),
    "pidato": dict(rh=("b", 78, -104), lh=("w", -1, 0), hrot=-4, lean=3, hy=-4),
    "pegang_sapu": dict(rh=("b", 62, 66)),
    "angkat_sapu": dict(rh=("b", 76, -96), lh=("b", -84, -70), hy=-6, lean=4),
    "intip": dict(lean=17, hrot=-9, hx=16, lh=("b", -30, 116), rh=("b", 50, 104)),
    "kaget_mundur": dict(lean=-11, hrot=7, hx=-12, lh=("b", -112, -64), rh=("b", 104, -84), hy=-6),
    "kaget": dict(lh=("b", -58, -118), rh=("b", 62, -124), hy=-6, lean=-3),
    "siap_sapu": dict(rh=("b", 16, 34), lh=("w", -1, 0), lean=2),
    "santai": dict(lh=("k", -.98, -.42), rh=("k", 1.04, .1), lean=-13, hrot=9),
    "tegak_telepon": dict(rh=("k", 1.04, .1), lh=("b", -74, -84), lean=1, hy=-10),
    "disembur": dict(lean=-7, hrot=-3, hx=-8, lh=("b", -60, -96), rh=("p", .7, -40)),
    # pose hidup: gerak berulangnya di gerak_pose()
    "jalan": {}, "lari": dict(lean=13, hrot=-6), "joget": {},
    "gemetar": dict(lh=("p", -.2, -110), rh=("p", .2, -110)),
}


def _tangan(kode, spek, sisi):
    s = PEMERAN[kode]
    j, u, v = spek
    a, b = s["kepala"]
    bx, by = s["lebar_bahu"] * sisi, s["bahu"]
    if j == "k":
        return u * a - bx, s["leher"] - b * .9 + v * b - by
    if j == "w":                                  # titik tolak pinggang
        return u * s["tolak"][0] - bx, s["tolak"][1] - by
    if j == "p":
        return u * s["pinggang"] - bx, s["pinggul"] + v - by
    return u, v


def pose(nama, kode):
    if nama not in POSE:
        raise KeyError(f"pose '{nama}' tidak ada. Pilihan: {', '.join(POSE)}")
    p = {**DASAR, **POSE[nama]}
    p["lhx"], p["lhy"] = _tangan(kode, p.pop("lh"), -1)
    p["rhx"], p["rhy"] = _tangan(kode, p.pop("rh"), 1)
    if p["py"] == "duduk":
        p["py"] = -PEMERAN[kode]["pinggul"] * .55
    return p


def gerak_pose(nama, p, t):
    if nama in ("jalan", "lari"):                 # jalan di tempat (latar yang bergerak): kaki menapak mundur, lalu diangkat maju
        lari = nama == "lari"; f, a, tg, h = (3.1, 74, 88, 74) if lari else (1.9, 42, 52, 32)
        for kaki, geser in (("l", 0), ("r", .5)):
            u = (t * f + geser) % 1
            p[kaki + "fx"] += a * (1 - 4 * u) if u < .5 else a * (-1 + 2 * (2 * u - 1) ** 2 * (3 - 2 * (2 * u - 1)))
            p[kaki + "fy"] -= 0 if u < .5 else math.sin((2 * u - 1) * math.pi) * h
        s = math.cos(t * f * math.tau)
        p["lhx"] -= tg * s; p["rhx"] += tg * s; p["lhy"] -= (46 if lari else 8); p["rhy"] -= (46 if lari else 8)
        p["py"] -= abs(math.sin(t * f * math.tau)) * (24 if lari else 11); p["hrot"] += 2.5 * s
    elif nama == "joget":
        s = math.sin(t * 10)
        p["lhy"] = -30 - 95 * s; p["rhy"] = -30 + 95 * s; p["lhx"] = -108; p["rhx"] = 108
        p["lean"] += 9 * s; p["hrot"] -= 12 * s; p["py"] -= abs(s) * 16; p["px"] += 14 * s
    elif nama == "gemetar":
        p["px"] += 5 * math.sin(t * 70); p["hx"] += 4 * math.sin(t * 83)
    return p


# ---------- EKSPRESI ----------
# pop: 0 mata titik .. 1 melotot; lid kelopak; pup pupil; ba sudut alis (+ marah); by tinggi alis;
# lx/ly arah lirik; mw lebar mulut; mo buka mulut; mc lengkung (+ senyum)
E0 = dict(pop=0, lid=0, pup=1, ba=0, by=0, lx=0, ly=0, mw=.7, mo=0, mc=.15,
          keringat=0, tangis=0, urat=0, pipi=0, biru=0)
EKSP = {
    "netral": {},
    "datar": dict(mc=-.05, mw=.6, by=8),
    "serius": dict(pop=.55, lid=.14, pup=.8, ba=.34, by=2, mc=-.3, mw=.75),
    "senyum": dict(mc=.95, mw=1, by=-6, pipi=.5),
    "kaget": dict(pop=.85, pup=.55, by=-20, mw=.7, mo=.7, mc=0),
    "syok_berat": dict(pop=1.15, pup=.3, by=-34, ba=-.2, mw=1.05, mo=1.25, mc=-.1, biru=1),
    "panik": dict(pop=1, pup=.4, by=-20, ba=-.4, mw=1.2, mo=.4, mc=-.6, keringat=1),
    "sedih": dict(pop=.4, lid=.2, ba=-.55, mc=-.85, mw=.75, ly=.4),
    "nangis": dict(pop=.6, lid=.45, ba=-.65, mc=-.9, mw=1.25, mo=.6, tangis=1),
    "marah": dict(pop=.6, lid=.2, pup=.8, ba=.65, by=8, mc=-.75, mw=1.05, mo=.2, urat=1),
    "ngamuk": dict(pop=1, pup=.4, ba=.8, by=2, mc=-.5, mw=1.35, mo=1.1, urat=1),
    "licik": dict(pop=.5, lid=.45, ba=.3, mc=.95, mw=1.05, lx=.7),
    "malas": dict(pop=.5, lid=.62, by=4, mc=-.1, mw=.6),
    "curiga": dict(pop=.5, lid=.5, ba=.25, by=4, mc=-.35, mw=.55, lx=.6),
    "bangga": dict(lid=1, by=-14, mc=1, mw=1.05, pipi=.4),
    "bingung": dict(pop=.45, ba=-.25, by=-12, mc=-.3, mw=.5, lx=.4, ly=-.6),
    "ngakak": dict(lid=1, by=-16, mc=1, mw=1.35, mo=1, pipi=.6),
    "lirik": dict(pop=.55, lid=.2, lx=1, mc=-.05, mw=.5, by=-6),
}


def eksp(nama):
    if nama not in EKSP:
        raise KeyError(f"ekspresi '{nama}' tidak ada. Pilihan: {', '.join(EKSP)}")
    return {**E0, **EKSP[nama]}


# ---------- GAMBAR ----------
def _mi(c, x0, y0, x1, y1, pj, arah, w, w_isi, lengan_baju=None):
    """Lengan/kaki mi dengan panjang tetap: makin dekat ujungnya, makin menekuk."""
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy) or 1
    e = math.sqrt(max(0, pj * pj - d * d)) * .8
    nx, ny = -dy / d, dx / d
    if nx * arah + ny * .35 < 0:
        nx, ny = -nx, -ny
    kx, ky = (x0 + x1) / 2 + nx * e, (y0 + y1) / 2 + ny * e
    p = jalur(("moveTo", x0, y0), ("quadTo", kx, ky, x1, y1))
    c.drawPath(p, garis(w + TEBAL * 2)); c.drawPath(p, garis(w, w_isi))
    if lengan_baju:
        s = .34
        ax, ay = x0 + (kx - x0) * s, y0 + (ky - y0) * s
        bx, by = kx + (x1 - kx) * s, ky + (y1 - ky) * s
        q = jalur(("moveTo", x0, y0), ("quadTo", ax, ay, ax + (bx - ax) * s, ay + (by - ay) * s))
        c.drawPath(q, garis(w + 12 + TEBAL * 2)); c.drawPath(q, garis(w + 12, lengan_baju))


def _mata(c, e, kedip, x, y, kulit):
    pop = max(0, e["pop"])
    lid = max(e["lid"], kedip)
    if lid > .93 and (pop > .15 or e["lid"] > .93):
        s = 1 if e["mc"] > .5 else -1
        c.drawPath(jalur(("moveTo", x - 20, y + 5 * s), ("quadTo", x, y - 20 * s, x + 20, y + 5 * s)), garis(TEBAL)); return
    if pop < .15:
        c.drawPath(oval(x + e["lx"] * 6, y + e["ly"] * 5, 10, max(2.5, 11 * (1 - lid))), isi(GARIS)); return
    rx, ry = 14 + 23 * pop, 15 + 31 * pop
    o = oval(x, y - 8 * pop, rx, ry); y = y - 8 * pop
    c.drawPath(o, isi("#FFFDF6"))
    c.save(); c.clipPath(o, True)
    pr = max(4.5, 13 * e["pup"])
    c.drawPath(oval(x + e["lx"] * (rx - pr) * .75, y + e["ly"] * (ry - pr) * .6 + ry * lid * .4, pr, pr * 1.1), isi(GARIS))
    if lid > .02:
        ly = y - ry + 2 * ry * lid
        c.drawRect(skia.Rect.MakeLTRB(x - rx - 5, y - ry - 5, x + rx + 5, ly), isi(gelap(kulit, .9)))
        c.drawLine(x - rx, ly, x + rx, ly, garis(7))
    c.restore()
    c.drawPath(o, garis(8))


def _mulut(c, e, x, y, b, w_bibir=GARIS):
    """Mulut dari ekspresi + bentuk bicara b (bibir.py). Bicara menang atas ekspresi: bibir tetap bisa menutup walau sedang panik."""
    _, lebar, gigi, rapat, bulat, lidah, gigit, tekan, aktif, _ = b; o, _ = terlihat(e, b)
    rapat *= min(1, max(0, (.62 - o) / .2))        # gigi rapat hanya saat mulut sempit; begitu membuka lebar, gigi bawah lepas
    w = 46 * (e["mw"] + (min(1.15, max(.8, e["mw"])) - e["mw"]) * aktif) * lebar; k = e["mc"] * (1 - .45 * aktif * min(1, bulat + tekan)); h = 78 * o
    if o < .08:                                   # menutup; 'tekan' = bibir dirapatkan (p, b, m): lebih lurus dan tebal
        c.drawPath(jalur(("moveTo", x - w, y - k * 8), ("quadTo", x, y + k * 24, x + w, y - k * 8)), garis(TEBAL + 5 * tekan * aktif, w_bibir)); return
    a = -k * 9; at = y + a + (k * 16 - (12 if k <= 0 else 0)) * .67 - bulat * h * .5; sudut = y + a + bulat * h * .3; u = .75 + .25 * k + bulat * .12
    p = jalur(("moveTo", x - w, sudut), ("cubicTo", x - w * (.5 + .45 * bulat), at, x + w * (.5 + .45 * bulat), at, x + w, sudut),
              ("cubicTo", x + w * 1.04, y + h * u, x + w * .5, y + h, x, y + h), ("cubicTo", x - w * .5, y + h, x - w * 1.04, y + h * u, x - w, sudut), ("close",))
    c.drawPath(p, isi("#5B1F27"))
    c.save(); c.clipPath(p, True)
    if lidah > .05:                               # l: lidah terangkat ke belakang gigi atas
        c.drawPath(oval(x, y + h * (1.05 - .55 * lidah), w * .42, h * .5), isi("#D9727A"))
    c.drawPath(oval(x, y + h * 1.02, w * .72, h * .42 * (1 - .8 * max(rapat, gigit))), isi("#D9727A"))
    g = 1 + (gigi - 1) * aktif; atas = min(at, sudut) - 30
    if g > .3 and (o > .2 or rapat * aktif > .3):
        c.drawRect(skia.Rect.MakeLTRB(x - w * 1.1, atas, x + w * 1.1, y + (min(14, h * .2) + 5 * bulat * -1) * g + rapat * aktif * h * .9), isi(warna("#FFFDF6", int(255 * min(1, g * 1.4)))))
    if rapat * aktif > .5:                        # i, s, t: gigi atas-bawah bertemu
        c.drawLine(x - w, y + a + h * .42, x + w, y + a + h * .42, garis(4, "#B9A9A0"))
    c.restore()
    c.drawPath(p, garis(TEBAL + 3 * bulat * aktif, w_bibir))
    if gigit * aktif > .4:                        # f, v: gigi atas menyentuh bibir bawah
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w * .5, y - 2, x + w * .5, y + h * .8), 5, 5), isi("#FFFDF6"))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w * .5, y - 2, x + w * .5, y + h * .8), 5, 5), garis(4)); c.drawLine(x, y, x, y + h * .75, garis(3))


def _tetes(c, x, y, a=255):
    q = jalur(("moveTo", x, y - 26), ("quadTo", x + 20, y + 6, x, y + 10), ("quadTo", x - 20, y + 6, x, y - 26), ("close",))
    c.drawPath(q, isi(warna("#8CC3DA", a)))
    if a > 90:
        c.drawPath(q, garis(5))


KAKI = {"pakde": (44, 26), "jangkung": (24, 21), "tante": (40, 24), "pakrt": (36, 25)}      # jarak, tebal
CELANA = ("jangkung", "pakrt")
CEPAT = 42                                        # px per frame; di bawah ini tangan digambar biasa
DIAM = {"kx": 0.0, "ky": 0.0, "bx": 0.0, "by": 0.0}


def _badan(c, kode, s, sq, ik, cermin=1):
    w = s["warna"]; g, v = ik["bx"] + sq * 40, ik["by"]
    if kode == "pakde":                           # perut dan ujung sarung menyusul belakangan
        g *= 1.15
        q = jalur(("moveTo", -60, -330), ("cubicTo", -205 + g, -215 + v, -172 + g, -70 + v, 0, -70),
                  ("cubicTo", 172 + g, -70 + v, 205 + g, -215 + v, 60, -330), ("close",))
        bentuk(c, q, w["baju"])
        c.save(); c.clipPath(q, True)
        c.drawPath(oval(0, -318, 46, 34), isi(w["kulit"])); c.drawPath(oval(0, -318, 46, 34), garis(6))
        c.restore(); c.drawPath(q, garis())
        h = g * .9
        sr = jalur(("moveTo", -164 + g * .5, -160 + v * .4), ("quadTo", g * .4, -96 + v * .5, 164 + g * .5, -160 + v * .4), ("cubicTo", 158 + h * .5, -62, 120 + h, -44, 104 + h, -40 + v * .3),
                   ("quadTo", h, -22 + v * .4, -104 + h, -40 + v * .3), ("cubicTo", -120 + h, -44, -158 + h * .5, -62, -164 + g * .5, -160 + v * .4), ("close",))
        c.drawPath(sr, isi(w["bawah"]))
        c.save(); c.clipPath(sr, True)
        for x in range(-150, 180, 50):
            c.drawLine(x + g * .4, -170, x * .8 + h, -20, garis(6, "#86A08F"))
        for y in (-104, -66):
            c.drawPath(jalur(("moveTo", -190, y - 24), ("quadTo", h * .6, y + 30 + v * .4, 190, y - 24)), garis(6, "#86A08F"))
        c.restore(); c.drawPath(sr, garis())
        c.drawPath(oval(g * .8, -178 + v * .8, 7, 9), isi(GARIS))
    elif kode == "jangkung":
        h = g * .5
        bentuk(c, jalur(("moveTo", -54, -396), ("quadTo", -54, -430, -20, -430), ("lineTo", 20, -430), ("quadTo", 54, -430, 54, -396), ("lineTo", 58 + h, -238 + v * .3),
                        ("quadTo", h, -218 + v * .5, -58 + h, -238 + v * .3), ("close",)), w["baju"])
    elif kode == "pakrt":                         # kemeja batik rapi, tanda pengenal ikut berayun
        h = g * .45
        c.drawPath(rrect(-62, -178, 62, -138, 18), isi(w["bawah"])); c.drawPath(rrect(-62, -178, 62, -138, 18), garis())
        q = jalur(("moveTo", -70, -346), ("quadTo", 0, -372, 70, -346), ("quadTo", 108, -330, 96, -286), ("lineTo", 80 + h, -152 + v * .3),
                  ("quadTo", h, -134 + v * .5, -80 + h, -152 + v * .3), ("lineTo", -96, -286), ("quadTo", -108, -330, -70, -346), ("close",))
        c.drawPath(q, isi(w["baju"])); c.save(); c.clipPath(q, True)
        for i, (x, y) in enumerate(((-62, -300), (-34, -236), (-66, -186), (62, -190), (36, -252), (70, -316), (-6, -186))):
            c.save(); c.translate(x + h * (y + 340) / 190, y); c.rotate(35 if i % 2 else -35)
            c.drawPath(oval(0, 0, 17, 8), isi("#6FA3A3")); c.restore()
        c.restore(); c.drawPath(q, garis())
        c.drawPath(jalur(("moveTo", -34, -360), ("lineTo", 0, -322), ("lineTo", 34, -360)), garis(7)); c.drawLine(0, -322, h * .7, -146, garis(5))
        c.save(); c.translate(-44, -286); c.rotate(-g * 1.1); bentuk(c, rrect(-25, 0, 25, 34, 5), "#F1E3C6", 6)
        from .teks import tulis
        c.scale(cermin, 1); tulis(c, "RT", 0, 27, 27, "#B5573F"); c.restore()
    else:
        g *= 1.5
        bentuk(c, jalur(("moveTo", -50, -300), ("quadTo", -88 + g * .2, -130, -150 + g, -58 + v * .5 - abs(g) * .1), ("quadTo", g * .7, -26 + v * .8, 150 + g, -58 + v * .5 - abs(g) * .1),
                        ("quadTo", 88 + g * .2, -130, 50, -300), ("close",)), w["baju"])
        c.drawPath(jalur(("moveTo", -84 + g * .3, -168), ("quadTo", g * .2, -146, 84 + g * .3, -168)), garis(7))


def di_muka(kode, p, sisi, pegang=False):
    """Tangan setinggi kepala digambar paling depan. Tangan yang memegang benda diberi kelonggaran: toa di mulut tidak boleh pindah ke belakang kepala saat mengangguk."""
    s = PEMERAN[kode]; return s["bahu"] + p["rhy" if sisi > 0 else "lhy"] < s["leher"] + (84 if pegang else 6)


def gambar(c, kode, p, e, t, x=540, y=1400, skala=1.0, hadap=1, bicara=DIAM_BIBIR, sq=0.0, pegang=None, seed=0,
           bayangan=True, ik=DIAM, kedip=None, kaki=True):
    """Gambar satu pemeran. p = pose, e = ekspresi, bicara = bentuk mulut (bibir.pada), sq = squash (+) / stretch (-),
    ik = gerak susulan rambut & badan (lihat gerak.Jejak), hadap boleh pecahan saat sedang berbalik."""
    s = PEMERAN[kode]; w = s["warna"]; kulit = w["kulit"]
    a, b = s["kepala"]; cermin = 1 if hadap >= 0 else -1; hadap = cermin * max(.62, abs(hadap))
    c.save(); c.translate(x, y); c.scale(skala, skala)
    if bayangan and kaki and abs(p["rot"]) < 30:
        k = max(.45, 1 + min(0, max(p["lfy"], p["rfy"])) / 260)        # bayangan mengecil saat melompat
        c.drawPath(oval(0, 5, (122 if kode not in CELANA else 94) * k * (1 + sq * .6), 16 * k), isi(skia.Color(30, 20, 25, 46)))
    napas = math.sin(t * 2.6 + seed)
    c.scale(hadap, 1); c.rotate(p["rot"]); c.scale(1 + sq * .8, 1 - sq)
    c.translate(p["px"], p["py"])
    pg = s["pinggul"]
    # kaki: telapak tidak ikut pinggul, jadi badan bisa bergoyang sementara kaki menapak
    jk, lk = KAKI[kode]
    for sg, fx, fy in ((-1, p["lfx"], p["lfy"]), (1, p["rfx"], p["rfy"])) if kaki else ():
        X, Y = sg * jk * 1.1 + fx - p["px"], fy - p["py"] - 14
        _mi(c, sg * jk, pg, X, Y, -pg - 14, sg, lk, w["bawah"] if kode in CELANA else kulit)
        c.save(); c.translate(X, Y); c.rotate(max(-26, min(26, -fy * .3 * (1 if fx >= 0 else -1)))); bentuk(c, oval(sg * 8, 4, lk * 1.15, lk * .55), w["sepatu"], 8); c.restore()
    c.save(); c.translate(0, pg); c.rotate(p["lean"]); c.scale(1 - .006 * napas, 1 + .011 * napas); c.translate(0, -pg)

    def tangan(sisi):
        bx, by = s["lebar_bahu"] * sisi, s["bahu"]
        hx, hy, ar = (p["rhx"], p["rhy"], p["rs"]) if sisi > 0 else (p["lhx"], p["lhy"], p["ls"])
        X, Y = bx + hx, by + hy
        d = math.hypot(hx, hy); mx = s["lengan"] * 1.12
        if d > mx: X, Y = bx + hx * mx / d, by + hy * mx / d
        _mi(c, bx, by, X, Y, s["lengan"], ar * sisi, 20, kulit, w["baju"] if kode != "pakde" else None)
        if sisi > 0 and pegang:
            c.save(); c.translate(X, Y); c.rotate(p["hpr"]); pegang(c); c.restore()
        vx, vy = ik.get("laju", (0, 0, 0, 0))[2 if sisi > 0 else 0:][:2]; v = math.hypot(vx, vy)
        if v > CEPAT and not pegang:              # sangat cepat: kepalan memanjang ke arah datangnya, supaya mata bisa mengikuti lompatan antar frame
            f = min(.75, (v - CEPAT) / v * 1.3); q = jalur(("moveTo", X - vx * f, Y - vy * f), ("lineTo", X, Y)); c.drawPath(q, garis(36 + 8)); c.drawPath(q, garis(36 - 8, kulit))
        bentuk(c, oval(X, Y, 18, 18), kulit, 8)
        if v > CEPAT and not pegang: c.drawLine(X - vx * .15, Y - vy * .15, X, Y, garis(28, kulit))

    depan = [sg for sg in (-1, 1) if di_muka(kode, p, sg, sg > 0 and pegang is not None)]
    _badan(c, kode, s, sq, ik, cermin)
    if kode == "jangkung":
        from .teks import tulis
        c.save(); c.translate(ik["bx"] * .2, 0); c.scale(cermin, 1); tulis(c, "WFH", 0, -318, 40, "#F1E3C6"); c.restore()
    for sg in (-1, 1):
        if sg not in depan:
            tangan(sg)

    # ---- kepala ----
    buka = bicara[0] * bicara[8]; o = terlihat(e, bicara)[0]; kx, ky = ik["kx"], ik["ky"]; tl = max(-1.15, min(1.15, p["toleh"]))
    rahang = 44 * max(0, o - .35)
    c.save(); c.translate(p["hx"], s["leher"] + p["hy"]); c.rotate(p["hrot"]); c.translate(0, -b * .9 - buka * 5 - rahang * .5)
    pop = max(0, e["pop"])
    if kode == "tante":                           # sanggul: makin tinggi makin telat ikut
        for dx, dy, r, l in ((-82, -70, 54, .55), (82, -70, 54, .55), (0, -118, 68, 1.0)):
            bentuk(c, oval(dx + kx * l - tl * 9, dy + ky * l * .8, r * (1 + ky * l * .003), r * (1 - ky * l * .003)), w["rambut"])
        c.drawPath(jalur(("moveTo", -34 + kx - tl * 9, -136 + ky * .8), ("quadTo", -6 + kx - tl * 9, -160 + ky * .8, 30 + kx - tl * 9, -146 + ky * .8)), garis(7, "#6B5054"))
    for sg in (-1, 1):                            # telinga di sisi yang ditoleh sembunyi
        bentuk(c, oval(sg * (a - 17 * max(0, sg * tl)) - tl * 5, 4, 20, 26), kulit)
    kep = rrect(-a, -b, a, b + rahang, min(a, b) * .82)
    bentuk(c, kep, kulit)
    c.save(); c.clipPath(kep, True)
    if e["biru"] > .02:
        c.drawRect(skia.Rect.MakeLTRB(-a, -b, a, -b * .05), isi(warna("#5B6FA8", int(105 * e["biru"]))))
    if e["pipi"] > .02:
        for sg in (-1, 1):
            c.drawPath(oval(sg * a * .68 + tl * 13, 34, 22, 14), isi(warna("#D9604F", int(110 * e["pipi"]))))
    c.restore()
    if kode == "pakde":
        for sg in (-1, 1):
            z = -tl * 7
            q = jalur(("moveTo", sg * (a - 4) + z, -8), ("cubicTo", sg * (a + 18) + z + kx * .2, -66, sg * (a - 32) + z + kx * .3, -92 + ky * .2, sg * (a - 34) + z, -70))
            c.drawPath(q, garis(30)); c.drawPath(q, garis(14, w["rambut"]))
        ber = min(1.2, pop) ** 2                  # rambut sisir sampingnya berdiri kalau kaget
        for i, d in enumerate((-14, 4, 22)):
            lx, ly = kx * (.35 + .75 * ber), ky * (.3 + .6 * ber)
            ex, ey = (a - 24) * (1 - ber) + (-20 + i * 40) * ber + lx, (-b + 24 + d * .3) * (1 - ber) + (-b - 66 + abs(i - 1) * 16) * ber + ly
            c.drawPath(jalur(("moveTo", -a + 24 + ber * (26 + i * 26), -b + 26 + d * .3 - ber * 14),
                             ("quadTo", ber * (-30 + i * 30) + lx * .35, -b - 18 + d - ber * 14 + ly * .5, ex, ey)), garis(6))
    if kode == "jangkung":
        v = kx * .8; n = 46 * min(1.2, pop)       # kaget = poni terangkat, jidat (dan alis) kelihatan
        for i, dx in enumerate((-6, 16)):         # jambul
            c.drawPath(jalur(("moveTo", dx, -b + 2 - n * .5), ("quadTo", dx + 2 + kx * .3, -b - 46 - n * .6 + ky * .3, dx + 20 - i * 5 + kx * .8, -b - 56 - n * .75 + ky * .7)), garis(11, w["rambut"]))
        z = tl * 8
        bentuk(c, jalur(("moveTo", -a - 10, -26), ("cubicTo", -a - 30 + v * .4, -b - 46 - n * .7 + ky * .3, a + 30 + v, -b - 58 - n * .7 + ky * .5, a + 10, -26),
                        ("quadTo", a - 8 + z, -46 - n * .5, a - 20 + z, -62 - n), ("quadTo", 34 + z + v * .4, -50 - n + ky * .3, 18 + z, -66 - n), ("quadTo", -8 + z + v * .4, -52 - n + ky * .3, -26 + z, -66 - n),
                        ("quadTo", -50 + z + v * .4, -50 - n + ky * .3, -a + 14 + z, -60 - n), ("quadTo", -a + 6 + z, -44 - n * .5, -a - 10, -26), ("close",)), w["rambut"])
    if kode == "pakrt":                           # cambang + peci; pecinya melompat kalau kaget
        for sg in (-1, 1):
            z = sg * (a - 5) - tl * 5; c.drawPath(rrect(z - 8, -58, z + 8, 0, 6), isi(w["rambut"]))
        n = 58 * max(0, min(1.2, pop) - .45); c.save(); c.translate(tl * 5 + kx * .55, -b + 34 - n + min(4, ky * .75)); c.rotate(kx * .32 - n * .16)
        q = jalur(("moveTo", -a - 5, 0), ("lineTo", -a + 12, -76), ("quadTo", 0, -92, a - 12, -76), ("lineTo", a + 5, 0), ("quadTo", 0, 18, -a - 5, 0), ("close",))
        bentuk(c, q, w["rambut"]); c.drawPath(jalur(("moveTo", -a + 14, -20), ("quadTo", 0, -4, a - 14, -20)), garis(5, "#5A5864")); c.restore()
    # muka: bergeser saat menoleh, hidung paling jauh
    siklus = (t + seed * 1.7) % 3.1
    if kedip is None: kedip = max(0, 1 - abs(siklus - 2.9) / .09) if pop < .9 else 0
    c.save(); c.translate(tl * a * .17, 0)
    my = {"pakde": -14, "jangkung": -12, "tante": -12, "pakrt": -8}[kode]
    jr = 27 + 9 * min(1, pop)
    if pop < .5 and e["lid"] < .9:                # kantung mata
        for sg in (-1, 1):
            c.drawPath(jalur(("moveTo", sg * jr - 14, my + 20 + 12 * pop), ("quadTo", sg * jr, my + 29 + 14 * pop, sg * jr + 14, my + 20 + 12 * pop)), garis(4))
    for sg in (-1, 1):
        _mata(c, e, kedip, sg * jr, my, kulit)
    for sg in (-1, 1):                            # alis; ikut terangkat sedikit saat suara menekan
        by = my - 27 - 34 * pop * (1 - .5 * e["lid"]) + e["by"] * .55 - buka * 5 + kedip * 4; by = max(by, -b + (12 if kode == "tante" else 44 - 58 * max(0, min(1.2, pop) - .45))) if kode in ("tante", "pakrt") else by; d = e["ba"] * 24
        x0, x1 = sg * jr - 22, sg * jr + 22
        y0, y1 = by + d * sg, by - d * sg
        c.drawLine(x0, y0, x1, y1, garis(15 if kode == "pakrt" else 11, w["alis"]))
    nx, ny = s["hidung"]
    hy = {"pakde": 26, "jangkung": 30, "tante": 24, "pakrt": 26}[kode]
    ml = hy + ny + (14 if kode not in ("pakde", "pakrt") else 20) - (12 if kode == "jangkung" else 0)
    _mulut(c, e, 4, ml, bicara, "#8F2D3A" if kode == "tante" else GARIS)
    kk, kv = kx * .22, ky * .25 - buka * 4
    if kode == "pakde":
        q = jalur(("moveTo", 4, ml - 18), ("cubicTo", 40, ml - 26, 62, ml - 8, 70 + kk, ml + 10 + kv), ("cubicTo", 44, ml + 4, 24, ml + 6, 4, ml - 2),
                  ("cubicTo", -16, ml + 6, -36, ml + 4, -62 + kk, ml + 10 + kv), ("cubicTo", -54, ml - 8, -32, ml - 26, 4, ml - 18), ("close",))
        bentuk(c, q, w["rambut"], 5)
    if kode == "pakrt":                           # kumis melenting ke atas
        q = jalur(("moveTo", 4, ml - 22), ("cubicTo", 30, ml - 30, 48, ml - 4, 76 + kk, ml - 26 + kv), ("cubicTo", 72 + kk, ml + 8, 30, ml + 10, 4, ml - 4),
                  ("cubicTo", -22, ml + 10, -64 + kk, ml + 8, -68 + kk, ml - 26 + kv), ("cubicTo", -40, ml - 4, -22, ml - 30, 4, ml - 22), ("close",))
        bentuk(c, q, w["rambut"], 5)
    tx = 6 + e["lx"] * 3 + tl * a * .13
    bentuk(c, oval(tx, hy + ky * .06, nx, ny), gelap(kulit, .93), 8)
    c.drawPath(oval(tx - nx * .3, hy - ny * .35, nx * .2, ny * .16), isi(skia.Color(255, 255, 255, 90)))
    if e["tangis"] > .05:
        for sg in (-1, 1):
            q = jalur(("moveTo", sg * jr, my + 26), ("quadTo", sg * (jr + 24), my + 60 + 6 * math.sin(t * 22), sg * (jr + 30), my + 128))
            c.drawPath(q, garis(24)); c.drawPath(q, garis(13, "#8CC3DA"))
    c.restore()
    if kode == "tante":
        for sg in (-1, 1):
            z = sg * (a - 17 * max(0, sg * tl)) - tl * 5
            c.drawLine(z, 28, z + kx * .45, 40 + ky * .2, garis(5)); bentuk(c, oval(z + kx * .55, 45 + ky * .25, 11, 11), "#E8C45A", 6)
    if e["keringat"] > .05:
        for qx, k0 in ((a + 16, 0), (-a - 18, .5)):
            u = (t * 1.3 + k0) % 1
            _tetes(c, qx, -b * .55 + u * 90, int(255 * e["keringat"] * (1 - u ** 3)))
    if e["urat"] > .3:
        z = 1 + .15 * math.sin(t * 18)
        c.save(); c.translate(a * .92, -b * .95); c.scale(z, z)
        for an in (0, 90, 180, 270):
            c.save(); c.rotate(an); c.drawPath(jalur(("moveTo", 6, 24), ("quadTo", 8, 8, 24, 6)), garis(8, "#B3261E")); c.restore()
        c.restore()
    c.restore()
    for sg in depan:
        tangan(sg)
    c.restore(); c.restore()
