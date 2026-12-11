"""Isi film whiteboard 'Kenapa susah berhenti scroll' (9:16).

Tiap kanvas digambar dengan satu pena berurutan; jangkar waktu diambil dari waktu kata narasi asli
(output/whiteboard/build/timeline.json). Kanvas berganti dengan potongan bersih (tanpa crossfade).
"""
import math

import numpy as np

from pena import (HITAM, MERAH, PACU, Caption, Film, bintang, busur, centang, elips, garis, kepala_panah, kotak,
                  lebar_teks, panah, silang, spline)


class Waktu:
    def __init__(self, tl):
        self.tl = tl
        self.b = {b["id"]: b for b in tl["bagian"]}

    def kata(self, bag, teks, ke=1, akhir=False):
        n = 0
        for k in self.b[bag]["kata"]:
            if k["teks"].lower().strip(".,:!?").startswith(teks.lower()):
                n += 1
                if n == ke:
                    return k["t1"] if akhir else k["t0"]
        raise KeyError(f"kata '{teks}' (ke-{ke}) tidak ada di bagian {bag}")

    def mulai(self, bag):
        return self.b[bag]["t0"]

    def bicara(self, bag):
        return self.b[bag]["bicara"]


# ------------------------------------------------------------------ bentuk gabungan

def hp(x0, y0, x1, y1, rng, layar=True):
    out = [kotak(x0, y0, x1, y1, r=min(10, (x1 - x0) * 0.14), rng=rng)]
    if layar:
        m = (x1 - x0) * 0.1
        out.append(kotak(x0 + m, y0 + m * 1.9, x1 - m, y1 - m * 2.6, r=2, rng=rng, lebih=3))
    return out


def jam(c, r, rng, jarum=(-90, -10)):
    a, b = jarum
    p1 = (c[0] + r * 0.62 * math.cos(math.radians(a)), c[1] + r * 0.62 * math.sin(math.radians(a)))
    p2 = (c[0] + r * 0.45 * math.cos(math.radians(b)), c[1] + r * 0.45 * math.sin(math.radians(b)))
    return [elips(c, r, rng=rng, mulai=-120), np.array([p1, c, p2])]


def otak(c, rx, ry, rng):
    t = np.linspace(0, 2 * math.pi + 0.15, 160)
    r = 1 + 0.07 * np.sin(7 * t + 0.4) + 0.025 * np.sin(13 * t)
    luar = np.stack([c[0] + rx * r * np.cos(t + math.pi), c[1] + ry * r * np.sin(t + math.pi) * 0.98], 1)
    tengah = spline([(c[0] + 2, c[1] - ry * 0.9), (c[0] - 4, c[1] - ry * 0.4), (c[0] + 4, c[1] + ry * 0.05),
                     (c[0] - 2, c[1] + ry * 0.55)], 10)
    lipat_kiri = spline([(c[0] - rx * 0.75, c[1] - ry * 0.05), (c[0] - rx * 0.58, c[1] - ry * 0.32),
                         (c[0] - rx * 0.38, c[1] - ry * 0.12), (c[0] - rx * 0.42, c[1] + ry * 0.2),
                         (c[0] - rx * 0.22, c[1] + ry * 0.38)], 8)
    lipat_kanan = spline([(c[0] + rx * 0.22, c[1] - ry * 0.45), (c[0] + rx * 0.42, c[1] - ry * 0.2),
                          (c[0] + rx * 0.62, c[1] - ry * 0.3), (c[0] + rx * 0.55, c[1] + ry * 0.05),
                          (c[0] + rx * 0.74, c[1] + ry * 0.22)], 8)
    batang = spline([(c[0] + rx * 0.18, c[1] + ry * 0.9), (c[0] + rx * 0.26, c[1] + ry * 1.25),
                     (c[0] + rx * 0.22, c[1] + ry * 1.45)], 6)
    return [luar, tengah, lipat_kiri, lipat_kanan, batang]


def segitiga_play(c, s):
    return np.array([(c[0] - s * 0.45, c[1] - s * 0.6), (c[0] - s * 0.45, c[1] + s * 0.6),
                     (c[0] + s * 0.65, c[1]), (c[0] - s * 0.45, c[1] - s * 0.62)])


