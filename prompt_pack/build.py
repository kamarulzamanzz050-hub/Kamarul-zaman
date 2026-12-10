#!/usr/bin/env python3
"""
Bangun paket prompt gambar Gemini untuk Shorts animasi stickman.

Hasil:
  output/stickman-gemini-prompts/      -> file .txt per kategori + prompts.json + prompts.csv
  output/stickman-gemini-prompts.zip   -> semua di atas dalam satu ZIP

Jalankan:  python3 prompt_pack/build.py
"""

import csv
import io
import json
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data as D  # noqa: E402

ROOT = HERE.parent
OUT_BASE = ROOT / "output"
OUT_DIR = OUT_BASE / D.PACK_SLUG
ZIP_PATH = OUT_BASE / f"{D.PACK_SLUG}.zip"
# Tanggal tetap di dalam ZIP supaya build ulang tidak mengubah file kalau isinya sama.
ZIP_DATE = (2026, 12, 10, 0, 0, 0)

RULE = "=" * 78
SUB = "-" * 78

SECTIONS = {
    "01_karakter": (
        "01 - KARAKTER (BUAT INI DULUAN!)",
        "Generate [K01] dulu sampai dapat yang paling bagus, simpan sebagai gambar MASTER.\n"
        "Lalu buat master tokoh lain (K03-K07). Gambar master inilah yang di-upload ke\n"
        "Gemini setiap kali kamu pakai prompt lain, supaya tokohnya konsisten.",
    ),
    "02_pose": (
        "02 - POSE BADAN PENUH (tokoh: STIKO, latar putih, 1:1)",
        "Upload master STIKO + tempel KALIMAT REFERENSI (lihat 00_MULAI_DISINI.txt) di awal.\n"
        "Mau pose untuk tokoh lain? Ganti paragraf 'Character: ...' dengan DNA tokoh itu\n"
        "dari 01_karakter.txt, dan ganti kata STIKO dengan namanya.",
    ),
    "03_ekspresi": (
        "03 - EKSPRESI WAJAH (close-up kepala, latar putih, 1:1)",
        "Dipakai untuk momen reaksi / close-up. Upload master STIKO dulu.\n"
        "Untuk tokoh lain: ganti paragraf 'Character: ...' dan nama STIKO.",
    ),
    "04_background": (
        "04 - BACKGROUND / LATAR (vertikal 9:16, tanpa tokoh)",
        "Tidak perlu upload master. Lantai sengaja dikosongkan di 1/3 bawah supaya tokoh\n"
        "(yang sudah dihapus latarnya) bisa ditaruh berdiri di atasnya.",
    ),
    "05_props_efek": (
        "05 - PROPS (latar putih) & EFEK (latar hijau), 1:1",
        "PR = props / benda (hapus latar putih pakai 'Hapus latar' otomatis).\n"
        "FX = efek kartun. Banyak efek berwarna putih (balon kata, asap, kilau), jadi\n"
        "latarnya hijau #00FF00 -> buang pakai 'Kunci kroma / Chroma key' di CapCut.",
    ),
    "06_frame_animasi": (
        "06 - FRAME ANIMASI / SPRITE SHEET (16:9)",
        "Satu gambar berisi beberapa frame berjejer. Potong per frame, lalu tampilkan\n"
        "bergantian di editor (+-0,08-0,12 detik per frame) = animasi frame-by-frame.\n"
        "Kalau Gemini kurang rapi untuk banyak frame, buat frame satu per satu pakai\n"
        "prompt 02_pose (+ prompt perbaikan 'Ganti pose saja').",
    ),
    "07_storyboard": (
        "07 - STORYBOARD CERITA SIAP PAKAI (1 adegan = 1 gambar 9:16)",
        "Tiap cerita +-20-30 detik. Upload master tokoh yang muncul di adegan itu\n"
        "(boleh lebih dari satu gambar), lalu tempel KALIMAT REFERENSI + prompt.\n"
        "'Teks layar' = caption yang kamu ketik di editor (bukan di gambar).",
    ),
    "08_thumbnail": (
        "08 - THUMBNAIL / COVER (vertikal 9:16)",
        "Sepertiga atas sengaja dikosongkan untuk judul besar yang kamu tambahkan\n"
        "sendiri di Canva / CapCut.",
    ),
    "10_tambahan": (
        "10 - TAMBAHAN v1.1 (pose tokoh pendukung + pose cerita + melambai v2)",
        "Hasil cek aset: tokoh pendukung baru punya 1 gambar master, dan beberapa adegan\n"
        "cerita butuh pose Stiko yang belum ada. Upload master tokohnya dulu, tempel\n"
        "KALIMAT REFERENSI + prompt. Simpan hasilnya di assets_src/02_pose/ (A04B di\n"
        "assets_src/06_frames/anim_04_melambai/), lalu jalankan pipeline aset.",
    ),
    "11_tambahan_v12": (
        "11 - TAMBAHAN v1.2 (latar, props & efek yang kurang untuk cerita S1-S8)",
        "Hasil cek 8 cerita storyboard terhadap aset: 4 latar, 1 props, dan 1 efek yang\n"
        "belum ada. Tidak perlu upload master (tidak ada tokoh). Simpan dengan nama dari\n"
        "\"Simpan sebagai\" di folder yang disebut di catatan tiap prompt.",
    ),
    "13_ikon_edukasi": (
        "13 - IKON EDUKASI v2.1 (props & efek buat konten edukasi / psikologi / keuangan)",
        "Biar video penjelasan nggak cuma tokoh ngomong: benda yang bisa muncul di samping\n"
        "tokoh pas narasi nyebut kata kuncinya (otak, dopamin, baterai, grafik, celengan,\n"
        "kartu kredit, ...). Tidak perlu upload master (tidak ada tokoh).\n"
        "- Kerjakan [WAJIB] dulu, [PENTING] dan [BONUS] kalau sempat.\n"
        "- Cek sebelum simpan: TIDAK ada angka / huruf / logo di gambar (Gemini suka\n"
        "  nambahin angka di kalkulator, kartu, grafik - generate ulang kalau ada).\n"
        "- Simpan dengan nama \"Simpan sebagai\" di folder yang disebut di catatan, lalu\n"
        "  jalankan pipeline aset. Begitu filenya ada, mesin langsung bisa pakai namanya\n"
        "  (props: otak, efek: panah_naik, ...).",
    ),
}

