"""Font satu-garis (SVG font EMS / Hershey, lisensi SIL OFL) -> goresan pena per huruf.

Tiap huruf terdiri dari beberapa sub-path (satu sub-path = satu goresan pena dari M sampai M berikutnya).
Koordinat keluar dalam satuan logis kanvas (y ke bawah), baseline di y=0.
"""
import html
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

FONTS = Path(__file__).resolve().parent / "fonts"


def _flatten(d):
    """Path SVG absolut (M, L, C, Q) -> list sub-path (list titik font-unit, y ke atas)."""
    tok = re.findall(r"[MLCQZmlcqz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    subs, cur, i, cmd = [], None, 0, None
    p = np.zeros(2)

    def ambil(n):
        nonlocal i
        v = [float(t) for t in tok[i:i + n]]
        i += n
        return v

    while i < len(tok):
        t = tok[i]
        if t.isalpha():
            cmd = t.upper()
            i += 1
            if cmd == "Z":
                if cur:
                    cur.append(cur[0])
                continue
        if cmd == "M":
            x, y = ambil(2)
            cur = [(x, y)]
            subs.append(cur)
            p = np.array([x, y])
            cmd = "L"
        elif cmd == "L":
            x, y = ambil(2)
            cur.append((x, y))
            p = np.array([x, y])
        elif cmd == "C":
            x1, y1, x2, y2, x, y = ambil(6)
            for s in np.linspace(0, 1, 9)[1:]:
                a = (1 - s) ** 3 * p + 3 * (1 - s) ** 2 * s * np.array([x1, y1]) + \
                    3 * (1 - s) * s * s * np.array([x2, y2]) + s ** 3 * np.array([x, y])
                cur.append(tuple(a))
            p = np.array([x, y])
        elif cmd == "Q":
            x1, y1, x, y = ambil(4)
            for s in np.linspace(0, 1, 7)[1:]:
                a = (1 - s) ** 2 * p + 2 * (1 - s) * s * np.array([x1, y1]) + s * s * np.array([x, y])
                cur.append(tuple(a))
            p = np.array([x, y])
        else:
            i += 1
    return [s for s in subs if len(s) >= 2]


class Font:
    def __init__(self, nama):
        teks = (FONTS / f"{nama}.svg").read_text(encoding="utf-8")
        self.nama = nama
        m = re.search(r'<font[^>]*horiz-adv-x="([\d.]+)"', teks)
        self.adv_bawaan = float(m.group(1)) if m else 500.0
        self.glyph = {}
        for g in re.finditer(r"<glyph\b([^>]*)/>", teks, re.S):
            at = dict(re.findall(r'([\w-]+)="([^"]*)"', g.group(1)))
            if "unicode" not in at:
                continue
            u = html.unescape(at["unicode"])
            if len(u) != 1:
                continue
            adv = float(at.get("horiz-adv-x", self.adv_bawaan))
            self.glyph[u] = (adv, _flatten(at.get("d", "")))
        # tinggi huruf kapital diukur dari 'H'
        hs = [y for sub in self.glyph.get("H", (0, []))[1] for _, y in sub]
        self.cap = max(hs) if hs else 700.0

    def punya(self, teks):
        return [c for c in teks if c not in self.glyph and c != " "]

    def susun(self, teks, cap, spasi=1.0):
        """Return (list huruf [(char, [sub-path np.array (x, y) logis])], lebar). baseline y=0, mulai x=0."""
        k = cap / self.cap
        x, out = 0.0, []
        for c in teks:
            adv, subs = self.glyph.get(c, self.glyph.get("?"))
            if c == " ":
                adv *= spasi
            paths = [np.array([(x + px * k, -py * k) for px, py in s]) for s in subs]
            out.append((c, paths))
            x += adv * k
        return out, x


@lru_cache(maxsize=None)
def font(nama="EMSReadability"):
    return Font(nama)
