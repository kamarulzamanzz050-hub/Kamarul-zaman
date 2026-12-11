"""Mesin papan tulis B9 (whiteboard): goresan pena yang tumbuh satu per satu.

Prinsip (dari standar B9 directing-stickman-videos):
- SATU pena global per kanvas: goresan berikutnya baru mulai setelah goresan aktif selesai + angkat pena.
- Goresan tumbuh menyusuri jalurnya dengan kecepatan berubah (pelan di awal/akhir), ada jeda angkat & pindah.
- Operasi editor (pilih -> seret -> mendarat -> lepas, ketik/sisip teks) menghentikan pena selama berjalan.
- Caption abu-abu tulisan tangan, satu baris statis, tanpa panel/animasi.

Semua koordinat logis 360 x 640 (dikali SKALA ke 1080 x 1920).
"""
import math
from dataclasses import dataclass, field

import cairo
import numpy as np

from huruf import font

LW, LH = 360, 640
SKALA = 3.0
HITAM = (0.07, 0.07, 0.07)
MERAH = (0.71, 0.11, 0.20)
ABU = (0x56 / 255, 0x56 / 255, 0x56 / 255)
ABU_UI = (0.52, 0.54, 0.57)
BIRU_UI = (0.36, 0.56, 0.82)
PEN = 2.55          # lebar pena logis (~7.6 px)
PEN_TEKS = 1.75     # pena tulisan label
FONT = "EMSTech"
# kecepatan pena global (pengali): gambar, huruf, dan waktu angkat-pindah pena. Diatur dari naskah.json "pena".
PACU = dict(gambar=1.3, huruf=1.15, angkat=1.0)


# ----------------------------------------------------------------- geometri dasar

def panjang(p):
    p = np.asarray(p, float)
    return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) if len(p) > 1 else 0.0


def resample(pts, step=1.0):
    p = np.asarray(pts, float)
    keep = np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6])
    p = p[keep]
    if len(p) < 2:
        return np.vstack([p[:1], p[:1] + 0.01])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(2, int(math.ceil(s[-1] / step)) + 1)
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], 1)


def goyang(pts, rng, amp=0.45, gel=(38, 13), step=1.0):
    """Getaran tangan halus: offset tegak lurus jalur dengan 2 gelombang acak."""
    p = resample(pts, step)
    if len(p) < 3 or amp <= 0:
        return p
    d = np.gradient(p, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    f1, f2 = gel[0] * rng.uniform(0.8, 1.3), gel[1] * rng.uniform(0.8, 1.3)
    off = amp * (0.7 * np.sin(2 * np.pi * s / f1 + rng.uniform(0, 6.3)) +
                 0.3 * np.sin(2 * np.pi * s / f2 + rng.uniform(0, 6.3)))
    return p + nrm * off[:, None]


def bezier(*k, n=40):
    k = [np.asarray(a, float) for a in k]
    t = np.linspace(0, 1, n)[:, None]
    if len(k) == 3:
        return (1 - t) ** 2 * k[0] + 2 * (1 - t) * t * k[1] + t * t * k[2]
    return (1 - t) ** 3 * k[0] + 3 * (1 - t) ** 2 * t * k[1] + 3 * (1 - t) * t * t * k[2] + t ** 3 * k[3]


def spline(titik, n=16):
    """Catmull-Rom lewat semua titik."""
    P = np.asarray(titik, float)
    if len(P) < 3:
        return P
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def garis(a, b, bengkok=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = (a + b) / 2
    d = b - a
    nrm = np.array([-d[1], d[0]])
    return bezier(a, m + nrm * bengkok, b, n=24)


def elips(c, rx, ry=None, mulai=-100, putar=1, lebih=12, rng=None, wobble=0.035):
    """Lingkaran tangan: mulai di sudut tertentu, sedikit lewat dari 360 derajat, jari-jari bergoyang."""
    ry = rx if ry is None else ry
    rng = rng or np.random.default_rng(0)
    a0 = math.radians(mulai)
    tot = 2 * math.pi + math.radians(lebih)
    t = np.linspace(0, tot, 90)
    w = 1 + wobble * np.sin(t * rng.uniform(1.6, 2.4) + rng.uniform(0, 6)) - 0.02 * t / tot
    ang = a0 + putar * t
    return np.stack([c[0] + rx * w * np.cos(ang), c[1] + ry * w * np.sin(ang)], 1)


def busur(c, rx, ry, a0, a1, n=40):
    t = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + rx * np.cos(t), c[1] + ry * np.sin(t)], 1)


