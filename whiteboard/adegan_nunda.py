"""Isi film whiteboard 'Kenapa kita suka nunda-nunda' (9:16), naskah: naskah_nunda.json.

Satu kanvas per kalimat (8 kanvas), satu pena per kanvas; jangkar waktu = waktu kata dari VO user.
Operasi editor: kertas tugas diseret menjauh (kanvas 4) dan sisipan ketik 'nggak ' (kanvas 6).
"""
import math

import numpy as np

from adegan import Waktu, buat_caption as _buat_caption, hp, jam, orang, otak
from pena import (MERAH, PACU, Film, bintang, busur, centang, elips, garis, kotak, lebar_teks, panah,
                  panah_kurva, silang, spline)


# ------------------------------------------------------------------ bentuk

def kertas(x0, y0, x1, y1, lipat=14):
    """Kertas dengan sudut kanan-atas terlipat (satu goresan) + garis lipatan."""
    f = lipat
    luar = np.array([(x0, y0), (x1 - f, y0), (x1, y0 + f), (x1, y1), (x0, y1), (x0, y0 + 2)])
    return [luar, np.array([(x1 - f, y0 + 1), (x1 - f, y0 + f), (x1 - 1, y0 + f)])]


def matahari(c, r, sinar=6):
    out = [elips(c, r, mulai=-90)]
    for i in range(sinar):
        a = math.radians(-90 + i * 360 / sinar + 15)
        out.append(garis((c[0] + (r + 6) * math.cos(a), c[1] + (r + 6) * math.sin(a)),
                         (c[0] + (r + 15) * math.cos(a), c[1] + (r + 15) * math.sin(a))))
    return out


def bulan(c, r):
    """Bulan sabit terbuka ke kanan, satu goresan (busur luar lalu busur dalam)."""
    luar = busur(c, r, r, 50, 310, 40)
    cd = (c[0] + r * 0.55, c[1])
    rd = math.hypot(r * math.cos(math.radians(310)) - r * 0.55, r * math.sin(math.radians(310)))
    a0 = math.degrees(math.atan2(r * math.sin(math.radians(310)), r * math.cos(math.radians(310)) - r * 0.55))
    a0 = a0 % 360
    dalam = busur(cd, rd, rd, a0, 360 - a0, 34)
    return [np.concatenate([luar, dalam])]


def awan(c, rx, ry):
    t = np.linspace(0, 2 * math.pi + 0.2, 180) + math.pi
    r = 1 + 0.15 * np.abs(np.sin(4 * t))
    return np.stack([c[0] + rx * r * np.cos(t), c[1] + ry * r * np.sin(t)], 1)


def coretan(x0, x1, y, tinggi=7, n=5):
    """Coretan kusut (perasaan nggak enak)."""
    xs = np.linspace(x0, x1, n * 2 + 1)
    return [spline([(x, y + (tinggi if i % 2 else -tinggi)) for i, x in enumerate(xs)], 5)]


def kaki_lari(pinggul, s=1.0):
    p = np.asarray(pinggul, float)
    depan = [p, p + (-14 * s, 14 * s), p + (-26 * s, 12 * s)]
    belakang = [p + (14 * s, 0), p + (22 * s, 16 * s), p + (36 * s, 12 * s)]
    return [np.array(depan), np.array(belakang)]


def hadiah(x0, y0, x1, y1, rng):
    cx = (x0 + x1) / 2
    return [kotak(x0, y0, x1, y1, r=3, rng=rng), garis((x0 - 3, y0 + 12), (x1 + 3, y0 + 12)),
            garis((cx, y0), (cx, y1), 0.01),
            spline([(cx, y0), (cx - 12, y0 - 13), (cx - 16, y0 - 3), (cx, y0),
                    (cx + 16, y0 - 3), (cx + 12, y0 - 13), (cx, y0)], 8)]


def kue(c, r):
    """Kue bulat yang sudah digigit di kanan atas + remah coklat acak (bukan pola wajah)."""
    def titik(sudut, rr):
        a = math.radians(sudut)
        return (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a))
    tepi = [titik(a, r * (1 + 0.04 * math.sin(a / 23))) for a in range(-10, 291, 12)] + [titik(290, r)]
    gigit = [titik(290, r), titik(304, r * 0.74), titik(316, r * 0.86), titik(328, r * 0.7),
             titik(340, r * 0.84), titik(350, r)]
    out = [np.array(tepi), spline(gigit, 6)]
    for dx, dy in ((-9, -4), (-6, 7), (2, 2), (7, 9)):
        out.append(elips((c[0] + dx, c[1] + dy), 1.8, mulai=0, lebih=40))
    return out