def kotak_video(x0, y0, w, h, rng):
    return [kotak(x0, y0, x0 + w, y0 + h, r=5, rng=rng),
            segitiga_play((x0 + w / 2, y0 + h / 2), min(w, h) * 0.32)]


def orang(c, r, rng, muka="datar"):
    """Kepala bulat + wajah. Return (goresan kepala/wajah, titik leher)."""
    out = [elips(c, r, rng=rng, mulai=-100)]
    ex = r * 0.38
    ey = c[1] - r * 0.12
    out.append(garis((c[0] - ex, ey - r * 0.09), (c[0] - ex, ey + r * 0.09)))
    out.append(garis((c[0] + ex, ey - r * 0.09), (c[0] + ex, ey + r * 0.09)))
    if muka == "senyum":
        out.append(busur((c[0], c[1] + r * 0.18), r * 0.36, r * 0.26, 20, 160, 16))
    elif muka == "cemas":
        out.append(busur((c[0], c[1] + r * 0.55), r * 0.3, r * 0.18, 200, 340, 16))
    else:
        out.append(garis((c[0] - r * 0.28, c[1] + r * 0.42), (c[0] + r * 0.28, c[1] + r * 0.38), 0.04))
    return out, (c[0], c[1] + r)


# ------------------------------------------------------------------ film

