"""Lip-sync bahasa Indonesia: huruf yang terdengar -> bentuk mulut A-H/X -> gerak mulut yang mulus.

Set bentuk (A-H, X) dan aturan waktunya diadaptasi dari Rhubarb Lip Sync (Daniel S. Wolf, MIT; lihat docs/SUMBER_GITHUB.md),
ditulis ulang untuk ejaan Indonesia dan digambar sebagai angka yang bisa dicampur, bukan sembilan gambar diam:
  - konsonan bibir (p b m) menutup SEBELUM vokalnya, dan penutupannya selalu cukup lama untuk tertangkap frame 30 fps
  - konsonan lain ikut bentuk tetangganya; vokal sudah mulai dibentuk sebelum bunyinya
  - tidak ada bentuk di bawah 2 frame (bergetar); mulut membuka cepat dan menutup lebih pelan
  - jeda pendek: mulut mengendur, bukan menutup; jeda panjang: menutup
"""
import re

import numpy as np

HZ = 120
MIN = .067                          # lama minimum satu bentuk: 2 frame
DULU = .03                          # gambar mendahului suara 1 frame
#         buka  lebar gigi rapat bulat lidah gigit tekan
BENTUK = {
    "X": (0.00, 1.00, 0, 0, 0, 0, 0, 0),        # diam: ikut lengkung ekspresi
    "A": (0.00, 0.84, 0, 0, 0, 0, 0, 1),        # p b m: bibir merapat
    "B": (0.27, 1.16, 1, 1, 0, 0, 0, 0),        # i, s, c, j, t: gigi rapat
    "C": (0.52, 1.08, 1, 0, 0, 0, 0, 0),        # e, a pendek
    "D": (0.92, 1.00, 1, 0, 0, 0, 0, 0),        # a
    "E": (0.66, 0.74, 0, 0, .7, 0, 0, 0),      # o
    "F": (0.34, 0.50, 0, 0, 1, 0, 0, 0),        # u, w: mengerucut
    "G": (0.20, 0.96, 1, 0, 0, 0, 1, 0),        # f v: gigi atas di bibir bawah
    "H": (0.50, 1.00, 1, 0, 0, 1, 0, 0)}        # l panjang: lidah naik
KENDUR = dict(zip("ABCDEFGHX", "ABBCCBXBX"))
DEKAT = {"A": "AXGBCHEDF", "B": "BGAXCHEDF", "C": "CHBGDAXEF", "D": "DCHBGAXEF", "E": "ECHBGAXDF", "F": "FBGAXCHED", "G": "GABCHXEDF", "H": "HCBGDAXEF", "X": "XAGBCHEDF"}
EJA = dict(zip("abcdefghijklmnopqrstuvwxyz", "a be ce de e ef ge ha i je ka el em en o pe ki er es te u ve we eks ye zet".split()))
ANGKA = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()
SINGKATAN = {"otw", "wa", "ig", "atm", "ac", "ktp", "umkm", "gps"}
VOKAL = "aiueoéè"


def eja(kata):
    """Kata seperti yang DIUCAPKAN: 'RT' -> 'erte', '5' -> 'lima'. -> [(huruf ucapan, nomor huruf asalnya di kata)]"""
    polos = "".join(c for c in kata.lower() if c.isalnum()); singkatan = len(polos) > 1 and (polos in SINGKATAN or not re.search(f"[{VOKAL}0-9]", polos))
    return [(q, i) for i, c in enumerate(polos) for q in (ANGKA[int(c)] if c in "0123456789" else EJA.get(c, c) if singkatan else c)]


def bunyi(d):
    """Dialog dari waktu.json -> [(bunyi, mulai, akhir, kata kunci?)]. Waktu per huruf ('h') dipakai kalau ada; kalau tidak, dibagi menurut lazimnya panjang bunyi."""
    out = []
    for kt in d["kata"]:
        asal = [c for c in kt["teks"] if c.isalnum()]; E = eja(kt["teks"]); a, b = kt["mulai"], kt["akhir"]
        if not E:
            continue
        if len(kt.get("h", ())) == len(asal):
            hw = [*kt["h"], b]; mulai = [hw[i] for i in range(len(asal))]; akhir = [max(hw[i] + .01, hw[i + 1]) for i in range(len(asal))]
            sama = {i: [n for n, (_, j) in enumerate(E) if j == i] for _, i in E}
            T = [(mulai[i] + (akhir[i] - mulai[i]) * sama[i].index(n) / len(sama[i]), mulai[i] + (akhir[i] - mulai[i]) * (sama[i].index(n) + 1) / len(sama[i])) for n, (_, i) in enumerate(E)]
        else:
            bb = np.array([(1.7 if c in VOKAL else 1.0) * (1.35 if n >= len(E) - 2 and c in VOKAL else 1) for n, (c, _) in enumerate(E)]); x = a + (b - a) * np.concatenate([[0], np.cumsum(bb) / bb.sum()]); T = list(zip(x, x[1:]))
        s = "".join(c for c, _ in E); n = 0
        while n < len(s):
            dua = s[n:n + 2]; m = 2 if dua in ("ng", "ny", "sy", "kh") else 1; f = dua if m == 2 else s[n]
            if f == "e":                                       # pepet (e lemah) atau taling (e terang)? ejaan tidak menandai, jadi dari letaknya
                f = "é" if n == len(s) - 1 or (n == len(s) - 2 and s[-1] in "hkr") or len(E) != len(asal) else "e"
            out.append((f, T[n][0], T[n + m - 1][1])); n += m
    return out


