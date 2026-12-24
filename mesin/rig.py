"""Karakter 2D: garis tebal, warna datar, tangan-kaki mi. Semua angka bisa diinterpolasi.

Titik (0,0) karakter = di antara kedua telapak kaki; y ke atas negatif.
"""
import json, math
from functools import lru_cache
from pathlib import Path
import skia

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


# ---------- POSE ----------
# lh/rh = tangan kiri/kanan (kiri layar) relatif ke bahu; b = tekuk siku; lf/rf = kaki; rot = putar seluruh badan
DASAR = dict(rot=0, px=0, py=0, lean=0, hrot=0, hx=0, hy=0, lhx=-52, lhy=118, rhx=52, rhy=118, lb=-22, rb=22,
             lfx=-38, lfy=0, rfx=38, rfy=0)
POSE = {
    "diam": {},
    "tunjuk": dict(rhx=172, rhy=-18, rb=10, lean=5, hrot=4),
    "tunjuk_diri": dict(rhx=-34, rhy=46, rb=70, hrot=-4),
    "angkat_tangan": dict(lhx=-120, lhy=-190, rhx=120, rhy=-190, lb=-34, rb=34, hy=-6),
    "pegang_kepala": dict(lhx=-74, lhy=-128, rhx=74, rhy=-128, lb=-92, rb=92, hy=8),
    "lipat_tangan": dict(lhx=74, lhy=62, rhx=-74, rhy=70, lb=-60, rb=60, lean=-3),
    "tutup_muka": dict(lhx=30, lhy=-86, rhx=-30, rhy=-86, lb=-70, rb=70, hrot=6, hy=14),
    "mikir": dict(rhx=-12, rhy=-34, rb=84, lhx=50, lhy=70, lb=-50, hrot=-7),
    "telepon": dict(rhx=66, rhy=-104, rb=88, hrot=5),
    "lihat_hp": dict(rhx=6, rhy=22, rb=84, hrot=6, hy=8),
    "mohon": dict(lhx=46, lhy=26, rhx=-46, rhy=26, lb=-74, rb=74, lean=7, hrot=5, hy=8),
    "pasrah": dict(lhx=-118, lhy=34, rhx=118, rhy=34, lb=-46, rb=46, hrot=-6, hy=4),
    "tolak_pinggang": dict(lhx=24, lhy=92, rhx=-24, rhy=92, lb=-100, rb=100, lean=-2),
    "lemas": dict(lean=12, hrot=16, hy=26, hx=12, lhx=-22, lhy=140, rhx=40, rhy=140, lb=-8, rb=8),
    "condong": dict(lean=14, hrot=-5, hx=16, lhx=-70, lhy=90, rhx=86, rhy=80),
    "mundur": dict(lean=-13, hrot=5, hx=-10, lhx=-120, lhy=-10, rhx=104, rhy=-24, lb=-30, rb=30),
    "duduk": dict(py=62, lfx=-84, lfy=-4, rfx=84, rfy=-4, lhx=-70, lhy=100, rhx=70, rhy=100),
    "rebahan": dict(rot=-90, hrot=34, lhx=-20, lhy=110, rhx=60, rhy=-8, rb=60, hx=6),
    "rebahan_telepon": dict(rot=-90, hrot=34, lhx=-20, lhy=110, rhx=92, rhy=-108, rb=64, hx=6),
    "jatuh": dict(rot=84, hrot=-10, lhx=-120, lhy=-60, rhx=120, rhy=-40, lfx=-60, rfx=70, rfy=-30),
    # pose bergerak: angka dasar di sini, geraknya di gerak_pose()
    "jalan": {}, "lari": dict(lean=14, hrot=-6), "joget": {}, "gemetar": dict(lhx=-20, lhy=10, rhx=20, rhy=10, lb=-70, rb=70),
}


def pose(nama):
    if nama not in POSE:
        raise KeyError(f"pose '{nama}' tidak ada. Pilihan: {', '.join(POSE)}")
    return {**DASAR, **POSE[nama]}


