"""Lokasi tetap Warga Kompor. Papan nama channel HANYA di pos ronda dan gang; di dalam ruangan cukup watermark. Tiga lokasi utama: pos_ronda, warung, gang; ditambah kamar Jangkung.
Koordinat dunia = kanvas 1080x1920, dilebihkan ke luar supaya kamera bebas bergerak. Lantai mulai y=1380; telapak kaki sekitar y=1450-1500.

Kedalaman: jauh (tanpa garis, bergeser lambat) -> tengah (garis 5-8) -> pemeran (garis 9) -> depan (gelap, di pojok bawah).
Supaya tidak ramai: area subtitle (y 330-480) hanya langit/dinding polos, dan tiap benda bisa dibuang per adegan: "latar": {"nama": "gang", "tanpa": ["motor"]}.
"""
import math

import skia

from .properti import PROP, p_galon, p_gas, p_jemuran, p_kopi, p_kursi_plastik, p_motor, p_papan_rt, p_pot, p_sapu, p_termos, p_tiang_listrik, p_toples
from .rig import GARIS, bentuk, garis, gelap, isi, jalur, oval, rrect, warna
from .teks import tulis

L, R, T, B = -900, 1980, -900, 2900
LANTAI = 1380
LANGIT = "#B4CBCF"


def _di(c, f, t, x, y, s=1.0, balik=False, **k):
    c.save(); c.translate(x, y); c.scale(-s if balik else s, s); f(c, t, **k); c.restore()


def _dasar(c, dinding, lantai, y=LANTAI):
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, y), isi(dinding)); c.drawRect(skia.Rect.MakeLTRB(L, y, R, B), isi(lantai)); c.drawLine(L, y, R, y, garis(8))


def papan_brand(c, x, y, brand, skala=1.0, w1="#7A4B3A", w2="#F1E3C6"):
    """Nama channel menempel di benda dalam adegan (poster/papan), bukan melayang."""
    c.save(); c.translate(x, y); c.scale(skala, skala)
    bentuk(c, rrect(-170, -62, 170, 62, 14), w1, 8); c.drawPath(rrect(-154, -46, 154, 46, 8), garis(3, w2)); tulis(c, brand["nama"], 0, 14, 42, w2, lebar=286)
    c.restore()


