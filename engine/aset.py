"""Akses aset lewat assets/manifest.json + cache gambar (dipotong & diskalakan)."""
import difflib
import json
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
ASSETS = REPO / "assets"


class AsetError(ValueError):
    pass


def saran(nama, pilihan):
    m = difflib.get_close_matches(str(nama), list(pilihan), n=3, cutoff=0.5)
    return f" Mungkin maksudnya: {', '.join(m)}." if m else ""


class Aset:
    def __init__(self, root=ASSETS):
        self.root = Path(root)
        self.m = json.loads((self.root / "manifest.json").read_text())
        K = self.m["konvensi"]["kanvas_tokoh"]
        self.ground_y, self.center_x, self.canvas = K["ground_y"], K["center_x"], K["lebar"]
        self.bg = {b["slug"]: b for b in self.m["background"]}
        self.tokoh = self.m["tokoh"]
        self.pose = {}
        for p in self.m["pose"]:
            self.pose.setdefault(p.get("tokoh", "stiko"), {})[p["slug"]] = p
        self.ekspresi = {e["slug"]: e for e in self.m["ekspresi"]}
        self.props = {p["slug"]: p for p in self.m["props"]}
        self.efek = {e["slug"]: e for e in self.m["efek"]}
        self.anim = {(a.get("tokoh", "stiko"), a["slug"]): a for a in self.m["animasi"]}
        self.anim_tokoh = {}
        for a in self.m["animasi"]:
            self.anim_tokoh.setdefault(a.get("tokoh", "stiko"), {})[a["slug"]] = a
        self._trim = {}
        self._scaled = {}

    # ------------------------------------------------------------ pencarian
    def cari_bg(self, slug):
        if slug not in self.bg:
            raise AsetError(f"background '{slug}' tidak ada.{saran(slug, self.bg)}")
        return self.bg[slug]

    def cari_pose(self, tokoh, slug):
        """Pose tokoh. 'master' = gambar master tokoh."""
        if tokoh not in self.tokoh:
            raise AsetError(f"tokoh '{tokoh}' tidak ada.{saran(tokoh, self.tokoh)}")
        if slug in (None, "master", "berdiri"):
            if tokoh == "stiko" and slug == "berdiri":
                return self.pose["stiko"]["berdiri_santai"]
            t = self.tokoh[tokoh]
            return dict(slug="master", file=t["master"], kepala=t.get("kepala"), wajah=t.get("wajah"),
                        bbox=t["bbox"], emosi="netral", napak_lantai=True, sudut="front view")
        pilihan = self.pose.get(tokoh, {})
        if slug not in pilihan:
            if tokoh != "stiko" and not pilihan:
                raise AsetError(f"{tokoh} baru punya pose 'master'. Pose '{slug}' belum dibuat "
                                f"(prompt-nya ada di 10_tambahan).")
            raise AsetError(f"pose '{slug}' untuk {tokoh} tidak ada.{saran(slug, pilihan)} "
                            f"Semua nama: python3 engine/render.py --daftar")
        return pilihan[slug]

    def cari_anim(self, tokoh, slug):
        """Animasi badan milik satu tokoh (set v1 Stiko + set v2.0 semua tokoh)."""
        if tokoh not in self.tokoh:
            raise AsetError(f"tokoh '{tokoh}' tidak ada.{saran(tokoh, self.tokoh)}")
        pilihan = {k: v for k, v in self.anim_tokoh.get(tokoh, {}).items() if v["jenis"] == "badan"}
        if slug in self.anim_tokoh.get(tokoh, {}) and slug not in pilihan:
            raise AsetError(f"animasi '{slug}' adalah overlay kepala; pakai 'bicara: true' / kedip otomatis.")
        if slug not in pilihan:
            lain = sorted(t for t, d in self.anim_tokoh.items() if slug in d and d[slug]["jenis"] == "badan")
            pesan = f"animasi '{slug}' untuk {tokoh} tidak ada.{saran(slug, pilihan)}"
            if lain:
                pesan += f" ('{slug}' baru ada untuk: {', '.join(lain)}.)"
            raise AsetError(pesan + f" Animasi {tokoh}: {', '.join(sorted(pilihan)) or '-'}")
        return pilihan[slug]

    def cari(self, jenis, slug):
        if jenis == "animasi":
            return self.cari_anim("stiko", slug)
        tabel = {"ekspresi": self.ekspresi, "props": self.props, "efek": self.efek}[jenis]
        if slug not in tabel:
            raise AsetError(f"{jenis} '{slug}' tidak ada.{saran(slug, tabel)}")
        return tabel[slug]

    # ------------------------------------------------------------ gambar
    def gambar(self, rel):
        return Image.open(self.root / rel).convert("RGBA")

    def potong(self, rel, flip=False):
        """Gambar dipotong ke isi (alpha), plus posisi potongan di kanvas aslinya."""
        key = (rel, flip)
        if key not in self._trim:
            im = self.gambar(rel)
            if flip:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            bb = im.getchannel("A").getbbox() or (0, 0, 1, 1)
            self._trim[key] = (im.crop(bb), bb[0], bb[1], im.width, im.height)
        return self._trim[key]

    def skala(self, rel, flip, sx, sy, sudut=0.0):
        """Potongan gambar diskalakan (dibulatkan supaya cache efektif)."""
        img, x0, y0, W, H = self.potong(rel, flip)
        w = max(1, int(round(img.width * sx)))
        h = max(1, int(round(img.height * sy)))
        sudut = round(sudut, 1)
        key = (rel, flip, w, h, sudut)
        out = self._scaled.get(key)
        if out is None:
            out = img.resize((w, h), Image.LANCZOS if (sx < 1 or sy < 1) else Image.BICUBIC)
            if sudut:
                out = out.rotate(sudut, resample=Image.BICUBIC, expand=True)
            if len(self._scaled) > 600:
                self._scaled.clear()
            self._scaled[key] = out
        return out, x0, y0, W, H

    def wajah_geser(self, rel, kep):
        """Pusat mata relatif pusat kepala, dibagi lebar kepala: (dx, dy). Cuma mata yang dihitung (bagian
        gelap di atas 0.12 x lebar kepala dari pusat): mulut yang sedang mangap lebar tidak menggeser hasilnya.
        Wajah depan ~(0, -0.034); tiga perempat / samping bergeser ke arah hadap."""
        key = ("wajah", rel)
        if key not in self._trim:
            import numpy as np
            a = np.asarray(self.gambar(rel)).astype(np.float32)
            r = int(0.4 * kep["w"])
            cx, cy = int(kep["cx"]), int(kep["cy"])
            y0, x0 = max(0, cy - r), max(0, cx - r)
            sub = a[y0:cy + r, x0:cx + r]
            yy, xx = np.mgrid[y0:y0 + sub.shape[0], x0:x0 + sub.shape[1]]
            lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
            gelap = ((np.hypot(xx - kep["cx"], yy - kep["cy"]) < r) & (sub[..., 3] > 128) & (lum < 90)
                     & (yy - kep["cy"] < 0.12 * kep["w"]))
            if gelap.sum() > 30:
                self._trim[key] = (float((xx[gelap].mean() - kep["cx"]) / kep["w"]),
                                   float((yy[gelap].mean() - kep["cy"]) / kep["w"]))
            else:
                self._trim[key] = (0.0, -0.034)
        return self._trim[key]
