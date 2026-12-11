"""Mesin video Shorts stickman: naskah YAML -> video MP4 1080x1920.

Pakai:
  python3 engine/render.py cerita/s2_sandal_emak.yaml            # video penuh -> output/video/
  python3 engine/render.py cerita/s2_sandal_emak.yaml --cepat    # pratinjau cepat (15 fps)
  python3 engine/render.py cerita/s2_sandal_emak.yaml --lembar   # lembar kontak (cek gambar tanpa video)
  python3 engine/render.py cerita/s2_sandal_emak.yaml --cek      # cuma cek naskah
  python3 engine/render.py --daftar                              # semua nama yang bisa dipakai

Naskah yang punya 'narasi' dibuatkan suaranya (ElevenLabs) waktu cek/render pertama, lalu disimpan
di output/narasi/. Lihat cerita/FORMAT.md bagian "Narasi & subtitle".
"""
import argparse
import math
import multiprocessing as mp
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cerita as C  # noqa: E402
import narasi as N  # noqa: E402
import suara as S  # noqa: E402
import teks as T  # noqa: E402
from aset import Aset  # noqa: E402

W, H = 1080, 1920
REPO = HERE.parent

FX_SUARA = {"ledakan_pow": "plak", "tanda_seru": "ding", "tanda_tanya": "boing", "tiga_tanya": "boing",
            "kilau": "ting", "bintang_pusing": "cuit", "petir": "gemuruh", "konfeti": "pop", "urat_marah": "pop",
            "kepala_meledak": "plak", "hati": "pop", "benar_salah": "ding", "garis_gerak": "whoosh",
            "awan_debu": "whoosh", "aura_gelap": "gemuruh", "api_semangat": "whoosh", "uap_marah": "gemuruh",
            "panah": "pop", "balon_kata": "pop", "balon_pikiran": "pop", "balon_teriak": "pop"}
FX_ANIM = {"bintang_pusing": "putar", "hati": "melayang", "zzz": "melayang", "keringat": "melayang",
           "air_mata": "melayang", "gelembung_tidur": "denyut", "aura_gelap": "kedip", "api_semangat": "getar",
           "urat_marah": "denyut", "kilau": "denyut", "petir": "kedip", "uap_marah": "getar", "garis_gerak": "tidak",
           "awan_debu": "pop", "garis_suara": "denyut"}
BALON_FX = {"kata": "balon_kata", "teriak": "balon_teriak", "pikiran": "balon_pikiran"}
VISEME_ULANG = [3, 5, 2, 4, 3, 1, 5, 2, 3, 4]


# ------------------------------------------------------------------ easing

