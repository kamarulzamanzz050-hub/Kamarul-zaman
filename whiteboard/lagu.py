"""Lagu latar per video: katalog rotasi (musik.json) + kredit otomatis.

Naskah cukup menulis  "musik": {"lagu": "bgm-carefree"}  (bawaan bgm-easy-lemon).
Opsional di naskah: mulai_detik (bawaan dari katalog), vol_bawah_suara, vol_jeda.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
AUDIO_DIR = REPO / "output" / "whiteboard" / "audio"  # hasil ekspor library skill (file, lisensi, bukti)
BAWAAN = "bgm-easy-lemon"


def katalog():
    return json.loads((HERE / "musik.json").read_text())


def _aset():
    sel = json.loads((AUDIO_DIR / "audio-selection.json").read_text())
    return {a["id"]: a for a in sel["assets"]}


def id_lagu(naskah):
    return (naskah.get("musik") or {}).get("lagu", BAWAAN)


def pilih(naskah):
    """Data lagu untuk naskah ini: path file, gain, titik mulai, judul, teks kredit."""
    lid = id_lagu(naskah)
    kat = katalog()["lagu"]
    if lid not in kat:
        raise SystemExit(f"Lagu '{lid}' tidak ada di whiteboard/musik.json. Pilihan: {', '.join(kat)}")
    aset = _aset().get(lid)
    if not aset:
        raise SystemExit(f"Lagu '{lid}' belum diekspor ke {AUDIO_DIR} (audio-selection.json).")
    k = kat[lid]
    m = naskah.get("musik") or {}
    atrib = aset["license"]["attribution"].split("\nSource:")[0].strip().splitlines()
    return {
        "id": lid,
        "judul": k["judul"],
        "file": AUDIO_DIR / aset["path"],
        "gain_db": k.get("gain_db", 0.0),
        "mulai_detik": m.get("mulai_detik", k.get("mulai_detik", 0.0)),
        "durasi": k.get("durasi"),
        "kredit_baris": atrib,  # 3 baris resmi CC BY dari library
        "lisensi": aset["license"]["id"],
        "sha256": aset["sha256"],
    }


def teks_kredit(naskah, folder_video=None):
    L = pilih(naskah)
    b1 = L["kredit_baris"][0]  # "Judul" Kevin MacLeod (incompetech.com)
    lengkap = "\n".join([f"Music: {b1}", *L["kredit_baris"][1:], "Edited: trimmed, faded and mixed under narration."])
    pendek = f"Music: {b1} · CC BY 4.0 creativecommons.org/licenses/by/4.0 · edited"
    bukti = "`output/whiteboard/audio/` (CREDITS.md, licenses/, evidence/)"
    if folder_video and (Path(folder_video) / "music-provenance.json").exists():
        bukti = "`music-provenance.json` di folder ini dan " + bukti
    return f"""# Kredit musik — tempel di deskripsi video

Lagu video ini: **{L['judul']}** (`{L['id']}`).

Tempel teks ini di deskripsi YouTube Shorts / TikTok / Reels (wajib, syarat lisensi CC BY 4.0):

```
{lengkap}
```

Kalau kolom deskripsi sempit (misalnya TikTok), versi pendek ini juga memenuhi syarat:

```
{pendek}
```

## Catatan

- Boleh dipakai buat konten yang dimonetisasi, asal kredit di atas dicantumkan.
- Lisensi tidak menjamin video bebas klaim Content ID otomatis. Kalau muncul klaim, ajukan sanggahan dengan kredit dan link lisensi di atas.
- Efek suara: Kenney "Interface Sounds" (CC0). Tidak wajib dikredit.
- Detail bukti lisensi: {bukti}.
"""


def tulis_kredit(naskah, folder_video):
    p = Path(folder_video) / "music-credits.md"
    p.write_text(teks_kredit(naskah, folder_video))
    return p
