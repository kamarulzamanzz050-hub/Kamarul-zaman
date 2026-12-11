"""Isi film whiteboard 'Mitos Begadang: tidur 4 jam cukup?' (9:16), naskah: naskah_begadang.json.

Kerangka K2 (mitos vs fakta). 6 papan, satu pena per papan; jangkar waktu = waktu kata dari VO user.
Papan 1 = kalimat 1-2, papan 2 = kalimat 3-4, papan 3-6 = kalimat 5-8.
Operasi editor: sisipan ketik '+ terbiasa' di kartu mitos (papan 1) dan label 'terbiasa' diseret
dari otak ke hati (papan 5).
"""
import math

import numpy as np

from adegan import Waktu, buat_caption as _buat_caption, jam, orang, otak
from adegan_nunda import gelembung, hati
from pena import MERAH, PACU, Film, centang, elips, garis, kotak, lebar_teks, panah, panah_kurva, silang, spline


# ------------------------------------------------------------------ bentuk

def bantal(x0, y0, x1, y1):
    """Bantal: sisi menggembung, sudut agak lancip, satu goresan."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = [(x0 + 4, y0 + 2), (cx, y0 - 5), (x1 - 4, y0 + 2), (x1 + 4, cy), (x1 - 4, y1 - 2), (cx, y1 + 5),
           (x0 + 4, y1 - 2), (x0 - 4, cy), (x0 + 4, y0 + 2)]
    return [spline(pts, 10)]


def zzz(kv, gid, x, y, at=None):
    """Tiga huruf z makin besar, naik ke kanan."""
    for i, (dx, dy, cap) in enumerate(((0, 0, 9), (12, -12, 11.5), (27, -27, 14))):
        kv.tulis(gid, "z", x + dx, y + dy, cap=cap, laju=420, jeda_huruf=0.0, jeda=0.02,
                 at=at if i == 0 else None, catatan="zzz: tidur")


def papan_klip(x0, y0, x1, y1, rng):
    """Papan klip penelitian: papan, penjepit, tiga baris bercentang."""
    cx = (x0 + x1) / 2
    out = [kotak(x0, y0, x1, y1, r=5, rng=rng), kotak(cx - 15, y0 - 7, cx + 15, y0 + 8, r=3, rng=rng, lebih=3)]
    for y in (y0 + 32, y0 + 56, y0 + 80):
        out.extend(centang((x0 + 14, y - 3), 6))
        out.append(garis((x0 + 26, y), (x1 - 10, y), 0.01))
    return out


def kalender_polos(x0, y0, x1, y1, rng):
    """Kalender sederhana: badan, garis kepala, dua cincin (isi ditulis terpisah)."""
    out = [kotak(x0, y0, x1, y1, r=5, rng=rng), garis((x0, y0 + 20), (x1, y0 + 20))]
    for x in (x0 + 24, x1 - 24):
        out.append(garis((x, y0 - 8), (x, y0 + 8)))
    return out


def baterai(x0, y0, x1, y1, isi, rng, n=4):
    """Baterai mendatar: badan, kutub, `isi` dari `n` batang terisi."""
    cy = (y0 + y1) / 2
    out = [kotak(x0, y0, x1, y1, r=4, rng=rng),
           np.array([(x1, cy - 7), (x1 + 6, cy - 7), (x1 + 6, cy + 7), (x1, cy + 7)])]
    w = (x1 - x0 - 6) / n
    for i in range(isi):
        a = x0 + 3 + i * w
        out.append(kotak(a + 2, y0 + 5, a + w - 2, y1 - 5, r=1.5, rng=rng, lebih=2))
    return out


def map_folder(x0, y0, x1, y1):
    """Map dokumen dengan tab di kiri atas, satu goresan."""
    w = x1 - x0
    return [np.array([(x0, y1), (x0, y0), (x0 + 0.34 * w, y0), (x0 + 0.42 * w, y0 + 7), (x1, y0 + 7), (x1, y1),
                      (x0 - 1, y1)])]


def gunting(c, s):
    """Gunting menghadap ke atas: dua mata berpotongan di poros c, dua gagang bulat di bawah."""
    cx, cy = c
    kiri = np.array([(cx + 0.26 * s, cy + 0.34 * s), (cx, cy), (cx - 0.22 * s, cy - 0.7 * s),
                     (cx - 0.3 * s, cy - 1.0 * s), (cx - 0.08 * s, cy - 0.62 * s), (cx + 0.06 * s, cy - 0.18 * s)])
    kanan = np.array([(cx - 0.26 * s, cy + 0.34 * s), (cx, cy), (cx + 0.22 * s, cy - 0.7 * s),
                      (cx + 0.3 * s, cy - 1.0 * s), (cx + 0.08 * s, cy - 0.62 * s), (cx - 0.06 * s, cy - 0.18 * s)])
    return [kiri, kanan, elips((cx - 0.36 * s, cy + 0.54 * s), 0.2 * s, 0.17 * s, mulai=-60),
            elips((cx + 0.36 * s, cy + 0.54 * s), 0.2 * s, 0.17 * s, mulai=-120)]


def siput(c, s):
    """Siput menghadap kanan: cangkang spiral, badan memanjang, dua antena."""
    cx, cy = c
    pc = (cx - 0.12 * s, cy - 0.42 * s)
    th = np.linspace(math.pi * 0.62, math.pi * 0.62 + 2.3 * 2 * math.pi, 150)
    r = np.linspace(0.5 * s, 0.07 * s, len(th))
    spiral = np.stack([pc[0] + r * np.cos(th), pc[1] + r * np.sin(th)], 1)
    badan = spline([(cx - 0.62 * s, cy + 0.04 * s), (cx - 0.8 * s, cy + 0.14 * s), (cx - 0.2 * s, cy + 0.16 * s),
                    (cx + 0.6 * s, cy + 0.14 * s), (cx + 0.86 * s, cy - 0.02 * s), (cx + 0.78 * s, cy - 0.24 * s),
                    (cx + 0.54 * s, cy - 0.2 * s), (cx + 0.36 * s, cy - 0.06 * s)], 8)
    ant = [np.array([(cx + 0.7 * s, cy - 0.24 * s), (cx + 0.74 * s, cy - 0.62 * s)]),
           np.array([(cx + 0.8 * s, cy - 0.2 * s), (cx + 0.96 * s, cy - 0.55 * s)]),
           elips((cx + 0.745 * s, cy - 0.66 * s), 0.045 * s, mulai=0, lebih=30),
           elips((cx + 0.975 * s, cy - 0.6 * s), 0.045 * s, mulai=0, lebih=30)]
    return [spiral, badan] + ant


def orang_jempol(c, r, rng):
    """Orang berdiri senyum, tangan kanan mengacungkan jempol. Return (kepala, badan)."""
    kepala, leher = orang(c, r, rng, "senyum")
    bahu = (leher[0], leher[1] + 0.7 * r)
    pg = (leher[0], leher[1] + 3.1 * r)
    siku = (bahu[0] + 1.25 * r, bahu[1] + 0.95 * r)
    tinju = (bahu[0] + 1.75 * r, bahu[1] - 0.1 * r)
    badan = [garis(leher, pg, 0.02), garis(pg, (pg[0] - r, pg[1] + 2.4 * r), 0.03),
             garis(pg, (pg[0] + r, pg[1] + 2.4 * r), -0.03),
             garis(bahu, (bahu[0] - 1.1 * r, bahu[1] + 2.0 * r), 0.08),
             np.array([bahu, siku, tinju])]
    fx, fy = tinju
    k = 0.42 * r
    jempol = [spline([(fx - k, fy - 0.6 * k), (fx + 1.1 * k, fy - 0.7 * k), (fx + 1.2 * k, fy + 0.9 * k),
                      (fx - k, fy + 1.0 * k), (fx - 1.1 * k, fy - 0.6 * k)], 8),
              spline([(fx - 0.7 * k, fy - 0.65 * k), (fx - 0.8 * k, fy - 2.2 * k), (fx - 0.1 * k, fy - 2.4 * k),
                      (fx + 0.2 * k, fy - 0.7 * k)], 8)]
    return kepala, badan, jempol


def jam_dinding(c, r, rng, jarum):
    out = jam(c, r, rng, jarum)
    for a in range(-90, 270, 90):
        t = math.radians(a)
        out.append(garis((c[0] + 0.8 * r * math.cos(t), c[1] + 0.8 * r * math.sin(t)),
                         (c[0] + 0.92 * r * math.cos(t), c[1] + 0.92 * r * math.sin(t))))
    return out


def garis_turun(x0, y0, x1, y1, n=14, seed=3):
    """Garis grafik 14 hari yang makin turun, sedikit naik-turun tiap hari."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, n)
    u = np.linspace(0, 1, n)
    ys = y0 + (y1 - y0) * (0.55 * u + 0.45 * u ** 1.6) + rng.uniform(-7, 7, n) * np.sin(math.pi * u)
    ys[0], ys[-1] = y0, y1
    return [np.stack([xs, ys], 1)]


