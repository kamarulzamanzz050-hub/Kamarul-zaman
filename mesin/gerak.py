"""Keluwesan gerak. Tiap bagian tubuh punya pegas sendiri, jadi tidak ada yang bergerak atau berhenti serentak.

Dari daftar aksi di naskah, Jejak menghitung satu lintasan per pemeran per shot (60 titik per detik):
  target pose -> + gestur tangan & anggukan ikut dialog -> pegas (antisipasi, lewat sedikit, mengendap)
  -> + langkah kaki yang menapak, napas, goyang badan, kedip -> rambut/perut/rok/peci menyusul belakangan
Semua pasti sama tiap kali dihitung, jadi render bisa dibagi ke beberapa proses.
"""
import math
import random

import numpy as np

from .rig import E0, EKSP, PEMERAN, POSE, eksp, gerak_pose, pose

HZ, DT = 60, 1 / 60
DAHULU = .08                    # aksi mulai sedikit lebih awal supaya hentakannya jatuh tepat di waktunya
TEPI = .5                       # lintasan dilebihkan di kedua ujung shot: dipakai transisi dan loop
KP = ("px", "py", "lean", "hrot", "hx", "hy", "lhx", "lhy", "rhx", "rhy", "ls", "rs", "lfx", "lfy", "rfx", "rfy", "hpr", "rot", "toleh")
KA = ("ax", "ay", "ar")         # aksen kepala saat bicara; tangan yang menempel di kepala (HP) ikut
KUNCI = [*KP, *E0, "y", "skala", "hadap", *KA, "tl", "tr"]
IX = {k: i for i, k in enumerate(KUNCI)}

# (frekuensi Hz, redaman, respons). Redaman < 1 = lewat sedikit lalu balik; respons negatif = ancang-ancang dulu.
_P = {**{k: (5, .9, 0) for k in KUNCI},
      "px": (2.8, .5, -.5), "py": (3.0, .5, -.6), "lean": (2.5, .45, -.8), "hrot": (2.9, .42, -.6), "hx": (2.8, .5, -.4), "hy": (3.2, .42, -.5),
      "lhx": (3.0, .55, -.6), "lhy": (3.5, .5, -.5), "rhx": (3.1, .55, -.6), "rhy": (3.4, .5, -.5), "ls": (4, 1, 0), "rs": (4, 1, 0),
      "lfx": (4.5, .8, 0), "lfy": (4.5, .8, 0), "rfx": (4.5, .8, 0), "rfy": (4.5, .8, 0), "hpr": (4, .8, 0), "rot": (2.3, .55, -.4), "toleh": (3.2, .65, -.25),
      "pop": (5.5, .42, 0), "lid": (9, 1, 0), "mw": (6, .6, 0), "mo": (6, .55, 0), "mc": (5, .8, 0), "by": (5, .5, 0), "ba": (5, .7, 0), "lx": (8, .9, 0), "ly": (8, .9, 0),
      "y": (3, .8, 0), "skala": (4, .8, 0), "hadap": (5.5, 1, 0), "ax": (3.6, .45, 0), "ay": (4.2, .4, 0), "ar": (3.4, .45, 0), "tl": (4, 1, 0), "tr": (4, 1, 0)}
_F, _Z, _R = (np.array([_P[k][i] for k in KUNCI], float) for i in range(3))
_R *= 2.2                       # di bawah ini ancang-ancangnya habis dalam satu frame dan tidak terlihat
REBAH = ("rebahan", "rebahan_telepon", "jatuh")
DUDUK = ("duduk", "duduk_hp")


def pegas(X, f, z, r, awal=None):
    """Deretan target (n, m) -> gerak pegas orde dua."""
    k1 = z / (np.pi * f); k2 = 1 / (2 * np.pi * f) ** 2; k3 = r * z / (2 * np.pi * f)
    k2 = np.maximum(k2, np.maximum(DT * DT / 2 + DT * k1 / 2, DT * k1))
    y = np.array(X[0] if awal is None else awal, float); v = np.zeros_like(y); xp = X[0]; Y = np.empty_like(X)
    for i in range(len(X)):
        x = X[i]; y = y + DT * v; v = v + DT * (x + k3 * (x - xp) / DT - y - k1 * v) / k2; xp = x; Y[i] = y
    return Y


