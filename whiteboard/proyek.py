"""Pilih video (proyek) whiteboard yang dikerjakan.

Tiap video punya satu file naskah. Isinya menentukan:
  "adegan"     : modul Python berisi bangun() + buat_caption()   (bawaan: adegan)
  "keluaran"   : folder hasil, relatif ke repo                    (bawaan: output/whiteboard)
  "nama_video" : nama file MP4 tanpa .mp4                         (bawaan: b9_susah_berhenti_scroll)

Naskah dipilih dengan --naskah PATH atau variabel lingkungan B9_NASKAH; tanpa keduanya dipakai
whiteboard/naskah.json (video "kenapa susah berhenti scroll").
"""
import importlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def path_naskah(arg=None):
    p = Path(arg or os.environ.get("B9_NASKAH") or HERE / "naskah.json")
    if not p.is_absolute():
        p = REPO / p if (REPO / p).exists() else Path.cwd() / p
    return p.resolve()


def pakai(arg=None):
    """Tetapkan naskah untuk proses ini (dipakai juga oleh modul lain lewat B9_NASKAH)."""
    p = path_naskah(arg)
    os.environ["B9_NASKAH"] = str(p)
    return p


def baca(arg=None):
    return json.loads(path_naskah(arg).read_text())


def keluaran(naskah):
    return REPO / naskah.get("keluaran", "output/whiteboard")


def nama_video(naskah):
    return naskah.get("nama_video", "b9_susah_berhenti_scroll")


def adegan(naskah):
    return importlib.import_module(naskah.get("adegan", "adegan"))