def gerak_pose(nama, p, t):
    """Tambahan gerak berulang untuk pose hidup."""
    if nama in ("jalan", "lari"):
        v, a, tg = (9, 42, 60) if nama == "jalan" else (17, 78, 100)
        s = math.sin(t * v)
        p["lfx"] = -10 + a * s; p["rfx"] = 10 - a * s
        p["lfy"] = -abs(min(0, math.cos(t * v))) * a * .55
        p["rfy"] = -abs(max(0, math.cos(t * v))) * a * .55
        p["lhx"] = -20 - tg * s; p["rhx"] = 20 + tg * s
        p["py"] -= abs(math.sin(t * v)) * 12
    elif nama == "joget":
        s = math.sin(t * 10)
        p["lhy"] = -60 - 90 * s; p["rhy"] = -60 + 90 * s; p["lhx"] = -120; p["rhx"] = 120
        p["lean"] = 9 * s; p["hrot"] = -12 * s; p["py"] -= abs(s) * 16; p["px"] = 14 * s
    elif nama == "gemetar":
        p["px"] += 5 * math.sin(t * 70); p["hx"] += 4 * math.sin(t * 83)
    return p


# ---------- EKSPRESI ----------
# lid: kelopak 0 buka..1 tutup; ew/eh ukuran mata; pup ukuran pupil; ba sudut alis (+ marah); by tinggi alis
# mw lebar mulut; mo buka dasar; mc lengkung (+ senyum)
E0 = dict(lid=0.08, ew=1, eh=1, pup=1, ba=0, by=0, mw=1, mo=0, mc=.25, lx=0, ly=0,
          keringat=0, tangis=0, urat=0, pipi=0, biru=0)
EKSP = {
    "netral": {},
    "senyum": dict(mc=.9, mw=1.15, by=-6, pipi=.5),
    "kaget": dict(lid=0, ew=1.22, eh=1.38, pup=.5, by=-34, mw=.7, mo=.75, mc=0),
    "panik": dict(lid=0, ew=1.2, eh=1.3, pup=.45, by=-26, ba=-.35, mw=1.25, mo=.45, mc=-.6, keringat=1),
    "sedih": dict(lid=.28, ba=-.5, by=-6, mc=-.8, mw=.85, ly=.4),
    "nangis": dict(lid=.5, ba=-.6, by=-4, mc=-.9, mw=1.3, mo=.55, tangis=1),
    "marah": dict(lid=.22, ba=.62, by=10, mc=-.7, mw=1.2, mo=.25, urat=1),
    "licik": dict(lid=.48, ba=.3, by=2, mc=.95, mw=1.25, lx=.7),
    "malas": dict(lid=.58, ba=-.08, by=4, mc=-.1, mw=.75),
    "datar": dict(lid=.45, ba=0, by=8, mc=0, mw=.8, pup=.8),
    "bangga": dict(lid=.35, by=-14, mc=1, mw=1.2, ly=-.4, pipi=.4),
    "bingung": dict(lid=.05, ew=1.05, ba=-.25, by=-16, mc=-.3, mw=.6, lx=.4, ly=-.6),
    "ngakak": dict(lid=1, by=-16, mc=1, mw=1.45, mo=.9, pipi=.6),
    "syok_berat": dict(lid=0, ew=1.35, eh=1.55, pup=.28, by=-44, ba=-.2, mw=.95, mo=1.15, mc=-.2, biru=1),
}


def eksp(nama):
    if nama not in EKSP:
        raise KeyError(f"ekspresi '{nama}' tidak ada. Pilihan: {', '.join(EKSP)}")
    return {**E0, **EKSP[nama]}