def kotak(x0, y0, x1, y1, r=4.0, rng=None, lebih=6):
    """Kotak sudut bulat satu goresan searah jarum jam, mulai kiri-atas, sedikit lewat titik awal."""
    rng = rng or np.random.default_rng(0)
    pts = []
    sudut = [((x1 - r, y0 + r), -90, 0), ((x1 - r, y1 - r), 0, 90), ((x0 + r, y1 - r), 90, 180),
             ((x0 + r, y0 + r), 180, 270)]
    pts.append((x0 + r, y0))
    for (cx, cy), a0, a1 in sudut:
        pts.extend(busur((cx, cy), r, r, a0, a1, 6).tolist())
    pts.append((x0 + r + lebih, y0 + rng.uniform(-0.6, 0.6)))
    return np.array(pts)


def kepala_panah(ujung, arah, uk=8.0, sudut=28):
    """Kepala panah 'V' satu goresan: sayap kiri -> ujung -> sayap kanan."""
    u = np.asarray(arah, float)
    u /= np.linalg.norm(u) + 1e-9
    def rot(v, a):
        a = math.radians(a)
        return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])
    e = np.asarray(ujung, float)
    return np.array([e - rot(u, sudut) * uk, e, e - rot(u, -sudut) * uk])


def panah(a, b, bengkok=0.0, uk=8.0):
    sh = garis(a, b, bengkok)
    arah = sh[-1] - sh[-4]
    return [sh, kepala_panah(sh[-1], arah, uk)]


def panah_kurva(titik, uk=8.0):
    sh = spline(titik)
    return [sh, kepala_panah(sh[-1], sh[-1] - sh[-5], uk)]


def centang(c, s=10.0):
    c = np.asarray(c, float)
    return [spline([c + (-0.9 * s, -0.05 * s), c + (-0.35 * s, 0.55 * s), c + (0.2 * s, -0.2 * s),
                    c + (1.0 * s, -1.0 * s)], 8)]


def silang(c, s=9.0):
    c = np.asarray(c, float)
    return [garis(c + (-s, -s), c + (s, s), 0.04), garis(c + (s, -s), c + (-s, s), -0.04)]


def bintang(c, r=14.0, rin=0.45, mulai=-90):
    pts = []
    for i in range(11):
        a = math.radians(mulai + i * 36)
        rr = r if i % 2 == 0 else r * rin
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    return np.array(pts)


def geser(polys, dx=0.0, dy=0.0):
    return [np.asarray(p, float) + (dx, dy) for p in polys]


def bbox(polys, pad=0.0):
    a = np.vstack([np.asarray(p) for p in polys])
    return [a[:, 0].min() - pad, a[:, 1].min() - pad, a[:, 0].max() + pad, a[:, 1].max() + pad]


# ----------------------------------------------------------------- data waktu