# ------------------------------------------------------------------ film

def bangun(tl, fps=30, pena=None):
    if pena:
        PACU.update(pena)
    W = Waktu(tl)
    F = Film(tl["durasi"], fps)
    sfx = F.sfx

    # ============ Papan 1 — katanya tidur 4 jam cukup (+ terbiasa)? -> MITOS! penelitian 2 minggu
    kv = F.kanvas_baru("p1_mitos", 0.0)
    r = kv.rng
    kv.tulis("p1.tidur", "tidur 4 jam", 180, 196, cap=22, rata="tengah", laju=560, jeda_huruf=0.003,
             at=W.kata(1, "katanya") - 0.05, catatan="anggapan: tidur 4 jam")
    kv.gambar("p1.kartu", [kotak(34, 150, 326, 262, r=8, rng=r)], laju=1100, mx=0.36, catatan="kartu anggapan")
    cap2 = 20
    w_full = lebar_teks("+ terbiasa = cukup", cap2)
    x0 = 180 - w_full / 2
    kv.tulis("p1.cukup", "= cukup", x0, 240, cap=cap2, laju=560, jeda_huruf=0.003, at=W.kata(1, "cukup") - 0.1,
             catatan="= cukup")
    kv.tunggu(W.kata(1, "asal") - 0.05)
    ket = kv.ketik_sisip("p1.terbiasa", "+ terbiasa ", x0, 240, cap2, gid_geser="p1.cukup", per_huruf=0.05,
                         warna=MERAH, kotak_teks=[x0 - 8, 240 - cap2 * 1.45, x0 + w_full + 10, 240 + cap2 * 0.55])
    for tk in ket["ketukan"]:
        sfx.append((tk, "click_002", 0.4))
    kv.tulis("p1.tanya", "?", 300, 136, cap=34, warna=MERAH, rata="tengah", laju=420, at=W.kata(1, "bener") - 0.1,
             catatan="bener nggak?")
    kv.gambar("p1.cap", [kotak(198, 268, 330, 314, r=4, rng=r)], warna=MERAH, laju=1100, mx=0.32,
              at=W.kata(2, "mitos") - 0.2, catatan="cap MITOS di kartu")
    kv.tulis("p1.cap", "MITOS!", 264, 305, cap=22, warna=MERAH, rata="tengah", laju=640, jeda_huruf=0.002,
             catatan="MITOS!")
    sfx.append((kv.t - 0.05, "tick_001", 1.0))
    kv.gambar("p1.klip", papan_klip(60, 338, 140, 434, r), at=W.kata(2, "penelitian") - 0.1, laju=1100, mx=0.36,
              mn=0.05, catatan="papan klip: penelitian")
    kv.gambar("p1.kalender", kalender_polos(198, 350, 302, 434, r), at=W.kata(2, "dua") - 0.15, laju=1100, mx=0.36,
              mn=0.05, catatan="kalender")
    kv.tulis("p1.l_kal", "14 hari", 250, 412, cap=15, warna=MERAH, rata="tengah", laju=560, jeda_huruf=0.002,
             catatan="dua minggu = 14 hari")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))

    # ============ Papan 2 — grafik: tidur <= 6 jam, fokus turun tiap hari; hari ke-14 = 2 malam nggak tidur
    kv = F.kanvas_baru("p2_grafik", W.mulai(3))
    r = kv.rng
    O = (60, 390)
    kv.gambar("p2.sumbu", panah(O, (60, 100), 0.0, uk=7) + panah(O, (326, 390), 0.0, uk=7),
              at=W.mulai(3) + 0.02, laju=1200, mx=0.32, catatan="sumbu grafik")
    kv.gambar("p2.judul", [np.array([(178, 112), (162, 120), (178, 128)]), garis((162, 134), (178, 134))],
              at=W.kata(3, "enam") - 0.15, laju=500, mn=0.05, catatan="tanda kurang-dari-sama-dengan")
    kv.tulis("p2.judul", "6 jam", 188, 132, cap=17, laju=620, jeda_huruf=0.002,
             catatan="kelompok tidur 6 jam atau kurang")
    kv.tulis("p2.fokus", "fokus", 70, 110, cap=15, laju=620, jeda_huruf=0.002, catatan="sumbu fokus")
    kv.gambar("p2.garis", garis_turun(74, 160, 304, 352), at=W.kata(3, "makin") - 0.05, laju=200, mx=1.5,
              catatan="fokus turun hari demi hari")
    kv.gambar("p2.h14", [garis((304, 384), (304, 396))], at=W.kata(4, "dua") - 0.15, laju=300, catatan="tik hari 14")
    kv.tulis("p2.h14", "hari 14", 290, 418, cap=13, rata="tengah", laju=560, jeda_huruf=0.002, catatan="hari 14")
    kv.gambar("p2.lingkar", [elips((304, 352), 17, 13, rng=r, mulai=-150)], warna=MERAH, laju=520,
              at=W.kata(4, "sejelek") - 0.15, catatan="hasil di hari 14 dilingkari")
    sfx.append((kv.t - 0.05, "pluck_001", 0.45))
    kv.gambar("p2.panah", panah_kurva([(282, 240), (300, 288), (300, 328)], uk=6), warna=MERAH, laju=480,
              catatan="sama dengan")
    kv.tulis("p2.malam", "nggak tidur", 262, 200, cap=15, warna=MERAH, rata="tengah", laju=620,
             jeda_huruf=0.002, at=W.kata(4, "nggak") - 0.15, catatan="nggak tidur")
    kv.tulis("p2.malam", "2 malam", 262, 228, cap=18, warna=MERAH, rata="tengah", laju=620, jeda_huruf=0.002,
             at=W.kata(4, "dua", 2) - 0.15, catatan="2 malam")

    # ============ Papan 3 — mereka cuma ngerasa agak ngantuk, ngerasa aman (aslinya lemot)
    kv = F.kanvas_baru("p3_aman", W.mulai(5))
    r = kv.rng
    kepala, badan, jempol = orang_jempol((84, 186), 20, r)
    kv.gambar("p3.orang", kepala, at=W.kata(5, "anehnya") - 0.12, laju=600, catatan="orang yang kurang tidur")
    kv.gambar("p3.orang", badan, laju=1000, catatan="badan")
    kv.gambar("p3.orang", jempol, laju=500, mn=0.05, catatan="jempol: merasa aman")
    kv.gambar("p3.ngantuk", [garis((174, 412), (336, 412)), kotak(196, 380, 236, 412, r=2, rng=r, lebih=3)],
              at=W.kata(5, "ngerasa") - 0.1, laju=900, catatan="batang rasa ngantuk: pendek")
    kv.tulis("p3.l_ngantuk", "ngantuk", 216, 436, cap=12, rata="tengah", laju=560, jeda_huruf=0.002,
             at=W.kata(5, "ngantuk") - 0.25, catatan="label ngantuk")
    kv.gambar("p3.lemot", [kotak(266, 214, 306, 412, r=2, rng=r, lebih=3)], warna=MERAH, laju=1000, mx=0.4,
              catatan="batang lemot (hasil tes): tinggi")
    kv.tulis("p3.l_lemot", "lemot", 286, 436, cap=12, warna=MERAH, rata="tengah", laju=560, jeda_huruf=0.002,
             catatan="label lemot")
    kv.tulis("p3.aman", "aman kok!", 196, 132, cap=18, rata="tengah", laju=620, jeda_huruf=0.003,
             at=W.kata(5, "aman") - 0.2, catatan="ngerasa masih aman")
    kv.gambar("p3.aman", [garis((140, 150), (110, 166), 0.05)], laju=400, catatan="garis bicara ke kepala")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))

    # ============ Papan 4 — saat tidur otak merapikan ingatan + mengisi fokus; tidur dipotong -> nggak selesai
    kv = F.kanvas_baru("p4_kerja_otak", W.mulai(6))
    r = kv.rng
    kv.gambar("p4.bantal", bantal(34, 150, 178, 194), at=W.kata(6, "pas") - 0.12, laju=1000, mx=0.36,
              catatan="bantal")
    kv.gambar("p4.otak", otak((104, 126), 40, 26, r), at=W.kata(6, "otak") - 0.1, laju=900, mx=0.4,
              catatan="otak tidur di bantal")
    kv.gambar("p4.map", map_folder(214, 86, 314, 120) + map_folder(214, 126, 314, 160),
              at=W.kata(6, "ingatan") - 0.15, laju=1100, mx=0.36, catatan="map ingatan tersusun rapi")
    kv.tulis("p4.l_ingat", "ingatan", 264, 182, cap=13, rata="tengah", laju=560, jeda_huruf=0.002,
             catatan="label ingatan")
    kv.gambar("p4.baterai", baterai(220, 206, 302, 240, 4, r), at=W.kata(6, "fokus") - 0.2, laju=1100, mx=0.36,
              mn=0.04, catatan="baterai fokus diisi penuh")
    kv.tulis("p4.l_fokus", "fokus", 261, 264, cap=13, rata="tengah", laju=560, jeda_huruf=0.002,
             catatan="label fokus")
    kv.gambar("p4.batang", [kotak(40, 304, 320, 338, r=4, rng=r)], laju=1200, mx=0.36, catatan="batang waktu tidur")
    kv.tulis("p4.l_tidur", "tidur", 58, 328, cap=14, laju=560, jeda_huruf=0.002, at=W.kata(6, "tidurnya") - 0.2,
             catatan="label tidur")
    kv.gambar("p4.potong", [garis((206, 294), (206, 348), 0.0)], warna=MERAH, laju=360,
              at=W.kata(6, "dipotong") - 0.1, catatan="garis potong")
    kv.gambar("p4.gunting", gunting((206, 386), 30), laju=900, mx=0.4, mn=0.05, catatan="gunting memotong tidur")
    sfx.append((kv.t - 0.05, "tick_001", 0.9))
    kv.tulis("p4.l_belum", "nggak selesai", 180, 448, cap=14, warna=MERAH, rata="tengah", laju=640,
             jeda_huruf=0.002, at=W.kata(6, "kerjaannya") - 0.1, catatan="kerjaannya nggak selesai")

    # ============ Papan 5 — yang terbiasa cuma perasaan (hati), bukan otak; nggak sadar lagi lemot
    kv = F.kanvas_baru("p5_terbiasa", W.mulai(7))
    r = kv.rng
    kv.gambar("p5.otak", otak((98, 150), 44, 30, r), at=W.kata(7, "jadi") - 0.12, laju=900, mx=0.4, catatan="otak")
    kv.gambar("p5.hati", hati((262, 148), 30), warna=MERAH, laju=900, mx=0.36, catatan="hati = perasaan")
    kv.tulis("p5.terbiasa", "terbiasa", 98, 230, cap=17, rata="tengah", laju=640, jeda_huruf=0.002,
             at=W.kata(7, "yang", 2) - 0.1, catatan="label terbiasa (di bawah otak)")
    op = kv.seret_objek("p5.terbiasa", (164, 0), at=W.kata(7, "perasaanmu") - 0.15,
                        alasan="yang terbiasa itu perasaanmu, bukan otakmu: label pindah dari otak ke hati",
                        dekat=0.15, pilih=0.18, gerak=0.5, mendarat=0.18, lepas=0.14, lengkung=0.22)
    sfx.append((op.t_pilih, "select_002", 0.55))
    sfx.append((op.t_gerak1 + 0.02, "drop_002", 0.5))
    kv.gambar("p5.bukan", silang((98, 220), 9), warna=MERAH, laju=420, at=W.kata(7, "bukan") - 0.05,
              catatan="otak tidak terbiasa")
    kv.gambar("p5.siput", siput((180, 384), 58), at=W.kata(7, "kamu") - 0.1, laju=900, mx=0.5, mn=0.04,
              catatan="siput: lemot")
    kv.tulis("p5.sadar", "nggak sadar", 180, 306, cap=16, rata="tengah", laju=620, jeda_huruf=0.002,
             at=W.kata(7, "nggak") - 0.15, catatan="nggak sadar")
    kv.tulis("p5.lemot", "lemot!", 180, 446, cap=17, warna=MERAH, rata="tengah", laju=620, jeda_huruf=0.002,
             at=W.kata(7, "lemot") - 0.15, catatan="lagi lemot")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))

    # ============ Papan 6 — kamu biasanya tidur jam berapa? tulis di komen
    kv = F.kanvas_baru("p6_komen", W.mulai(8))
    r = kv.rng
    kv.gambar("p6.jam", jam_dinding((168, 176), 52, r, (-90, -60)), at=W.kata(8, "kamu") - 0.12, laju=1100,
              mx=0.4, mn=0.04, catatan="jam dinding")
    kv.tulis("p6.tanya", "?", 262, 150, cap=34, warna=MERAH, rata="tengah", laju=420,
             at=W.kata(8, "berapa") - 0.1, catatan="jam berapa?")
    kv.gambar("p6.balon", gelembung(74, 290, 316, 358, (58, 366)), at=W.kata(8, "tulis") - 0.1, laju=1100,
              mx=0.42, catatan="balon komentar")
    kv.tulis("p6.isi", "tidur jam ...?", 195, 332, cap=16, rata="tengah", laju=600, jeda_huruf=0.003,
             catatan="isi komentar")
    sfx.append((kv.t - 0.05, "pluck_001", 0.3))  # di ekor (tanpa suara): transien pluck lebih kecil supaya true peak AAC aman

    F.tutup()
    return F