def bangun(tl, fps=30, pena=None):
    if pena:
        PACU.update(pena)
    W = Waktu(tl)
    F = Film(tl["durasi"], fps)
    sfx = F.sfx

    # ============ Kanvas 1 — buka HP cuma mau lihat jam ... udah satu jam
    kv = F.kanvas_baru("k1_jam", 0.0)
    r = kv.rng
    kv.gambar("k1.hp", hp(64, 72, 156, 236, r), at=W.kata(1, "buka") - 0.15, laju=640, mx=0.6,
              catatan="HP dibuka (kontur + layar)")
    kv.gambar("k1.jam_kecil", jam((110, 150), 20, r, (-90, -60)), at=W.kata(1, "lihat"), laju=300,
              catatan="cuma mau lihat jam: jam kecil di layar")
    kv.gambar("k1.panah", panah((168, 168), (214, 262), bengkok=-0.35, uk=9), at=W.kata(1, "eh"), laju=380,
              catatan="tahu-tahu: panah waktu berjalan")
    kv.gambar("k1.jam_besar", jam((222, 334), 50, r, (-90, -90)), at=W.kata(1, "tahu") + 0.05, laju=560,
              mx=0.6, catatan="jam besar")
    kv.gambar("k1.satu_jam", [busur((222, 334), 61, 61, -86, 250, 60)], warna=MERAH, laju=640, mx=0.55,
              catatan="satu putaran penuh = satu jam (busur merah)")
    ujung = busur((222, 334), 61, 61, -86, 250, 60)
    kv.gambar("k1.satu_jam", [kepala_panah(ujung[-1], ujung[-1] - ujung[-3], 9)], warna=MERAH, laju=200,
              catatan="kepala panah busur")
    kv.tulis("k1.label", "1 jam!", 222, 437, cap=19, warna=MERAH, rata="tengah", laju=440,
             catatan="label 1 jam")
    sfx.append((kv.t - 0.05, "pluck_001", 0.5))

    # ============ Kanvas 2 — bukan karena kamu lemah, aplikasinya dibikin begitu
    kv = F.kanvas_baru("k2_dirancang", W.mulai(2))
    r = kv.rng
    kepala, leher = orang((150, 168), 21, r, "cemas")
    kv.gambar("k2.orang", kepala, at=W.mulai(2) + 0.02, laju=420, catatan="kamu (kepala & wajah)")
    bahu = (leher[0], leher[1] + 16)
    pinggul = (leher[0], leher[1] + 82)
    kv.gambar("k2.orang", [garis(leher, pinggul, 0.02),
                           garis(pinggul, (pinggul[0] - 24, pinggul[1] + 62), 0.03),
                           garis(pinggul, (pinggul[0] + 22, pinggul[1] + 62), -0.03),
                           garis(bahu, (bahu[0] - 26, bahu[1] + 52), 0.08)], laju=520,
              catatan="badan, kaki, tangan kiri")
    kv.tulis("k2.lemah", "lemah?", 36, 128, cap=15, warna=HITAM, laju=470, at=W.kata(2, "lemah") - 0.2,
             catatan="label lemah?")
    kv.gambar("k2.coret", [garis((30, 121), (100, 116), 0.05)], warna=MERAH, laju=340,
              catatan="dicoret: bukan karena lemah")
    sfx.append((kv.t - 0.05, "tick_001", 1.0))
    tangan = (bahu[0] + 44, bahu[1] + 20)
    kv.gambar("k2.orang", [spline([bahu, (bahu[0] + 22, bahu[1] + 30), tangan], 10)], laju=420,
              at=W.kata(2, "aplikasinya") - 0.1, catatan="tangan kanan memegang HP (aplikasi)")
    kv.gambar("k2.hp", [kotak(tangan[0] - 4, tangan[1] - 34, tangan[0] + 20, tangan[1] + 6, r=4, rng=r)],
              laju=460, catatan="HP di genggaman")
    kv.gambar("k2.panah", panah((206, 196), (252, 132), bengkok=-0.25, uk=8), laju=460,
              catatan="dari aplikasi ke penjelasan")
    info = kv.tulis("k2.dirancang", "dirancang", 262, 118, cap=17, warna=MERAH, rata="tengah", laju=500,
                    at=W.kata(2, "dibikin") - 0.15, catatan="label dirancang")
    kv.gambar("k2.dirancang", [garis((info["x0"] - 2, 128), (info["x1"] + 4, 126), 0.03)], warna=MERAH,
              laju=320, catatan="garis bawah")

    # ============ Kanvas 3 — dopamin, hadiah acak, video berikutnya, mesin slot
    kv = F.kanvas_baru("k3_dopamin", W.mulai(3))
    r = kv.rng
    kv.gambar("k3.video_a", kotak_video(26, 100, 54, 46, r), at=W.kata(3, "video") - 0.2, laju=380,
              catatan="video seru")
    kv.gambar("k3.panah_a", panah((86, 123), (118, 123), bengkok=0.0, uk=6), laju=300,
              catatan="video masuk ke otak")
    kv.gambar("k3.otak", otak((172, 122), 44, 32, r), at=W.kata(3, "otak"), laju=460, mx=0.7,
              catatan="otak")
    kv.gambar("k3.bintang", [bintang((292, 108), 17)], at=W.kata(3, "hadiah"), laju=330,
              catatan="hadiah kecil (bintang)")
    sfx.append((kv.t - 0.05, "glass_001", 0.42))
    kv.gambar("k3.panah_b", panah((270, 114), (226, 120), bengkok=-0.12, uk=6), laju=300,
              catatan="hadiah masuk ke otak")
    kv.tulis("k3.dopamin", "dopamin", 292, 150, cap=14, warna=MERAH, rata="tengah", laju=300,
             at=W.kata(3, "dopamin") - 0.12, catatan="label dopamin")
    # baris feed: video datang acak
    feed_y, fw, fh = 206, 52, 48
    xs = [34, 104, 174, 244]
    kv.gambar("k3.feed1", kotak_video(xs[0], feed_y, fw, fh, r), at=W.kata(4, "tapi"), laju=480,
              catatan="video ke-1 di feed")
    kv.gambar("k3.feed2", kotak_video(xs[1], feed_y, fw, fh, r), laju=480, catatan="video ke-2 di feed")
    kv.gambar("k3.tanda1", centang((xs[0] + fw - 4, feed_y + 4), 9), warna=MERAH, at=W.kata(4, "kadang"),
              laju=280, catatan="kadang seru")
    sfx.append((kv.t - 0.05, "pluck_001", 0.45))
    kv.gambar("k3.feed3", kotak_video(xs[2], feed_y, fw, fh, r), laju=480, catatan="video ke-3 di feed")
    kv.gambar("k3.tanda2", silang((xs[1] + fw - 4, feed_y + 4), 7), at=W.kata(4, "kadang", 2), laju=260,
              catatan="kadang garing")
    sfx.append((kv.t - 0.05, "tick_001", 0.85))
    kv.gambar("k3.tanda3", silang((xs[2] + fw - 4, feed_y + 4), 7), laju=260, catatan="garing lagi")
    sfx.append((kv.t - 0.05, "tick_001", 0.8))
    # video berikutnya: belum pasti
    qx, qy = 34, 304
    kv.gambar("k3.berikut", [kotak(qx, qy, qx + fw, qy + fh, r=5, rng=r)], at=W.kata(5, "karena"), laju=420,
              catatan="video berikutnya (belum pasti)")
    kv.tulis("k3.berikut", "?", qx + fw / 2, qy + fh / 2 + 9, cap=19, warna=MERAH, rata="tengah", laju=260,
             catatan="isi belum pasti")
    kv.tulis("k3.penasaran", "??", 214, 86, cap=14, warna=MERAH, rata="kiri", laju=260,
             at=W.kata(5, "penasaran") - 0.3, catatan="otak penasaran")
    op = kv.seret_objek("k3.berikut", (xs[3] - qx, feed_y - qy), at=W.kata(5, "video") - 0.3,
                        alasan="video berikutnya ditarik masuk ke slot feed berikutnya: otak menunggu isinya",
                        dekat=0.2, pilih=0.24, gerak=0.72, lengkung=0.36)
    sfx.append((op.t_pilih, "select_002", 0.55))
    sfx.append((op.t_gerak1 + 0.02, "drop_002", 0.5))
    # mesin slot
    sx0, sy0, sx1, sy1 = 112, 300, 246, 416
    kv.gambar("k3.slot", [kotak(sx0, sy0, sx1, sy1, r=9, rng=r)], at=W.kata(5, "persis") - 0.1, laju=720,
              mx=0.6, catatan="mesin slot")
    kv.gambar("k3.slot", [garis((sx0 + 45, sy0 + 22), (sx0 + 45, sy1 - 34), 0.01),
                          garis((sx0 + 89, sy0 + 22), (sx0 + 89, sy1 - 34), -0.01)], laju=600,
              catatan="sekat gulungan")
    kv.gambar("k3.slot", centang((sx0 + 22, sy0 + 52), 8) + silang((sx0 + 67, sy0 + 52), 6.5),
              laju=420, catatan="hasil acak di gulungan")
    kv.tulis("k3.slot", "?", sx0 + 111, sy0 + 61, cap=18, warna=MERAH, rata="tengah", laju=380,
             catatan="gulungan ketiga belum berhenti")
    kv.gambar("k3.slot", [garis((sx1, sy0 + 70), (sx1 + 22, sy0 + 26), -0.05),
                          elips((sx1 + 24, sy0 + 20), 6, rng=r)], laju=450, catatan="tuas")
    sfx.append((kv.t - 0.05, "tick_001", 0.8))

    # ============ Kanvas 4 — bukan karena seru, tapi karena NUNGGUIN yang seru
    kv = F.kanvas_baru("k4_nungguin", W.mulai(6))
    r = kv.rng
    kv.gambar("k4.hp", [kotak(150, 66, 210, 168, r=8, rng=r)], at=W.mulai(6) + 0.02, laju=480,
              catatan="HP yang di-scroll")
    kv.gambar("k4.scroll", panah((180, 150), (180, 92), 0.0, uk=8), laju=360, catatan="jempol scroll ke atas")
    cap4 = 15
    w_full = lebar_teks("karena nungguin yang seru", cap4)
    x0 = 180 - w_full / 2
    w_karena = lebar_teks("karena ", cap4)
    kv.tulis("k4.karena", "karena", x0, 282, cap=cap4, laju=380, jeda_huruf=0.008,
             at=W.kata(6, "scroll") - 0.25, catatan="karena")
    kv.tulis("k4.seru", "seru", x0 + w_karena, 282, cap=cap4, laju=380, jeda_huruf=0.008, catatan="seru")
    kv.tunggu(W.kata(6, "tapi") - 0.15)
    w_sisip = lebar_teks("nungguin yang ", cap4)
    ket = kv.ketik_sisip("k4.nungguin", "nungguin yang ", x0 + w_karena, 282, cap4, gid_geser="k4.seru",
                         per_huruf=0.062, warna=MERAH,
                         kotak_teks=[x0 - 8, 282 - cap4 * 1.45, x0 + w_full + 10, 282 + cap4 * 0.55])
    for tk in ket["ketukan"]:
        sfx.append((tk, "click_002", 0.35))
    kv.gambar("k4.garis", [garis((x0 + w_karena - 2, 291), (x0 + w_karena + w_sisip - 7, 290), 0.02)],
              warna=MERAH, laju=380, catatan="garis bawah: yang bikin nagih adalah menunggu")

    # ============ Kanvas 5 — cara lawannya 1-2-3
    kv = F.kanvas_baru("k5_cara", W.mulai(7))
    r = kv.rng
    judul = kv.tulis("k5.judul", "3 cara", 180, 86, cap=22, rata="tengah", laju=520, jeda_huruf=0.006,
                     at=W.mulai(7) + 0.05, catatan="judul: 3 cara melawan")
    kv.gambar("k5.judul", [garis((judul["x0"] - 4, 97), (judul["x1"] + 4, 96), 0.02)], warna=MERAH, laju=520,
              catatan="garis bawah judul")
    # 1. HP jauh dari kasur
    kv.tulis("k5.n1", "1", 34, 160, cap=20, warna=MERAH, laju=300, at=W.kata(7, "satu"), catatan="nomor 1")
    kv.gambar("k5.kasur", [np.array([(66, 128), (66, 162)]), np.array([(66, 152), (140, 152)]),
                           np.array([(140, 146), (140, 162)])], laju=520, mx=0.35, catatan="kasur")
    kv.gambar("k5.kasur", [elips((84, 144), 8, 5, rng=r)], laju=320, catatan="bantal")
    kv.gambar("k5.hp1", [kotak(232, 124, 250, 156, r=3, rng=r)], laju=360, at=W.kata(7, "HP") - 0.1,
              catatan="HP ditaruh")
    kv.gambar("k5.jauh", panah((150, 142), (222, 140), 0.08, uk=6), laju=460, catatan="jauh dari kasur")
    kv.tulis("k5.l1", "jauh", 168, 128, cap=13, warna=MERAH, laju=380, jeda_huruf=0.005, catatan="label jauh")
    # 2. batas waktu
    kv.tulis("k5.n2", "2", 34, 264, cap=20, warna=MERAH, laju=300, at=W.kata(7, "dua"), catatan="nomor 2")
    kv.gambar("k5.timer", jam((84, 256), 15, r, (-90, -20)) + [garis((80, 237), (88, 237), 0)], laju=360,
              catatan="timer")
    kv.tulis("k5.l2", "batas waktu", 112, 262, cap=14, laju=420, jeda_huruf=0.005, at=W.kata(7, "batas") - 0.2,
             catatan="label batas waktu")
    # 3. lagi scroll -> berhenti -> tarik napas
    kv.tulis("k5.n3", "3", 34, 372, cap=20, warna=MERAH, laju=300, at=W.kata(7, "tiga"), catatan="nomor 3")
    kv.gambar("k5.hp3", [kotak(64, 342, 84, 378, r=3, rng=r)] + panah((74, 372), (74, 350), 0, uk=4),
              laju=360, at=W.kata(7, "sadar") - 0.1, catatan="lagi scroll")
    okt = np.array([(124 + 15 * math.cos(math.radians(22.5 + 45 * i)), 362 + 15 * math.sin(math.radians(22.5 + 45 * i)))
                    for i in range(9)])
    kv.gambar("k5.stop", [okt], warna=MERAH, laju=320, at=W.kata(7, "berhenti") - 0.2, catatan="tanda berhenti")
    kv.gambar("k5.stop", [garis((116, 362), (132, 362), 0)], warna=MERAH, laju=220, catatan="palang")
    sfx.append((kv.t - 0.05, "tick_001", 0.8))
    kv.tulis("k5.l3", "tarik napas", 152, 370, cap=14, laju=420, jeda_huruf=0.005,
             at=W.kata(7, "tarik") - 0.2, catatan="label tarik napas")
    kv.gambar("k5.napas", [spline([(156, 384), (172, 378), (188, 384), (204, 378), (220, 384)], 8)], laju=240,
              catatan="hembusan napas")
    sfx.append((kv.t - 0.05, "pluck_001", 0.4))

    # ============ Kanvas 6 — kamu yang pegang HP, bukan HP yang pegang kamu
    kv = F.kanvas_baru("k6_pegang", W.mulai(8))
    r = kv.rng
    kepala, leher = orang((112, 112), 22, r, "senyum")
    kv.gambar("k6.kamu", kepala, at=W.mulai(8) + 0.02, laju=360, catatan="kamu, tenang")
    bahu = (leher[0], leher[1] + 15)
    pg = (leher[0], leher[1] + 72)
    kv.gambar("k6.kamu", [garis(leher, pg, 0.02), garis(pg, (pg[0] - 20, pg[1] + 50), 0.03),
                          garis(pg, (pg[0] + 20, pg[1] + 50), -0.03),
                          garis(bahu, (bahu[0] - 22, bahu[1] + 44), 0.08)], laju=460, catatan="badan")
    tg = (bahu[0] + 38, bahu[1] + 14)
    kv.gambar("k6.kamu", [spline([bahu, (bahu[0] + 18, bahu[1] + 24), tg], 10)], laju=380,
              catatan="tangan memegang HP")
    kv.gambar("k6.hp_kecil", [kotak(tg[0] - 3, tg[1] - 26, tg[0] + 15, tg[1] + 4, r=3, rng=r)], laju=360,
              catatan="HP kecil di tangan")
    kv.gambar("k6.ok", centang((236, 140), 15), warna=MERAH, laju=300, at=W.kata(8, "HP") + 0.1,
              catatan="benar: kamu yang pegang")
    sfx.append((kv.t - 0.05, "pluck_001", 0.45))
    # bawah: HP raksasa menggenggam orang kecil
    kv.gambar("k6.hp_besar", hp(168, 262, 248, 410, r, layar=False), at=W.kata(8, "bukan") - 0.05, laju=600,
              mx=0.6, catatan="HP besar")
    kv.gambar("k6.hp_besar", [spline([(168, 330), (140, 338), (118, 330)], 8),
                              elips((112, 322), 9, 11, rng=r, mulai=40)], laju=420,
              catatan="lengan HP menggenggam")
    kv.gambar("k6.kamu_kecil", [elips((112, 300), 7, rng=r), garis((112, 307), (112, 336), 0.02),
                                garis((112, 336), (104, 354), 0.02), garis((112, 336), (120, 354), -0.02)],
              laju=380, catatan="kamu kecil tergenggam")
    kv.gambar("k6.salah", silang((236, 300), 13), warna=MERAH, laju=300, at=W.kata(8, "kamu", 2) - 0.05,
              catatan="salah: HP yang pegang kamu")
    sfx.append((kv.t - 0.05, "tick_001", 1.0))

    F.tutup()
    return F