def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_io(u):
    u = min(1.0, max(0.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


@dataclass
class Goresan:
    id: str
    scene: str
    gid: str
    pts: np.ndarray
    warna: tuple
    lebar: float
    start: float
    end: float
    k: float = 0.45        # kelengkungan profil kecepatan (pelan awal/akhir)
    jenis: str = "gambar"  # gambar | huruf

    def progres(self, t):
        if t <= self.start:
            return 0.0
        if t >= self.end:
            return 1.0
        u = (t - self.start) / (self.end - self.start)
        return (1 - self.k) * u + self.k * u * u * (3 - 2 * u)


@dataclass
class Ketikan:
    """Huruf yang diketik (muncul utuh per tombol), bukan goresan pena."""
    gid: str
    t: float
    pts: list
    warna: tuple
    lebar: float


@dataclass
class Seret:
    gid: list
    t_dekat: float      # kursor mulai mendekat
    t_pilih: float      # seleksi muncul (acquire)
    t_gerak0: float
    t_gerak1: float
    t_lepas: float      # seleksi & kursor hilang
    delta: tuple
    alasan: str
    lengkung: float = 0.12
    pegang: tuple = (0.75, 0.8)  # titik pegang relatif bbox


@dataclass
class Geser:
    """Pergeseran teks karena sisipan ketikan (reflow), bukan seret."""
    gid: str
    kunci: list  # [(t, dx_total)]


@dataclass
class EditTeks:
    gid_teks: list
    t0: float
    t1: float
    kotak: list  # bbox logis kotak teks
    caret: list  # [(t, x)] posisi caret
    y0: float
    y1: float


class Kanvas:
    def __init__(self, nama, t0, seed=1):
        self.nama = nama
        self.t0 = t0
        self.t1 = None
        self.t = t0             # kursor antrean pena
        self.goresan = []
        self.ketikan = []
        self.seret = []
        self.geser_ops = []
        self.edit_teks = []
        self.rng = np.random.default_rng(seed)
        self.n = 0
        self.ujung = None       # posisi pena terakhir (buat jarak pindah)
        self.catatan = []       # rencana per objek (buat ledger)
        self.pacu_gambar = PACU["gambar"]  # pengali kecepatan pena (gambar / huruf)
        self.pacu_huruf = PACU["huruf"]
        self.angkat = PACU["angkat"]

    # ---- antrean pena
    def tunggu(self, t):
        self.t = max(self.t, t)

    def _tambah(self, gid, pts, warna, lebar, laju, jenis, mn, mx, amp):
        p = goyang(pts, self.rng, amp=amp) if amp > 0 else resample(pts)
        L = panjang(p)
        if self.ujung is not None:  # angkat pena + pindah ke awal goresan berikutnya
            jarak = float(np.linalg.norm(p[0] - self.ujung))
            if jenis == "huruf":
                self.t += (0.018 + min(0.06, jarak / 2600) + self.rng.uniform(0.0, 0.012)) * self.angkat
            else:
                self.t += (0.026 + min(0.1, jarak / 2200) + self.rng.uniform(0.0, 0.02)) * self.angkat
        pacu = self.pacu_huruf if jenis == "huruf" else self.pacu_gambar
        dur = float(np.clip(L / (laju * pacu * self.rng.uniform(0.85, 1.18)), mn, mx))
        self.n += 1
        g = Goresan(f"{self.nama}:{self.n:03d}", self.nama, gid, p, warna,
                    lebar * self.rng.uniform(0.95, 1.05), round(self.t, 4), round(self.t + dur, 4),
                    k=self.rng.uniform(0.3, 0.65), jenis=jenis)
        self.goresan.append(g)
        self.t += dur
        self.ujung = p[-1]
        return g

    def gambar(self, gid, polys, at=None, warna=HITAM, lebar=PEN, laju=330.0, amp=0.45, jeda=0.06,
               mn=0.07, mx=0.9, catatan=""):
        if at is not None:
            self.tunggu(at)
        t_awal = self.t
        out = [self._tambah(gid, p, warna, lebar, laju, "gambar", mn, mx, amp) for p in polys]
        self.t += jeda
        self.catatan.append(dict(gid=gid, mulai=round(t_awal, 3), selesai=round(self.t, 3), catatan=catatan,
                                 jangkar=None if at is None else round(at, 3)))
        return out

    def tulis(self, gid, teks, x, y, cap=12.0, warna=HITAM, lebar=PEN_TEKS, rata="kiri", laju=230.0,
              at=None, jeda_huruf=0.012, jeda=0.05, catatan=""):
        """Tulisan tangan: tiap sub-path huruf = satu goresan. Return info tata letak."""
        f = font(FONT)
        hur, lb = f.susun(teks, cap)
        x0 = x - lb / 2 if rata == "tengah" else (x - lb if rata == "kanan" else x)
        if at is not None:
            self.tunggu(at)
        t_awal = self.t
        posisi = []
        for c, paths in hur:
            px = [p + (x0, y) for p in paths]
            posisi.append((c, px))
            for p in px:
                self._tambah(gid, p, warna, lebar, laju, "huruf", 0.07, 0.4, amp=0.12 * cap / 12)
            if paths:
                self.t += jeda_huruf
        self.t += jeda
        self.catatan.append(dict(gid=gid, mulai=round(t_awal, 3), selesai=round(self.t, 3),
                                 catatan=catatan or f"tulis '{teks}'", jangkar=None if at is None else round(at, 3)))
        semua = [p for _, ps in posisi for p in ps]
        return dict(x0=x0, x1=x0 + lb, lebar=lb, bbox=bbox(semua) if semua else [x0, y - cap, x0 + lb, y],
                    posisi=posisi)

    # ---- operasi editor
    def seret_objek(self, gid, delta, alasan, at=None, dekat=0.22, pilih=0.28, gerak=0.75, mendarat=0.22,
                    lepas=0.16, lengkung=0.12, pegang=(0.75, 0.8)):
        gid = gid if isinstance(gid, list) else [gid]
        if at is not None:
            self.tunggu(at)
        t = self.t + 0.05
        op = Seret(gid, t, t + dekat, t + dekat + pilih, t + dekat + pilih + gerak,
                   t + dekat + pilih + gerak + mendarat + lepas, tuple(delta), alasan, lengkung, pegang)
        self.seret.append(op)
        self.t = op.t_lepas + 0.12
        self.ujung = None
        return op

    def ketik_sisip(self, gid_baru, teks, x, y, cap, gid_geser=None, at=None, per_huruf=0.075, warna=HITAM,
                    lebar=PEN_TEKS, kotak_teks=None):
        """Ketik teks di posisi (x, y) baseline; teks gid_geser terdorong ke kanan tiap huruf (reflow)."""
        f = font(FONT)
        if at is not None:
            self.tunggu(at)
        t = self.t + 0.25   # caret muncul dulu
        hur, lb = f.susun(teks, cap)
        k = cap / f.cap
        kunci = [(self.t, 0.0)]
        caret = [(self.t, x)]
        cx = x
        for c, paths in hur:
            adv = f.glyph.get(c, f.glyph["?"])[0] * k
            if paths:
                self.ketikan.append(Ketikan(gid_baru, round(t, 4), [p + (x, y) for p in paths], warna, lebar))
            cx += adv
            kunci.append((round(t, 4), cx - x))
            caret.append((round(t, 4), cx))
            t += per_huruf * self.rng.uniform(0.75, 1.3) * (1.6 if c == " " else 1.0)
        if gid_geser:
            self.geser_ops.append(Geser(gid_geser, kunci))
        t_selesai = t + 0.2
        self.edit_teks.append(EditTeks([gid_baru] + ([gid_geser] if gid_geser else []), self.t, t_selesai,
                                       kotak_teks, caret, y - cap * 1.25, y + cap * 0.35))
        self.t = t_selesai + 0.08
        self.ujung = None
        return dict(t0=kunci[0][0], t1=t_selesai, lebar=lb, ketukan=[a for a, _ in kunci[1:]])

    # ---- posisi pemilik (owner) di waktu t
    def offset(self, gid, t):
        dx = dy = 0.0
        for op in self.seret:
            if gid in op.gid and t >= op.t_gerak0:
                u = ease_io((t - op.t_gerak0) / (op.t_gerak1 - op.t_gerak0))
                dx += op.delta[0] * u
                dy += op.delta[1] * u
                # lintasan sedikit melengkung (gerak tangan), nol di awal & akhir
                L = math.hypot(*op.delta)
                if L > 0:
                    nx, ny = -op.delta[1] / L, op.delta[0] / L
                    b = op.lengkung * L * math.sin(math.pi * u)
                    dx += nx * b
                    dy += ny * b
        for op in self.geser_ops:
            if op.gid == gid:
                v = prev = 0.0
                for tk, vk in op.kunci[1:]:  # teks terdorong dulu, huruf baru muncul tepat di tk
                    if t >= tk:
                        v = prev = vk
                    elif t >= tk - 0.05:
                        v = prev + (vk - prev) * ease_io((t - (tk - 0.05)) / 0.05)
                        break
                    else:
                        break
                dx += v
        return dx, dy

    def bbox_gid(self, gids, t=None):
        ps = [g.pts for g in self.goresan if g.gid in gids]
        ps += [p for k in self.ketikan if k.gid in gids for p in k.pts]
        return bbox(ps)

    def ledger(self):
        return [dict(scene=g.scene, id=g.id, gid=g.gid, start=g.start, end=g.end, kind=g.jenis)
                for g in self.goresan]


# ----------------------------------------------------------------- caption

@dataclass
class Caption:
    t0: float
    t1: float
    teks: str


CAP_CAPTION = 13.5
Y_CAPTION = 486.0     # baseline logis (= 1458 px): di atas zona UI bawah Shorts/TikTok/Reels
LEBAR_CAPTION = 2.3 / SKALA


def lebar_teks(teks, cap):
    return font(FONT).susun(teks, cap)[1]


# ----------------------------------------------------------------- render

def _jalur(ctx, p):
    ctx.move_to(p[0][0], p[0][1])
    for q in p[1:]:
        ctx.line_to(q[0], q[1])


def gambar_goresan(ctx, g, t, dx, dy):
    pr = g.progres(t)
    if pr <= 0:
        return
    p = g.pts
    n = len(p)
    if pr < 1:
        f = pr * (n - 1)
        i = int(f)
        sisa = f - i
        bag = p[:i + 1]
        if i + 1 < n:
            bag = np.vstack([bag, p[i] + (p[i + 1] - p[i]) * sisa])
        p = bag
        if len(p) < 2:
            p = np.vstack([p, p + 0.05])
    ctx.set_source_rgb(*g.warna)
    ctx.set_line_width(g.lebar)
    _jalur(ctx, p + (dx, dy))
    ctx.stroke()


def kursor(ctx, x, y, s=1.0):
    pts = [(0, 0), (0, 13), (3.2, 10), (5.6, 15.2), (7.6, 14.3), (5.3, 9.3), (9.4, 9.1)]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.08, 0.08, 0.08)
    ctx.set_line_width(0.9)
    ctx.stroke()
    ctx.restore()


def seleksi(ctx, b):
    x0, y0, x1, y1 = b
    ctx.set_source_rgb(*ABU_UI)
    ctx.set_line_width(0.7)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.stroke()
    for hx, hy in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
        ctx.rectangle(hx - 1.7, hy - 1.7, 3.4, 3.4)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ABU_UI)
        ctx.set_line_width(0.6)
        ctx.stroke()