def hati(c, s):
    t = np.linspace(0, 2 * math.pi, 120)
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    return [np.stack([c[0] + x * s / 16, c[1] + y * s / 16], 1)]


def kalender(x0, y0, x1, y1, rng):
    out = [kotak(x0, y0, x1, y1, r=5, rng=rng), garis((x0, y0 + 22), (x1, y0 + 22))]
    for x in (x0 + 24, x1 - 24):
        out.append(garis((x, y0 - 8), (x, y0 + 8)))
    w = (x1 - x0) / 4
    for j in range(2):
        for i in range(4):
            cx = x0 + w * (i + 0.5)
            cy = y0 + 46 + j * 32
            out.append(garis((cx - 7, cy), (cx + 7, cy)))
    return out


def tetes(c, s):
    """Tetes keringat."""
    return [spline([(c[0], c[1] - s), (c[0] - s * 0.5, c[1] + s * 0.25), (c[0], c[1] + s * 0.6),
                    (c[0] + s * 0.5, c[1] + s * 0.25), (c[0], c[1] - s)], 8)]


def tangga(x0, y0, w, h, n=3):
    pts = [(x0, y0)]
    x, y = x0, y0
    for _ in range(n):
        y -= h
        pts.append((x, y))
        x += w
        pts.append((x, y))
    return [np.array(pts)]


def api(c, s):
    luar = spline([(c[0], c[1] + s), (c[0] - s * 0.62, c[1] + s * 0.2), (c[0] - s * 0.3, c[1] - s * 0.45),
                   (c[0] - s * 0.05, c[1] - s * 1.15), (c[0] + s * 0.4, c[1] - s * 0.4),
                   (c[0] + s * 0.62, c[1] + s * 0.25), (c[0], c[1] + s)], 10)
    dalam = spline([(c[0], c[1] + s * 0.7), (c[0] - s * 0.25, c[1] + s * 0.25), (c[0] + s * 0.02, c[1] - s * 0.3),
                    (c[0] + s * 0.25, c[1] + s * 0.25), (c[0], c[1] + s * 0.7)], 8)
    return [luar, dalam]


def gelembung(x0, y0, x1, y1, ekor):
    """Balon kata: kotak bulat dengan ekor ke `ekor` (di kiri), satu goresan."""
    r = 12
    ym = (y0 + y1) / 2
    pts = [(x0 + r, y0)]
    for (cx, cy), a0, a1 in (((x1 - r, y0 + r), -90, 0), ((x1 - r, y1 - r), 0, 90), ((x0 + r, y1 - r), 90, 180)):
        pts.extend(busur((cx, cy), r, r, a0, a1, 6).tolist())
    pts += [(x0, ym + 8), ekor, (x0, ym - 6)]
    pts.extend(busur((x0 + r, y0 + r), r, r, 180, 270, 6).tolist())
    pts.append((x0 + r + 6, y0))
    return [np.array(pts)]


def orang_jalan(c, r, rng):
    """Orang melangkah ke kanan: kepala senyum, badan condong, kaki melangkah, tangan berayun."""
    kepala, leher = orang(c, r, rng, "senyum")
    pg = (leher[0] - 3, leher[1] + 3.3 * r)
    bahu = (leher[0] - 1, leher[1] + 0.8 * r)
    badan = [garis(leher, pg, 0.03),
             np.array([pg, (pg[0] + 1.0 * r, pg[1] + 1.4 * r), (pg[0] + 1.6 * r, pg[1] + 2.4 * r)]),
             np.array([pg, (pg[0] - 0.7 * r, pg[1] + 1.3 * r), (pg[0] - 1.5 * r, pg[1] + 2.3 * r)]),
             np.array([bahu, (bahu[0] + 1.1 * r, bahu[1] + 1.0 * r), (bahu[0] + 1.9 * r, bahu[1] + 0.5 * r)]),
             np.array([bahu, (bahu[0] - 1.0 * r, bahu[1] + 1.2 * r), (bahu[0] - 1.3 * r, bahu[1] + 2.0 * r)])]
    return kepala, badan


# ------------------------------------------------------------------ film