def aturan(f, lama):
    """Bentuk yang boleh dipakai satu bunyi. Lebih dari satu = ikut tetangganya."""
    if f == "a": return "D"
    if f in "éè": return "C"
    if f == "l": return "H" if lama >= .09 else "BEFH"
    return {"i": "B", "u": "F", "o": "E", "e": "BC", "p": "A", "b": "A", "m": "A", "f": "G", "v": "G", "w": "F", "n": "BCFH", "ng": "BCEF", "ny": "BC", "t": "BF", "d": "BF",
            "s": "BF", "z": "BF", "c": "BF", "j": "BF", "sy": "BF", "r": "BEF", "y": "BCF", "k": "BCEFH", "g": "BCEFH", "kh": "BCEFH", "q": "BCEFH", "x": "B"}.get(f, "BCDEFGH")


def _terdekat(dari, boleh):
    return next(b for b in DEKAT[dari] if b in boleh)


def bentuk(d):
    """-> [[bentuk, mulai, akhir]] tanpa celah, dari awal sampai akhir dialog"""
    B = bunyi(d); kr = d.get("keras") or []; vokal = "a"; R = []                                       # [boleh, mulai, akhir, vokal tunggal?]
    for f, a, b in B:
        if f in "pb": a, b = a - .03, a + .045                  # rapat tepat sebelum letupannya
        elif f == "m": a -= .01
        a = max(a, R[-1][1] + .02) if R else a
        if R and a < R[-1][2]: R[-1][2] = a
        elif R and a - R[-1][2] > .001: R.append(["X", R[-1][2], a, False])
        k = aturan(f, b - a)
        if len(k) > 1 and b - a > .14:                         # konsonan panjang (..ng, ..h): mulut mengendur, tidak membeku; ujung teriakan ("HILAAANG") tetap terbuka
            x = kr[int(max(0, a + .07 - d["mulai"]) * 30):max(1, int((b - d["mulai"]) * 30))]
            R.append([k, a, a + .07, False]); a += .07; k = "C" if x and sum(x) / len(x) > .3 and vokal in "aoéè" else "BC"
        if f in VOKAL: vokal = f
        R.append([k, a, max(b, a + .01), f in VOKAL and len(k) == 1])
    if not R:
        return [["X", d["mulai"], d["akhir"]]]
    # maju: pilih bentuk yang paling dekat dengan bentuk sebelumnya yang sudah mengendur; mundur: vokal mulai dibentuk lebih dulu
    S, acuan, batas = [], "X", -1.0
    for i, (boleh, a, b, tunggal) in enumerate(R):
        S.append(_terdekat(acuan, boleh)); acuan = KENDUR[S[-1]]
        if tunggal:
            acuan = r = S[-1]
            for j in range(i - 1, -1, -1):
                if R[j][1] <= batas or a - R[j][1] > .2 or R[j][0] == "X": break
                S[j] = _terdekat(r, R[j][0])
                if S[j] != r: break
            batas = a
    G = []                                                     # [bentuk, mulai, akhir, tingkat]: 2 bibir menutup, 1 vokal, 0 ikut tetangga
    for i, (k, (boleh, a, b, tunggal)) in enumerate(zip(S, R)):
        t = 2 if boleh in ("A", "G") else int(tunggal)
        if k == "X" and G:                                     # jeda di dalam dialog: pendek = tahan, sedang = mengendur, panjang = menutup
            j = b - a; lalu = G[-1][0]; k = "X" if j > .35 else "B" if lalu in "AG" else lalu if j < .12 else KENDUR[lalu]
        if G and G[-1][0] == k: G[-1][2] = b; G[-1][3] = max(t, G[-1][3])
        else: G.append([k, a, b, t])
    for t, cukup in ((1, .09), (2, MIN + .008)):               # vokal dan penutupan bibir harus sempat terlihat: ambil waktu dari tetangganya
        for i, q in enumerate(G):
            kurang = cukup - (q[2] - q[1])
            for n, sisi in ((i + 1, 1), (i - 1, 0)):
                if q[3] == t and kurang > 0 and 0 <= n < len(G) and G[n][3] <= t:
                    g = G[n]; x = min(kurang, max(0, g[2] - g[1] - (MIN if g[3] == t else .0))); kurang -= x
                    if sisi: q[2] += x; g[1] += x
                    else: q[1] -= x; g[2] -= x
    while len(G) > 1:                                          # sisa yang terlalu singkat dilebur, mulai dari yang paling tidak penting
        c = [(q[3], q[2] - q[1], i) for i, q in enumerate(G) if q[3] < 2 and q[2] - q[1] < MIN - .001]
        if not c: break
        i = min(c)[2]; q = G[i]; tt = [G[n] for n in (i - 1, i + 1) if 0 <= n < len(G)]
        g = min([g for g in tt if g[3] < 2] or tt, key=lambda g: (DEKAT[q[0]].index(g[0]), g[2] - g[1]))
        if q[0] == "D" and g[0] in "CH": g[0] = "D"            # C dan D mirip, D lebih menarik
        if g[1] < q[1]: g[2] = q[2]
        else: g[1] = q[1]
        G.pop(i); n = 1
        while n < len(G):
            if G[n][0] == G[n - 1][0]: G[n - 1][2] = G[n][2]; G[n - 1][3] = max(G[n - 1][3], G[n][3]); G.pop(n)
            else: n += 1
    return [q[:3] for q in G]


