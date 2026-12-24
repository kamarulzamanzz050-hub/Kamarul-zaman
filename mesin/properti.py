"""Properti dunia warga. Titik (0,0) = tengah bawah benda, kecuali yang digantung (tengah atas).
Aturan: garis lebih tipis (5-8) daripada pemeran (9) dan warna redup, supaya mata tetap ke wajah."""
import math

import skia

from .rig import GARIS, bentuk, garis, isi, jalur, oval, rrect, warna
from .teks import tulis


def _bulat(c, x, y, r, w, tb=7):
    bentuk(c, oval(x, y, r, r), w, tb)


# ---------- perabot & kamar ----------
def p_kasur(c, t, **k):
    bentuk(c, rrect(-470, -120, 470, 0, 34), "#E9DFC6"); bentuk(c, rrect(-470, -56, 470, 30, 20), "#7A8FA0")
    bentuk(c, rrect(-440, -190, -190, -96, 44), "#F6EFE0")


def p_selimut(c, t, **k):
    n = math.sin(t * 2.2) * 6; m = math.sin(t * 2.2 - .9) * 4
    q = jalur(("moveTo", -60, -110), ("cubicTo", -70, -270 - n, 120, -290 - n, 250, -230 - m), ("cubicTo", 380, -210 - m, 480, -180, 490, -20),
              ("lineTo", -70, -10), ("quadTo", -86, -60, -60, -110), ("close",)); bentuk(c, q, "#8E5572")
    c.save(); c.clipPath(q, True)
    for x in range(0, 520, 110):
        c.drawPath(jalur(("moveTo", x, -330), ("quadTo", x - 14 + n, -140, x - 60, 20)), garis(15, "#A56C89"))
    c.restore(); c.drawPath(q, garis())


def p_ranjang(c, t, bagian="belakang", **k):
    """Ranjang tampak samping, lebar 980. bagian 'belakang' (sandaran + bantal) digambar di belakang pemeran, 'depan' (kasur + selimut) menutupi kakinya."""
    if bagian == "belakang":
        bentuk(c, rrect(-492, -520, -436, 0, 18), "#7A4B3A", 8)
        c.save(); c.translate(-352, -372); c.rotate(-14); bentuk(c, rrect(-92, -150, 92, 150, 64), "#F6EFE0", 8); c.drawPath(jalur(("moveTo", 30, -96), ("quadTo", 52, -20, 34, 60)), garis(5, "#D8CDB8")); c.restore(); return
    for x in (-452, 440):
        bentuk(c, rrect(x - 18, -70, x + 18, 6, 6), "#7A4B3A", 7)
    bentuk(c, rrect(-484, -236, 484, -96, 30), "#E9DFC6", 8); bentuk(c, rrect(-492, -110, 492, -42, 14), "#8C5B45", 8)
    n, m = math.sin(t * 2.2) * 5, math.sin(t * 2.2 - .9) * 4
    q = jalur(("moveTo", -330, -262 - n * .5), ("cubicTo", -250, -318 - n, -120, -300 - n, -40, -318 - n), ("cubicTo", 60, -346 - n, 130, -318 - m, 220, -286 - m), ("cubicTo", 330, -262 - m, 398, -330, 446, -284),
              ("cubicTo", 486, -240, 484, -150, 470, -92), ("quadTo", 380, -70, 270, -90), ("quadTo", 140, -66, 10, -90), ("quadTo", -120, -66, -220, -90), ("quadTo", -300, -78, -344, -98), ("cubicTo", -362, -160, -356, -226, -330, -262 - n * .5), ("close",))
    bentuk(c, q, "#8E5572"); c.save(); c.clipPath(q, True)
    for x in range(-240, 520, 120):
        c.drawPath(jalur(("moveTo", x + 30, -380), ("quadTo", x + 6 + n, -200, x - 24, -40)), garis(15, "#A56C89"))
    c.restore(); c.drawPath(q, garis())
    bentuk(c, jalur(("moveTo", -340, -238), ("cubicTo", -330, -300 - n, -262, -330 - n, -214, -314 - n), ("quadTo", -226, -200, -232, -84), ("quadTo", -290, -70, -350, -92), ("quadTo", -360, -170, -340, -238), ("close",)), "#EBD9E0", 8)