# ------------------------------------------------------------------ caption (dipecah per makna)

CAPTION = {
    1: [("Katanya,", "jam"), ("itu", "cukup,"), ("asal", "terbiasa."), ("Bener", "nggak?")],
    2: [("Mitos!", "Mitos!"), ("Ada", "ngetes"), ("ini", "penuh.")],
    3: [("Yang", "jam"), ("atau", "malam,"), ("makin", "tes"), ("fokusnya", "turun.")],
    4: [("Setelah", "minggu,"), ("hasilnya", "sejelek"), ("orang", "tidur"), ("sampai", "malam!")],
    5: [("Anehnya,", "sendiri"), ("cuma", "ngantuk."), ("Ngerasa", "aman!")],
    6: [("Pas", "ngerapihin"), ("ingatan", "itu"), ("dan", "fokus"), ("buat", "besok."), ("Kalau", "dipotong,"),
        ("kerjaannya", "selesai.")],
    7: [("Jadi", "bener:"), ("yang", "itu"), ("cuma", "perasaanmu,"), ("bukan", "otakmu."), ("Kamu", "makin"),
        ("nggak", "lemot!")],
    8: [("Kamu", "tidur"), ("jam", "berapa?"), ("Tulis", "komen!")],
}


def buat_caption(tl, durasi):
    return _buat_caption(tl, durasi, CAPTION)
