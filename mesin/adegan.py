"""Membaca naskah.json + waktu.json, lalu menggambar frame ke-t.

Semua waktu di naskah ditulis sebagai angka detik ATAU jangkar ke dialog, sehingga kalau suara diganti,
animasinya ikut bergeser sendiri:
  "@d1:hilang" saat kata itu diucapkan   "@d1" awal dialog d1   "@d1.akhir" akhirnya   "@d2.2" frasa ke-2 dialog d2   "@d2.2.akhir"   "@suara" akhir suara terakhir
  boleh ditambah/dikurangi detik: "@d3-0.15", "@d1.akhir+0.4"
"""
import json
import math
import re
from pathlib import Path

import skia

from . import FPS, H, W
from .gerak import DUDUK, REBAH, Jejak, lama_jalan
from .latar import DEPAN, LATAR
from .properti import PEGANG, PROP
from .rig import PEMERAN, eksp, gambar, garis, isi, jalur, pose
from .teks import font, subtitle

AKAR = Path(__file__).resolve().parent.parent
Y_HANDLE, Y_SUB = 262, 392          # garis dasar watermark, tengah baris pertama subtitle
TRANSISI = {"potong": 0, "geser": .3, "lingkar": .5, "tembus": .28}      # nama: lamanya (detik)
VOKAL = {"a": (.85, 1.0), "i": (.32, 1.25), "e": (.5, 1.15), "u": (.38, .55), "o": (.72, .7)}


def muat_brand():
    return json.loads((AKAR / "mesin/brand.json").read_text())


def pelan(u):
    u = min(1, max(0, u)); return 1 - (1 - u) ** 3


def halus(u):
    """Pelan di awal dan akhir: untuk kamera dan transisi."""
    u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)


def pegas_keluar(u):
    u = min(1, max(0, u)); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2