def _mulus(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def lama_jalan(kode, jarak, skala, lari=False):
    pj = PEMERAN[kode]["langkah"] * skala * (1.55 if lari else 1); m = max(2, round(abs(jarak) / pj) + 1)
    return m, m * (.155 if lari else .25)


def berjalan(T, ta, dur, x0, x1, m, tinggi):
    """Badan bergerak x0->x1 sambil kaki bergantian menapak. Kaki yang menapak DIAM di tanah (tidak meluncur).
    -> x badan, (dx, dy) kaki kiri, (dx, dy) kaki kanan, fase langkah, takaran jalan 0..1"""
    u = np.clip((T - ta) / dur, 0, 1); a = .18
    s = np.where(u < a, u * u / (2 * a), np.where(u > 1 - a, 1 - a - (1 - u) ** 2 / (2 * a), u - a / 2)) / (1 - a)   # mempercepat, tetap, melambat
    D = x1 - x0; X = x0 + D * s; ell = 1 / m; g = np.minimum(m - 1, np.floor(s * m)).astype(int); v = np.clip(s * m - g, 0, 1)
    tapak = [0.0 if i < 0 else 1.0 if i >= m - 2 else (i + 1.5) * ell for i in range(-2, m)]      # titik tapak ayunan ke-i ada di tapak[i+2]
    tapak = np.array(tapak); mulai = 0 if D > 0 else 1                                              # kaki sisi tujuan melangkah dulu
    kaki = []
    for sisi in (1, 0):                                                                             # 1 = kiri, 0 = kanan
        ayun = (g + mulai) % 2 == sisi
        lalu, tuju = tapak[np.maximum(0, g)], tapak[g + 2]                                          # tapak terakhir kaki ini, tujuan berikutnya
        diam = tapak[g + 1]
        px = np.where(ayun, lalu + (tuju - lalu) * _mulus(v), diam); py = np.where(ayun, -np.sin(np.pi * v) * tinggi, 0)
        kaki.append(np.stack([x0 + D * px - X, py], 1))
    gerak = (u > 0) & (u < 1)
    return X, kaki[0], kaki[1], (g + v) * np.pi + (np.pi if mulai else 0), np.where(gerak, np.minimum(1, np.minimum(u, 1 - u) / .12), 0.0)


def puncak(d, w):
    """Saat suara paling keras di satu kata = suku kata yang ditekan. Di sinilah gestur harus mendarat."""
    kr = d.get("keras") or [1]; a = int((w["mulai"] - d["mulai"]) * 30); q = kr[a:max(a + 1, int((w["akhir"] - d["mulai"]) * 30) + 1)]
    return d["mulai"] + (a + q.index(max(q)) + .5) / 30 if q else w["mulai"]


class Jejak:
    def __init__(self, ep, s, k, nomor=0):
        r = s["_rantai"][k]; self.t0 = s["_t"] - TEPI; n = int((s["_akhir"] - s["_t"] + 2 * TEPI) * HZ) + 2
        T = self.t0 + np.arange(n) / HZ; rng = random.Random(f"{ep.id}{k}{nomor}"); fase = rng.random() * 6
        V = np.array([self._vektor(st, k) for st in r]); I = np.searchsorted([st["t"] - DAHULU for st in r[1:]], T, side="right")
        X = V[I].copy(); hadap = np.sign(X[:, IX["hadap"]]); nama = [r[i]["pose"] for i in I]
        bebas = {h: np.array([f"{h}h" not in POSE[st["pose"]] and st["pose"] not in ("joget",) for st in r])[I] for h in "lr"}
        rebah = np.array([a in REBAH for a in nama]); X0x = r[0]["x"]

        # ---- pose yang geraknya berulang ----
        for i in np.flatnonzero(np.isin(nama, ("jalan", "lari", "joget"))):
            if r[I[i]].get("_jalan") is None:
                q = gerak_pose(nama[i], pose(nama[i], k), T[i])
                for a in ("px", "py", "lean", "hrot", "lhx", "lhy", "rhx", "rhy", "lfx", "lfy", "rfx", "rfy"): X[i, IX[a]] = q[a]

        # ---- berpindah tempat: melangkah, bukan meluncur ----
        XB = np.full(n, float(X0x)); KK = np.zeros((n, 2, 2)); naik = np.zeros(n); arah_jalan = np.zeros(n); x0 = float(X0x)
        for st in r[1:]:
            D = st["x"] - x0; ta = st["t"] - DAHULU
            if not D:
                continue
            if st.get("_jalan"):
                m, dur, lari = st["_jalan"]; sk = st["skala"]
                xb, kl, kr, fs, w = berjalan(T, ta, dur, x0, st["x"], m, (72 if lari else 34) * sk); q = T >= ta
                XB[q] = xb[q]; KK[q, 0] = kl[q] / sk; KK[q, 1] = kr[q] / sk
                naik -= w * np.abs(np.sin(fs)) * (24 if lari else 11); arah_jalan = np.where(w > 0, np.sign(D), arah_jalan)
                X[:, IX["lean"]] += w * hadap * np.sign(D) * (11 if lari else 5); X[:, IX["toleh"]] += w * np.sign(D) * .8
                for h, sg in (("l", -1), ("r", 1)):
                    X[:, IX[h + "hx"]] += bebas[h] * w * np.cos(fs) * (92 if lari else 54); X[:, IX[h + "hy"]] -= bebas[h] * w * ((40 if lari else 6) + 14 * np.abs(np.cos(fs)))
            else:                                                       # geseran kecil / dibawa benda
                q = T >= ta; XB[q] = x0 + D * _mulus((T[q] - ta) / st.get("durasi", .3))
            x0 = st["x"]

        # ---- dialog: gestur, hentakan, siapa melihat siapa ----
        letak = {o: a["x"] for o, a in s.get("aktor", {}).items()}; bicara = np.zeros(n)
        for did, d in ep.w["dialog"].items():
            siapa = ep.dialog[did]["siapa"]
            if d["akhir"] < T[0] or d["mulai"] > T[-1]:
                continue
            if siapa != k:                                              # pendengar menoleh ke yang bicara
                if siapa in letak:
                    q = (T >= d["mulai"] + .06 + .1 * rng.random()) & (T < d["akhir"] + .25); a = np.sign(letak[siapa] - XB) * q * ~rebah
                    polos_ = np.array([EKSP[st["eksp"]].get("lx", 0) == 0 for st in r])[I]
                    X[:, IX["toleh"]] += .62 * a; X[:, IX["lx"]] += .75 * a * hadap * polos_
                    for f in d["frasa"]:                                # sesekali mengangguk
                        if rng.random() < .45: X[(T > f["akhir"] - .06) & (T < f["akhir"] + .08), IX["ay"]] += 11
                continue
            sorot = {_b(z) for q in ep.dialog[did].get("sorot", []) for z in q.split()}; lain = [x for o, x in letak.items() if o != k]
            for i, f in enumerate(d["frasa"]):
                q = (T >= f["mulai"] - .1) & (T < f["akhir"] + .1)
                if not q.any():
                    continue
                g = random.Random(f"{did}{i}{k}"); st = r[I[np.flatnonzero(q)[len(np.flatnonzero(q)) // 2]]]; kuat = float(st.get("gestur", 1)); marah = eksp(st["eksp"])["ba"] > .4
                utama = "r" if (i + g.randrange(2)) % 2 else "l"
                if not bebas[utama][q].any(): utama = "l" if utama == "r" else "r"
                G = g.choice(((92, -58), (112, -34), (70, -92)) if marah else ((106, 14), (90, -34), (116, 46), (54, 34)))
                for h, sg in (("l", -1), ("r", 1)):
                    w = (q & bebas[h] & (arah_jalan == 0) & ~rebah) * min(1, kuat) * (1 if h == utama else .3)
                    X[:, IX[h + "hx"]] += w * (sg * G[0] - X[:, IX[h + "hx"]]); X[:, IX[h + "hy"]] += w * (G[1] - X[:, IX[h + "hy"]])
                bicara[q] = 1; X[q, IX["ar"]] += g.choice((-2.6, 2.6)) * kuat
                if lain:
                    X[:, IX["toleh"]] += q * ~rebah * .3 * np.sign(min(lain, key=lambda x: abs(x - letak[k])) - XB)
                kt = [w for w in d["kata"] if f["mulai"] - .01 <= w["mulai"] < f["akhir"]]
                tekan = [w for w in kt if _b(w["teks"]) in sorot] or [max(kt, key=lambda w: len(w["teks"]))] if kt else []
                hidup = f["mulai"] - .4 > s["_t"] and (i == 0 or f["mulai"] - d["frasa"][i - 1]["akhir"] > .1)
                if hidup:                                               # tarik napas dulu: dada naik, dagu terangkat; paling jelas di awal dialog
                    p = (T >= f["mulai"] - .36) & (T < f["mulai"] - .07) & ~rebah; z = kuat * (1 if i == 0 else .6); X[p, IX["ay"]] -= 9 * z; X[p, IX["py"]] -= 7 * z
                p = q & ~rebah & (arah_jalan == 0); X[p, IX["px"]] += (9 if i % 2 else -9) * kuat; X[p, IX["lean"]] += (-1.1 if i % 2 else 1.1) * kuat      # berat badan pindah tiap frasa
                lalu = -9.0
                for w in tekan[:3]:                                     # ayunan: tangan & kepala naik dulu, lalu jatuh tepat di suku kata yang paling keras
                    tp = puncak(d, w)
                    if tp - lalu < .3: continue
                    lalu = tp; naik_, turun = (T >= tp - .3) & (T < tp - .125), (T >= tp - .125) & (T < tp + .06)
                    X[naik_, IX["ay"]] -= 8 * kuat; X[turun, IX["ay"]] += 17 * kuat; X[turun, IX["lean"]] += 2 * kuat
                    for h in "lr":
                        z = kuat * (1 if h == utama else .55) * (bebas[h] & ~rebah); X[:, IX[h + "hy"]] += z * (turun * 40.0 - naik_ * 34.0)
        X[:, IX["toleh"]] = np.clip(X[:, IX["toleh"]], -1, 1) * hadap

        # ---- mata: lirik kecil, dan 'take' (merem + merunduk sebelum melotot) ----
        tt = T[0]
        while tt < T[-1]:
            b = tt + .5 + rng.random() * 1.3; X[(T >= tt) & (T < b), IX["lx"]] += rng.choice((0, 0, -.28, .28, .16)); tt = b
        SQ = np.zeros(n); hent = np.zeros(n); lompat = np.zeros(n); kedip = np.zeros(n); waktu_kedip = []
        for a, b in zip(r, r[1:]):
            ts = b["t"]; beda = np.abs(V[r.index(b)] - V[r.index(a)]); besar = min(1, (beda[IX["lhx"]:IX["rhy"] + 1].sum() / 420) + beda[IX["lean"]] / 25 + beda[IX["pop"]] * .6)
            if V[r.index(b)][IX["pop"]] - V[r.index(a)][IX["pop"]] > .45:
                q = (T >= ts - .12) & (T < ts - .02); X[q, IX["lid"]] = 1; X[q, IX["ay"]] += 26
            elif besar > .25: waktu_kedip.append(ts - .03)
            hent[max(0, min(n - 1, int((ts - DAHULU - T[0]) * HZ)))] += (.5 + 2.1 * besar) if ts > T[0] else 0
            if b.get("loncat"):
                u = T - ts; h = b["loncat"]; tb = .3 + h / 900
                lompat -= np.where((u > 0) & (u < tb), 4 * h * (u / tb) * (1 - u / tb), 0); SQ += .16 * np.exp(-((u + .05) / .05) ** 2) - .13 * np.exp(-((u - .07) / .06) ** 2)
                hent[max(0, min(n - 1, int((ts + tb - T[0]) * HZ)))] += 3.4

        # ---- simulasi ----
        Y = pegas(X, _F, _Z, _R)
        v = y = 0.0; w0 = 2 * math.pi * 3.3
        for i in range(n):                                              # squash & stretch: satu pegas untuk seluruh badan
            v += hent[i] - (w0 * w0 * y + 2 * .26 * w0 * v) * DT; y += v * DT; SQ[i] += y
        SQ = np.clip(SQ, -.15, .19)

        # ---- hidup saat diam ----
        tenang = np.where(rebah, .35, 1.0) * np.where(np.isin(nama, ("joget", "gemetar")), .3, 1)
        def ayun(a, f1, f2, geser): return tenang * a * (.65 * np.sin(T * f1 + fase + geser) + .35 * np.sin(T * f2 + fase * 1.7 + geser))
        Y[:, IX["px"]] += ayun(7, 1.25, 2.1, 0); Y[:, IX["lean"]] += ayun(1.5, 1.25, 2.3, .5); Y[:, IX["py"]] += naik
        ex, ey, er = ayun(3, 1.6, 2.7, 1), ayun(3.5, 2.6, 1.7, .4), ayun(2.4, 1.15, 2.4, 1.9)
        Y[:, IX["toleh"]] += ayun(.13, .8, 1.7, 2)
        ex, ey, er = ex + Y[:, IX["ax"]], ey + Y[:, IX["ay"]], er + Y[:, IX["ar"]]
        Y[:, IX["hx"]] += ex; Y[:, IX["hy"]] += ey; Y[:, IX["hrot"]] += er
        jari = PEMERAN[k]["kepala"][1] * .9
        for h, tm, sg in (("l", "tl", -1), ("r", "tr", 1)):             # tangan di telinga/muka ikut kepala; tangan lain mengayun sendiri
            m = np.clip(Y[:, IX[tm]], 0, 1)
            Y[:, IX[h + "hx"]] += m * (ex + np.radians(er) * jari) + (1 - m) * ayun(6, 1.7, 2.9, sg); Y[:, IX[h + "hy"]] += m * (ey + sg * np.radians(er) * jari) + (1 - m) * ayun(6, 2.6, 1.9, 2 + sg)
        g = np.array([a == "gemetar" for a in nama]); Y[g, IX["px"]] += 5 * np.sin(T[g] * 70); Y[g, IX["hx"]] += 4 * np.sin(T[g] * 83)
        for j, h in enumerate("lr"):
            Y[:, IX[h + "fx"]] += KK[:, j, 0] * hadap; Y[:, IX[h + "fy"]] += KK[:, j, 1] + lompat
        Y[:, IX["py"]] += lompat

        # ---- ikutan: rambut, sanggul, peci, perut, rok menyusul gerak badan ----
        P = PEMERAN[k]; H = P["pinggul"] - P["leher"]; ln = np.sin(np.radians(Y[:, IX["lean"]] + Y[:, IX["rot"]])); sk = Y[:, IX["skala"]]
        bx = XB / sk + hadap * (Y[:, IX["px"]] + ln * H * .4); by = Y[:, IX["y"]] / sk + Y[:, IX["py"]] + SQ * H * .5
        kx = XB / sk + hadap * (Y[:, IX["px"]] + ln * H + Y[:, IX["hx"]] + np.radians(Y[:, IX["hrot"]]) * jari * 1.4); ky = by + Y[:, IX["hy"]] + SQ * H * .7
        B = np.stack([kx, ky, bx, by], 1); K = pegas(B, np.array([2.5, 3.1, 2.7, 3.3]), np.array([.2, .24, .2, .22]), 0.0) - B
        K[:, 0] *= hadap; K[:, 2] *= hadap; self.K = np.clip(K, [-46, -34, -34, -26], [46, 34, 34, 26])
        for h, tm in (("l", "tl"), ("r", "tr")):
            m = 1 - np.clip(Y[:, IX[tm]], 0, 1); Y[:, IX[h + "hx"]] += m * self.K[:, 2] * .55; Y[:, IX[h + "hy"]] += m * self.K[:, 3] * .5

        # ---- kedip: jaraknya acak, kadang dobel ----
        tt = T[0] + .3 + rng.random() * 1.6
        while tt < T[-1]:
            waktu_kedip.append(tt); waktu_kedip += [tt + .24] if rng.random() < .2 else []; tt += 1.5 + rng.random() * 2.2
        diam = [-.2] if s["_no"] == 0 else []; diam += [e["_t"] for e in s.get("efek", []) if e["nama"] == "beku"]      # frame pertama dan pose beku: mata harus terbuka
        for tb in (q for q in waktu_kedip if all(abs(q - z) > .45 for z in diam)):
            u = T - tb; kedip = np.maximum(kedip, np.clip(np.where(u < 0, 1 + u / .06, 1.25 - u / .1), 0, 1))
        self.kedip = np.where(Y[:, IX["pop"]] > .85, 0, kedip)
        for a, lo, hi in (("lid", 0, 1), ("pop", 0, 1.35), ("mo", 0, 1.5), ("pup", .2, 1.2), ("mw", .3, 1.6), ("keringat", 0, 1), ("tangis", 0, 1), ("urat", 0, 1), ("pipi", 0, 1), ("biru", 0, 1), ("lx", -1, 1)):
            Y[:, IX[a]] = np.clip(Y[:, IX[a]], lo, hi)
        L = np.stack([XB / sk * hadap + Y[:, IX["px"]] + Y[:, IX["lhx"]], Y[:, IX["py"]] + Y[:, IX["lhy"]], XB / sk * hadap + Y[:, IX["px"]] + Y[:, IX["rhx"]], Y[:, IX["py"]] + Y[:, IX["rhy"]]], 1)
        self.V = np.zeros_like(L); self.V[2:] = L[2:] - L[:-2]; self.V[2:][hadap[2:] != hadap[:-2]] = 0      # laju tangan per frame video: dipakai untuk bentuk memanjang saat sangat cepat
        self.Y, self.X, self.SQ, self.n, self.T = Y, XB, SQ, n, T

    @staticmethod
    def _vektor(st, k):
        q = {**pose(st["pose"], k), **eksp(st["eksp"]), "y": st["y"], "skala": st["skala"], "hadap": st["hadap"], "toleh": st.get("toleh", 0), "ax": 0, "ay": 0, "ar": 0}
        if st.get("pegang") == "toa" and not st["pose"].startswith("toa"): q["hpr"] = 78      # toa diturunkan menghadap tanah
        for h in "lr": q["t" + h] = 1.0 if POSE[st["pose"]].get(h + "h", " ")[0] == "k" else 0.0
        return [float(q[a]) for a in KUNCI]

    def pada(self, t):
        u = min(self.n - 1.001, max(0, (t - self.t0) * HZ)); i = int(u); f = u - i
        L = lambda A: A[i] * (1 - f) + A[i + 1] * f
        y = L(self.Y); K = L(self.K); d = {a: float(y[j]) for a, j in IX.items()}
        return {"p": d, "e": d, "x": float(L(self.X)), "y": d["y"], "skala": d["skala"], "hadap": d["hadap"], "sq": float(L(self.SQ)), "kedip": float(L(self.kedip)),
                "ik": {"kx": float(K[0]), "ky": float(K[1]), "bx": float(K[2]), "by": float(K[3]), "laju": L(self.V).tolist()}}


def _b(k):
    return k.strip(".,!?…\"'()").lower()