def ease_io(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def ease_out(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def ease_back(p):
    p = min(max(p, 0.0), 1.0)
    c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def ease(gaya, p):
    return {"linear": lambda q: min(max(q, 0.0), 1.0), "halus": ease_io, "cepat": ease_out}.get(gaya, ease_io)(p)


# ------------------------------------------------------------------ overlay kepala (mulut & kedip)

class Overlay:
    """Potongan wajah dari frame mulut/kedip, dimasker ke area mulut atau mata saja."""

    def __init__(self, A):
        self.A = A
        mul = A.anim[("stiko", "mulut")]
        ked = A.anim[("stiko", "kedip")]
        ref = mul["kepala_acuan"]
        self.cx, self.cy, self.w = ref["cx"], ref["cy"], ref["w"]
        self.mulut = [self._patch(f, "mulut") for f in mul["frames"]]
        self.kedip = [self._patch(f, "mata") for f in ked["frames"]]
        netral = A.ekspresi["netral"]
        self.acuan = A.wajah_geser(netral["file"], netral["kepala"])  # wajah sumber overlay

    def _patch(self, rel, bagian):
        im = self.A.gambar(rel)
        a = np.array(im).astype(np.float32)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        w = self.w
        if bagian == "mulut":
            # kotak membulat 0.07..0.45 x lebar kepala di bawah pusat: menutup mulut 'A' paling tinggi
            # (mulai 0.10) dan mulut asli yang mangap lebar, tapi tidak menyentuh mata (wajah 3/4 matanya lebih rendah)
            ex, ey, rx, ry = self.cx, self.cy + 0.26 * w, 0.34 * w, 0.19 * w
            d = ((np.abs(xx - ex) / rx) ** 4 + (np.abs(yy - ey) / ry) ** 4) ** 0.25
        else:
            ex, ey, rx, ry = self.cx, self.cy - 0.05 * w, 0.38 * w, 0.16 * w
            d = np.sqrt(((xx - ex) / rx) ** 2 + ((yy - ey) / ry) ** 2)
        m = np.clip((1 - d) * 8, 0, 1)
        a[..., 3] *= m
        im = Image.fromarray(a.astype(np.uint8))
        bb = im.getchannel("A").getbbox()
        return im.crop(bb), bb[0] - self.cx, bb[1] - self.cy

    def tempel(self, canvas, patch, hx, hy, hw, flip, geser=(0.0, 0.0)):
        """geser: selisih letak wajah target vs wajah sumber (x lebar kepala), untuk wajah tiga perempat."""
        im, ox, oy = patch
        s = hw / self.w
        if abs(geser[0]) > 0.05:  # wajah tiga perempat: fitur sedikit lebih kecil
            s *= 0.85
        img = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            ox = -(ox + im.width)
        px = hx + geser[0] * hw * (-1 if flip else 1) + ox * s
        py = hy + geser[1] * hw + oy * s
        # jangan sampai menimpa garis kepala: potong ke lingkaran bagian dalam kepala
        m = Image.new("L", img.size, 0)
        r = 0.48 * hw  # hw = lebar bagian putih kepala, garis kepala ada di luarnya
        ImageDraw.Draw(m).ellipse((hx - r - px, hy - r - py, hx + r - px, hy + r - py), fill=255)
        img.putalpha(ImageChops.multiply(img.getchannel("A"), m))
        paste(canvas, img, px, py)


class OverlayWajah:
    """Mulut & kedip untuk tokoh selain Stiko, dari close-up 01_mulut / 02_kedip set v2.0.
    Yang ditempel cuma kotak area_ganti (bagian yang berubah antar frame) plus sedikit kulit di sekitarnya.
    Letaknya dihitung dari kotak wajah putih: lebar wajah untuk skala, dagu (bawah kotak) untuk posisi."""

    def __init__(self, A, tokoh):
        self.A = A
        mul, ked = A.anim.get((tokoh, "mulut")), A.anim.get((tokoh, "kedip"))
        self.mulut = self._patches(mul, 0.6, False) if mul and mul.get("area_ganti") else None
        self.kedip = self._patches(ked, 0.25, True) if ked and ked.get("area_ganti") else None
        self.master = self._wajah_master(A.tokoh[tokoh])
        # tokoh berkumis: garis gelap frame target di atas area mulut (kumis) dijaga, tidak ketiban tempelan
        self.jaga_kumis = None
        if tokoh in BERKUMIS and self.mulut:
            ac = mul["kepala_acuan"]
            self.jaga_kumis = (mul["area_ganti"][1] - ac["cy"] - ac["h"] / 2) / ac["w"]
        acuan = (mul or ked or {}).get("kepala_acuan")
        self.rasio = acuan["h"] / acuan["w"] if acuan else 1.0
        self.mata_master = A.tokoh[tokoh].get("mata") or 1.0

    def mata_terbuka(self, mata):
        """mata = gelap area mata frame / close-up mata terbuka (manifest mata_per_frame). Dibanding master
        tokohnya: jauh lebih kecil = mata sedang merem / sipit / melirik, kedip dilewati."""
        return mata is None or mata / self.mata_master >= 0.75

    def _wajah_master(self, t):
        """Seluruh isi wajah master (untuk frame yang gambar aslinya tanpa mata & mulut)."""
        w = t.get("wajah")
        if not w:
            return None
        a = np.array(self.A.gambar(t["master"])).astype(np.float32)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        dw = ((xx - w["cx"]) / (0.47 * w["w"])) ** 2 + ((yy - w["cy"]) / (0.47 * w["h"])) ** 2
        a[..., 3] *= np.clip((1 - dw) * 12, 0, 1)
        im = Image.fromarray(a.astype(np.uint8))
        bb = im.getchannel("A").getbbox()
        dagu = w["cy"] + w["h"] / 2
        return im.crop(bb), (bb[0] - w["cx"]) / w["w"], (bb[1] - dagu) / w["w"], w["w"]

    def _patches(self, an, my, buang_tetap):
        ac, (x0, y0, x1, y1) = an["kepala_acuan"], an["area_ganti"]
        m = 0.06 * ac["w"]
        x0, y0, x1, y1 = x0 - m, y0 - my * m, x1 + m, y1 + my * m
        arr = [np.array(self.A.gambar(f)).astype(np.float32) for f in an["frames"]]
        yy, xx = np.mgrid[0:arr[0].shape[0], 0:arr[0].shape[1]]
        ex, ey, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        d = (np.abs(xx - ex) / rx) ** 4 + (np.abs(yy - ey) / ry) ** 4
        mask = np.clip((1 - d) * 4, 0, 1)
        # jangan bawa kerudung / topi / garis kepala dari close-up: potong ke elips wajah sumber
        dw = ((xx - ac["cx"]) / (0.47 * ac["w"])) ** 2 + ((yy - ac["cy"]) / (0.47 * ac["h"])) ** 2
        mask *= np.clip((1 - dw) * 12, 0, 1)
        if buang_tetap:  # mata: garis yang sama di semua frame (bingkai kacamata, alis) pakai milik frame target
            gelap = [(0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2] < 110) & (a[..., 3] > 128)
                     for a in arr]
            mask *= ~np.logical_and.reduce(gelap)
        dagu = ac["cy"] + ac["h"] / 2
        out = []
        for a in arr:
            a = a.copy()
            a[..., 3] *= mask
            im = Image.fromarray(a.astype(np.uint8))
            bb = im.getchannel("A").getbbox()
            out.append((im.crop(bb), (bb[0] - ac["cx"]) / ac["w"], (bb[1] - dagu) / ac["w"], ac["w"]))
        return out

    def cocok(self, waj):
        return abs(waj["h"] / waj["w"] - self.rasio) < 0.3

    def tempel(self, canvas, patch, waj, flip, kumis=False):
        """waj: kotak wajah di layar dict(cx, cy, w, h)."""
        im, ox, oy, wsrc = patch
        if kumis and self.jaga_kumis is not None:
            batas = waj["cy"] + waj["h"] / 2 + self.jaga_kumis * waj["w"]
            x0, y0 = int(waj["cx"] - waj["w"] / 2), int(waj["cy"] - waj["h"] / 2)
            x1, y1 = int(waj["cx"] + waj["w"] / 2), int(batas)
            if x1 > x0 and y1 > y0:
                kotak = (max(0, x0), max(0, y0), min(canvas.width, x1), min(canvas.height, y1))
                asli = canvas.crop(kotak)
                gelap = asli.convert("L").point(lambda v: 255 if v < 100 else 0)
                self.tempel(canvas, patch, waj, flip)
                canvas.paste(asli, kotak[:2], gelap)
                return
        s = waj["w"] / wsrc
        img = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        px = waj["cx"] + ox * waj["w"]
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            px = waj["cx"] - (ox * waj["w"] + img.width)
        py = waj["cy"] + waj["h"] / 2 + oy * waj["w"]
        m = Image.new("L", img.size, 0)
        rx, ry = 0.48 * waj["w"], 0.48 * waj["h"]
        ImageDraw.Draw(m).ellipse((waj["cx"] - rx - px, waj["cy"] - ry - py, waj["cx"] + rx - px, waj["cy"] + ry - py),
                                  fill=255)
        img.putalpha(ImageChops.multiply(img.getchannel("A"), m))
        paste(canvas, img, px, py)


def paste(canvas, img, x, y):
    x, y = int(round(x)), int(round(y))
    if x >= canvas.width or y >= canvas.height or x + img.width <= 0 or y + img.height <= 0:
        return
    sx, sy = max(0, -x), max(0, -y)
    if sx or sy:
        img = img.crop((sx, sy, img.width, img.height))
    canvas.alpha_composite(img, (max(0, x), max(0, y)))


def alpha_mul(img, a):
    if a >= 0.999:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * max(a, 0))))
    return img