def lintasan(d, sorot=()):
    """-> (waktu awal, array [n, 10]): 8 angka bentuk + 'aktif' (0 diam .. 1 bicara) + 'nyaring' (keras suara 0..1.2), HZ titik per detik"""
    G = bentuk(d); t0 = d["mulai"] - .25; n = int((d["akhir"] - t0 + .45) * HZ) + 1; T = t0 + np.arange(n) / HZ
    G = [["X", t0, G[0][1]], *G, [KENDUR[G[-1][0]], d["akhir"], d["akhir"] + .1], ["X", d["akhir"] + .1, T[-1] + 1]]
    kr = np.array(d.get("keras") or [.9], float); u = (T - d["mulai"]) * 30
    nyaring = np.interp(u, np.arange(len(kr)) + .5, kr, left=0, right=0) if len(kr) > 1 else np.where((T >= d["mulai"]) & (T <= d["akhir"]), .9, 0)
    g = np.exp(-(np.arange(-6, 7) / 3.2) ** 2); halus = np.convolve(nyaring, g / g.sum(), "same"); kuat = np.clip(.42 + .66 * halus, .42, 1.14)
    for kt in d["kata"]:                                       # kata kunci diucapkan dengan mulut lebih lebar
        if kt["teks"].strip(".,!?…\"'()").lower() in sorot: kuat[(T >= kt["mulai"]) & (T < kt["akhir"])] *= 1.12
    V = np.array(BENTUK["X"], float)[None].repeat(n, 0)
    for i in range(1, len(G)):
        k, a, b = G[i]; w0, w1 = BENTUK[G[i - 1][0]], np.array(BENTUK[k], float); m = min(b - a, G[i - 1][2] - G[i - 1][1])
        lama = min(.04 if w1[0] > w0[0] or k in "AG" else .085, max(.02, m * .8))      # membuka: cepat; menutup santai: lebih pelan
        s = np.clip((T - (a - lama * (.3 if G[i - 1][0] in "AG" else .75))) / lama, 0, 1)      # bibir baru lepas setelah letupannya
        s = s[:, None]; s = s * s * (3 - 2 * s); V = V * (1 - s) + w1 * s
    V[:, 0] *= np.where(V[:, 7] + V[:, 6] > .5, 1, kuat)
    aktif = np.clip(np.minimum((T - d["mulai"] + .1) / .08, (d["akhir"] + .2 - T) / .12), 0, 1)
    return t0, np.column_stack([V, aktif, halus])


DIAM = (0.0, 1.0, 0, 0, 0, 0, 0, 0, 0.0, 0.0)


def pada(jejak, t):
    """Bentuk mulut di waktu t (sudah mendahului suara 1 frame)."""
    t0, V = jejak; u = (t + DULU - t0) * HZ
    if not 0 <= u < len(V) - 1:
        return DIAM
    i = int(u); f = u - i; return tuple((V[i] * (1 - f) + V[i + 1] * f).tolist())


def terlihat(e, b):
    """(bukaan, lebar) yang benar-benar tergambar. Saat bicara, ekspresi hanya memperbesar bukaan; tidak boleh menahan mulut tetap menganga."""
    a = b[8]; return e["mo"] * (1 - a) + b[0] * (1 + .28 * min(1.2, e["mo"])) * a, b[1]