# ------------------------------------------------------------------ caption (dipecah per makna)

CAPTION = {
    1: [("Pernah", "jam"), ("eh,", "jam?")],
    2: [("Itu", "lemah."), ("Aplikasinya", "begitu.")],
    3: [("Tiap", "seru,"), ("otak", "dopamin!")],
    4: [("Tapi", "acak."), ("Kadang", "garing.")],
    5: [("Karena", "pasti,"), ("otak", "penasaran"), ("sama", "berikutnya."), ("Persis", "slot!")],
    6: [("Jadi", "seru..."), ("tapi", "seru.")],
    7: [("Cara", "lawannya:"), ("satu,", "kasur."), ("Dua,", "waktu."), ("Tiga,", "scroll..."),
        ("berhenti,", "napas.")],
    8: [("Ingat:", "HP,"), ("bukan", "kamu.")],
}


def _norm(x):
    return x.lower().strip(".,:!?")


def buat_caption(tl, durasi, peta=None):
    """peta: {id bagian: [(kata awal, kata akhir), ...]} — potongan caption per makna (bawaan CAPTION)."""
    peta = peta or CAPTION
    rows = []
    for b in tl["bagian"]:
        kata = b["kata"]
        i = 0
        for a, z in peta[b["id"]]:
            while _norm(kata[i]["teks"]) != _norm(a):
                i += 1
            j = i
            while _norm(kata[j]["teks"]) != _norm(z):
                j += 1
            teks = " ".join(k["teks"] for k in kata[i:j + 1]).replace("...", "...")
            rows.append([kata[i]["t0"] - 0.08, kata[j]["t1"], teks])
            i = j + 1
        if i != len(kata):
            raise ValueError(f"caption bagian {b['id']} tidak mencakup semua kata")
    out = []
    for n, (t0, t1, teks) in enumerate(rows):
        nxt = rows[n + 1][0] if n + 1 < len(rows) else durasi
        akhir = nxt if nxt - t1 < 0.7 else t1 + 0.45
        out.append(Caption(round(max(0.0, t0), 3), round(min(akhir, nxt), 3), teks))
    return out