def p_kipas(c, t, **k):
    c.drawLine(0, 0, 0, -330, garis(34)); c.drawLine(0, 0, 0, -330, garis(16, "#8B9196"))
    bentuk(c, rrect(-90, -26, 90, 6, 14), "#4F6D7A")
    c.save(); c.translate(0, -420); g = math.cos(t * .9) * .12; c.scale(1 - abs(g), 1)            # kepala kipas menoleh pelan
    bentuk(c, oval(0, 0, 130, 130), "#DCE3E0")
    c.save(); c.rotate(t * 900 % 360)
    for a in (0, 120, 240):
        c.save(); c.rotate(a); c.drawPath(oval(0, -58, 32, 54), isi("#7A8FA0")); c.restore()
    c.restore(); c.drawPath(oval(0, 0, 22, 22), isi(GARIS))
    for r in (62, 96):
        c.drawPath(oval(0, 0, r, r), garis(3))
    c.restore()
    if k.get("angin"):
        for i in range(3):
            u = (t * 1.6 + i / 3) % 1; y = -500 + i * 80; x = -150 - u * 330
            q = jalur(("moveTo", x, y), ("quadTo", x - 45, y - 24, x - 90, y), ("quadTo", x - 130, y + 20, x - 170, y))
            c.drawPath(q, garis(9, skia.Color(255, 255, 255, int(230 * math.sin(u * math.pi)))))


def p_meja(c, t, **k):
    for x in (-230, 230):
        c.drawLine(x, -170, x, 0, garis(40)); c.drawLine(x, -170, x, 0, garis(22, "#7A4B3A"))
    bentuk(c, rrect(-300, -205, 300, -165, 10), "#A0714F")


def p_laptop(c, t, **k):
    bentuk(c, rrect(-130, -170, 130, -8, 12), "#8B9196", 8); bentuk(c, rrect(-160, -14, 160, 8, 8), "#6E7378", 8); c.drawPath(oval(0, -90, 16, 16), isi("#DCE3E0"))


def p_pintu(c, t, **k):
    bentuk(c, rrect(-190, -760, 190, 0, 8), "#7F5A44"); c.drawPath(oval(145, -360, 15, 15), isi("#E8C45A"))


def p_baju_kotor(c, t, **k):
    for x, y, rx, ry, w in ((-60, -26, 74, 34, "#4F6D7A"), (50, -24, 70, 30, "#B5573F"), (0, -62, 62, 34, "#E0B34F")):
        bentuk(c, oval(x, y, rx, ry), w, 7)
    c.drawPath(jalur(("moveTo", -34, -78), ("quadTo", 0, -56, 30, -74)), garis(4))


# ---------- HP & layar ----------
def p_hp(c, t, **k):
    bentuk(c, rrect(-26, -88, 30, 16, 12), "#3A3F4B", 7); c.drawPath(rrect(-17, -76, 21, 0, 5), isi("#BFE0E6"))


def p_layar(c, t, judul="", isi_teks="", catatan="", **k):
    """HP besar menghadap penonton: untuk chat / saldo / notifikasi."""
    bentuk(c, rrect(-230, -860, 230, 0, 54), "#33343F", 11); c.drawPath(rrect(-200, -820, 200, -40, 30), isi("#F1EBDD"))
    tulis(c, judul, 0, -700, 44, "#6B6A70", lebar=350); tulis(c, isi_teks, 0, -470, 84, "#2A2224", lebar=360)
    tulis(c, catatan, 0, -350, 38, "#B5573F", lebar=350)


def p_awan_pikir(c, t, teks="", **k):
    for x, y, r in ((-120, 60, 18), (-90, 26, 28)):
        bentuk(c, oval(x, y, r, r), "#FFFDF6", 7)
    bentuk(c, rrect(-230, -150, 230, 10, 76), "#FFFDF6"); tulis(c, teks, 0, -52, 52, "#2A2224", lebar=400)


