"""Latar minimal + properti. Koordinat dunia = kanvas 1080x1920, dilebihkan ke luar supaya kamera bebas bergerak.
Lantai mulai y=1380; telapak kaki karakter biasanya di y=1450.
Palet sengaja agak redup (krem, biru debu, terakota), bukan warna pelangi, supaya terasa humor dewasa."""
import math
import skia
from .rig import GARIS, bentuk, garis, gelap, isi, jalur, oval, rrect
from .teks import tulis

L, R, T, B = -700, 1780, -700, 2700
LANTAI = 1380


def _dasar(c, dinding, lantai, y=LANTAI):
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, y), isi(dinding))
    c.drawRect(skia.Rect.MakeLTRB(L, y, R, B), isi(lantai))
    c.drawLine(L, y, R, y, garis(8))


def papan_brand(c, x, y, brand, skala=1.0, w1="#7A4B3A", w2="#F1E3C6"):
    """Nama channel menempel di benda dalam adegan (poster/papan), bukan melayang."""
    c.save(); c.translate(x, y); c.scale(skala, skala)
    bentuk(c, rrect(-170, -62, 170, 62, 14), w1, 8)
    c.drawPath(rrect(-154, -46, 154, 46, 8), garis(3, w2))
    tulis(c, brand["nama"], 0, 14, 42, w2, lebar=286)
    c.restore()


def _jendela(c, x, y, langit, malam):
    bentuk(c, rrect(x - 140, y - 170, x + 140, y + 170, 10), langit)
    if malam:
        c.drawPath(oval(x + 60, y - 80, 34, 34), isi("#F4E6B8")); c.drawPath(oval(x + 74, y - 90, 30, 30), isi(langit))
    else:
        c.save(); c.clipPath(rrect(x - 140, y - 170, x + 140, y + 170, 10), True)
        for dx, dy, r in ((-60, 60, 44), (-10, 40, 56), (50, 64, 40)):
            c.drawPath(oval(x + dx, y + dy, r, r * .7), isi("#F6EFE0"))
        c.restore()
    c.drawLine(x, y - 170, x, y + 170, garis(8)); c.drawLine(x - 140, y, x + 140, y, garis(8))
    c.drawPath(rrect(x - 140, y - 170, x + 140, y + 170, 10), garis())


def kamar(c, t, brand, malam=False):
    d, l = ("#59627F", "#454862") if malam else ("#C9B79A", "#A0714F")
    _dasar(c, d, l)
    _jendela(c, 830, 800, "#2F3658" if malam else "#A9C4CB", malam)
    papan_brand(c, 300, 740, brand)
    c.drawLine(120, 960, 420, 960, garis(12, gelap(d, .6)))      # gantungan baju
    for x, w in ((180, "#B5573F"), (270, "#4F6D7A"), (355, "#D9A033")):
        bentuk(c, rrect(x - 34, 962, x + 34, 1090, 16), w, 7)


def teras(c, t, brand):
    _dasar(c, "#B9C2AE", "#9C8D7C")
    bentuk(c, rrect(620, 760, 930, LANTAI, 6), "#7F5A44")                # pintu rumah
    c.drawPath(oval(895, 1090, 13, 13), isi("#E8C45A"))
    tulis(c, "NO. 7", 775, 850, 44, "#F1E3C6")
    papan_brand(c, 290, 800, brand)
    for x in (120, 205):                                                 # sandal
        bentuk(c, oval(x, 1420, 34, 13), "#3F6C8F", 7)
    bentuk(c, rrect(950, 1240, 1050, LANTAI + 14, 12), "#B5573F", 8)      # pot
    for a in (-34, 0, 34):
        p = skia.Path(); p.moveTo(1000, 1240); p.quadTo(1000 + a, 1150, 1000 + a * 2.0, 1100); c.drawPath(p, garis(26)); c.drawPath(p, garis(12, "#5F7F45"))