@lru_cache(None)
def _kepala(jenis, w, h):
    """Path kepala, pusat (0,0)."""
    p = skia.Path()
    a, b = w / 2, h / 2
    if jenis == "kotak":
        p = rrect(-a, -b, a, b, 62)
    elif jenis == "lonjong":                      # telur miring: pipi lebar, dahi sempit
        p.moveTo(0, -b); p.cubicTo(a * .95, -b, a * .95, -b * .1, a, b * .3)
        p.cubicTo(a * 1.02, b * .95, a * .5, b, 0, b)
        p.cubicTo(-a * .5, b, -a * 1.02, b * .95, -a, b * .3); p.cubicTo(-a * .95, -b * .1, -a * .95, -b, 0, -b); p.close()
    elif jenis == "tahu":
        p.moveTo(-a * .92, -b * .86); p.quadTo(0, -b * 1.02, a * .95, -b * .82); p.quadTo(a * 1.04, 0, a * .9, b * .9)
        p.quadTo(0, b * 1.03, -a * .95, b * .86); p.quadTo(-a * 1.05, 0, -a * .92, -b * .86); p.close()
    elif jenis == "cabe":
        p.moveTo(-a * .9, -b * .55); p.cubicTo(-a * .8, -b * 1.05, a * .8, -b * 1.05, a * .9, -b * .55)
        p.cubicTo(a * 1.1, b * .4, a * .5, b * .9, a * .15, b * 1.05); p.cubicTo(-a * .5, b * .8, -a * 1.1, b * .3, -a * .9, -b * .55); p.close()
    elif jenis == "cicak":
        p.moveTo(-a * .55, -b * .9); p.quadTo(0, -b * .6, a * .55, -b * .9); p.cubicTo(a * 1.05, -b * .9, a * 1.15, b * .5, a * .6, b * .85)
        p.quadTo(0, b * 1.15, -a * .6, b * .85); p.cubicTo(-a * 1.15, b * .5, -a * 1.05, -b * .9, -a * .55, -b * .9); p.close()
    else:
        p = oval(0, 0, a, b)
    return p