# ---------- makanan & minuman ----------
def p_kopi(c, t, **k):
    bentuk(c, oval(44, -44, 22, 22), "#F6EFE0", 8); bentuk(c, rrect(-40, -88, 40, 0, 12), "#F6EFE0", 8)
    for i in (-14, 14):
        c.drawPath(jalur(("moveTo", i, -104), ("quadTo", i + 14 * math.sin(t * 3 + i), -128, i + 6 * math.sin(t * 3 + i + 1), -150)), garis(6, skia.Color(255, 255, 255, 170)))


def p_gorengan(c, t, **k):
    bentuk(c, oval(0, -14, 150, 26), "#F1E3C6")
    for x, y, r in ((-70, -44, 44), (0, -54, 52), (72, -44, 42), (-32, -98, 40), (38, -100, 42)):
        bentuk(c, oval(x, y, r, r * .8), "#D08E3C", 8)


def p_toples(c, t, warna_isi="#D08E3C", **k):
    bentuk(c, rrect(-46, -112, 46, 0, 18), "#DCE7E4", 6); c.drawPath(rrect(-38, -70, 38, -8, 12), isi(warna_isi)); bentuk(c, rrect(-40, -134, 40, -106, 8), "#B5573F", 6)


def p_termos(c, t, **k):
    bentuk(c, rrect(-34, -150, 34, 0, 14), "#B5573F", 6); c.drawRect(skia.Rect.MakeLTRB(-31, -96, 31, -74), isi("#F1E3C6")); bentuk(c, rrect(-24, -180, 24, -146, 8), "#E9DFC6", 6)


# ---------- lingkungan RT ----------
def p_kursi_plastik(c, t, warna_kursi="#B5573F", **k):
    for x0, x1 in ((-62, -78), (62, 78)):
        c.drawLine(x0, -120, x1, 0, garis(24)); c.drawLine(x0, -120, x1, 0, garis(12, warna_kursi))
    q = rrect(-72, -310, 72, -140, 26); bentuk(c, q, warna_kursi, 7)
    for x in (-30, 0, 30):
        c.drawLine(x, -278, x, -180, garis(9, warna("#2A2224", 90)))
    bentuk(c, rrect(-88, -146, 88, -108, 16), warna_kursi, 7)


def p_galon(c, t, **k):
    bentuk(c, rrect(-58, -150, 58, 0, 22), "#8FBBD0", 7)
    for y in (-106, -62):
        c.drawLine(-52, y, 52, y, garis(5, "#5F8FA8"))
    bentuk(c, rrect(-22, -186, 22, -146, 8), "#8FBBD0", 7); bentuk(c, rrect(-26, -200, 26, -180, 6), "#4F6D7A", 6)
    c.drawPath(rrect(-42, -140, -30, -40, 6), isi(skia.Color(255, 255, 255, 110)))


def p_gas(c, t, **k):
    """Tabung melon 3 kg."""
    bentuk(c, rrect(-52, -112, 52, 0, 40), "#7FA05A", 7); bentuk(c, rrect(-32, -146, 32, -112, 8), "#7FA05A", 7); c.drawPath(oval(0, -56, 24, 24), isi("#A9C08A"))


def p_pot(c, t, **k):
    for i, a in enumerate((-58, -26, 8, 36, 64)):                    # daun ikut angin, makin ke ujung makin jauh
        g = 7 * math.sin(t * 1.7 + i * .8); x1, y1 = a * 1.35 + g, -212 - 44 * math.cos(a / 40)
        q = jalur(("moveTo", 0, -96), ("quadTo", a * .3 - 16, -170, x1, y1), ("quadTo", a * .9 + 22, -160, 0, -96), ("close",)); bentuk(c, q, "#6F8A52" if i % 2 else "#5F7747", 6)
    bentuk(c, jalur(("moveTo", -62, -100), ("lineTo", 62, -100), ("lineTo", 46, 0), ("lineTo", -46, 0), ("close",)), "#B5674C", 7); bentuk(c, rrect(-70, -116, 70, -88, 8), "#B5674C", 7)