class Episode:
    def __init__(self, eid, akar=None):
        self.id = eid
        self.dir = Path(akar or AKAR / "episode") / eid
        self.n = json.loads((self.dir / "naskah.json").read_text())
        fw = self.dir / "waktu.json"
        if not fw.exists():
            raise SystemExit(f"{fw} belum ada. Jalankan dulu: python3 -m mesin suara {eid}  (atau transkrip {eid} FILE)")
        self.w = json.loads(fw.read_text())
        self.brand = muat_brand()
        self.dialog = {d["id"]: d for d in self.n["dialog"]}
        self.akhir_suara = max([v["akhir"] for v in self.w["dialog"].values()] or [0])
        self.durasi = round(self.waktu(self.n.get("durasi", "@suara+1.2")) * FPS) / FPS
        self.jml = round(self.durasi * FPS)
        self.loop = self.n.get("loop", {"mode": "geser", "durasi": .3})
        self._siap()

    # ---- waktu ----
    def waktu(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        m = re.fullmatch(r"\s*@?([a-zA-Z]\w*)?(?::(\w+))?(?:\.(\d+))?(\.akhir)?\s*([+-]\s*[\d.]+)?\s*", str(x))
        if not m:
            try:
                return float(x)
            except ValueError:
                raise ValueError(f"waktu '{x}' tidak dimengerti (contoh benar: 1.5, '@d1', '@d2.2.akhir+0.3')")
        nama, kt, fr, ak, geser = m.groups(); g = float(geser.replace(" ", "")) if geser else 0
        if nama == "suara":
            return self.akhir_suara + g
        if nama not in self.w["dialog"]:
            raise ValueError(f"waktu '{x}': dialog '{nama}' tidak ada di waktu.json")
        d = self.w["dialog"][nama]
        if kt:
            d = next((k for k in d["kata"] if re.sub(r"\W", "", k["teks"]).lower() == kt.lower()), None)
            if d is None:
                raise ValueError(f"waktu '{x}': kata '{kt}' tidak ada di dialog {nama}")
        elif fr:
            if int(fr) > len(d["frasa"]):
                raise ValueError(f"waktu '{x}': dialog {nama} hanya punya {len(d['frasa'])} frasa")
            d = d["frasa"][int(fr) - 1]
        return d["akhir" if ak else "mulai"] + g

    def _siap(self):
        self.shot = []
        for s in self.n["shot"]:
            s = json.loads(json.dumps(s)); s["_t"] = self.waktu(s["mulai"])
            if s["latar"]["nama"] not in LATAR:
                raise KeyError(f"latar '{s['latar']['nama']}' tidak ada. Pilihan: {', '.join(LATAR)}")
            for k in [*s.get("aktor", {}), *[a["siapa"] for a in s.get("aksi", [])]]:
                if k not in PEMERAN:
                    raise KeyError(f"pemeran '{k}' tidak ada. Pilihan: {', '.join(PEMERAN)}")
                if k not in s.get("aktor", {}):
                    raise KeyError(f"shot {s['mulai']}: ada aksi untuk '{k}', tapi dia tidak ada di 'aktor' shot itu")
            for a in s.get("aksi", []) + s.get("efek", []) + s.get("kamera_aksi", []):
                a["_t"] = self.waktu(a["t"])
            for k in ("aksi", "kamera_aksi"):
                s[k] = sorted(s.get(k, []), key=lambda a: a["_t"])
            for p in s.get("properti", []):
                if p["nama"] not in PROP:
                    raise KeyError(f"properti '{p['nama']}' tidak ada. Pilihan: {', '.join(PROP)}")
                p["_a"] = self.waktu(p["mulai"]) if "mulai" in p else -1e9
                p["_b"] = self.waktu(p["sampai"]) if "sampai" in p else 1e9
            self.shot.append(s)
        self.shot.sort(key=lambda s: s["_t"])
        self.shot[0]["_t"] = min(0, self.shot[0]["_t"])
        for i, s in enumerate(self.shot):
            s["_akhir"] = self.shot[i + 1]["_t"] if i + 1 < len(self.shot) else self.durasi
            s["_rantai"] = {k: self._rantai(s, k) for k in s.get("aktor", {})}; s["_jejak"] = {}; s["_no"] = i
            # transisi masuk: pindah lokasi = "geser" (arah berbalik kalau kembali ke lokasi sebelumnya), lokasi sama = "potong"
            tr = s.get("masuk") or ("potong" if i == 0 or s["latar"]["nama"] == self.shot[i - 1]["latar"]["nama"] else "geser")
            tr = {"nama": tr} if isinstance(tr, str) else dict(tr)
            if tr["nama"] not in TRANSISI:
                raise KeyError(f"transisi '{tr['nama']}' tidak ada. Pilihan: {', '.join(TRANSISI)}")
            kembali = i > 1 and s["latar"]["nama"] == self.shot[i - 2]["latar"]["nama"] and self.shot[i - 1]["_masuk"].get("arah", 1) == 1
            tr.setdefault("arah", -1 if kembali else 1); tr.setdefault("durasi", TRANSISI[tr["nama"]] if i else 0); s["_masuk"] = tr
        # subtitle: satu frasa tampil sampai frasa berikutnya, paling lama 0.45 dtk sesudah selesai diucapkan, dan tidak terbawa ke shot orang lain
        fr = [(f["mulai"], f["akhir"], f["teks"], did) for did, d in self.w["dialog"].items() for f in d["frasa"]]
        fr.sort()
        self.frasa = [(a, min(b + .45, fr[i + 1][0] if i + 1 < len(fr) else b + .45), tx, d) for i, (a, b, tx, d) in enumerate(fr)]
        self.frasa = [(a, min([b] + [s["_t"] for s in self.shot if q[1] - .1 < s["_t"] < b]), tx, d) for (a, b, tx, d), q in zip(self.frasa, fr)]
        if self.frasa and self.frasa[0][0] < .35:          # teks hook sudah terbaca dari frame pertama
            self.frasa[0] = (-1.0, *self.frasa[0][1:])

    def _rantai(self, s, k):
        a = s["aktor"][k]
        st = {"t": -1e9, "pose": a.get("pose", "diam"), "eksp": a.get("eksp", "netral"), "x": a["x"], "y": a["y"], "toleh": a.get("toleh", 0),
              "hadap": a.get("hadap", 1), "pegang": a.get("pegang"), "skala": a.get("skala", 1.25), "gestur": a.get("gestur", 1)}
        r = [st]; bebas = 0.0
        for ak in s["aksi"]:
            if ak["siapa"] != k:
                continue
            lalu = st; st = {**{q: v for q, v in st.items() if q not in ("durasi", "loncat", "_jalan")}, **{q: v for q, v in ak.items() if q not in ("siapa", "t", "_t", "geser")}, "t": ak["_t"]}
            if abs(st["x"] - lalu["x"]) > 30 and not ak.get("geser") and st["pose"] not in REBAH + DUDUK:   # pindah tempat selalu melangkah
                m, d = lama_jalan(k, st["x"] - lalu["x"], st["skala"], st["pose"] == "lari")
                st["_jalan"] = (m, float(ak.get("durasi", d)), st["pose"] == "lari"); st["durasi"] = st["_jalan"][1]
                if st["t"] < bebas - .1:
                    raise ValueError(f"{k}: disuruh pindah lagi di {st['t']:.2f} dtk padahal langkah sebelumnya baru selesai {bebas:.2f} dtk")
                bebas = st["t"] + st["_jalan"][1]
            r.append(st)
            if st.get("_jalan") and st["pose"] in ("jalan", "lari"):                                        # sampai tujuan: berdiri biasa
                r.append({**{q: v for q, v in st.items() if q not in ("_jalan", "durasi", "loncat")}, "pose": ak.get("lalu", "diam"), "t": bebas - .1})
        r.sort(key=lambda q: q["t"])
        for st in r:                                       # salah ketik ketahuan sekarang, bukan di tengah render
            pose(st["pose"], k); eksp(st["eksp"])
            if st["pegang"] and st["pegang"] not in PEGANG:
                raise KeyError(f"pegang '{st['pegang']}' tidak ada. Pilihan: {', '.join(PEGANG)}")
        return r

    # ---- mulut ----
    def bicara(self, siapa, t):
        """(bukaan, lebar) mulut: bentuk dari huruf yang diucapkan, besarnya dari keras suara aslinya. Mendahului suara 30 md."""
        b = l = 0.0
        for dt, w in ((-.005, .25), (.03, .5), (.065, .25)):
            x, y = self._huruf(siapa, t + dt); b += x * w; l += y * w
        return b, l

    def _huruf(self, siapa, t):
        for did, d in self.w["dialog"].items():
            if self.dialog[did]["siapa"] != siapa or not d["mulai"] <= t <= d["akhir"]:
                continue
            kr = d.get("keras"); kuat = .3 + .8 * kr[min(len(kr) - 1, int((t - d["mulai"]) * 30))] if kr else 1.0
            for i, kt in enumerate(d["kata"]):
                if kt["mulai"] <= t < kt["akhir"]:
                    h = re.sub(r"[^a-z]", "", kt["teks"].lower()) or "a"
                    j = min(len(h) - 1, int((t - kt["mulai"]) / max(.01, kt["akhir"] - kt["mulai"]) * len(h)))
                    if h[j] in VOKAL:
                        return VOKAL[h[j]][0] * kuat, VOKAL[h[j]][1]
                    return (0.0, .9) if h[j] in "mbp" else (.22 * kuat, 1.0)
                if kt["akhir"] <= t < (d["kata"][i + 1]["mulai"] if i + 1 < len(d["kata"]) else 0) < kt["akhir"] + .12:
                    return .14, 1.0                        # sela pendek antar kata: tidak menutup penuh
        return 0.0, 1.0

    # ---- keadaan pemeran ----
    def _keadaan(self, s, k, t):
        if k not in s["_jejak"]:                           # dihitung sekali per shot, saat pertama dibutuhkan
            s["_jejak"][k] = Jejak(self, s, k, s["_no"])
        return next(st for st in reversed(s["_rantai"][k]) if st["t"] <= t or st["t"] < -1e8), s["_jejak"][k].pada(t)

    def _kamera(self, s, t):
        km = s.get("kamera", {})
        x, y, z = km.get("x", W / 2), km.get("y", H / 2), km.get("zoom", 1.0)
        for a in s["kamera_aksi"]:
            if t >= a["_t"] - .06:
                f = halus((t - a["_t"] + .06) / (a.get("durasi", .35) * 1.35))
                x += (a.get("x", x) - x) * f; y += (a.get("y", y) - y) * f; z += (a.get("zoom", z) - z) * f
        z *= 1 + km.get("rayap", .012) * (t - s["_t"])
        dx = dy = 0
        for e in s.get("efek", []):
            u = t - e["_t"]
            if u < 0:
                continue
            if e["nama"] == "zoom" and u < e.get("durasi", .5):
                z *= 1 + e.get("kuat", .14) * math.exp(-6 * u)
            if e["nama"] == "getar" and u < e.get("durasi", .5):
                g = e.get("kuat", 16) * (1 - u / e.get("durasi", .5)); dx += g * math.sin(u * 95); dy += g * math.sin(u * 81)
        return x + dx, y + dy, z

    # ---- frame ----
    def _isi(self, c, t):
        """Gambar adegan pada waktu t, termasuk transisi halus antar shot."""
        for s in self.shot[1:]:
            tr = s["_masuk"]; d = tr["durasi"]
            if d and abs(t - s["_t"]) < d / 2:
                return self._transisi(c, self.shot[s["_no"] - 1], s, t, (t - s["_t"]) / d + .5, tr)
        self._isi_shot(c, next((q for q in reversed(self.shot) if q["_t"] <= t), self.shot[0]), t)

    def _transisi(self, c, a, b, t, u, tr):
        f = halus(u)
        if tr["nama"] == "geser":                          # seperti pindah kotak komik
            w = W + 18; ar = tr["arah"]
            for s, x in ((a, -w * f * ar), (b, w * (1 - f) * ar)):
                c.save(); c.translate(x, 0); c.clipRect(skia.Rect.MakeWH(W, H)); self._isi_shot(c, s, t); c.restore()
            x = -w * f + W + 9 if ar > 0 else w * f - 9
            c.drawRect(skia.Rect.MakeLTRB(x - 9, 0, x + 9, H), isi(skia.Color(42, 34, 36)))
        elif tr["nama"] == "lingkar":                      # lingkaran membuka: ganti waktu/tempat
            self._isi_shot(c, a, t); r = 1200 * f; q = skia.Path(); q.addCircle(tr.get("x", 540), tr.get("y", 1000), max(1, r))
            c.save(); c.clipPath(q, True); self._isi_shot(c, b, t); c.restore(); c.drawPath(q, garis(18))
        else:                                              # "tembus": mendekat lalu berganti di tengah
            s, z = (a, 1 + .9 * (2 * u) ** 3) if u < .5 else (b, 1 + .5 * (2 - 2 * u) ** 3)
            c.save(); c.translate(W / 2, H * .55); c.scale(z, z); c.translate(-W / 2, -H * .55); self._isi_shot(c, s, t); c.restore()

    def _isi_shot(self, c, s, t):
        c.save()
        x, y, z = self._kamera(s, t); beku = next((e for e in s.get("efek", []) if e["nama"] == "beku" and t >= e["_t"]), None)
        if beku: t = beku["_t"]                            # semua berhenti di pose puncak; hanya kamera yang terus mendekat
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-x, -y)
        lt = {k: v for k, v in s["latar"].items() if k not in ("nama", "malam", "depan")}; nl = s["latar"]["nama"]; kam = x - W / 2
        LATAR[nl](c, t, self.brand, kam=kam, **lt)
        # selapis kabut tipis: latar mundur, pemeran bergaris tebal tetap paling menonjol
        c.drawRect(skia.Rect.MakeLTRB(-900, -900, 2000, 2900), isi(skia.Color(26, 30, 66, 120) if s["latar"].get("malam") else skia.Color(246, 238, 222, 34)))
        for e in s.get("efek", []):
            u = t - e["_t"]
            if e["nama"] == "garis_kejut" and 0 <= u < e.get("durasi", .7):
                self._garis_kejut(c, e, u)
        # urutan tumpukan: properti belakang 0, pemeran 10, properti "depan" 20; "z" di naskah mengalahkan semuanya
        L = [(p.get("z", 20 if p.get("depan") else 0), i, None, p) for i, p in enumerate(s.get("properti", []))]
        L += [(a.get("z", 10), 100 + i, k, a) for i, (k, a) in enumerate(s.get("aktor", {}).items())]
        for _, n, k, p in sorted(L, key=lambda q: q[:2]):
            if k is None:
                self._properti(c, p, t)
            else:
                self.gambar_pemeran(c, s, k, t, n)
        if nl in DEPAN and s["latar"].get("depan", True):  # lapisan paling dekat kamera, bergeser lebih cepat
            c.save(); c.translate(-kam * .35, 0); DEPAN[nl](c, t); c.restore()
        for e in s.get("efek", []):
            u = t - e["_t"]
            if u < 0 or u > e.get("durasi", 1.0):
                continue
            if e["nama"] == "teks":
                subtitle(c, e["isi"], u, e.get("y", 900), e.get("uk", 90), warna_sorot=e.get("warna", "#FFD25A"), sorot=[e["isi"]], cx=e.get("x", 540), lebar=e.get("lebar", 700))
            elif e["nama"] in ("tanya", "seru"):
                k = pegas_keluar(u / .2); c.save(); c.translate(e.get("x", 760), e.get("y", 640)); c.rotate(10 + 6 * math.sin(t * 9)); c.scale(k, k)
                subtitle(c, "?" if e["nama"] == "tanya" else "!", 1, 0, 170, sorot=["?", "!"], warna_sorot="#FFD25A", cx=0); c.restore()
        c.restore()

    def gambar_pemeran(self, c, s, k, t, n=0):
        st, q = self._keadaan(s, k, t); buka, lebar = self.bicara(k, t); g = PEGANG[st["pegang"]] if st["pegang"] else None; ik = q["ik"]
        if st.get("embus"):                                # rambut tertiup (disembur toa, angin): -1 ke kiri, 1 ke kanan
            ik = {**ik, "kx": ik["kx"] + st["embus"] * (46 + 9 * math.sin(t * 47)) * (1 if q["hadap"] > 0 else -1), "ky": ik["ky"] - 14 + 6 * math.sin(t * 39)}
        gambar(c, k, q["p"], q["e"], t, q["x"], q["y"], q["skala"], q["hadap"], buka, lebar, q["sq"], (lambda cc, b=buka if st["pose"].startswith("toa") else 0: g(cc, t, buka=b)) if g else None, seed=n * 1.3, ik=ik, kedip=q["kedip"], kaki=not s["aktor"][k].get("tanpa_kaki"))

    def _properti(self, c, p, t):
        if not p["_a"] <= t < p["_b"]:
            return
        k = pegas_keluar((t - p["_a"]) / .22) if p["_a"] > -1e8 else 1
        c.save(); c.translate(p["x"], p["y"]); q = p.get("skala", 1) * max(.01, k); c.scale(q * (-1 if p.get("balik") else 1), q); c.rotate(p.get("putar", 0))
        PROP[p["nama"]](c, t, **{a: b for a, b in p.items() if a not in ("nama", "x", "y", "z", "skala", "putar", "balik", "depan", "mulai", "sampai", "_a", "_b")}); c.restore()

    def _garis_kejut(self, c, e, u):
        cx, cy = e.get("x", 540), e.get("y", 900)
        q = isi(skia.Color(255, 255, 255, 150))
        for i in range(26):
            a = i / 26 * math.tau + (int(u * 12) % 2) * .09; r0 = 430 + (i * 71) % 130; b = .035
            q2 = jalur(("moveTo", cx + math.cos(a) * r0, cy + math.sin(a) * r0), ("lineTo", cx + math.cos(a - b) * 2400, cy + math.sin(a - b) * 2400),
                       ("lineTo", cx + math.cos(a + b) * 2400, cy + math.sin(a + b) * 2400), ("close",))
            c.drawPath(q2, q)

    def _tumpuk(self, c, t):
        """Subtitle + watermark: di atas gambar, tidak ikut kamera."""
        s = next((q for q in reversed(self.shot) if q["_t"] <= t), self.shot[0])
        for a, b, tx, did in self.frasa:
            if a <= t < b:
                subtitle(c, tx, t - a, s.get("sub_y", Y_SUB), self.n.get("sub_uk", 92), self.dialog[did].get("sorot", []), self.brand["warna_sorot"])
        if self.brand.get("tampilkan_handle"):
            f = font(self.brand.get("ukuran_handle", 46)); h = self.brand["handle"]; x = W / 2 - f.measureText(h) / 2
            c.drawString(h, x, Y_HANDLE, f, garis(9, skia.Color(32, 24, 28, 170))); c.drawString(h, x, Y_HANDLE, f, isi(skia.Color(255, 255, 255, 240)))

    def lukis(self, c, t):
        """Frame lengkap. Di ujung video, frame pertama 'menyelip masuk' supaya loop-nya mulus."""
        d = self.loop.get("durasi", .3) if self.loop.get("mode") in ("geser", "lingkar") else 0
        u = (t - (self.durasi - d)) / d if d else 0
        if u <= 0:
            self._isi(c, t); self._tumpuk(c, t); return
        if self.loop["mode"] == "lingkar":                 # adegan pertama membuka dari satu titik (mis. corong toa)
            x, y = self.loop.get("x", W / 2), self.loop.get("y", H / 2); r = 1.05 * math.hypot(max(x, W - x), max(y, H - y)) * halus(min(1, u * 1.08)); q = skia.Path(); q.addCircle(x, y, max(1, r))
            self._isi(c, t); self._tumpuk(c, t); c.save(); c.clipPath(q, True); self._isi(c, t - self.durasi); self._tumpuk(c, t - self.durasi); c.restore()
            c.drawPath(q, garis(20 * min(1, 4 * (1 - u)))); return
        # f(1 - 1/frame) hampir 1 sehingga frame terakhir ~ frame 0
        f = pelan(u * 1.06); x = W * (1 - f)
        c.save(); c.translate(-W * f, 0); c.clipRect(skia.Rect.MakeWH(W, H)); self._isi(c, t); self._tumpuk(c, t); c.restore()
        c.save(); c.translate(x, 0); c.clipRect(skia.Rect.MakeWH(W, H)); self._isi(c, t - self.durasi); self._tumpuk(c, t - self.durasi); c.restore()
        if x > 2:
            c.drawLine(x, 0, x, H, garis(16))

    def gambar_frame(self, t, skala=1.0):
        s = skia.Surface(int(W * skala), int(H * skala)); c = s.getCanvas(); c.scale(skala, skala)
        self.lukis(c, t)
        return s