def _kampung_jauh(c, t, kam, y=LANTAI, langit=LANGIT):
    """Langit, awan, siluet atap dan pohon tanpa garis: terasa jauh, tidak merebut perhatian."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, y), isi(langit)); c.save(); c.translate(kam * .55, 0)
    for i, (x, yy, s) in enumerate(((120, 560, 1.0), (880, 470, .8), (1420, 600, 1.1))):
        c.save(); c.translate(x + 26 * math.sin(t * .12 + i), yy); c.scale(s, s)
        for dx, r in ((-70, 34), (-20, 50), (40, 42), (84, 26)): c.drawPath(oval(dx, 0, r * 1.2, r * .62), isi("#C9D9DA"))
        c.restore()
    for i, x in enumerate(range(-620, 1800, 210)):
        h = (300, 380, 260, 340)[i % 4]; w = ("#9FB5B2", "#A8B9AE")[i % 2]
        c.drawRect(skia.Rect.MakeLTRB(x, y - h, x + 176, y), isi(w)); c.drawPath(jalur(("moveTo", x - 22, y - h), ("lineTo", x + 88, y - h - 86), ("lineTo", x + 198, y - h), ("close",)), isi("#93A9A8"))
    c.restore(); c.save(); c.translate(kam * .35, 0)
    for i, (x, r) in enumerate(((-190, 190), (1230, 210), (1010, 130), (60, 120))):
        g = 5 * math.sin(t * .9 + i)
        c.drawPath(oval(x + g, y - 90 - r * .5, r, r * .86), isi("#86A08B")); c.drawPath(oval(x - r * .5 + g * .6, y - 60, r * .7, r * .6), isi("#7D9884"))
    c.restore()


def _kabel(c, t, y=640):
    for i, d in enumerate((0, 26)):
        s = 6 * math.sin(t * 1.1 + i); c.drawPath(jalur(("moveTo", L, y + d), ("quadTo", 200, y + 120 + d + s, 1130, y - 10 + d), ("quadTo", 1500, y + 70 + d + s, R, y + d)), garis(4, warna("#2A2224", 120)))


def _jendela(c, x, y, langit, malam, t=0):
    bentuk(c, rrect(x - 140, y - 170, x + 140, y + 170, 10), langit); c.save(); c.clipPath(rrect(x - 140, y - 170, x + 140, y + 170, 10), True)
    if malam:
        c.drawPath(oval(x + 60, y - 80, 34, 34), isi("#F4E6B8")); c.drawPath(oval(x + 74, y - 90, 30, 30), isi(langit))
    else:
        for dx, dy, r in ((-60, 60, 44), (-10, 40, 56), (50, 64, 40)): c.drawPath(oval(x + dx + 10 * math.sin(t * .2), y + dy, r, r * .7), isi("#F6EFE0"))
        c.drawRect(skia.Rect.MakeLTRB(x - 140, y + 104, x + 140, y + 170), isi("#93A9A8"))
    c.restore(); c.drawLine(x, y - 170, x, y + 170, garis(8)); c.drawLine(x - 140, y, x + 140, y, garis(8)); c.drawPath(rrect(x - 140, y - 170, x + 140, y + 170, 10), garis())
    for sg in (-1, 1):                                                   # gorden melambai
        g = 7 * math.sin(t * 1.5 + sg); q = jalur(("moveTo", x + sg * 164, y - 190), ("lineTo", x + sg * 92, y - 190), ("quadTo", x + sg * (104 + g), y, x + sg * (124 + g), y + 178), ("lineTo", x + sg * 170, y + 178), ("close",))
        bentuk(c, q, "#B98A78", 6)
    c.drawLine(x - 184, y - 192, x + 184, y - 192, garis(12))


def _jam(c, t, x, y, r):
    """Jam dinding: di pos ronda dan di kamar Jangkung menunjuk jam yang sama."""
    c.save(); c.translate(x, y); c.scale(r / 46, r / 46); bentuk(c, oval(0, 0, 46, 46), "#EFE6D2", 6); c.drawLine(0, 0, 0, -30, garis(6)); c.drawLine(0, 0, -22, 12, garis(6)); c.rotate(math.floor(t) * 6); c.drawLine(0, 8, 0, -34, garis(3, "#B5573F")); c.restore()


def pos_ronda(c, t, brand, kam=0, tanpa=(), papan="KERJA BAKTI / MINGGU 07.00"):
    """Ciri utama channel: pos ronda RT, tempat semua warga berkumpul."""
    _kampung_jauh(c, t, kam); _kabel(c, t)
    c.drawRect(skia.Rect.MakeLTRB(L, LANTAI, R, B), isi("#B3A48C")); c.drawLine(L, LANTAI, R, LANTAI, garis(8))
    for i, (x, y) in enumerate(((-120, 1450), (330, 1660), (700, 1600), (1010, 1700), (160, 1780), (820, 1800))):
        c.drawPath(oval(x, y, 60 + i * 7, 11), isi("#A39479"))                                      # retakan/kerikil tanah
    for x in (110, 960):
        c.drawLine(x, 740, x, LANTAI, garis(38)); c.drawLine(x, 740, x, LANTAI, garis(22, "#7A4B3A"))
    c.drawRect(skia.Rect.MakeLTRB(130, 760, 940, LANTAI - 90), isi("#D8C7A6"))
    for x in range(190, 940, 90):
        c.drawLine(x, 776, x, LANTAI - 100, garis(4, "#C9B690"))                                    # dinding papan
    if "papan" not in tanpa:
        a = [q.strip() for q in papan.split("/")]
        bentuk(c, rrect(186, 812, 396, 962, 6), "#7A4B3A", 6); c.drawPath(rrect(198, 824, 384, 950, 3), isi("#EFE6D2")); c.drawRect(skia.Rect.MakeLTRB(198, 824, 384, 854), isi("#4F7A66")); tulis(c, "PAPAN RT", 291, 847, 22, "#F6EFE0")
        for i, q in enumerate(a[:2]): tulis(c, q, 291, 893 + i * 36, 29, "#4A3B38", lebar=172)
    if "jam" not in tanpa:
        _jam(c, t, 690, 862, 46)
    bentuk(c, rrect(90, LANTAI - 100, 980, LANTAI, 6), "#A0714F"); c.drawLine(100, LANTAI - 52, 970, LANTAI - 52, garis(4, "#7F5A44"))
    if "termos" not in tanpa:
        _di(c, p_termos, t, 872, LANTAI - 98, .72); _di(c, p_kopi, t, 806, LANTAI - 98, .5)
    q = jalur(("moveTo", 10, 770), ("lineTo", 180, 590), ("lineTo", 890, 590), ("lineTo", 1070, 770), ("close",)); bentuk(c, q, "#B5674C", 8)
    for i in range(1, 8): c.drawLine(180 + i * 89, 594, 10 + i * 132, 766, garis(5, "#97503B"))
    papan_brand(c, 540, 684, brand, 1.0, w1="#5E3A2E")                                              # di atap: tidak pernah tertutup kepala
    c.save(); c.translate(842, 770); c.rotate(3 * math.sin(t * 1.4)); c.drawLine(0, 0, 0, 76, garis(5)); bentuk(c, rrect(-26, 76, 26, 246, 22), "#C79A5B", 6); c.drawRect(skia.Rect.MakeLTRB(-6, 112, 6, 214), isi(GARIS)); c.restore()
    if "kursi" not in tanpa: _di(c, p_kursi_plastik, t, 40, LANTAI + 40, .82, warna_kursi="#5F8F86")
    if "motor" not in tanpa: _di(c, p_motor, t, 1120, LANTAI + 46, .95, balik=True)
    if "pot" not in tanpa: _di(c, p_pot, t, -110, LANTAI + 34, .95)


def gang(c, t, brand, kam=0, tanpa=(), papan="TAMU 1 X 24 JAM / WAJIB LAPOR"):
    """Gang depan rumah: jemuran, motor, pot, papan RT."""
    _kampung_jauh(c, t, kam)
    c.drawRect(skia.Rect.MakeLTRB(L, LANTAI, R, B), isi("#A9A094")); c.drawLine(L, LANTAI, R, LANTAI, garis(8))
    c.drawPath(jalur(("moveTo", L, 1560), ("quadTo", 540, 1536, R, 1560)), garis(6, "#978E82"))
    bentuk(c, rrect(430, 720, 1500, LANTAI, 4), "#CDBB97", 7)                                       # rumah
    bentuk(c, jalur(("moveTo", 372, 738), ("lineTo", 520, 560), ("lineTo", 1600, 560), ("lineTo", 1600, 738), ("close",)), "#B5674C", 8)
    for i in range(1, 9): c.drawLine(520 + i * 128, 564, 372 + i * 146, 734, garis(5, "#97503B"))
    c.drawRect(skia.Rect.MakeLTRB(434, LANTAI - 120, 1500, LANTAI - 4), isi("#B9A681"))
    bentuk(c, rrect(800, 850, 1010, LANTAI, 6), "#7F5A44", 7); c.drawPath(oval(984, 1120, 10, 10), isi("#E8C45A")); tulis(c, "NO. 7", 905, 926, 38, "#F1E3C6")
    bentuk(c, rrect(520, 880, 720, 1080, 6), "#8FA9AD", 7); c.drawLine(620, 880, 620, 1080, garis(6)); c.drawLine(520, 980, 720, 980, garis(6)); papan_brand(c, 800, 652, brand, .92, w1="#5E3A2E")
    bentuk(c, rrect(L, 1120, 380, LANTAI, 4), "#B7A48A", 7)                                         # tembok pagar
    for x in range(L + 40, 380, 120): c.drawLine(x, 1180, x + 60, 1180, garis(4, "#A08D73")); c.drawLine(x + 50, 1260, x + 110, 1260, garis(4, "#A08D73"))
    if "tiang" not in tanpa: _di(c, p_tiang_listrik, t, 26, LANTAI + 6); _kabel(c, t, 540)
    if "jemuran" not in tanpa: _di(c, p_jemuran, t, 226, 930, .9, lebar=430)
    if "papan" not in tanpa: _di(c, p_papan_rt, t, 190, LANTAI + 20, .82, judul="PENGUMUMAN RT", isi_teks=papan)
    if "motor" not in tanpa: _di(c, p_motor, t, 1190, LANTAI + 46, .98, balik=True, warna_motor="#A85A48")
    if "pot" not in tanpa: _di(c, p_pot, t, 742, LANTAI + 16, .82); _di(c, p_pot, t, 1050, LANTAI + 10, .66)


def warung(c, t, brand, kam=0, tanpa=()):
    """Warung Tante: rak, renceng saset, etalase, galon, gas melon."""
    _dasar(c, "#CDB48C", "#97795F")
    for y in (820, 990):                                                                             # rak
        bentuk(c, rrect(530, y, 1300, y + 20, 4), "#7A4B3A", 6)
        for i in range(8):
            x = 560 + i * 84; h = (84, 66, 98, 72)[(i + y // 100) % 4]
            bentuk(c, rrect(x, y - h, x + 56, y, 9), ("#B5674C", "#5F7B86", "#D9B05A", "#7D8E6E")[(i * 3 + y // 60) % 4], 5); c.drawRect(skia.Rect.MakeLTRB(x + 9, y - h * .62, x + 47, y - h * .3), isi("#EFE6D2"))
    if "saset" not in tanpa:
        for j, x in enumerate((30, 90, 452, 508)):                                                  # renceng saset bergoyang
            for i in range(6):
                g = 2.4 * i * math.sin(t * 1.5 + j * .8 - i * .25); bentuk(c, rrect(x - 22 + g, 676 + i * 46, x + 22 + g, 716 + i * 46, 4), ("#B5674C", "#7D8E6E", "#D9B05A", "#5F7B86")[j], 4)
    papan_brand(c, 270, 770, {"nama": "WARUNG TANTE"}, .86, w1="#4F6D7A")
    bentuk(c, rrect(-160, 640, 1300, 668, 4), "#7A4B3A", 7)
    for i in range(17):                                                                              # terpal, ujungnya bergelombang
        x = -160 + i * 90; g = 5 * math.sin(t * 1.6 + i * .6); q = jalur(("moveTo", x, 520), ("lineTo", x + 90, 520), ("lineTo", x + 90, 606 + g), ("quadTo", x + 45, 660 + g, x, 606 + g), ("close",)); bentuk(c, q, "#B5674C" if i % 2 else "#EFE6D2", 6)
    if "etalase" not in tanpa:                                                                       # meja etalase di belakang pemeran
        bentuk(c, rrect(-160, 1180, 560, LANTAI + 6, 6), "#A0714F", 7); c.drawPath(rrect(-140, 1216, 540, 1350, 6), isi("#C7D3CE")); c.drawPath(rrect(-140, 1216, 540, 1350, 6), garis(5))
        for i in range(6): c.drawPath(oval(-80 + i * 112, 1326, 38, 20), isi(("#D08E3C", "#C27F45")[i % 2]))
        for i, w in enumerate(("#D08E3C", "#EFE6D2", "#B5674C")): _di(c, p_toples, t, 20 + i * 108, 1180, .82, warna_isi=w)
    if "galon" not in tanpa: _di(c, p_galon, t, 1010, LANTAI + 30, .95); _di(c, p_galon, t, 1130, LANTAI + 44, .95)
    if "gas" not in tanpa: _di(c, p_gas, t, 890, LANTAI + 26, .92)
    if "kursi" not in tanpa: _di(c, p_kursi_plastik, t, -80, LANTAI + 80, .9, warna_kursi="#A85A48")


def kamar(c, t, brand, kam=0, malam=False, tanpa=()):
    """Kamar kos Jangkung."""
    d, l = ("#59627F", "#454862") if malam else ("#C9B79A", "#A0714F")
    _dasar(c, d, l)
    c.drawRect(skia.Rect.MakeLTRB(L, LANTAI - 22, R, LANTAI - 4), isi(gelap(d, .86)))
    _jendela(c, 800, 770, "#2F3658" if malam else LANGIT, malam, t)
    if "jam" not in tanpa: _jam(c, t, 130, 620, 50)
    if "gantungan" not in tanpa:
        c.drawLine(110, 930, 440, 930, garis(12, gelap(d, .6)))
        for i, (x, w) in enumerate(((170, "#B5674C"), (268, "#5F7B86"), (366, "#D9B05A"))):
            g = 4 * math.sin(t * 1.3 + i); bentuk(c, jalur(("moveTo", x - 22, 932), ("lineTo", x + 22, 932), ("lineTo", x + 46, 968), ("lineTo", x + 32 + g, 1070), ("lineTo", x - 32 + g, 1070), ("lineTo", x - 46, 968), ("close",)), w, 6)
    if "stiker" not in tanpa:
        for x, y, w, r in ((520, 1040, "#EFE6D2", -4), (600, 1070, "#D9B05A", 5)):
            c.save(); c.translate(x, y); c.rotate(r); bentuk(c, rrect(-34, -44, 34, 44, 3), w, 5); c.drawLine(-18, -16, 18, -16, garis(4, "#8B7B6B")); c.drawLine(-18, 6, 10, 6, garis(4, "#8B7B6B")); c.restore()
    if "baju_kotor" not in tanpa: _di(c, PROP["baju_kotor"], t, 30, LANTAI + 40, .95)


def teras(c, t, brand, kam=0, tanpa=()):
    _dasar(c, "#B9C2AE", "#9C8D7C"); bentuk(c, rrect(620, 760, 930, LANTAI, 6), "#7F5A44", 8); c.drawPath(oval(895, 1090, 13, 13), isi("#E8C45A")); tulis(c, "NO. 7", 775, 850, 44, "#F1E3C6")
    for x in (120, 205): bentuk(c, oval(x, 1420, 34, 13), "#3F6C8F", 7)                              # sandal
    if "pot" not in tanpa: _di(c, p_pot, t, 1010, LANTAI + 20)
    if "kursi" not in tanpa: _di(c, p_kursi_plastik, t, 470, LANTAI + 10, .85, warna_kursi="#5F8F86")


def ruang_wfh(c, t, brand, kam=0, tanpa=()):
    _dasar(c, "#C3BBAF", "#8B6B57"); _jendela(c, 850, 800, "#C5D5D8", False, t)
    for x0, y0, w in ((90, 900, "#E0B34F"), (190, 930, "#D98F7B"), (120, 1010, "#9DB3A0"), (300, 890, "#9DB3A0")): bentuk(c, rrect(x0, y0, x0 + 82, y0 + 82, 3), w, 5)


def kantor(c, t, brand, kam=0, tanpa=()):
    _dasar(c, "#AEB9BC", "#6E7378"); _jendela(c, 820, 790, "#C5D5D8", False, t)
    for x0, w in ((80, "#D9A033"), (190, "#B5573F"), (300, "#4F6D7A")): bentuk(c, rrect(x0, 920, x0 + 84, 1010, 4), w, 6)


def jalan(c, t, brand, kam=0, laju=0.0, tanpa=()):
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi(LANGIT)); g = t * laju
    for i in range(-2, 9):
        x = ((i * 260 - g * .35 + 520) % 2600) - 760; h = (380, 520, 300, 450)[i % 4]
        bentuk(c, rrect(x, LANTAI - h, x + 230, LANTAI + 10, 4), ("#C98A6B", "#D3AE7F", "#8FA08B", "#B79A8A")[i % 4], 7)
        for wy in range(int(LANTAI - h + 50), LANTAI - 60, 100):
            for wx in (44, 134): c.drawRect(skia.Rect.MakeXYWH(x + wx, wy, 48, 50), isi("#F1E3C6"))
    c.drawRect(skia.Rect.MakeLTRB(L, LANTAI, R, B), isi("#6B6A70")); c.drawLine(L, LANTAI, R, LANTAI, garis(8))
    for i in range(12):
        x = ((i * 220 - g) % 2640) - 760; c.drawPath(rrect(x, 1540, x + 120, 1562, 6), isi("#E9DFC6"))


def polos(c, t, brand, kam=0, warna_dasar="#C9A66B", garis_laju=False, tanpa=()):
    """Latar warna saja: close-up. garis_laju = garis kecepatan (kesan bergerak)."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi(warna_dasar))
    if garis_laju:
        q = isi(skia.Color(255, 255, 255, 120))
        for i in range(26):
            y = (i * 137) % 1920; pj = 160 + (i * 53) % 260; x = 1300 - ((t * (1500 + (i * 211) % 900) + i * 330) % 1900); c.drawPath(rrect(x, y, x + pj, y + 9, 4), q)