_ANIM_INTRO = (
    "Set animasi lengkap v2.0 untuk {nama}: sprite sheet 16:9 yang dipotong otomatis jadi\n"
    "frame oleh pipeline aset.\n"
    "{langkah1}"
    "- Untuk tiap sheet: upload master {nama}{plus}, prompt-nya sudah berisi kalimat\n"
    "  referensi, tinggal tempel dan kirim. Generate 2-4 kali, pilih yang paling rapi.\n"
    "- Kerjakan [WAJIB] dulu, lalu [PENTING], [BONUS] kalau sempat.\n"
    "- Cek sebelum simpan: jumlah figur = jumlah frame, ukuran figur sama, garis tidak lebih\n"
    "  tebal dari master, tidak ada angka/teks. Kalau ada 1 frame jelek, generate ulang sheet-nya.\n"
    "- Simpan dengan nama \"Simpan sebagai\" di assets_src/06_sheets/."
)
for _key in ["stiko", "emak", "bimo", "pakbos", "adik", "mira"]:
    _nama = D.CHARACTERS[_key]["nama"]
    SECTIONS[f"12_animasi_{_key}"] = (
        f"12 - ANIMASI LENGKAP {_nama} (v2.0)",
        _ANIM_INTRO.format(
            nama=_nama,
            langkah1=("" if _key == "stiko" else
                      f"- PERTAMA: buat turnaround {_nama} [TR] di paling atas file ini.\n"),
            plus=" + turnaround" + ("" if _key != "stiko" else " (K02)"),
        ),
    )