_OV_TOKOH = {}
BERKUMIS = {"pakbos"}


def ov_tokoh(A, tokoh):
    if tokoh not in _OV_TOKOH:
        _OV_TOKOH[tokoh] = OverlayWajah(A, tokoh)
    return _OV_TOKOH[tokoh]


# ------------------------------------------------------------------ tokoh

def urutan_frame(ref, lt, kecepatan=1.0, mundur=False, ulang=None):
    """Nomor frame (mulai 1) yang tampil lt detik sejak animasi mulai.
    loop: intro sekali lalu sequence berulang. Tidak loop: intro + sequence sekali, lalu tahan frame terakhir.
    mundur: urutan dibalik (transisi jadi 'balik ke pose netral'); ulang: paksa loop (true) / sekali (false)."""
    ms = (ref.get("ms_per_frame") or 100) / 1000 / kecepatan
    intro = list(ref.get("intro") or [])
    seq = list(ref.get("sequence") or range(1, ref["jumlah_frame"] + 1))
    loop = ref.get("loop", True) if ulang is None else ulang
    if mundur:
        seq = seq[::-1] if loop else (intro + seq)[::-1]
        intro = []
    i = int(lt / ms + 1e-6)
    if i < len(intro):
        return intro[i]
    if loop:
        return seq[(i - len(intro)) % len(seq)]
    return seq[min(i - len(intro), len(seq) - 1)]