def _anggota(c, x0, y0, x1, y1, tekuk, w, warna_isi):
    """Lengan/kaki mi: satu lengkung, garis luar lalu isi."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1
    p = skia.Path(); p.moveTo(x0, y0); p.quadTo(mx + abs(dy) / n * tekuk, my + abs(dx) / n * abs(tekuk) * .6, x1, y1)
    c.drawPath(p, garis(w + TEBAL * 2)); c.drawPath(p, garis(w, warna_isi))


def _mata(c, e, kedip, x, y, r, kulit):
    rx, ry = r * .82 * e["ew"], r * e["eh"]
    lid = max(e["lid"], kedip)
    if lid > .93:                                  # mata merem: lengkung
        p = skia.Path(); s = 1 if e["mc"] > .5 else -1
        p.moveTo(x - rx, y + 6 * s); p.quadTo(x, y - 26 * s, x + rx, y + 6 * s); c.drawPath(p, garis(TEBAL)); return
    o = oval(x, y, rx, ry)
    c.drawPath(o, isi("#FFFDF6"))
    c.save(); c.clipPath(o, True)
    pr = r * .4 * e["pup"]
    c.drawPath(oval(x + e["lx"] * rx * .45, y + e["ly"] * ry * .4 + ry * lid * .35, pr, pr * 1.1), isi(GARIS))
    ly = y - ry + 2 * ry * lid
    c.drawRect(skia.Rect.MakeLTRB(x - rx - 5, y - ry - 5, x + rx + 5, ly), isi(gelap(kulit, .9)))
    c.drawLine(x - rx, ly, x + rx, ly, garis(7))
    c.restore()
    c.drawPath(o, garis(7))


def _mulut(c, e, x, y, buka, lebar):
    w = 44 * e["mw"] * lebar
    o = max(e["mo"] * .85, buka)
    k = e["mc"]
    if o < .07:
        p = skia.Path(); p.moveTo(x - w, y - k * 8); p.quadTo(x, y + k * 26, x + w, y - k * 8); c.drawPath(p, garis(TEBAL)); return
    h = 74 * o
    atas = -k * 10
    p = skia.Path(); p.moveTo(x - w, y + atas)
    p.quadTo(x, y + atas + k * 16 - (12 if k <= 0 else 0), x + w, y + atas)
    p.cubicTo(x + w * 1.02, y + h * (.75 + .25 * k), x + w * .5, y + h, x, y + h)
    p.cubicTo(x - w * .5, y + h, x - w * 1.02, y + h * (.75 + .25 * k), x - w, y + atas); p.close()
    c.drawPath(p, isi("#5B1F27"))
    c.save(); c.clipPath(p, True)
    c.drawPath(oval(x, y + h * 1.02, w * .72, h * .42), isi("#D9727A"))
    if o > .25:
        c.drawPath(rrect(x - w * .8, y - 30, x + w * .8, y + min(16, h * .22), 8), isi("#FFFDF6"))
    c.restore(); c.drawPath(p, garis(TEBAL))


def gambar(c, kode, p, e, t, x=540, y=1400, skala=1.0, hadap=1, buka=0.0, lebar=1.0, sq=0.0, pegang=None, seed=0,
           bayangan=True):
    """Gambar satu karakter. p=pose numerik, e=ekspresi numerik, buka=bukaan mulut saat bicara (0..1)."""
    s = PEMERAN[kode]; w = s["warna"]; kos = s["kelompok"] == "kos"
    kulit = w["kulit"]; g = s["tinggi"]
    c.save(); c.translate(x, y); c.scale(skala, skala)
    if bayangan and abs(p["rot"]) < 30:
        c.drawPath(oval(p["px"], 6, 120, 17), isi(skia.Color(30, 20, 25, 46)))
    napas = math.sin(t * 2.6 + seed) * 3
    c.scale(hadap, 1); c.rotate(p["rot"]); c.scale(1 + sq * .8, 1 - sq)
    pinggul = -104 * g; badan_h = 158 * g; bahu = pinggul - badan_h + 30
    c.translate(p["px"], p["py"])
    if "ekor" in s["aksesori"]:
        q = skia.Path(); q.moveTo(-20, pinggul); q.cubicTo(-150, pinggul + 40, -190, pinggul - 120 + 20 * math.sin(t * 4), -120, pinggul - 150)
        c.drawPath(q, garis(34 + TEBAL * 2)); c.drawPath(q, garis(34, kulit))
    # kaki
    kaki = kulit if s["baju"] in ("daster", "polos") else w["bawah"]
    for sx, fx, fy in ((-28, p["lfx"], p["lfy"]), (28, p["rfx"], p["rfy"])):
        _anggota(c, sx, pinggul, fx, fy - p["py"] - 14, 8 if sx > 0 else -8, 30, kaki)
        c.drawPath(oval(fx + 10, fy - p["py"] - 10, 34, 17), isi(kulit)); c.drawPath(oval(fx + 10, fy - p["py"] - 10, 34, 17), garis(8))
    c.save(); c.translate(0, pinggul); c.rotate(p["lean"]); c.translate(0, -pinggul)
    lengan = kulit if s["baju"] in ("singlet", "polos") else w["baju"]

    def tangan(sisi):
        bx = 58 * sisi
        hx, hy, b = (p["rhx"], p["rhy"], p["rb"]) if sisi > 0 else (p["lhx"], p["lhy"], p["lb"])
        X, Y = bx + hx, bahu + hy
        _anggota(c, bx, bahu + 8, X, Y, b, 26, kulit)
        if lengan != kulit:                       # lengan pendek kaos
            _anggota(c, bx, bahu + 8, bx + hx * .3 + b * .25, bahu + 8 + hy * .3, b * .2, 36, lengan)
        if sisi > 0 and pegang:
            c.save(); c.translate(X, Y); pegang(c); c.restore()
        c.drawPath(oval(X, Y, 23, 23), isi(kulit)); c.drawPath(oval(X, Y, 23, 23), garis(8))

    belakang = p["lhy"] > -40
    if belakang:
        tangan(-1)
    # badan
    top = pinggul - badan_h
    if s["baju"] == "daster":
        q = skia.Path(); q.moveTo(-58, top + 6); q.lineTo(58, top + 6); q.quadTo(84, pinggul - 40, 122, pinggul + 44)
        q.quadTo(0, pinggul + 66, -122, pinggul + 44); q.quadTo(-84, pinggul - 40, -58, top + 6); q.close()
        bentuk(c, q, w["baju"])
        for bx, by in ((-46, -8), (30, 14), (-6, -60), (62, -26), (-78, 26)):
            c.drawPath(oval(bx, pinggul + by, 9, 9), isi(w["aksen"]))
    else:
        bw = 72 if s["baju"] != "singlet" else 80
        q = rrect(-bw, top, bw, pinggul + 24, 40)
        bentuk(c, q, w["baju"])
        c.save(); c.clipPath(q, True)
        if kos:
            c.drawRect(skia.Rect.MakeLTRB(-120, pinggul - 14, 120, pinggul + 60), isi(w["bawah"]))
            c.drawLine(-120, pinggul - 14, 120, pinggul - 14, garis(7))
        c.restore(); c.drawPath(q, garis())
        if s["baju"] == "singlet":
            c.drawPath(oval(0, top + 18, 34, 24), isi(kulit))
    if "handuk" in s["aksesori"]:
        q = skia.Path(); q.moveTo(-60, top + 14); q.quadTo(0, top + 54, 60, top + 14); c.drawPath(q, garis(30 + 14)); c.drawPath(q, garis(28, w["aksen"]))
        bentuk(c, rrect(36, top + 16, 70, top + 92, 8), w["aksen"], 7)
    # kepala
    a, b = s["kw"] / 2, s["kh"] / 2
    c.save(); c.translate(p["hx"], top + 14 + p["hy"] + napas); c.rotate(p["hrot"] + buka * 2.2 * math.sin(t * 13)); c.translate(0, -b - buka * 5)
    if s["rambut"] == "rol":
        for i in range(5):
            an = math.pi * (1.12 + .19 * i); bentuk(c, oval(math.cos(an) * a * .92, math.sin(an) * b * .96, 40, 34), w["aksen"], 8)
    if s["rambut"] != "" and kos:                 # telinga
        for sx in (-1, 1):
            bentuk(c, oval(sx * a * .98, b * .16, 22, 27), kulit)
    kep = _kepala(s["kepala"], s["kw"], s["kh"])
    bentuk(c, kep, kulit)
    c.save(); c.clipPath(kep, True)
    if e["biru"] > .02:
        c.drawRect(skia.Rect.MakeLTRB(-a, -b, a, -b * .1), isi(warna("#5B6FA8", int(110 * e["biru"]))))
    if s["kepala"] == "tahu":
        for bx, by, r in ((-88, 70, 9), (84, -70, 11), (70, 84, 7), (-94, -58, 7)):
            c.drawPath(oval(bx, by, r, r), isi(gelap(kulit, .86)))
    if s["rambut"] == "rol":
        q = skia.Path(); q.moveTo(-a, -b * .30); q.quadTo(0, -b * 1.18, a, -b * .30); q.lineTo(a, -b * 1.2); q.lineTo(-a, -b * 1.2); q.close()
        c.drawPath(q, isi(w["rambut"])); c.drawPath(q, garis(7))
    if s["rambut"] == "jambul":
        q = skia.Path(); q.moveTo(-a, -b * .42); q.quadTo(-a * .2, -b * .98, a, -b * .56); q.lineTo(a, -b * 1.2); q.lineTo(-a, -b * 1.2); q.close()
        c.drawPath(q, isi(w["rambut"]))
    c.restore(); c.drawPath(kep, garis())
    if s["rambut"] == "jambul":
        ay = math.sin(t * 3 + seed) * 5
        q = skia.Path(); q.moveTo(-46, -b * .86); q.cubicTo(-50, -b - 60, 10 + ay, -b - 92, 74 + ay, -b - 66)
        q.cubicTo(38, -b - 56, 52, -b - 20, 40, -b * .88); q.close(); bentuk(c, q, w["rambut"])
    elif s["rambut"] == "botak":
        for i in (-1, 0, 1):
            q = skia.Path(); q.moveTo(i * 12, -b); q.quadTo(i * 18, -b - 26, i * 30 + 10, -b - 34); c.drawPath(q, garis(7))
    elif s["rambut"] == "tangkai":
        q = skia.Path(); q.moveTo(0, -b * .9); q.quadTo(4, -b - 50, 46, -b - 62); c.drawPath(q, garis(34)); c.drawPath(q, garis(18, w["aksen"]))
        bentuk(c, oval(0, -b * .9, 62, 22), w["aksen"], 8)
    # muka
    siklus = (t + seed * 1.7) % 3.1
    kedip = max(0, 1 - abs(siklus - 2.9) / .09)
    my, r = b * .02, 41
    jarak = 49 if s["kepala"] != "cabe" else 42
    if s["kepala"] == "cicak":
        my, jarak, r = -b * .55, 86, 46
    if e["pipi"] > .02:
        for sx in (-1, 1):
            c.drawPath(oval(sx * a * .7, b * .48, 25, 15), isi(warna("#D9604F", int(110 * e["pipi"]))))
    for sx in (-1, 1):
        _mata(c, e, kedip if e["mo"] < .7 else 0, sx * jarak + 6, my, r, kulit)
    if "kacamata" in s["aksesori"]:
        for sx in (-1, 1):
            c.drawPath(oval(sx * jarak + 6, my + 2, 52, 54), garis(8, "#6B3550"))
        c.drawLine(-4, my, 16, my, garis(8, "#6B3550"))
    for sx in (-1, 1):                            # alis
        bx, by = sx * jarak + 6, my - r * e["eh"] - 20 + e["by"] * .6; d = e["ba"] * 26
        if kos:                                   # tepi warna kulit supaya alis tetap terbaca di atas rambut
            c.drawLine(bx - 30, by + (d if sx > 0 else -d), bx + 30, by + (-d if sx > 0 else d), garis(25, kulit))
        c.drawLine(bx - 30, by + (d if sx > 0 else -d), bx + 30, by + (-d if sx > 0 else d), garis(13, w["rambut"] if kos else GARIS))
    mly = b * .52 if s["kepala"] != "cicak" else b * .22
    if "kumis" in s["aksesori"]:
        _mulut(c, e, 6, mly + 14, buka, lebar)
        q = skia.Path(); q.moveTo(6, mly - 14); q.cubicTo(40, mly - 26, 66, mly - 6, 78, mly + 14); q.cubicTo(46, mly + 8, 24, mly + 12, 6, mly + 4)
        q.cubicTo(-12, mly + 12, -34, mly + 8, -66, mly + 14); q.cubicTo(-54, mly - 6, -28, mly - 26, 6, mly - 14); q.close(); c.drawPath(q, isi(w["rambut"]))
    else:
        _mulut(c, e, 6, mly, buka, lebar)
    if e["keringat"] > .05:
        for i, (kx, k0) in enumerate(((a * .86, 0), (-a * .9, .5))):
            u = (t * 1.3 + k0) % 1; ky = -b * .5 + u * 90
            q = skia.Path(); q.moveTo(kx, ky - 26); q.quadTo(kx + 20, ky + 6, kx, ky + 10); q.quadTo(kx - 20, ky + 6, kx, ky - 26); q.close()
            pp = isi(warna("#8CC3DA", int(255 * e["keringat"] * (1 - u ** 3)))); c.drawPath(q, pp)
            if u < .85: c.drawPath(q, garis(5))
    if e["tangis"] > .05:
        for sx in (-1, 1):
            q = skia.Path(); x0 = sx * jarak + 6; q.moveTo(x0, my + 28)
            q.quadTo(x0 + sx * 26, my + 60 + 6 * math.sin(t * 22), x0 + sx * 34, my + 130); c.drawPath(q, garis(26)); c.drawPath(q, garis(15, "#8CC3DA"))
    if e["urat"] > .3:
        z = 1 + .15 * math.sin(t * 18); c.save(); c.translate(a * .62, -b * .72); c.scale(z, z)
        for an in (0, 90, 180, 270):
            c.save(); c.rotate(an); q = skia.Path(); q.moveTo(6, 24); q.quadTo(8, 8, 24, 6); c.drawPath(q, garis(8, "#B3261E")); c.restore()
        c.restore()
    c.restore()
    if not belakang:
        tangan(-1)
    tangan(1)
    c.restore(); c.restore()