def render_item(it):
    lines = [SUB, f"[{it['id']}] {it['judul']}"]
    meta = [f"Rasio: {it['rasio']}"]
    if it["tokoh"]:
        meta.append("Tokoh: " + ", ".join(it["tokoh"]))
    meta.append(f"Simpan sebagai: {it['nama_file']}")
    lines.append(" | ".join(meta))
    if "teks_layar" in it:
        teks = it["teks_layar"] or "(tanpa teks)"
        lines.append(f"Teks layar: {teks}   | Durasi: +-{it['durasi_detik']} detik")
    if it.get("catatan"):
        lines.append(f"Catatan: {it['catatan']}")
    lines.append(SUB)
    lines.append(it["prompt"])
    lines.append("")
    return "\n".join(lines)


def render_section(key, items):
    title, intro = SECTIONS[key]
    out = [RULE, title, RULE, intro, "", f"Jumlah prompt di file ini: {len(items)}", ""]
    if key == "07_storyboard":
        by_story = {}
        for it in items:
            by_story.setdefault(it["cerita_id"], []).append(it)
        stories = {s["id"]: s for s in D.STORIES}
        for sid, its in by_story.items():
            s = stories[sid]
            total = sum(i["durasi_detik"] for i in its)
            tokoh = []
            for i in its:
                for t in i["tokoh"]:
                    if t not in tokoh:
                        tokoh.append(t)
            out += [
                "",
                RULE,
                f"CERITA {sid}: {s['judul']}",
                f"Genre: {s['genre']} | {len(its)} adegan | +-{total} detik | Tokoh: {', '.join(tokoh)}",
                f"Sinopsis: {s['sinopsis']}",
                RULE,
                "",
            ]
            out += [render_item(i) for i in its]
    else:
        out += [render_item(i) for i in items]
    return "\n".join(out).rstrip() + "\n"


def render_karakter_header():
    lines = ["DAFTAR TOKOH (DNA KARAKTER)", SUB]
    for key in D.CHARACTER_ORDER:
        c = D.CHARACTERS[key]
        lines += [
            f"{c['nama']} - {c['peran']}",
            f"  Ciri: {c['ciri']}",
            f"  DNA (jangan diubah, ini kunci konsistensi):",
            f"  {c['dna']}",
            "",
        ]
    return "\n".join(lines)


def render_fixes():
    out = [
        RULE,
        "09 - PROMPT PERBAIKAN (kalau hasil Gemini meleset)",
        RULE,
        "Jangan ulang dari nol. Di chat yang SAMA (gambar masih ada), ketik salah satu",
        "prompt di bawah. Ganti bagian [ ... ] dengan isi kamu sendiri.",
        "",
    ]
    for i, (judul, prompt) in enumerate(D.FIXES, 1):
        out += [SUB, f"[F{i:02d}] {judul}", SUB, prompt, ""]
    out += [SUB, "TIPS", SUB, D.FIX_FLIP_NOTE, ""]
    return "\n".join(out)