def p_motor(c, t, warna_motor="#4F6D7A", **k):
    """Motor bebek parkir miring khas gang."""
    for x in (-150, 150):
        bentuk(c, oval(x, -62, 60, 60), "#3B3840", 7); c.drawPath(oval(x, -62, 30, 30), isi("#B9B4AC")); c.drawPath(oval(x, -62, 8, 8), isi(GARIS))
    c.drawLine(150, -62, 104, -270, garis(24)); c.drawLine(150, -62, 104, -270, garis(11, "#8B9196"))
    q = jalur(("moveTo", -206, -170), ("cubicTo", -150, -226, -60, -196, -10, -168), ("cubicTo", 20, -112, 50, -112, 74, -160), ("lineTo", 96, -262), ("lineTo", 134, -236),
              ("cubicTo", 128, -150, 96, -78, 44, -72), ("lineTo", -70, -72), ("cubicTo", -110, -120, -160, -130, -206, -170), ("close",)); bentuk(c, q, warna_motor, 7)
    bentuk(c, rrect(-190, -226, 4, -186, 20), "#3B3840", 7)
    bentuk(c, jalur(("moveTo", 84, -262), ("quadTo", 92, -318, 132, -302), ("quadTo", 158, -276, 134, -240), ("close",)), warna_motor, 7); _bulat(c, 134, -274, 15, "#F4E6B8", 5)
    c.drawLine(98, -300, 66, -326, garis(9)); c.drawLine(104, -306, 92, -352, garis(6)); bentuk(c, oval(90, -362, 17, 12), "#8B9196", 5)


def p_jemuran(c, t, lebar=520, **k):
    """Tali jemuran (0,0 = tengah tali). Kain melambai, ujung bawahnya menyusul."""
    a = lebar / 2; y = lambda x: 26 * (1 - (x / a) ** 2)
    c.drawPath(jalur(("moveTo", -a, 0), ("quadTo", 0, 52, a, 0)), garis(5))
    n = max(2, int(lebar / 150))
    for i in range(n):
        x = -a + (i + .5) * lebar / n; w = ("#B5573F", "#E9DFC6", "#4F6D7A", "#E0B34F")[i % 4]; s1, s2 = 7 * math.sin(t * 1.8 + i), 15 * math.sin(t * 1.8 + i - .7); y0 = y(x); lb, tg = (46, 150) if i % 2 else (56, 120)
        if i % 3 == 2:                                               # celana
            q = jalur(("moveTo", x - 40, y0), ("lineTo", x + 40, y0), ("lineTo", x + 46 + s2, y0 + 160), ("lineTo", x + 10 + s2, y0 + 160), ("lineTo", x + s1, y0 + 60), ("lineTo", x - 10 + s2, y0 + 160), ("lineTo", x - 46 + s2, y0 + 160), ("close",))
        elif i % 3 == 0:                                             # kaus
            q = jalur(("moveTo", x - 34, y0), ("lineTo", x + 34, y0), ("lineTo", x + 74 + s1, y0 + 40), ("lineTo", x + 54 + s1, y0 + 64), ("lineTo", x + 38 + s1, y0 + 50), ("lineTo", x + 38 + s2, y0 + tg),
                      ("lineTo", x - 38 + s2, y0 + tg), ("lineTo", x - 38 + s1, y0 + 50), ("lineTo", x - 54 + s1, y0 + 64), ("lineTo", x - 74 + s1, y0 + 40), ("close",))
        else:                                                        # handuk
            q = jalur(("moveTo", x - lb, y0), ("lineTo", x + lb, y0), ("quadTo", x + lb + s1, y0 + 80, x + lb + s2, y0 + tg), ("quadTo", x + s2, y0 + tg + 10, x - lb + s2, y0 + tg), ("quadTo", x - lb + s1, y0 + 80, x - lb, y0), ("close",))
        bentuk(c, q, w, 6)
        for d in (-26, 26):
            c.drawLine(x + d, y0 - 9, x + d, y0 + 11, garis(7, "#7A4B3A"))