class Tokoh:
    def __init__(self, sc, d, A, idx):
        self.d, self.A, self.sc = d, A, sc
        self.k = sc["char_scale"] * d["skala"]
        self.y0 = float(d["y"]) if d["y"] is not None else sc["stand_y"]
        self.fase = idx * 1.7
        self.rng = np.random.default_rng(sc["no"] * 31 + idx)
        dur = sc["durasi"]
        self.kedip_t = []
        t = self.rng.uniform(0.6, 1.8)
        while t < dur:
            self.kedip_t.append(t)
            t += self.rng.uniform(2.2, 3.8)
        # narasi yang diucapkan tokoh ini: (mulai, bentuk mulut 60 Hz)
        self.narasi = [(n["mulai"], n["vis"]) for n in sc.get("narasi", ()) if n["pembicara"] == d["id"]]

    def mulut_narasi(self, t):
        """Bentuk mulut dari narasi pada waktu t (0 = mulut asli gambar), None kalau tokoh tidak sedang bernarasi."""
        for m, vis in self.narasi:
            k = int((t - m) * 60)
            if 0 <= k < len(vis):
                return int(vis[k])
        return None

    def visual_pada(self, t):
        cur = self.d["visual"][0]
        for v in self.d["visual"]:
            if v[0] <= t + 1e-9:
                cur = v
        return cur

    def hadap_pada(self, t):
        h = self.d["hadap"]
        for tg, v in self.d["hadap_ganti"]:
            if tg <= t:
                h = v
        return h

    def posisi(self, t):
        x, y = self.d["x"], self.y0
        for g in self.d["gerak"]:
            if t <= g["mulai"]:
                continue
            p = ease(g["gaya"], (t - g["mulai"]) / max(g["durasi"], 1e-3))
            x = x + (g["ke_x"] - x) * p
            if g["ke_y"] is not None:
                y = y + (float(g["ke_y"]) - y) * p
        for l in self.d["loncat"]:
            if l["t"] <= t <= l["t"] + l["durasi"]:
                p = (t - l["t"]) / l["durasi"]
                y -= l["tinggi"] * self.k * 4 * p * (1 - p)
        if self.d["goyang"]:
            x += 5 * math.sin(2 * math.pi * 17 * t)
        m = self.d["masuk"]
        if m in ("kiri", "kanan", "bawah") and t < self.d["mulai"] + 0.45:
            p = ease_out((t - self.d["mulai"]) / 0.45)
            if m == "kiri":
                x = -250 + (x + 250) * p
            elif m == "kanan":
                x = W + 250 + (x - W - 250) * p
            else:
                y = H + 900 + (y - H - 900) * p
        return x, y

    def frame(self, t):
        """(file, kepala_kanvas, anchor_kanvas, k_tampil, emosi, sudut, ref, wajah_kanvas) untuk waktu t."""
        tv, v = self.visual_pada(t)
        ref = v["ref"]
        if v["jenis"] == "pose":
            return (ref["file"], ref.get("kepala"), (540, 926), self.k, ref.get("emosi"), ref.get("sudut", ""), ref,
                    ref.get("wajah"))
        if v["jenis"] == "ekspresi":
            return (ref["file"], ref.get("kepala"), (540, 1080), 1.3 * self.d["skala"], ref.get("emosi"),
                    "seen from the front", ref, None)
        n = urutan_frame(ref, t - tv, v.get("kecepatan", 1.0), v.get("mundur", False), v.get("ulang"))
        f = ref["frames"][n - 1]
        kep = (ref.get("kepala_per_frame") or [None] * 99)[n - 1]
        waj = (ref.get("wajah_per_frame") or [None] * 99)[n - 1]
        if waj:
            waj = dict(waj, mata=(ref.get("mata_per_frame") or [None] * 99)[n - 1],
                       kosong=n in (ref.get("wajah_kosong") or ()))
        return f, kep, (540, 926), self.k, "animasi", ref.get("tampak", ""), ref, waj

    def gambar(self, canvas, t, ov, layar):
        if t < self.d["mulai"]:
            return None
        file, kep, (ax, ay), k, emosi, sudut, ref, waj = self.frame(t)
        flip = self.hadap_pada(t) == "kiri"
        X, Y = self.posisi(t)
        if ay == 1080 and self.d["y"] is None:
            Y = H
        sx = sy = 1.0
        if self.d["napas"] and emosi != "animasi":
            b = math.sin(2 * math.pi * t / 2.4 + self.fase)
            sy, sx = 1 + 0.011 * b, 1 - 0.004 * b
        if self.d["masuk"] == "pop":
            p = (t - self.d["mulai"]) / 0.32
            if p < 1:
                s = max(0.01, ease_back(p))
                sx, sy = sx * s, sy * s
        img, x0, y0, CW, CH = self.A.skala(file, flip, k * sx, k * sy)
        left = X + (x0 - ax) * k * sx
        top = Y + (y0 - ay) * k * sy
        paste(canvas, img, left, top)
        # posisi kepala di layar
        if kep:
            cx = (CW - kep["cx"]) if flip else kep["cx"]
            hx, hy, hw = X + (cx - ax) * k * sx, Y + (kep["cy"] - ay) * k * sy, kep["w"] * k * sx
        else:
            bb = ref.get("bbox") or [400, 200, 680, 926]
            hgt = bb[3] - bb[1]
            cx = (CW - (bb[0] + bb[2]) / 2) if flip else (bb[0] + bb[2]) / 2
            hx, hy, hw = X + (cx - ax) * k * sx, Y + (bb[1] + 0.13 * hgt - ay) * k * sy, 0.27 * hgt * k * sx
        info = dict(hx=hx, hy=hy, hw=hw, X=X, Y=Y, k=k, flip=flip,
                    badan=(left, top, left + img.width, top + img.height))
        # mulut & kedip
        bicara = any(a <= t <= b for a, b in self.d["bicara"])
        anim = emosi == "animasi"
        boleh_mulut = ref.get("mulut_overlay", True) if anim else True
        boleh_kedip = (ref.get("kedip_overlay", True) if anim else
                       emosi in ("netral", "santai", "senang", "percaya_diri", "fokus"))
        j = self.kedip_j(t) if self.d["kedip"] and boleh_kedip else 0
        vn = self.mulut_narasi(t)
        if vn is not None:
            vi = vn if boleh_mulut else 0
        else:
            vi = VISEME_ULANG[int(t / 0.09) % len(VISEME_ULANG)] if bicara and boleh_mulut else 0
        if self.d["id"] == "stiko" and kep and (vi or j):
            depan = "front" in (sudut or "") or anim
            gx, gy = self.A.wajah_geser(file, kep)  # diukur di gambar asli; tempel() yang membalik
            geser = (gx - ov.acuan[0], max(-0.1, min(0.15, gy - ov.acuan[1])))
            if vi and abs(geser[0]) <= 0.2:
                ov.tempel(canvas, ov.mulut[vi - 1], hx, hy, hw, flip, geser)
            if j and depan:
                ov.tempel(canvas, ov.kedip[j], hx, hy, hw, flip, geser)
        elif self.d["id"] != "stiko" and waj and (vi or j or waj.get("kosong")) and ("front" in (sudut or "") or anim):
            ow = ov_tokoh(self.A, self.d["id"])
            kosong = waj.get("kosong")  # gambar aslinya tanpa mata & mulut: selalu tempel yang netral
            if ow.cocok(waj):
                cx = (CW - waj["cx"]) if flip else waj["cx"]
                ws = dict(cx=X + (cx - ax) * k * sx, cy=Y + (waj["cy"] - ay) * k * sy, w=waj["w"] * k * sx,
                          h=waj["h"] * k * sy)
                if kosong and ow.master:
                    ow.tempel(canvas, ow.master, ws, flip)
                if vi and ow.mulut:
                    ow.tempel(canvas, ow.mulut[vi - 1], ws, flip, kumis=True)
                if (j or kosong) and ow.kedip and (kosong or ow.mata_terbuka(waj.get("mata"))):
                    ow.tempel(canvas, ow.kedip[j], ws, flip)
        layar[self.d["id"]] = info
        return info

    def kedip_j(self, t):
        """Frame kedip (0 = mata terbuka, 1 = setengah, 2 = tertutup) pada waktu t."""
        for tk in self.kedip_t:
            dt = t - tk
            if 0 <= dt < 0.2:
                return [0, 1, 2, 1, 0][min(4, int(dt / 0.04))]
        return 0


# ------------------------------------------------------------------ efek, props, balon

def titik_efek(posisi, info, sc):
    if not info:
        return W / 2, sc["stand_y"] - 500 * sc["char_scale"]
    hx, hy, hw, f = info["hx"], info["hy"], info["hw"], (-1 if info["flip"] else 1)
    bx0, by0, bx1, by1 = info["badan"]
    return {
        "atas_kepala": (hx, hy - hw * 0.58),  # titik dasar: efek berdiri di atas ubun-ubun
        "samping_kepala": (hx + f * hw * 0.62, hy - hw * 0.22),
        "pojok_kepala": (hx + f * hw * 0.45, hy - hw * 0.45),
        "keliling_kepala": (hx, hy - hw * 0.62),
        "mata": (hx, hy - hw * 0.02),
        "samping_mulut": (hx + f * hw * 0.85, hy + hw * 0.18),
        "belakang_badan": ((bx0 + bx1) / 2, (by0 + by1) / 2),
        "kaki": (info["X"], info["Y"] - 30 * info["k"]),
        "titik_tabrakan": (hx, hy - hw * 0.1),
        "dekat_objek": (hx + f * hw * 0.9, hy + hw * 0.4),
        "penunjuk": (hx + f * hw * 1.2, hy - hw * 0.3),
        "samping_tokoh": (bx1 + 60 if f > 0 else bx0 - 60, (by0 + by1) / 2),
        "tangan": (hx + f * hw * 0.75, hy + hw * 1.25),
        "depan": (hx + f * hw * 0.6, hy + hw * 1.1),
        "layar_penuh": (W / 2, H / 2),
    }[posisi]