def render_readme(sections, total):
    counts = {k: len(v) for k, v in sections.items()}
    n_story = len(D.STORIES)
    n_props = sum(1 for i in sections["05_props_efek"] if i["kategori"] == "props")
    n_fx = counts["05_props_efek"] - n_props
    return f"""{D.PACK_NAME} (v{D.PACK_VERSION})
{RULE}

Total: {total} prompt gambar siap copy-paste + {len(D.FIXES)} prompt perbaikan.

ISI PAKET
  00_MULAI_DISINI.txt        -> baca ini dulu
  01_karakter.txt            -> {counts['01_karakter']} prompt: 6 tokoh + turnaround + lineup (WAJIB PERTAMA)
  02_pose.txt                -> {counts['02_pose']} pose badan penuh
  03_ekspresi.txt            -> {counts['03_ekspresi']} ekspresi wajah close-up
  04_background.txt          -> {counts['04_background']} latar vertikal 9:16
  05_props_efek.txt          -> {n_props} props + {n_fx} efek kartun
  06_frame_animasi.txt       -> {counts['06_frame_animasi']} sprite sheet (jalan, lari, lompat, lip-sync, kedip...)
  07_storyboard.txt          -> {n_story} cerita lengkap = {counts['07_storyboard']} adegan 9:16
  08_thumbnail.txt           -> {counts['08_thumbnail']} cover / thumbnail
  09_prompt_perbaikan.txt    -> prompt buat benerin hasil yang meleset
  10_tambahan.txt            -> {counts['10_tambahan']} prompt baru v1.1: pose Emak/Bimo/Pak Bos/Adik/Mira,
                                pose cerita Stiko, melambai v2
  11_tambahan_v12.txt        -> {counts['11_tambahan_v12']} prompt baru v1.2: latar jalur gunung, mal, restoran,
                                lorong rumah, papan presentasi, bayangan monster
  12_animasi_<tokoh>.txt     -> {sum(v for k, v in counts.items() if k.startswith('12_'))} prompt v2.0: set animasi lengkap semua tokoh
                                (stiko {counts['12_animasi_stiko']}, emak {counts['12_animasi_emak']}, bimo {counts['12_animasi_bimo']}, pakbos {counts['12_animasi_pakbos']},
                                adik {counts['12_animasi_adik']}, mira {counts['12_animasi_mira']})
  13_ikon_edukasi.txt        -> {counts['13_ikon_edukasi']} prompt v2.1: ikon edukasi & keuangan (otak, baterai,
                                grafik, celengan, kartu, panah tren, uang terbang, ...)
  prompts.json / prompts.csv -> semua prompt dalam format data (buat mesin / otomasi
                                tahap berikutnya; CSV bisa dibuka di Excel / Sheets)

BARU DI v2.1 - IKON EDUKASI
  - 13_ikon_edukasi.txt: {sum(1 for i in sections['13_ikon_edukasi'] if i['kategori'] == 'props')} props + {sum(1 for i in sections['13_ikon_edukasi'] if i['kategori'] == 'efek')} efek buat video penjelasan: otak & dopamin,
    mesin slot, magnet, baterai penuh/habis, jam pasir, grafik naik/turun,
    celengan, koin, kartu, kalkulator, struk panjang, tagihan, panah tren, uang
    terbang, tanda larangan, lingkaran sorot, garis fokus manga, hujan koin.
  - Muncul di samping tokoh pas narator nyebut kata kuncinya = video nggak
    monoton walau isinya cuma penjelasan.

BARU DI v2.0 - SET ANIMASI LENGKAP
  - 12_animasi_<tokoh>.txt: satu file per tokoh. Isinya:
      turnaround 4 sisi (referensi kedua, WAJIB pertama untuk tokoh pendukung),
      siklus jalan 8 frame & lari 8 frame, gestur ngobrol, melambai,
      transisi masuk ke pose (frame 1 selalu pose berdiri netral, frame terakhir
      pose tujuan -> mesin putar maju untuk masuk pose, mundur untuk kembali),
      gestur loop (ketawa, nangis, ngomel, marah...), aksi khas tiap tokoh
      (Emak lempar sandal, Bimo mind blown, Pak Bos nunjuk marah, ...),
      dan mulut lip-sync 6 bentuk + kedip 3 frame untuk TIAP tokoh.
  - Tiap prompt diberi label [WAJIB] / [PENTING] / [BONUS]. Kolom "prioritas"
    dan "frame" ada di prompts.csv: pakai sebagai checklist.
  - Simpan sheet di assets_src/06_sheets/ pakai nama "Simpan sebagai". Pipeline
    memotong frame-nya otomatis.
  - Urutan kerja yang disarankan per tokoh: master (sudah ada) -> turnaround ->
    mulut + kedip -> jalan -> lari -> sisanya.

BARU DI v1.2
  - 11_tambahan_v12.txt: aset yang masih kurang untuk cerita S1-S8: 4 latar (jalur
    gunung S3, mal & restoran S4, lorong rumah S7), papan presentasi kosong (S6), dan
    efek bayangan monster (S8).

BARU DI v1.1
  - 10_tambahan.txt: {sum(1 for i in sections['10_tambahan'] if i['tokoh'] != ['STIKO'])} pose tokoh pendukung (Emak 7, Bimo 5, Pak Bos 4, Adik 4,
    Mira 3), {sum(1 for i in sections['10_tambahan'] if i['tokoh'] == ['STIKO'] and i['kategori'] == 'pose_tambahan')} pose Stiko untuk cerita S1-S8, dan A04B (melambai v2, gaya garis
    disamakan dengan master).

LANGKAH CEPAT
  1. Buka Gemini (gemini.google.com atau aplikasinya) lalu minta buat gambar, atau
     Google AI Studio (aistudio.google.com) dengan model gambar Gemini
     (yang sering disebut "Nano Banana").
  2. BUAT TOKOH DULU: copy prompt [K01] dari 01_karakter.txt, generate 2-4 kali,
     pilih yang paling bagus, SIMPAN. Itu "gambar master" Stiko.
     Ulangi untuk tokoh lain yang kamu butuhkan (K03-K07).
  3. Untuk prompt lain: upload gambar master tokohnya, lalu tempel KALIMAT
     REFERENSI di bawah ini + prompt-nya, kirim.
  4. Download hasilnya, kasih nama sesuai "Simpan sebagai" biar rapi.
  5. Hapus latar (CapCut: Hapus latar belakang / Remove background, atau Canva,
     remove.bg), susun di CapCut / Alight Motion, lalu animasikan pakai keyframe
     (posisi, rotasi, skala) dan tukar-tukar gambar pose / ekspresi.

KALIMAT REFERENSI (tempel di AWAL prompt kalau kamu upload gambar master)
{SUB}
{D.REFERENCE_PREFIX}
{SUB}

TIPS BIAR TOKOH KONSISTEN
  - Selalu upload gambar master tokoh yang muncul.
  - Jangan ubah paragraf "Character: ..." - itu DNA tokohnya.
  - Kalau hasil mulai melenceng, buka chat baru, upload master lagi.
  - Generate 2-4 kali lalu pilih yang terbaik. Wajar kalau tidak langsung sempurna.
  - Ada yang salah? Jangan ulang dari nol: pakai 09_prompt_perbaikan.txt.
  - Tokoh mau menghadap kiri? Flip saja di editor, jangan minta Gemini.

KENAPA PROMPT-NYA BAHASA INGGRIS?
  Model gambar paling patuh dengan bahasa Inggris (pose, warna, gaya lebih tepat).
  Judul, catatan, dan teks layar tetap bahasa Indonesia. Kamu tetap boleh
  menambah instruksi pakai bahasa Indonesia kalau mau.

RASIO GAMBAR
  9:16 (vertikal) -> background, adegan storyboard, thumbnail Shorts/TikTok/Reels
  1:1  (kotak)    -> tokoh, pose, ekspresi, props, efek (gampang dipotong & ditumpuk)
  16:9 (lebar)    -> turnaround, lineup, sprite sheet animasi
  Rasio sudah ditulis di dalam prompt. Di AI Studio, kalau ada pilihan
  "Aspect ratio", set juga ke rasio yang sama.

LATAR PUTIH vs HIJAU
  - Tokoh, pose, ekspresi, props: latar putih -> paling gampang "Hapus latar".
  - Efek (FX): latar hijau #00FF00 -> "Kunci kroma / Chroma key" di CapCut.
  - Mau tokoh juga latar hijau? Di prompt, ganti kalimat yang diawali
    "Background: plain solid pure white..." dengan kalimat ini:
    {D.BG_GREEN}

URUTAN PALING CEPAT UNTUK VIDEO PERTAMA
  K01 (Stiko) -> K05 (Emak) -> cerita S2 "Kekuatan Sandal Emak" (8 adegan)
  -> tambah teks layar + suara + musik di CapCut -> export 1080x1920.

CATATAN
  - Gemini kadang tetap menaruh teks / angka aneh -> pakai [F04] di file 09.
  - Teks, judul, subtitle sebaiknya ditambahkan di editor, bukan di gambar:
    lebih tajam dan bisa diedit.
  - Gambar dari aplikasi Gemini bisa ada tanda kecil di pojok. Prompt aset sudah
    minta objek di tengah dengan margin lebar, jadi aman di-crop.
  - Semua tokoh dan cerita di paket ini original. Bebas ganti nama, warna, dan
    cerita sesuai channel kamu (ubah di prompt_pack/data.py lalu build ulang).
"""


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    sections = D.build_all()
    all_items = [it for items in sections.values() for it in items]
    total = len(all_items)

    ids = [it["id"] for it in all_items]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise SystemExit(f"ID prompt dobel: {sorted(dupes)}")

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    write_text(OUT_DIR / "00_MULAI_DISINI.txt", render_readme(sections, total))
    for key, items in sections.items():
        text = render_section(key, items)
        if key == "01_karakter":
            title_end = text.index("Jumlah prompt")
            text = text[:title_end] + render_karakter_header() + "\n" + text[title_end:]
        write_text(OUT_DIR / f"{key}.txt", text)
    write_text(OUT_DIR / "09_prompt_perbaikan.txt", render_fixes())

    payload = {
        "nama_paket": D.PACK_NAME,
        "versi": D.PACK_VERSION,
        "jumlah_prompt": total,
        "kalimat_referensi": D.REFERENCE_PREFIX,
        "gaya": {
            "aset": D.STYLE,
            "adegan": D.STYLE_SCENE,
            "latar_putih": D.BG_WHITE,
            "latar_hijau": D.BG_GREEN,
        },
        "tokoh": [
            {"id": k, **{f: D.CHARACTERS[k][f] for f in ("nama", "peran", "ciri", "dna")}}
            for k in D.CHARACTER_ORDER
        ],
        "cerita": [
            {f: s[f] for f in ("id", "judul", "genre", "sinopsis")} for s in D.STORIES
        ],
        "prompts": all_items,
        "prompt_perbaikan": [{"judul": j, "prompt": p} for j, p in D.FIXES],
    }
    write_text(OUT_DIR / "prompts.json", json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    cols = ["id", "kategori", "judul", "tokoh", "rasio", "nama_file", "prioritas", "frame",
            "teks_layar", "durasi_detik", "prompt", "status"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n")
    w.writeheader()
    for it in all_items:
        w.writerow({
            "id": it["id"], "kategori": it["kategori"], "judul": it["judul"],
            "tokoh": ", ".join(it["tokoh"]), "rasio": it["rasio"],
            "nama_file": it["nama_file"], "prioritas": it.get("prioritas", ""), "frame": it.get("frame", ""),
            "teks_layar": it.get("teks_layar", ""),
            "durasi_detik": it.get("durasi_detik", ""), "prompt": it["prompt"],
            "status": "",
        })
    # utf-8-sig supaya Excel membaca huruf dengan benar
    (OUT_DIR / "prompts.csv").write_text(buf.getvalue(), encoding="utf-8-sig", newline="")

    ZIP_PATH.unlink(missing_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(OUT_DIR.iterdir()):
            info = zipfile.ZipInfo(f"{D.PACK_SLUG}/{f.name}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, f.read_bytes())

    print(f"OK: {total} prompt")
    for key, items in sections.items():
        print(f"  {key:<20} {len(items):>4}")
    print(f"  {'09_prompt_perbaikan':<20} {len(D.FIXES):>4}")
    print(f"Folder : {OUT_DIR.relative_to(ROOT)}")
    print(f"ZIP    : {ZIP_PATH.relative_to(ROOT)} ({ZIP_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