def pos_ronda(c, t, brand):
    """Ciri channel: pos ronda RT, tempat semua warga berkumpul."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, LANTAI), isi("#A9C4CB")); c.drawRect(skia.Rect.MakeLTRB(L, LANTAI, R, B), isi("#A89A84"))
    for x, r in ((-120, 210), (1190, 230), (980, 150)):
        c.drawPath(oval(x, LANTAI - 60, r, r * .8), isi("#8FA08B"))
    c.drawLine(L, LANTAI, R, LANTAI, garis(8))
    for x in (110, 960):
        c.drawLine(x, 740, x, LANTAI, garis(40)); c.drawLine(x, 740, x, LANTAI, garis(22, "#7A4B3A"))
    c.drawRect(skia.Rect.MakeLTRB(130, 760, 940, LANTAI - 90), isi("#D8C7A6"))
    bentuk(c, rrect(90, LANTAI - 100, 980, LANTAI, 6), "#A0714F")
    q = skia.Path(); q.moveTo(10, 770); q.lineTo(180, 590); q.lineTo(890, 590); q.lineTo(1070, 770); q.close(); bentuk(c, q, "#B5573F")
    for i in range(1, 8):
        c.drawLine(180 + i * 89, 594, 10 + i * 132, 766, garis(5, "#8E4030"))
    papan_brand(c, 540, 684, brand, 1.0, w1="#5E3A2E")   # di atap: tidak pernah tertutup kepala
    c.drawLine(840, 770, 840, 850, garis(5)); bentuk(c, rrect(812, 850, 868, 1030, 24), "#C79A5B", 7); c.drawRect(skia.Rect.MakeLTRB(834, 890, 846, 995), isi(GARIS))


def ruang_wfh(c, t, brand):
    _dasar(c, "#C3BBAF", "#8B6B57")
    _jendela(c, 850, 800, "#C5D5D8", False)
    papan_brand(c, 290, 760, brand, w1="#3F5560")
    for x0, y0, w in ((90, 900, "#E0B34F"), (190, 930, "#D98F7B"), (120, 1010, "#9DB3A0"), (300, 890, "#9DB3A0")):
        bentuk(c, rrect(x0, y0, x0 + 82, y0 + 82, 3), w, 5)


def warung(c, t, brand):
    _dasar(c, "#D3AE7F", "#8B6B57")
    for y in (780, 960):                                                 # rak
        bentuk(c, rrect(560, y, 1240, y + 22, 4), "#7A4B3A", 7)
        for i in range(8):
            x = 590 + i * 74; h = (84, 66, 98, 72)[(i + y // 100) % 4]
            bentuk(c, rrect(x, y - h, x + 52, y, 10), ("#B5573F", "#4F6D7A", "#E0B34F", "#6F8060")[(i * 3 + y // 60) % 4], 6)
    papan_brand(c, 270, 780, brand, w1="#4F6D7A")
    bentuk(c, rrect(-60, 640, 1240, 672, 4), "#7A4B3A", 7)
    for i in range(14):                                                  # terpal
        x = -60 + i * 96; q = skia.Path(); q.moveTo(x, 500); q.lineTo(x + 96, 500); q.lineTo(x + 96, 610); q.quadTo(x + 48, 666, x, 610); q.close()
        bentuk(c, q, "#B5573F" if i % 2 else "#F1E3C6", 7)


def kantor(c, t, brand):
    _dasar(c, "#AEB9BC", "#6E7378")
    _jendela(c, 820, 790, "#C5D5D8", False)
    papan_brand(c, 290, 780, brand, w1="#3F5560")
    for x0, w in ((80, "#D9A033"), (190, "#B5573F"), (300, "#4F6D7A")):
        bentuk(c, rrect(x0, 920, x0 + 84, 1010, 4), w, 6)


def jalan(c, t, brand, laju=0.0):
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi("#A9C4CB"))
    g = t * laju
    for i in range(-2, 9):
        x = ((i * 260 - g * .35 + 520) % 2600) - 760; h = (380, 520, 300, 450)[i % 4]
        bentuk(c, rrect(x, LANTAI - h, x + 230, LANTAI + 10, 4), ("#C98A6B", "#D3AE7F", "#8FA08B", "#B79A8A")[i % 4], 7)
        for wy in range(int(LANTAI - h + 50), LANTAI - 60, 100):
            for wx in (44, 134):
                c.drawRect(skia.Rect.MakeXYWH(x + wx, wy, 48, 50), isi("#F1E3C6"))
    c.drawRect(skia.Rect.MakeLTRB(L, LANTAI, R, B), isi("#6B6A70")); c.drawLine(L, LANTAI, R, LANTAI, garis(8))
    for i in range(12):
        x = ((i * 220 - g) % 2640) - 760
        c.drawPath(rrect(x, 1540, x + 120, 1562, 6), isi("#E9DFC6"))


def polos(c, t, brand, warna_dasar="#C9A66B", garis_laju=False):
    """Latar warna saja: close-up. garis_laju = garis kecepatan (kesan bergerak)."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi(warna_dasar))
    if garis_laju:
        q = isi(skia.Color(255, 255, 255, 120))
        for i in range(26):
            y = (i * 137) % 1920; pj = 160 + (i * 53) % 260
            x = 1300 - ((t * (1500 + (i * 211) % 900) + i * 330) % 1900)
            c.drawPath(rrect(x, y, x + pj, y + 9, 4), q)