def gambar_efek(canvas, A, e, t, layar, sc):
    if not (e["mulai"] <= t <= e["selesai"]):
        return
    ref = e["ref"]
    info = layar.get(e["nempel"]) if e["nempel"] else None
    if e["x"] is not None:
        cx, cy = float(e["x"]), float(e["y"] if e["y"] is not None else H / 2)
        k = sc["char_scale"]
    else:
        cx, cy = titik_efek(e["posisi"], info, sc)
        k = info["k"] if info else sc["char_scale"]
    cx, cy = cx + e["dx"], cy + e["dy"]
    lebar = (W if e["posisi"] == "layar_penuh" else ref["lebar_saran_px"] * k) * e["ukuran"]
    img0, *_ = A.potong(ref["file"], e["balik"] or bool(info and info["flip"] and e["posisi"] != "layar_penuh"))
    s = lebar / img0.width
    lt = t - e["mulai"]
    anim = e["animasi"] or FX_ANIM.get(ref["slug"], "pop")
    sudut, alpha, oy, ox = e["putar"], 1.0, 0.0, 0.0
    if anim != "tidak" and lt < 0.25:
        s *= max(0.02, ease_back(lt / 0.25))
    if anim == "putar":
        sudut += -lt * 300
    elif anim == "melayang":
        oy = -18 * math.sin(2 * math.pi * lt / 1.6) - 10 * lt
    elif anim == "kedip":
        alpha = 0.72 + 0.28 * math.sin(2 * math.pi * lt * 2.2)
    elif anim == "denyut":
        s *= 1 + 0.08 * math.sin(2 * math.pi * lt * 2.5)
    elif anim == "getar":
        ox, oy = 4 * math.sin(lt * 71), 4 * math.cos(lt * 53)
    sisa = e["selesai"] - t
    if sisa < 0.15 and e["selesai"] < sc["durasi"] - 1e-3:
        alpha *= max(0.0, sisa / 0.15)
    img, *_ = A.skala(ref["file"], e["balik"] or bool(info and info["flip"] and e["posisi"] != "layar_penuh"),
                      s, s, sudut)
    img = alpha_mul(img, alpha)
    if e["posisi"] == "atas_kepala" and e["x"] is None:
        paste(canvas, img, cx + ox - img.width / 2, cy + oy - img.height)
    else:
        paste(canvas, img, cx + ox - img.width / 2, cy + oy - img.height / 2)


def gambar_props(canvas, A, p, t, layar, sc):
    if not (p["mulai"] <= t <= p["selesai"]):
        return
    ref = p["ref"]
    info = layar.get(p["nempel"]) if p["nempel"] else None
    k = info["k"] if info else sc["char_scale"]
    tinggi = float(p["tinggi"]) if p["tinggi"] else ref["tinggi_saran_px"] * k
    if info:
        x, y = titik_efek(p["posisi"], info, sc)
    else:
        x = float(p["x"]) if p["x"] is not None else W / 2
        y = float(p["y"]) if p["y"] is not None else sc["stand_y"] - tinggi / 2
    sudut = p["putar"]
    g = p["gerak"]
    if g and t >= g["mulai"]:
        q = ease(g["gaya"], (t - g["mulai"]) / max(g["durasi"], 1e-3))
        x0, y0 = x, y
        x = x0 + (g["ke"][0] - x0) * q
        y = y0 + (g["ke"][1] - y0) * q - g["lengkung"] * 4 * q * (1 - q)
        sudut += g["putar"] * q
    if p["goyang"]:
        sudut += 9 * math.sin(2 * math.pi * 14 * t)
        x += 3 * math.sin(2 * math.pi * 23 * t)
    img0, *_ = A.potong(ref["file"], p["balik"])
    s = tinggi / img0.height
    lt = t - p["mulai"]
    if p["masuk"] == "pop" and lt < 0.25 and p["mulai"] > 0:
        s *= max(0.02, ease_back(lt / 0.25))
    img, *_ = A.skala(ref["file"], p["balik"], s, s, sudut)
    paste(canvas, img, x - img.width / 2, y - img.height / 2)


class Balon:
    def __init__(self, A):
        self.A = A
        self.cache = {}

    def gambar(self, jenis, teks, lebar, flip):
        key = (jenis, teks, int(lebar), flip)
        if key not in self.cache:
            ref = self.A.efek[BALON_FX[jenis]]
            img = self.A.potong(ref["file"])[0]
            if flip:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            img = T.isi_balon(img, teks)
            s = lebar / img.width
            img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
            a = np.array(img.getchannel("A")) > 128
            ys, xs = np.where(a)
            bawah = ys.max()
            ujung_x = xs[ys >= bawah - 0.04 * img.height].mean()
            self.cache[key] = (img, ujung_x, bawah)
        return self.cache[key]

    def tempel(self, canvas, b, t, layar, kam, batas_atas=40):
        if not (b["mulai"] <= t <= b["selesai"]):
            return
        info = layar.get(b["tokoh"])
        if not info:
            return
        hx, hy = kam.titik(info["hx"], info["hy"])
        hw = info["hw"] * kam.z
        if b["sisi"] == "auto":
            flip = hx > W * 0.55
        else:
            flip = b["sisi"] == "kiri"
        tip_x = hx + (-1 if flip else 1) * hw * 0.35
        tip_y = hy - hw * 0.62
        lebar = b["lebar"]
        img, ux, uy = self.gambar(b["jenis"], b["teks"], lebar, flip)
        if tip_y - uy < batas_atas:
            # tidak muat di atas kepala: kecilkan balon dulu (maks 35%), baru geser turun
            k = max(0.65, (tip_y - batas_atas) / uy)
            lebar = round(lebar * k / 10) * 10
            img, ux, uy = self.gambar(b["jenis"], b["teks"], lebar, flip)
        left, top = tip_x - ux, tip_y - uy
        left = min(max(left, 12), W - img.width - 12)
        top = max(top, batas_atas)
        lt = t - b["mulai"]
        if lt < 0.22:
            s = max(0.02, ease_back(lt / 0.22))
            im2 = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
            paste(canvas, im2, left + ux - ux * s, top + uy - uy * s)
        else:
            paste(canvas, img, left, top)