def render_kanvas(ctx, kv, t):
    """Gambar isi kanvas di waktu t (koordinat logis; ctx sudah di-scale)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    cache = {}

    def off(gid):
        if gid not in cache:
            cache[gid] = kv.offset(gid, t)
        return cache[gid]

    for g in kv.goresan:
        if g.start <= t:
            gambar_goresan(ctx, g, t, *off(g.gid))
    for k in kv.ketikan:
        if k.t <= t:
            dx, dy = off(k.gid)
            ctx.set_source_rgb(*k.warna)
            ctx.set_line_width(k.lebar)
            for p in k.pts:
                _jalur(ctx, p + (dx, dy))
                ctx.stroke()
    # UI edit teks: kotak teks tipis + caret
    for e in kv.edit_teks:
        if e.t0 <= t < e.t1:
            if e.kotak:
                x0, y0, x1, y1 = e.kotak
                ctx.set_source_rgb(*BIRU_UI)
                ctx.set_line_width(0.6)
                ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
                ctx.stroke()
            cx = e.caret[0][1]
            for tc, xc in e.caret:
                if t >= tc:
                    cx = xc
            ketik_baru = any(0 <= t - tc < 0.35 for tc, _ in e.caret[1:])
            if ketik_baru or int((t - e.t0) / 0.27) % 2 == 0:
                ctx.set_source_rgb(0.1, 0.1, 0.1)
                ctx.set_line_width(0.8)
                ctx.move_to(cx + 1.2, e.y0)
                ctx.line_to(cx + 1.2, e.y1)
                ctx.stroke()
    # UI seret: kursor mendekat -> seleksi -> gerak -> mendarat -> lepas
    for op in kv.seret:
        if not (op.t_dekat <= t < op.t_lepas):
            continue
        dx, dy = kv.offset(op.gid[0], t)
        b0 = kv.bbox_gid(op.gid)
        pad = 4.0
        b = [b0[0] - pad + dx, b0[1] - pad + dy, b0[2] + pad + dx, b0[3] + pad + dy]
        gx = b[0] + (b[2] - b[0]) * op.pegang[0]
        gy = b[1] + (b[3] - b[1]) * op.pegang[1]
        if t < op.t_pilih:  # kursor meluncur masuk dari kanan bawah
            u = ease_io((t - op.t_dekat) / (op.t_pilih - op.t_dekat))
            kursor(ctx, gx + (1 - u) * 26, gy + (1 - u) * 20)
            continue
        seleksi(ctx, b)
        kursor(ctx, gx, gy)


def render_caption(ctx, teks):
    f = font(FONT)
    hur, lb = f.susun(teks, CAP_CAPTION)
    x0 = LW / 2 - lb / 2
    ctx.set_source_rgb(*ABU)
    ctx.set_line_width(LEBAR_CAPTION)
    for _, ps in hur:
        for p in ps:
            _jalur(ctx, p + (x0, Y_CAPTION))
            ctx.stroke()


# ----------------------------------------------------------------- watermark

@dataclass
class Watermark:
    """Tanda channel statis bergaya coretan papan: ikon TV kecil + nama, abu-abu dengan aksen merah.
    Bukan bagian kanvas (tidak ikut pena tunggal); tampil sama di semua frame."""
    teks: str = "srulix"
    aksen: str = "tv"
    x: float = 18.0        # kiri ikon (logis)
    y: float = 47.0        # baseline tulisan (logis)
    cap: float = 9.0
    alpha: float = 0.85
    seed: int = 7
    _goresan: list = field(default_factory=list, repr=False)

    def siapkan(self):
        rng = np.random.default_rng(self.seed)
        g = []   # (warna, lebar, [polyline])
        x, y, c = self.x, self.y, self.cap
        # ikon TV: layar sudut bulat, antena V, kaki, segitiga play merah
        w, h = 1.95 * c, 1.5 * c
        x0, y1 = x, y + 0.15 * c
        y0 = y1 - h
        ikon = [goyang(kotak(x0, y0, x0 + w, y1, r=2.6, rng=rng, lebih=3), rng, amp=0.18, gel=(20, 8), step=0.6)]
        mx = x0 + w / 2
        ikon.append(goyang(np.array([(mx - 0.42 * c, y0 - 0.78 * c), (mx, y0 - 0.06 * c),
                                     (mx + 0.48 * c, y0 - 0.86 * c)]), rng, amp=0.12, step=0.6))
        ikon.append(garis((x0 + 0.28 * w, y1 + 0.05 * c), (x0 + 0.2 * w, y1 + 0.42 * c)))
        ikon.append(garis((x0 + 0.72 * w, y1 + 0.05 * c), (x0 + 0.8 * w, y1 + 0.42 * c)))
        g.append((ABU, 1.45, ikon))
        cy = (y0 + y1) / 2
        tri = np.array([(mx - 0.26 * c, cy - 0.34 * c), (mx - 0.26 * c, cy + 0.34 * c), (mx + 0.36 * c, cy),
                        (mx - 0.26 * c, cy - 0.34 * c)])
        g.append((MERAH, 1.3, [goyang(tri, rng, amp=0.1, step=0.5)]))
        f = font(FONT)
        tx = x0 + w + 0.62 * c
        hur, lb = f.susun(self.teks, c)
        g.append((ABU, 1.35, [p + (tx, y) for _, ps in hur for p in ps]))
        if self.aksen:
            hur2, _ = f.susun(self.aksen, c)
            g.append((MERAH, 1.35, [p + (tx + lb + 0.55 * c, y) for _, ps in hur2 for p in ps]))
        self._goresan = g
        return self

    def bbox(self):
        return bbox([p for _, _, ps in self._goresan for p in ps])

    def render(self, ctx):
        if not self._goresan:
            self.siapkan()
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.push_group()
        for warna, lebar, ps in self._goresan:
            ctx.set_source_rgb(*warna)
            ctx.set_line_width(lebar)
            for p in ps:
                _jalur(ctx, p)
                ctx.stroke()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(self.alpha)
        ctx.restore()


class Film:
    def __init__(self, durasi, fps=30):
        self.durasi = durasi
        self.fps = fps
        self.kanvas = []
        self.caption = []
        self.sfx = []   # (t, nama, vol)
        self.wm = None  # Watermark opsional

    def kanvas_baru(self, nama, t0, seed=None):
        if self.kanvas:
            self.kanvas[-1].t1 = t0
        kv = Kanvas(nama, t0, seed=seed if seed is not None else len(self.kanvas) + 11)
        self.kanvas.append(kv)
        return kv

    def tutup(self):
        """Potongan bersih: kanvas baru mulai tepat saat goresan pertamanya sudah terlihat (tanpa frame kosong);
        kanvas sebelumnya tetap tampil utuh sampai titik itu."""
        for i, kv in enumerate(self.kanvas):
            if i > 0 and kv.goresan:
                mulai = min(g.start for g in kv.goresan) + 0.6 / self.fps
                self.kanvas[i - 1].t1 = mulai
                kv.t0 = mulai
        if self.kanvas:
            self.kanvas[-1].t1 = self.durasi

    def kanvas_di(self, t):
        for kv in self.kanvas:
            if kv.t0 <= t < kv.t1:
                return kv
        return None

    def caption_di(self, t):
        for c in self.caption:
            if c.t0 <= t < c.t1:
                return c
        return None

    def frame(self, t, surface=None):
        W, H = int(LW * SKALA), int(LH * SKALA)
        s = surface or cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        ctx = cairo.Context(s)
        ctx.set_source_rgb(1, 1, 1)
        ctx.paint()
        ctx.scale(SKALA, SKALA)
        kv = self.kanvas_di(t)
        if kv:
            render_kanvas(ctx, kv, t)
        c = self.caption_di(t)
        if c:
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            render_caption(ctx, c.teks)
        if self.wm:
            self.wm.render(ctx)
        s.flush()
        return s

    def ledger(self):
        out = []
        for kv in self.kanvas:
            out.extend(kv.ledger())
        return out