def sorot(c, t, brand):
    """Drama: gelap dengan satu lampu sorot (hook yang pura-pura serius)."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi("#4A4560"))
    q = skia.Path(); q.moveTo(440, -100); q.lineTo(640, -100); q.lineTo(960, 1470); q.lineTo(120, 1470); q.close()
    c.drawPath(q, isi(skia.Color(255, 236, 190, 60))); c.drawPath(oval(540, 1470, 430, 80), isi(skia.Color(255, 236, 190, 120)))


LATAR = {"kamar": kamar, "kamar_malam": lambda c, t, b, **k: kamar(c, t, b, malam=True, **k), "teras": teras, "pos_ronda": pos_ronda, "ruang_wfh": ruang_wfh, "warung": warung,
         "kantor": kantor, "jalan": jalan, "polos": polos, "sorot": sorot}


# ---------- PROPERTI (titik 0,0 = tengah bawah) ----------
def p_kasur(c, t, **k):
    bentuk(c, rrect(-470, -120, 470, 0, 34), "#E9DFC6"); bentuk(c, rrect(-470, -56, 470, 30, 20), "#7A8FA0")
    bentuk(c, rrect(-440, -190, -190, -96, 44), "#F6EFE0")


def p_selimut(c, t, **k):
    n = math.sin(t * 2.2) * 6
    q = skia.Path(); q.moveTo(-60, -110); q.cubicTo(-70, -270 - n, 120, -290 - n, 250, -230); q.cubicTo(380, -210, 480, -180, 490, -20)
    q.lineTo(-70, -10); q.quadTo(-86, -60, -60, -110); q.close(); bentuk(c, q, "#8E5572")
    c.save(); c.clipPath(q, True)
    for x in range(0, 520, 110):
        c.drawLine(x, -330, x - 60, 20, garis(15, "#A56C89"))
    c.restore(); c.drawPath(q, garis())


def p_kipas(c, t, **k):
    c.drawLine(0, 0, 0, -330, garis(34)); c.drawLine(0, 0, 0, -330, garis(16, "#8B9196"))
    bentuk(c, rrect(-90, -26, 90, 6, 14), "#4F6D7A"); bentuk(c, oval(0, -420, 130, 130), "#DCE3E0")
    c.save(); c.translate(0, -420); c.rotate(t * 900 % 360)
    for a in (0, 120, 240):
        c.save(); c.rotate(a); c.drawPath(oval(0, -58, 32, 54), isi("#7A8FA0")); c.restore()
    c.restore(); c.drawPath(oval(0, -420, 22, 22), isi(GARIS))
    for r in (62, 96):
        c.drawPath(oval(0, -420, r, r), garis(3))
    if k.get("angin"):
        for i in range(3):
            u = (t * 1.6 + i / 3) % 1; y = -500 + i * 80; x = -150 - u * 330
            q = skia.Path(); q.moveTo(x, y); q.quadTo(x - 45, y - 24, x - 90, y); q.quadTo(x - 130, y + 20, x - 170, y)
            c.drawPath(q, garis(9, skia.Color(255, 255, 255, int(230 * math.sin(u * math.pi)))))


def p_hp(c, t, **k):
    bentuk(c, rrect(-26, -88, 30, 16, 12), "#3A3F4B", 7); c.drawPath(rrect(-17, -76, 21, 0, 5), isi("#BFE0E6"))


def p_layar(c, t, judul="", isi_teks="", catatan="", **k):
    """HP besar menghadap penonton: untuk chat / saldo / notifikasi."""
    bentuk(c, rrect(-230, -860, 230, 0, 54), "#33343F", 11); c.drawPath(rrect(-200, -820, 200, -40, 30), isi("#F1EBDD"))
    tulis(c, judul, 0, -700, 44, "#6B6A70", lebar=350); tulis(c, isi_teks, 0, -470, 84, "#2A2224", lebar=360)
    tulis(c, catatan, 0, -350, 38, "#B5573F", lebar=350)


def p_meja(c, t, **k):
    for x in (-230, 230):
        c.drawLine(x, -170, x, 0, garis(40)); c.drawLine(x, -170, x, 0, garis(22, "#7A4B3A"))
    bentuk(c, rrect(-300, -205, 300, -165, 10), "#A0714F")


def p_laptop(c, t, **k):
    bentuk(c, rrect(-130, -170, 130, -8, 12), "#8B9196", 8); bentuk(c, rrect(-160, -14, 160, 8, 8), "#6E7378", 8); c.drawPath(oval(0, -90, 16, 16), isi("#DCE3E0"))


def p_kopi(c, t, **k):
    bentuk(c, oval(44, -44, 22, 22), "#F6EFE0", 8); bentuk(c, rrect(-40, -88, 40, 0, 12), "#F6EFE0", 8)
    for i in (-14, 14):
        c.drawPath(jalur(("moveTo", i, -104), ("quadTo", i + 14 * math.sin(t * 3 + i), -128, i, -150)), garis(6, skia.Color(255, 255, 255, 170)))


def p_gorengan(c, t, **k):
    bentuk(c, oval(0, -14, 150, 26), "#F1E3C6")
    for x, y, r in ((-70, -44, 44), (0, -54, 52), (72, -44, 42), (-32, -98, 40), (38, -100, 42)):
        bentuk(c, oval(x, y, r, r * .8), "#D08E3C", 8)


def p_pintu(c, t, **k):
    bentuk(c, rrect(-190, -760, 190, 0, 8), "#7F5A44"); c.drawPath(oval(145, -360, 15, 15), isi("#E8C45A"))


def p_awan_pikir(c, t, teks="", **k):
    for x, y, r in ((-120, 60, 18), (-90, 26, 28)):
        bentuk(c, oval(x, y, r, r), "#FFFDF6", 7)
    bentuk(c, rrect(-230, -150, 230, 10, 76), "#FFFDF6"); tulis(c, teks, 0, -52, 52, "#2A2224", lebar=400)


PROP = {"kasur": p_kasur, "selimut": p_selimut, "kipas": p_kipas, "hp": p_hp, "layar": p_layar, "meja": p_meja, "gorengan": p_gorengan, "laptop": p_laptop, "kopi": p_kopi,
        "pintu": p_pintu, "awan_pikir": p_awan_pikir}
PEGANG = {"hp": p_hp, "kopi": p_kopi, "gorengan": lambda c, t: bentuk(c, oval(4, -26, 40, 32), "#D08E3C", 8)}