def sorot(c, t, brand, kam=0, tanpa=()):
    """Drama: gelap dengan satu lampu sorot (hook yang pura-pura serius)."""
    c.drawRect(skia.Rect.MakeLTRB(L, T, R, B), isi("#4A4560")); g = 14 * math.sin(t * .8)
    c.drawPath(jalur(("moveTo", 440, -100), ("lineTo", 640, -100), ("lineTo", 960 + g, 1470), ("lineTo", 120 + g, 1470), ("close",)), isi(skia.Color(255, 236, 190, 60))); c.drawPath(oval(540 + g, 1470, 430, 80), isi(skia.Color(255, 236, 190, 120)))


LATAR = {"pos_ronda": pos_ronda, "warung": warung, "gang": gang, "kamar": kamar, "kamar_malam": lambda c, t, b, **k: kamar(c, t, b, malam=True, **k), "teras": teras, "ruang_wfh": ruang_wfh,
         "kantor": kantor, "jalan": jalan, "polos": polos, "sorot": sorot}


# ---------- lapisan depan: hanya pojok bawah, gelap dan tanpa rincian ----------
def _daun_depan(c, t, x, y, s, w="#4E6148"):
    c.save(); c.translate(x, y); c.scale(s, abs(s))
    for i, a in enumerate((-70, -46, -20, 6, 30)):
        c.save(); c.rotate(a + 3 * math.sin(t * 1.2 + i * .7)); c.drawPath(jalur(("moveTo", -20, 0), ("quadTo", -44, -170, 0, -300), ("quadTo", 44, -170, 20, 0), ("close",)), isi(w if i % 2 else "#445640")); c.restore()
    c.restore()


DEPAN = {"pos_ronda": lambda c, t: _daun_depan(c, t, 1100, 1990, .95), "gang": lambda c, t: _daun_depan(c, t, -10, 1990, -1.0)}
