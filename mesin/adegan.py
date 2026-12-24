"""Membaca naskah.json + waktu.json, lalu menggambar frame ke-t.

Semua waktu di naskah ditulis sebagai angka detik ATAU jangkar ke dialog, sehingga kalau suara diganti,
animasinya ikut bergeser sendiri:
  "@d1" awal dialog d1   "@d1.akhir" akhirnya   "@d2.2" frasa ke-2 dialog d2   "@d2.2.akhir"   "@suara" akhir suara terakhir
  boleh ditambah/dikurangi detik: "@d3-0.15", "@d1.akhir+0.4"
"""
import json
import math
import re
from pathlib import Path

import skia

from . import FPS, H, W
from .latar import LATAR, PEGANG, PROP
from .rig import PEMERAN, eksp, gambar, garis, gerak_pose, isi, jalur, pose
from .teks import font, subtitle

AKAR = Path(__file__).resolve().parent.parent
VOKAL = {"a": (.85, 1.0), "i": (.32, 1.25), "e": (.5, 1.15), "u": (.38, .55), "o": (.72, .7)}


def muat_brand():
    return json.loads((AKAR / "mesin/brand.json").read_text())


def pelan(u):
    u = min(1, max(0, u)); return 1 - (1 - u) ** 3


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
        m = re.fullmatch(r"\s*@?([a-zA-Z]\w*)?(?:\.(\d+))?(\.akhir)?\s*([+-]\s*[\d.]+)?\s*", str(x))
        if not m:
            try:
                return float(x)
            except ValueError:
                raise ValueError(f"waktu '{x}' tidak dimengerti (contoh benar: 1.5, '@d1', '@d2.2.akhir+0.3')")
        nama, fr, ak, geser = m.groups(); g = float(geser.replace(" ", "")) if geser else 0
        if nama == "suara":
            return self.akhir_suara + g
        if nama not in self.w["dialog"]:
            raise ValueError(f"waktu '{x}': dialog '{nama}' tidak ada di waktu.json")
        d = self.w["dialog"][nama]
        if fr:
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
            for k, a in s.get("aktor", {}).items():
                if k not in PEMERAN:
                    raise KeyError(f"pemeran '{k}' tidak ada. Pilihan: {', '.join(PEMERAN)}")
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
            s["_rantai"] = {k: self._rantai(s, k) for k in s.get("aktor", {})}
        # subtitle: satu frasa tampil sampai frasa berikutnya, paling lama 0.45 dtk sesudah selesai diucapkan
        fr = [(f["mulai"], f["akhir"], f["teks"], did) for did, d in self.w["dialog"].items() for f in d["frasa"]]
        fr.sort()
        self.frasa = [(a, min(b + .45, fr[i + 1][0] if i + 1 < len(fr) else b + .45), tx, d) for i, (a, b, tx, d) in enumerate(fr)]
        if self.frasa and self.frasa[0][0] < .35:          # teks hook sudah terbaca dari frame pertama
            self.frasa[0] = (-1.0, *self.frasa[0][1:])

    def _rantai(self, s, k):
        a = s["aktor"][k]
        st = {"t": -1e9, "pose": a.get("pose", "diam"), "eksp": a.get("eksp", "netral"), "x": a["x"], "y": a["y"],
              "hadap": a.get("hadap", 1), "pegang": a.get("pegang"), "skala": a.get("skala", 1.25), "durasi": .24}
        r = [st]
        for ak in s["aksi"]:
            if ak["siapa"] == k:
                st = {**st, "durasi": .24, "gerak": None, **{q: ak[q] for q in ("pose", "eksp", "x", "y", "hadap", "pegang", "skala", "durasi") if q in ak}, "t": ak["_t"]}
                r.append(st)
        for st in r:                                       # salah ketik ketahuan sekarang, bukan di tengah render
            pose(st["pose"], k); eksp(st["eksp"])
            if st["pegang"] and st["pegang"] not in PEGANG:
                raise KeyError(f"pegang '{st['pegang']}' tidak ada. Pilihan: {', '.join(PEGANG)}")
        return r

    # ---- mulut ----
    def bicara(self, siapa, t):
        """(bukaan, lebar) mulut dari huruf yang sedang diucapkan; jalan juga tanpa file suara."""
        b = l = 0.0
        for dt in (-.035, 0, .035):
            x, y = self._huruf(siapa, t + dt); b += x / 3; l += y / 3
        return b, l

    def _huruf(self, siapa, t):
        for did, d in self.w["dialog"].items():
            if self.dialog[did]["siapa"] != siapa or not d["mulai"] <= t <= d["akhir"]:
                continue
            for kt in d["kata"]:
                if kt["mulai"] <= t < kt["akhir"]:
                    h = re.sub(r"[^a-z]", "", kt["teks"].lower()) or "a"
                    i = min(len(h) - 1, int((t - kt["mulai"]) / max(.01, kt["akhir"] - kt["mulai"]) * len(h)))
                    if h[i] in VOKAL:
                        return VOKAL[h[i]]
                    return (0.0, .9) if h[i] in "mbp" else (.22, 1.0)
        return 0.0, 1.0

    # ---- keadaan pemeran ----
    def _keadaan(self, s, k, t):
        r = s["_rantai"][k]
        i = max(j for j, st in enumerate(r) if st["t"] <= t) if t > -1e8 else 0
        st = r[i]

        def campur(j, tt):
            q = r[j]
            tujuan = (gerak_pose(q["pose"], pose(q["pose"], k), tt), eksp(q["eksp"]), {z: q[z] for z in ("x", "y", "skala")})
            if j == 0 or tt - q["t"] > max(q["durasi"], .3):
                return tujuan
            a = campur(j - 1, tt); u = (tt - q["t"]) / q["durasi"]
            f = (pegas_keluar(u), pelan((tt - q["t"]) / .12), pelan(u))
            return tuple({z: a[n][z] + (tujuan[n][z] - a[n][z]) * f[n] for z in tujuan[n]} for n in range(3))
        p, e, xy = campur(i, t)
        sq = 0.0
        for q in r[1:i + 1]:
            u = t - q["t"]
            if u < .8:
                sq += .13 * math.exp(-7 * u) * math.sin(26 * u + .6)
        return st, p, e, xy, sq

    def _kamera(self, s, t):
        km = s.get("kamera", {})
        x, y, z = km.get("x", W / 2), km.get("y", H / 2), km.get("zoom", 1.0)
        for a in s["kamera_aksi"]:
            if t >= a["_t"]:
                f = pelan((t - a["_t"]) / a.get("durasi", .35))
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
        s = next((q for q in reversed(self.shot) if q["_t"] <= t), self.shot[0])
        c.save()
        x, y, z = self._kamera(s, t)
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-x, -y)
        lt = {k: v for k, v in s["latar"].items() if k != "nama"}
        LATAR[s["latar"]["nama"]](c, t, self.brand, **lt)
        for e in s.get("efek", []):
            u = t - e["_t"]
            if e["nama"] == "garis_kejut" and 0 <= u < e.get("durasi", .7):
                self._garis_kejut(c, e, u)

        def prop(depan):
            for p in s.get("properti", []):
                if bool(p.get("depan")) == depan and p["_a"] <= t < p["_b"]:
                    k = pegas_keluar((t - p["_a"]) / .22) if p["_a"] > -1e8 else 1
                    c.save(); c.translate(p["x"], p["y"]); q = p.get("skala", 1) * max(.01, k); c.scale(q, q); c.rotate(p.get("putar", 0))
                    PROP[p["nama"]](c, t, **{a: b for a, b in p.items() if a not in ("nama", "x", "y", "skala", "putar", "depan", "mulai", "sampai", "_a", "_b")}); c.restore()
        prop(False)
        for n, k in enumerate(s.get("aktor", {})):
            st, p, e, xy, sq = self._keadaan(s, k, t)
            buka, lebar = self.bicara(k, t)
            g = PEGANG[st["pegang"]] if st["pegang"] else None
            gambar(c, k, p, e, t, xy["x"], xy["y"], xy["skala"], st["hadap"], buka, lebar, sq, (lambda cc, g=g: g(cc, t)) if g else None, seed=n * 1.3)
        prop(True)
        for e in s.get("efek", []):
            u = t - e["_t"]
            if u < 0 or u > e.get("durasi", 1.0):
                continue
            if e["nama"] == "teks":
                subtitle(c, e["isi"], u, e.get("y", 900), e.get("uk", 90), warna_sorot=e.get("warna", "#FFD25A"), sorot=[e["isi"]], cx=e.get("x", 540), lebar=e.get("lebar", 700))
            elif e["nama"] in ("tanya", "seru"):
                k = pegas_keluar(u / .2); c.save(); c.translate(e.get("x", 760), e.get("y", 640)); c.rotate(10 + 6 * math.sin(t * 9)); c.scale(k, k)
                subtitle(c, "?" if e["nama"] == "tanya" else "!", 1, 0, 170, sorot=["?", "!"], warna_sorot="#FFD25A"[:7], cx=0); c.restore()
        c.restore()
        return s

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
                subtitle(c, tx, t - a, s.get("sub_y", 385), self.n.get("sub_uk", 92), self.dialog[did].get("sorot", []), self.brand["warna_sorot"])
        if self.brand.get("tampilkan_handle"):
            f = font(32); h = self.brand["handle"]; x = W / 2 - f.measureText(h) / 2
            c.drawString(h, x, 262, f, garis(6, skia.Color(32, 24, 28, 150))); c.drawString(h, x, 262, f, isi(skia.Color(255, 255, 255, 235)))

    def lukis(self, c, t):
        """Frame lengkap. Di ujung video, frame pertama 'menyelip masuk' supaya loop-nya mulus."""
        d = self.loop.get("durasi", .3) if self.loop.get("mode") == "geser" else 0
        u = (t - (self.durasi - d)) / d if d else 0
        if u <= 0:
            self._isi(c, t); self._tumpuk(c, t); return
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