# ------------------------------------------------------------------ kamera & suasana

def vinyet(kuat):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.68)) ** 2)
    a = np.clip((d - 0.55) / 0.6, 0, 1) ** 1.6 * kuat
    return (a * 255).astype(np.uint8)


class Suasana:
    def __init__(self):
        self.cache = {}

    def lapisan(self, nama):
        if nama not in self.cache:
            if nama == "gelap":
                warna, a0, v = (10, 8, 40), 0.42, 0.85
            elif nama == "merah":
                warna, a0, v = (150, 0, 0), 0.22, 0.75
            elif nama == "senja":
                warna, a0, v = (255, 120, 30), 0.14, 0.45
            else:  # malam
                warna, a0, v = (5, 15, 60), 0.30, 0.6
            vig = vinyet(v).astype(np.float32) / 255
            a = np.clip(a0 + vig * (1 - a0), 0, 1)
            arr = np.zeros((H, W, 4), np.uint8)
            arr[..., :3] = warna
            arr[..., 3] = (a * 255).astype(np.uint8)
            self.cache[nama] = Image.fromarray(arr)
        return self.cache[nama]


def tendangan(sc, t):
    """Pengali zoom gaya editor Shorts: 'punch' kecil tiap ganti adegan dan tiap kata sorotan diucapkan."""
    k = 1.0
    if t < 0.22:
        k *= 1 + 0.07 * (1 - ease_out(t / 0.22))
    for tk in sc.get("sorot_t", ()):
        dt = t - tk
        if 0 <= dt < 0.4:
            k *= 1 + 0.075 * (dt / 0.06 if dt < 0.06 else (1 - (dt - 0.06) / 0.34) ** 2)
    return k


class Kamera:
    """Hasil hitungan kamera untuk satu frame: crop + rotasi. Bisa memetakan titik dunia -> layar."""

    def __init__(self, sc, t, layar):
        kam = sc["kamera"]
        dur = sc["durasi"]
        z0, z1 = kam["zoom"]
        z = z0 + (z1 - z0) * ease(kam["gaya"], t / max(dur, 1e-3))
        if sc.get("dinamis"):
            z *= tendangan(sc, t)
        ox = oy = 0.0
        for g in kam["goyang"]:
            if g["t"] <= t <= g["t"] + g["durasi"]:
                p = 1 - (t - g["t"]) / g["durasi"]
                ox += g["kuat"] * p * math.sin(t * 97.0)
                oy += g["kuat"] * p * math.cos(t * 83.0)
        if ox or oy:
            z = max(z, 1.0 + 2.2 * max(abs(ox), abs(oy)) / W)
        self.sudut = kam["miring"]
        self.aktif = z > 1.0001 or bool(self.sudut)
        f = kam["fokus"]
        if isinstance(f, str) and f in layar:
            fx, fy = layar[f]["hx"], layar[f]["hy"] + layar[f]["hw"] * 0.6
        elif isinstance(f, list):
            fx, fy = float(f[0]), float(f[1])
        else:
            fx, fy = W / 2, H / 2
        cw, ch = W / z, H / z
        left = min(max(fx - cw / 2 + ox, 0), W - cw)
        top = min(max(fy - ch * 0.55 + oy, 0), H - ch)
        self.cx, self.cy = left + cw / 2, top + ch / 2
        if self.sudut:
            # rotasi di sekitar pusat crop, lalu crop lebih kecil supaya sudut tidak kosong
            r = math.radians(abs(self.sudut))
            s = math.cos(r) + (H / W) * math.sin(r)
            cw, ch = cw / s, ch / s
        self.box = (self.cx - cw / 2, self.cy - ch / 2, self.cx + cw / 2, self.cy + ch / 2)
        self.z = W / cw

    def terapkan(self, frame):
        if not self.aktif:
            return frame
        if self.sudut:
            frame = frame.rotate(self.sudut, resample=Image.BICUBIC, center=(self.cx, self.cy))
        return frame.resize((W, H), Image.BICUBIC, box=self.box)

    def titik(self, x, y):
        """Titik di dunia -> titik di layar setelah kamera."""
        if not self.aktif:
            return x, y
        if self.sudut:
            r = math.radians(self.sudut)
            dx, dy = x - self.cx, y - self.cy
            x, y = self.cx + dx * math.cos(r) + dy * math.sin(r), self.cy - dx * math.sin(r) + dy * math.cos(r)
        return (x - self.box[0]) * self.z, (y - self.box[1]) * self.z


# ------------------------------------------------------------------ render adegan