def p_papan_rt(c, t, judul="PENGUMUMAN", isi_teks="", tiang=True, **k):
    """Papan pengumuman RT; isi_teks boleh beberapa baris dipisah '/'."""
    if tiang:
        for x in (-120, 120):
            c.drawLine(x, -170, x, 0, garis(28)); c.drawLine(x, -170, x, 0, garis(14, "#7A4B3A"))
    bentuk(c, rrect(-176, -420, 176, -160, 8), "#7A4B3A", 7); c.drawPath(rrect(-158, -402, 158, -178, 4), isi("#E9DFC6"))
    c.drawRect(skia.Rect.MakeLTRB(-158, -402, 158, -350), isi("#4F7A66")); tulis(c, judul, 0, -363, 36, "#F6EFE0", lebar=290)
    b = [q.strip() for q in isi_teks.split("/") if q.strip()]
    for i, q in enumerate(b):
        tulis(c, q, 0, -350 + 172 * (i + 1) / (len(b) + 1) + 14, min(46, 120 // max(1, len(b)) + 6), "#4A3B38", lebar=290)


def p_tiang_listrik(c, t, **k):
    c.drawLine(0, 0, 0, -1500, garis(38)); c.drawLine(0, 0, 0, -1500, garis(24, "#9A948C"))


def p_sapu(c, t, **k):
    """Sapu lidi tersandar / tergeletak (0,0 = ujung bawah)."""
    c.drawLine(0, -110, 0, -400, garis(18)); c.drawLine(0, -110, 0, -400, garis(8, "#C79A5B"))
    bentuk(c, jalur(("moveTo", -14, -140), ("lineTo", 14, -140), ("lineTo", 46, 0), ("quadTo", 0, 12, -46, 0), ("close",)), "#A9794A", 6); c.drawLine(-18, -112, 18, -112, garis(7, "#7A4B3A"))


def p_ember(c, t, **k):
    bentuk(c, jalur(("moveTo", -64, -110), ("lineTo", 64, -110), ("lineTo", 46, 0), ("lineTo", -46, 0), ("close",)), "#5F8FA8", 7); bentuk(c, oval(0, -110, 64, 16), "#4A7389", 6)


# ---------- dipegang (0,0 = telapak tangan) ----------
def g_sapu(c, t, buka=0):
    c.save(); c.rotate(7)
    c.drawLine(0, -210, 0, 150, garis(20)); c.drawLine(0, -210, 0, 150, garis(9, "#C79A5B"))
    bentuk(c, jalur(("moveTo", -14, -190), ("lineTo", 14, -190), ("lineTo", 50, -330), ("quadTo", 0, -350, -50, -330), ("close",)), "#A9794A", 7); c.drawLine(-19, -216, 19, -216, garis(7, "#7A4B3A")); c.restore()


def g_toa(c, t, buka=0):
    """Toa Pak RT. Bergetar dan mengeluarkan gelombang saat dipakai bicara."""
    c.save(); c.rotate(-16 + buka * 5 * math.sin(t * 40))
    bentuk(c, rrect(-14, -26, 14, 30, 8), "#3B3840", 7)
    bentuk(c, jalur(("moveTo", -54, -58), ("lineTo", 34, -64), ("lineTo", 142, -112), ("lineTo", 142, 34), ("lineTo", 34, -16), ("lineTo", -54, -22), ("close",)), "#E9DFC6", 8)
    bentuk(c, oval(142, -39, 22, 76), "#B5573F", 8); c.drawPath(oval(142, -39, 9, 40), isi("#5B1F27")); c.drawLine(34, -62, 34, -18, garis(6))
    if buka > .12:
        for i in range(3):
            u = (t * 2.6 + i / 3) % 1; r = 42 + u * 62; q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(150 - r, -39 - r, 150 + r, -39 + r), -38, 76)
            c.drawPath(q, garis(9, skia.Color(255, 253, 246, int(230 * (1 - u)))))
    c.restore()


PROP = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}
PEGANG = {"hp": lambda c, t, buka=0: p_hp(c, t), "kopi": lambda c, t, buka=0: p_kopi(c, t), "gorengan": lambda c, t, buka=0: bentuk(c, oval(4, -26, 40, 32), "#D08E3C", 8), "sapu": g_sapu, "toa": g_toa}