def bangun(tl, fps=30, pena=None):
    if pena:
        PACU.update(pena)
    W = Waktu(tl)
    F = Film(tl["durasi"], fps)
    sfx = F.sfx

    # ============ Kanvas 1 — niatnya ngerjain tugas dari pagi ... udah malem, belum mulai
    kv = F.kanvas_baru("k1_pagi_malem", 0.0)
    r = kv.rng
    kv.gambar("k1.tugas", kertas(128, 74, 232, 206), at=W.kata(1, "ngerjain") - 0.1, laju=760, mx=0.5,
              catatan="kertas tugas")
    kv.tulis("k1.tugas", "tugas", 180, 112, cap=16, rata="tengah", laju=420, jeda_huruf=0.006,
             at=W.kata(1, "tugas") - 0.15, catatan="judul tugas")
    kv.gambar("k1.pagi", matahari((82, 292), 22), at=W.kata(1, "pagi") - 0.12, laju=560, mn=0.05,
              catatan="matahari pagi")
    kv.tulis("k1.l_pagi", "pagi", 82, 352, cap=12, rata="tengah", laju=380, jeda_huruf=0.004,
             catatan="label pagi")
    kv.gambar("k1.panah", panah((122, 300), (236, 300), bengkok=-0.32, uk=8), at=W.kata(1, "tahu") - 0.2,
              laju=420, catatan="tahu-tahu: waktu lewat")
    kv.gambar("k1.malem", bulan((280, 292), 24), at=W.kata(1, "malem") - 0.25, laju=520, mx=0.6,
              catatan="bulan: udah malem")
    kv.gambar("k1.malem", [bintang((318, 262), 6), bintang((246, 258), 4.5)], laju=320, mn=0.05,
              catatan="bintang kecil")
    kv.tulis("k1.l_malem", "malem", 280, 352, cap=12, rata="tengah", laju=380, jeda_huruf=0.004,
             catatan="label malem")
    kv.tulis("k1.belum", "belum mulai?!", 180, 414, cap=19, warna=MERAH, rata="tengah", laju=520,
             jeda_huruf=0.004, at=W.kata(1, "belum") - 0.15, catatan="tugas masih kosong")
    sfx.append((kv.t - 0.05, "pluck_001", 0.5))

    # ============ Kanvas 2 — bukan karena males; otak kabur dari rasa nggak enak
    kv = F.kanvas_baru("k2_kabur", W.mulai(2))
    r = kv.rng
    kepala, leher = orang((92, 132), 20, r, "datar")
    kv.gambar("k2.kamu", kepala, at=W.mulai(2) + 0.02, laju=420, catatan="kamu (tenang)")
    bahu = (leher[0], leher[1] + 15)
    pg = (leher[0], leher[1] + 70)
    kv.gambar("k2.kamu", [garis(leher, pg, 0.02), garis(pg, (pg[0] - 20, pg[1] + 50), 0.03),
                          garis(pg, (pg[0] + 20, pg[1] + 50), -0.03), garis(bahu, (bahu[0] - 24, bahu[1] + 44), 0.08),
                          garis(bahu, (bahu[0] + 24, bahu[1] + 44), -0.08)], laju=560, catatan="badan")
    info = kv.tulis("k2.males", "males?", 160, 150, cap=18, laju=470, jeda_huruf=0.006,
                    at=W.kata(2, "males") - 0.3, catatan="label males?")
    kv.gambar("k2.coret", [garis((info["x0"] - 6, 143), (info["x1"] + 6, 138), 0.04)], warna=MERAH, laju=380,
              catatan="dicoret: bukan karena males")
    sfx.append((kv.t - 0.05, "tick_001", 1.0))
    kv.gambar("k2.otak", otak((128, 318), 40, 28, r), at=W.kata(2, "otakmu") - 0.12, laju=520, mx=0.6,
              catatan="otakmu")
    kv.gambar("k2.otak", kaki_lari((128, 346)), laju=420, catatan="otak berkaki, lari ke kiri")
    kv.gambar("k2.cepat", [garis((182, 300), (208, 300)), garis((186, 316), (216, 316)), garis((182, 332), (206, 332))],
              laju=420, mn=0.05, catatan="garis gerak")
    kv.gambar("k2.awan", [awan((282, 310), 46, 30)], at=W.kata(2, "rasa") - 0.2, laju=640, mx=0.6,
              catatan="awan rasa nggak enak")
    kv.gambar("k2.awan", coretan(258, 306, 310, 6, 3), laju=480, catatan="coretan kusut di dalam awan")
    kv.tulis("k2.l_awan", "nggak enak", 282, 372, cap=13, warna=MERAH, rata="tengah", laju=420,
             jeda_huruf=0.004, catatan="label nggak enak")

    # ============ Kanvas 3 — tugas berat bikin cemas, bosen, takut gagal; otak mau sekarang juga
    kv = F.kanvas_baru("k3_rasa", W.mulai(3))
    r = kv.rng
    kv.gambar("k3.tumpuk", [np.array([(52, 104), (52, 96), (124, 96), (124, 184), (116, 184)]),
                            np.array([(46, 108), (46, 102), (118, 102), (118, 190), (112, 190)])],
              at=W.mulai(3) + 0.02, laju=900, mx=0.3, catatan="tumpukan tugas (kertas di belakang)")
    kv.gambar("k3.tumpuk", kertas(40, 108, 112, 196, 10), laju=900, mx=0.3, catatan="kertas paling depan")
    kv.tulis("k3.berat", "berat", 76, 158, cap=14, rata="tengah", laju=640, jeda_huruf=0.002,
             catatan="label berat di kertas")
    baris = [("cemas", "cemas", 108), ("bosen", "bosen", 160), ("takut", "takut gagal", 212)]
    for kata, teks, y in baris:
        kv.gambar(f"k3.p_{kata}", panah((132, 152), (180, y - 6), bengkok=0.05 if y < 152 else -0.05, uk=6),
                  at=W.kata(3, kata) - 0.25, laju=600, catatan=f"tugas -> {teks}")
        info = kv.tulis(f"k3.{kata}", teks, 190, y, cap=15, laju=600, jeda_huruf=0.003, catatan=f"label {teks}")
        if kata == "takut":
            kv.gambar("k3.gagal", silang((info["x1"] + 16, y - 6), 6), warna=MERAH, laju=420,
                      catatan="tanda gagal")
    kv.gambar("k3.otak", otak((110, 336), 44, 31, r), at=W.kata(3, "otak") - 0.1, laju=540, mx=0.6,
              catatan="otak")
    kv.gambar("k3.bicara", gelembung(184, 296, 326, 360, (160, 334)), at=W.kata(3, "hilang") - 0.3, laju=720,
              mx=0.6, catatan="balon kata otak")
    kv.tulis("k3.sekarang", "sekarang!", 255, 336, cap=18, warna=MERAH, rata="tengah", laju=520,
             jeda_huruf=0.004, at=W.kata(3, "sekarang") - 0.15, catatan="maunya sekarang juga")
    sfx.append((kv.t - 0.05, "pluck_001", 0.45))

    # ============ Kanvas 4 — kabur ke HP, beres-beres meja, ngemil; tugas disingkirkan (drag)
    kv = F.kanvas_baru("k4_kabur_ke", W.mulai(4))
    r = kv.rng
    kepala, leher = orang((180, 128), 19, r, "senyum")
    kv.gambar("k4.kamu", kepala, at=W.mulai(4) + 0.02, laju=440, catatan="kamu")
    bahu = (leher[0], leher[1] + 14)
    pg = (leher[0], leher[1] + 62)
    kv.gambar("k4.kamu", [garis(leher, pg, 0.02), garis(pg, (pg[0] - 18, pg[1] + 46), 0.03),
                          garis(pg, (pg[0] + 18, pg[1] + 46), -0.03), garis(bahu, (bahu[0] - 22, bahu[1] + 38), 0.08),
                          garis(bahu, (bahu[0] + 22, bahu[1] + 38), -0.08)], laju=600, catatan="badan")
    kv.gambar("k4.p_hp", panah((156, 170), (104, 156), bengkok=0.1, uk=6), at=W.kata(4, "buka") - 0.25,
              laju=460, catatan="kabur ke HP")
    kv.gambar("k4.hp", hp(52, 118, 92, 190, r), laju=640, mx=0.5, catatan="HP")
    kv.gambar("k4.p_meja", panah((204, 170), (254, 158), bengkok=-0.1, uk=6), at=W.kata(4, "beres") - 0.2,
              laju=460, catatan="kabur ke meja")
    kv.gambar("k4.meja", [garis((258, 170), (334, 170)), garis((266, 170), (266, 206)), garis((326, 170), (326, 206))],
              laju=600, catatan="meja")
    kv.gambar("k4.meja", [bintang((282, 150), 7), bintang((312, 138), 5.5)], laju=420, mn=0.05,
              catatan="kilau: meja beres")
    kv.gambar("k4.p_kue", panah((168, 250), (118, 282), bengkok=0.12, uk=6), at=W.kata(4, "ngemil") - 0.25,
              laju=460, catatan="kabur ke camilan")
    kv.gambar("k4.kue", kue((96, 300), 18), laju=480, mn=0.05, catatan="camilan (kue)")
    kv.gambar("k4.tugas", kertas(156, 268, 212, 338, 10), at=W.kata(4, "apa") - 0.1, laju=760, mx=0.45,
              catatan="tugas di depan kamu")
    kv.tulis("k4.tugas", "tugas", 182, 296, cap=11, rata="tengah", laju=420, jeda_huruf=0.004,
             catatan="label tugas")
    op = kv.seret_objek("k4.tugas", (112, 82), at=W.kata(4, "asal") - 0.15,
                        alasan="apa aja, asal bukan tugasnya: tugas disingkirkan ke pojok",
                        dekat=0.2, pilih=0.24, gerak=0.7, lengkung=0.25)
    sfx.append((op.t_pilih, "select_002", 0.55))
    sfx.append((op.t_gerak1 + 0.02, "drop_002", 0.5))

    # ============ Kanvas 5 — nunda -> lega -> hadiah -> nunda: otak ketagihan
    kv = F.kanvas_baru("k5_lingkaran", W.mulai(5))
    r = kv.rng
    kv.tulis("k5.nunda", "nunda", 180, 130, cap=18, rata="tengah", laju=480, jeda_huruf=0.004,
             at=W.kata(5, "nunda") - 0.2, catatan="nunda")
    kv.gambar("k5.p1", panah_kurva([(226, 122), (268, 150), (284, 214)], uk=7), laju=480,
              catatan="nunda -> lega")
    kv.tulis("k5.lega", "lega", 284, 262, cap=18, rata="tengah", laju=480, jeda_huruf=0.004,
             at=W.kata(5, "lega") - 0.25, catatan="rasanya lega")
    kv.gambar("k5.p2", panah_kurva([(266, 316), (196, 350), (124, 304)], uk=7), at=W.kata(5, "nah") - 0.05,
              laju=480, catatan="lega -> hadiah")
    kv.gambar("k5.hadiah", hadiah(58, 248, 112, 296, r), at=W.kata(5, "hadiah") - 0.4, laju=600, mx=0.4,
              catatan="kado = hadiah")
    sfx.append((kv.t - 0.05, "glass_001", 0.42))
    kv.tulis("k5.l_hadiah", "hadiah", 85, 324, cap=13, warna=MERAH, rata="tengah", laju=480, jeda_huruf=0.004,
             catatan="label hadiah")
    kv.gambar("k5.p3", panah_kurva([(64, 236), (80, 170), (132, 124)], uk=7), laju=520,
              catatan="hadiah -> nunda lagi")
    kv.gambar("k5.otak", otak((180, 226), 28, 20, r), at=W.kata(5, "otak") - 0.15, laju=560, mx=0.5,
              catatan="otak di tengah lingkaran")
    kv.tulis("k5.ketagihan", "ketagihan!", 180, 410, cap=18, warna=MERAH, rata="tengah", laju=560,
             jeda_huruf=0.004, catatan="otak ketagihan nunda")

    # ============ Kanvas 6 — tugas (nggak) hilang; makin mepet, makin panik
    kv = F.kanvas_baru("k6_mepet", W.mulai(6))
    r = kv.rng
    cap6 = 20
    w_full = lebar_teks("tugas nggak hilang", cap6)
    x0 = 180 - w_full / 2
    w_tugas = lebar_teks("tugas ", cap6)
    kv.tulis("k6.tugas", "tugas", x0, 130, cap=cap6, laju=520, jeda_huruf=0.005, at=W.mulai(6) + 0.02,
             catatan="tugas")
    kv.tulis("k6.hilang", "hilang", x0 + w_tugas, 130, cap=cap6, laju=520, jeda_huruf=0.005,
             catatan="hilang (harapannya)")
    kv.tunggu(W.kata(6, "nggak") - 0.2)
    w_sisip = lebar_teks("nggak ", cap6)
    ket = kv.ketik_sisip("k6.nggak", "nggak ", x0 + w_tugas, 130, cap6, gid_geser="k6.hilang",
                         per_huruf=0.06, warna=MERAH,
                         kotak_teks=[x0 - 8, 130 - cap6 * 1.45, x0 + w_full + 10, 130 + cap6 * 0.55])
    for tk in ket["ketukan"]:
        sfx.append((tk, "click_002", 0.4))
    kv.gambar("k6.garis", [garis((x0 + w_tugas - 2, 140), (x0 + w_tugas + w_sisip - 8, 139), 0.02)],
              warna=MERAH, laju=380, catatan="garis bawah: tugasnya tetap ada")
    kv.gambar("k6.kalender", kalender(46, 222, 170, 330, r), at=W.kata(6, "makin") - 0.35, laju=950, mx=0.4,
              mn=0.045, catatan="kalender")
    kv.gambar("k6.deadline", [elips((154, 300), 15, 11, rng=r, mulai=-150)], warna=MERAH, laju=420,
              catatan="deadline dilingkari: makin mepet")
    kepala, leher = orang((272, 262), 24, r, "cemas")
    kv.gambar("k6.panik", kepala, at=W.kata(6, "panik") - 0.35, laju=520, catatan="wajah panik")
    kv.gambar("k6.panik", tetes((306, 244), 7) + tetes((240, 250), 6), laju=360, mn=0.05, catatan="keringat")
    kv.tulis("k6.panik_l", "panik!", 272, 332, cap=17, warna=MERAH, rata="tengah", laju=600, jeda_huruf=0.003,
             catatan="label panik")
    sfx.append((kv.t - 0.05, "tick_001", 0.9))

    # ============ Kanvas 7 — 3 cara: mulai kecil 2 menit, HP jauh, maafin diri lalu mulai lagi
    kv = F.kanvas_baru("k7_cara", W.mulai(7))
    r = kv.rng
    judul = kv.tulis("k7.judul", "3 cara", 180, 86, cap=22, rata="tengah", laju=520, jeda_huruf=0.006,
                     at=W.kata(7, "cara") - 0.15, catatan="judul: 3 cara melawan")
    kv.gambar("k7.judul", [garis((judul["x0"] - 4, 97), (judul["x1"] + 4, 96), 0.02)], warna=MERAH, laju=520,
              catatan="garis bawah judul")
    # 1. mulai dari langkah kecil, 2 menit
    kv.tulis("k7.n1", "1", 34, 168, cap=20, warna=MERAH, laju=300, at=W.kata(7, "satu"), catatan="nomor 1")
    kv.gambar("k7.tangga", tangga(66, 172, 22, 14), at=W.kata(7, "langkah") - 0.25, laju=520,
              catatan="tangga: langkah kecil")
    kv.gambar("k7.tangga", [elips((77, 151), 4.5, mulai=0)], warna=MERAH, laju=300, mn=0.05,
              catatan="mulai di anak tangga pertama")
    kv.gambar("k7.timer", jam((168, 160), 13, r, (-90, -18)) + [garis((164, 143), (172, 143), 0)], laju=440,
              at=W.kata(7, "dua") - 0.25, catatan="timer")
    kv.tulis("k7.l1", "2 menit", 192, 168, cap=15, laju=460, jeda_huruf=0.005, catatan="label 2 menit")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))
    # 2. taruh HP jauh
    kv.tulis("k7.n2", "2", 34, 268, cap=20, warna=MERAH, laju=300, at=W.kata(7, "dua", 2), catatan="nomor 2")
    kv.gambar("k7.jauh", panah((70, 256), (226, 256), 0.06, uk=7), at=W.kata(7, "taruh") - 0.1, laju=560,
              catatan="jauh")
    kv.gambar("k7.hp", [kotak(236, 236, 256, 272, r=3, rng=r)], laju=420, catatan="HP ditaruh jauh")
    kv.tulis("k7.l2", "jauh", 148, 242, cap=13, warna=MERAH, rata="tengah", laju=420, jeda_huruf=0.004,
             catatan="label jauh")
    # 3. maafin diri sendiri, mulai lagi
    kv.tulis("k7.n3", "3", 34, 372, cap=20, warna=MERAH, laju=300, at=W.kata(7, "tiga"), catatan="nomor 3")
    kv.gambar("k7.hati", hati((82, 360), 13), warna=MERAH, laju=360, at=W.kata(7, "maafin") - 0.25,
              catatan="hati: maafin diri")
    kv.tulis("k7.l3", "maafin diri", 108, 370, cap=15, laju=480, jeda_huruf=0.004, catatan="label maafin diri")
    kv.gambar("k7.ulang", panah_kurva([(70, 392), (80, 410), (102, 412)], uk=6), laju=420,
              at=W.kata(7, "terus") - 0.1, catatan="panah mulai lagi")
    kv.tulis("k7.l4", "mulai lagi", 110, 418, cap=15, warna=MERAH, laju=480, jeda_huruf=0.004,
             catatan="label mulai lagi")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))

    # ============ Kanvas 8 — nggak perlu semangat dulu; mulai dulu, semangat nyusul
    kv = F.kanvas_baru("k8_mulai_dulu", W.mulai(8))
    r = kv.rng
    # atas: anggapan keliru "semangat (api) -> baru mulai", dicoret
    kv.gambar("k8.salah1", api((58, 128), 18), warna=MERAH, at=W.mulai(8) + 0.05, laju=600,
              catatan="anggapan: semangat (api) dulu")
    kv.gambar("k8.salah1", panah((84, 128), (126, 128), 0.0, uk=6), laju=560, catatan="panah")
    b = kv.tulis("k8.salah1", "mulai", 136, 136, cap=17, laju=560, jeda_huruf=0.003, catatan="baru mulai")
    kv.gambar("k8.coret", [garis((32, 126), (b["x1"] + 10, 121), 0.03)], warna=MERAH, laju=480,
              at=W.kata(8, "semangat") - 0.1, catatan="dicoret: nggak perlu semangat dulu")
    kv.gambar("k8.coret", silang((b["x1"] + 34, 126), 8), warna=MERAH, laju=420, catatan="salah")
    sfx.append((kv.t - 0.05, "tick_001", 0.9))
    # bawah: urutan yang benar "mulai (melangkah) -> semangat (api) nyusul"
    kepala, badan = orang_jalan((96, 236), 17, r)
    kv.gambar("k8.jalan", kepala, at=W.kata(8, "mulai", 2) - 0.6, laju=600, catatan="kamu mulai melangkah")
    kv.gambar("k8.jalan", badan, laju=760, mn=0.05, catatan="badan melangkah")
    kv.gambar("k8.panah", panah((150, 296), (230, 296), 0.05, uk=7), at=W.kata(8, "semangatnya") - 0.2,
              laju=640, catatan="lalu")
    kv.gambar("k8.api", api((272, 292), 26), warna=MERAH, laju=600, catatan="semangat (api)")
    kv.tulis("k8.nyusul", "nyusul!", 272, 382, cap=17, warna=MERAH, rata="tengah", laju=600, jeda_huruf=0.003,
             at=W.kata(8, "nyusul") - 0.1, catatan="semangatnya nyusul")
    kv.gambar("k8.ok", centang((328, 372), 11), warna=MERAH, laju=360, catatan="benar: mulai dulu")
    sfx.append((kv.t - 0.05, "pluck_001", 0.5))

    F.tutup()
    return F


# ------------------------------------------------------------------ caption (dipecah per makna)

CAPTION = {
    1: [("Niatnya", "pagi..."), ("eh,", "malem,"), ("belum", "juga?!")],
    2: [("Tenang,", "males!"), ("Otakmu", "kabur"), ("dari", "enak!")],
    3: [("Tugas", "cemas,"), ("bosen,", "gagal."), ("Otak", "hilang,"), ("sekarang", "juga!")],
    4: [("Makanya", "HP,"), ("beres-beres", "ngemil!"), ("Apa", "tugasnya!")],
    5: [("Pas", "lega."), ("Nah,", "hadiah,"), ("bikin", "nunda!")],
    6: [("Masalahnya,", "hilang."), ("Makin", "panik!")],
    7: [("Cara", "lawannya:"), ("satu,", "langkah"), ("paling", "aja!"), ("Dua,", "jauh!"), ("Tiga,", "nunda,"),
        ("maafin", "sendiri,"), ("terus", "lagi!")],
    8: [("Inget:", "perlu"), ("semangat", "mulai."), ("Mulai", "nyusul!")],
}


def buat_caption(tl, durasi):
    return _buat_caption(tl, durasi, CAPTION)