class Penyusun:
    def __init__(self, A):
        self.A = A
        self.ov = Overlay(A)
        self.balon = Balon(A)
        self.suasana = Suasana()
        self.bg_cache = {}

    def bg(self, b):
        if b["file"] not in self.bg_cache:
            im = self.A.gambar(b["file"])
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            self.bg_cache[b["file"]] = im
        return self.bg_cache[b["file"]]

    def frame(self, sc, t, tokoh_obj):
        canvas = self.bg(sc["bg"]).copy()
        layar = {}
        # posisi kepala dulu (untuk efek di belakang badan), gambar di kanvas sementara
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        urut = sorted(tokoh_obj, key=lambda o: o.d["lapisan"])
        for o in urut:
            o.gambar(tmp, t, self.ov, layar)
        for e in sc["efek"]:
            if e["posisi"] == "belakang_badan":
                gambar_efek(canvas, self.A, e, t, layar, sc)
        for p in sc["props"]:
            if p["lapisan"] == "belakang":
                gambar_props(canvas, self.A, p, t, layar, sc)
        canvas.alpha_composite(tmp)
        for p in sc["props"]:
            if p["lapisan"] != "belakang":
                gambar_props(canvas, self.A, p, t, layar, sc)
        for e in sc["efek"]:
            if e["posisi"] != "belakang_badan":
                gambar_efek(canvas, self.A, e, t, layar, sc)
        kam = Kamera(sc, t, layar)
        out = kam.terapkan(canvas)
        # balon jangan menutupi caption yang sedang tampil di bagian atas layar
        batas = 40
        for tx in sc["teks"]:
            if tx["mulai"] <= t <= tx["selesai"] and tx["y"] < H / 2:
                batas = max(batas, tx["y"] + T.caption(tx["isi"], tx["gaya"]).height / 2 + 24)
        for b in sc["balon"]:
            self.balon.tempel(out, b, t, layar, kam, batas)
        if sc["suasana"] != "normal":
            out.alpha_composite(self.suasana.lapisan(sc["suasana"]))
        for tx in sc["teks"]:
            if tx["mulai"] <= t <= tx["selesai"]:
                img = T.caption(tx["isi"], tx["gaya"])
                lt = t - tx["mulai"]
                if lt < 0.2:
                    s = max(0.02, ease_back(lt / 0.2))
                    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
                paste(out, img, W / 2 - img.width / 2, tx["y"] - img.height / 2)
        sub = sc.get("subtitle_cfg")
        for p in sc["subtitle"]:
            if p["t0"] <= t < p["t1"]:
                aktif = max(i for i, w in enumerate(p["waktu"]) if w <= t + 1e-6) if sub["kotak"] else -1
                img = T.subtitle(p["kata"], sub["ukuran"], sub["kapital"], aktif=aktif, warna_kotak=sub["kotak"])
                lt = t - p["t0"]
                if lt < 0.12:
                    s = 0.82 + 0.18 * ease_back(lt / 0.12)
                    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
                paste(out, img, W / 2 - img.width / 2, sc.get("subtitle_y", sub["y"]) - img.height / 2)
        if sc["transisi"] == "hitam" and t < 0.35:
            out.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - t / 0.35)))))
        elif sc["transisi"] == "putih" and t < 0.2:
            out.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - t / 0.2)))))
        return out


def peristiwa_suara(cer):
    ev = []
    t0 = 0.0
    for sc in cer["adegan"]:
        for s in sc["suara"]:
            ev.append((t0 + s["t"], s["nama"], s["vol"], s["durasi"]))
        for e in sc["efek"]:
            nama = e["suara"] if e["suara"] is not None else FX_SUARA.get(e["ref"]["slug"])
            if nama and S.ada_efek(nama):
                ev.append((t0 + e["mulai"], nama, 0.8, None))
        for b in sc["balon"]:
            nama = b["suara"] if b["suara"] is not None else "pop"
            if nama and S.ada_efek(nama):
                ev.append((t0 + b["mulai"], nama, 0.7, None))
        for p in sc["props"]:
            if p["gerak"] and p["suara"] is not False:
                ev.append((t0 + p["gerak"]["mulai"], p["suara"] or "whoosh", 0.8, p["gerak"]["durasi"] + 0.1))
            elif p["mulai"] > 0 and p["masuk"] == "pop" and p["suara"] is not False:
                ev.append((t0 + p["mulai"], p["suara"] or "pop", 0.6, None))
        for d in sc["tokoh"]:
            if d["masuk"] == "pop":
                ev.append((t0 + d["mulai"], "pop", 0.6, None))
            elif d["masuk"] in ("kiri", "kanan", "bawah"):
                ev.append((t0 + d["mulai"], "whoosh", 0.6, 0.4))
            for l in d["loncat"]:
                ev.append((t0 + l["t"], "boing", 0.6, None))
        for tx in sc["teks"]:
            if tx["gaya"] == "besar":
                ev.append((t0 + tx["mulai"], "pop", 0.7, None))
        if sc.get("dinamis") and t0 > 0:  # desir halus di tiap potongan adegan
            ev.append((max(0.0, t0 - 0.12), "whoosh", 0.22, 0.3))
        t0 += sc["durasi"]
    return ev


def narasi_trek(cer):
    out, t0 = [], 0.0
    for sc in cer["adegan"]:
        for n in sc["narasi"]:
            out.append((t0 + n["mulai"], n["x"]))
        t0 += sc["durasi"]
    return out


def _render_adegan(args):
    naskah, idx, fps, out_path, skala = args
    A = Aset()
    cer = C.muat(naskah, A, boleh_buat=False, log=lambda *_: None)
    sc = cer["adegan"][idx]
    P = Penyusun(A)
    tokoh_obj = [Tokoh(sc, d, A, i) for i, d in enumerate(sc["tokoh"])]
    n = int(round(sc["durasi"] * fps))
    ow, oh = int(W * skala) // 2 * 2, int(H * skala) // 2 * 2
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(out_path)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        im = P.frame(sc, i / fps, tokoh_obj).convert("RGB")
        if skala != 1:
            im = im.resize((ow, oh), Image.BILINEAR)
        pr.stdin.write(im.tobytes())
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError(f"ffmpeg gagal di adegan {idx + 1}")
    return idx


def render(naskah, out, fps=None, skala=1.0, jobs=None):
    A = Aset()
    cer = C.muat(naskah, A, log=lambda *_: None)  # narasi sudah dibuat waktu cek di main()
    fps = fps or cer["fps"]
    total = sum(sc["durasi"] for sc in cer["adegan"])
    out.parent.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        segs = [td / f"adegan_{i:02d}.mp4" for i in range(len(cer["adegan"]))]
        tugas = [(str(naskah), i, fps, segs[i], skala) for i in range(len(segs))]
        jobs = jobs or max(1, min(len(tugas), (mp.cpu_count() or 2)))
        with mp.Pool(jobs) as pool:
            for i in pool.imap_unordered(_render_adegan, tugas):
                print(f"  adegan {i + 1}/{len(segs)} selesai")
        lst = td / "daftar.txt"
        lst.write_text("".join(f"file '{s}'\n" for s in segs))
        wav = td / "suara.wav"
        S.simpan_wav(S.campur(peristiwa_suara(cer), total, cer["musik"], cer["vol_musik"],
                              narasi_trek(cer), cer["vol_narasi"], cer["latar"], cer["vol_latar"]), wav)
        # video bernarasi: keras suara disamakan ke standar Shorts/TikTok (-14 LUFS)
        norm = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(S.SR)] if narasi_trek(cer) else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", *norm, "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(f"Selesai: {out.relative_to(REPO) if out.is_relative_to(REPO) else out} "
          f"({total:.1f} detik video, {time.time() - t_start:.0f} detik render)")


def lembar(naskah, out, per_adegan=3):
    A = Aset()
    cer = C.muat(naskah, A, log=lambda *_: None)
    P = Penyusun(A)
    tiles = []
    for sc in cer["adegan"]:
        tok = [Tokoh(sc, d, A, i) for i, d in enumerate(sc["tokoh"])]
        for j in range(per_adegan):
            t = sc["durasi"] * (j + 0.5) / per_adegan
            im = P.frame(sc, t, tok).convert("RGB").resize((270, 480), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), f"A{sc['no']} t={t:.1f}", fill=(255, 0, 120))
            tiles.append(im)
    cols = per_adegan * 2
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 274, rows * 484), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 274, (i // cols) * 484))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"Lembar kontak: {out}")


def daftar():
    """Cetak semua nama yang bisa dipakai di naskah."""
    A = Aset()
    print("BACKGROUND:", ", ".join(A.bg))
    for t in A.tokoh:
        pose = ["master"] + sorted(A.pose.get(t, {})) if t != "stiko" else sorted(A.pose.get(t, {}))
        print(f"POSE {t}:", ", ".join(pose))
    print("EKSPRESI (stiko):", ", ".join(A.ekspresi))
    for t in A.tokoh:
        badan = [k for k, v in A.anim_tokoh.get(t, {}).items() if v["jenis"] == "badan"]
        lip = "lip-sync+kedip" if (t, "mulut") in A.anim else "belum ada lip-sync"
        print(f"ANIMASI {t} ({lip}):", ", ".join(badan) or "-")
    print("PROPS:", ", ".join(A.props))
    print("EFEK:", ", ".join(A.efek))
    print("SUARA (efek, rumus):", ", ".join(S.SFX))
    P = S.pustaka()
    if P["efek"]:
        print("SUARA (efek suasana, pustaka):", ", ".join(P["efek"]))
        print("MUSIK (musik: <nama>):", ", ".join(P["musik"]))
        print("LATAR SUARA (latar_suara: <nama> / otomatis):", ", ".join(P["latar"]))
    else:
        print("Pustaka musik & suara suasana belum dibuat: python3 asset_pipeline/buat_suara.py")
    print("SUARA NARASI (narator: suara):", ", ".join(N.SUARA))


def main():
    ap = argparse.ArgumentParser(description="Render naskah cerita stickman jadi video MP4.")
    ap.add_argument("naskah", nargs="?")
    ap.add_argument("--daftar", action="store_true", help="tampilkan semua nama aset/efek/suara yang tersedia")
    ap.add_argument("--keluar", help="path MP4 hasil (default output/video/<nama>.mp4)")
    ap.add_argument("--cepat", action="store_true", help="pratinjau cepat: 15 fps, setengah resolusi")
    ap.add_argument("--lembar", nargs="?", const="", help="buat lembar kontak PNG saja")
    ap.add_argument("--cek", action="store_true", help="cek naskah saja")
    ap.add_argument("--jobs", type=int)
    a = ap.parse_args()
    if a.daftar:
        daftar()
        return
    if not a.naskah:
        ap.error("sebutkan file naskah, contoh: python3 engine/render.py cerita/s1_alarm_pagi.yaml")
    naskah = Path(a.naskah)
    try:
        cer = C.muat(naskah, Aset())
    except C.NaskahError as e:
        print(f"Naskah bermasalah: {e}")
        sys.exit(1)
    total = sum(sc["durasi"] for sc in cer["adegan"])
    print(f"'{cer['judul']}': {len(cer['adegan'])} adegan, {total:.1f} detik")
    nar = [n for sc in cer["adegan"] for n in sc["narasi"]]
    if nar:
        kata = sum(len(n["kata"]) for n in nar)
        print(f"  narasi: {len(nar)} potong, {kata} kata, suara {cer['narator']['suara']}"
              f" ({cer['narator']['model']}), subtitle {'aktif' if cer['subtitle'] else 'mati'}")
        print("  durasi adegan: " + " | ".join(f"{sc['no']}:{sc['durasi']:.1f}" for sc in cer["adegan"]))
    for kunci, label in (("musik", "musik"), ("latar_suara", "suara latar")):
        bag, mulai = [], None
        for sc in cer["adegan"] + [None]:  # kelompokkan adegan berurutan yang sama
            f = sc[kunci] if sc else object()
            if mulai is None or f != mulai[1]:
                if mulai and mulai[1] is not None:
                    rentang = f"{mulai[0]}" if mulai[0] == akhir else f"{mulai[0]}-{akhir}"
                    bag.append(f"{Path(mulai[1]).stem} (adegan {rentang})")
                mulai = (sc["no"], f) if sc else None
            if sc:
                akhir = sc["no"]
        if bag:
            print(f"  {label}: " + " -> ".join(bag))
    if a.cek:
        print("Naskah OK.")
        return
    if a.lembar is not None:
        lembar(naskah, Path(a.lembar) if a.lembar else REPO / "output" / "video" / f"{naskah.stem}_lembar.png")
        return
    out = Path(a.keluar) if a.keluar else REPO / "output" / "video" / (naskah.stem + ("_cepat" if a.cepat else "") + ".mp4")
    render(naskah, out, fps=15 if a.cepat else None, skala=0.5 if a.cepat else 1.0, jobs=a.jobs)


if __name__ == "__main__":
    main()
