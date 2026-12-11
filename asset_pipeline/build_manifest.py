"""Bikin assets/manifest.json: satu katalog semua aset untuk mesin video.

Jalankan setelah build_assets.py:  python3 asset_pipeline/build_manifest.py
Judul & deskripsi diambil dari prompt_pack/data.py (+ data_animasi.py untuk set animasi v2.0),
ukuran & titik jangkar dari build_log.json.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = REPO / "assets"
sys.path.insert(0, str(REPO / "prompt_pack"))
import data as D  # noqa: E402
import data_animasi as DA  # noqa: E402

sys.path.insert(0, str(HERE))
import imgops as O  # noqa: E402

LOG = json.loads((HERE / "build_log.json").read_text())
A = LOG["assets"]
C = LOG["conventions"]

# ------------------------------------------------------------------ tabel tag
# pose: (emosi utama, tag Indonesia, tag Inggris)
POSE_TAGS = {
    "berdiri_santai": ("netral", ["diam", "santai", "berdiri"], ["idle", "standing", "neutral"]),
    "melambai": ("senang", ["sapa", "halo", "dadah"], ["wave", "hello", "greeting"]),
    "menunjuk_samping": ("netral", ["tunjuk", "jelaskan", "lihat itu"], ["point side", "explain"]),
    "menunjuk_atas": ("semangat", ["ide", "penting", "tunjuk atas"], ["point up", "idea", "important"]),
    "menunjuk_penonton": ("semangat", ["kamu", "penonton", "ajakan"], ["point at viewer", "you", "call to action"]),
    "berpikir": ("bingung", ["mikir", "ragu", "hmm"], ["think", "wonder"]),
    "facepalm": ("kecewa", ["duh", "malu", "capek"], ["facepalm", "disappointed"]),
    "tangan_pinggang": ("percaya_diri", ["pede", "menantang", "nunggu jawaban"], ["hands on hips", "confident"]),
    "tangan_bersilang": ("kesal", ["cuek", "nggak setuju", "ngambek"], ["arms crossed", "annoyed"]),
    "angkat_bahu": ("bingung", ["entahlah", "bodo amat", "nggak tahu"], ["shrug", "dunno"]),
    "jalan": ("netral", ["jalan", "pergi", "datang"], ["walk"]),
    "lari": ("panik", ["lari", "buru-buru", "telat", "kabur"], ["run", "hurry", "late"]),
    "lompat_senang": ("senang", ["girang", "hore", "menang"], ["jump", "joy", "celebrate"]),
    "duduk_kursi": ("netral", ["duduk", "nunggu"], ["sit", "chair"]),
    "duduk_bersila": ("netral", ["duduk", "lesehan", "santai"], ["sit cross-legged"]),
    "tidur": ("ngantuk", ["tidur", "molor", "mager"], ["sleep", "lazy"]),
    "tersandung": ("kaget", ["sial", "ceroboh", "jatuh"], ["trip", "stumble", "clumsy"]),
    "terkapar": ("capek", ["KO", "tepar", "pingsan", "kalah"], ["knocked out", "exhausted", "defeated"]),
    "berlutut_sedih": ("sedih", ["galau", "menyesal", "putus asa"], ["kneel", "regret", "despair"]),
    "menangis": ("sedih", ["nangis", "mewek"], ["cry", "sad"]),
    "tertawa": ("senang", ["ngakak", "lucu", "ketawa"], ["laugh", "funny"]),
    "marah": ("marah", ["kesal", "ngamuk"], ["angry", "mad"]),
    "kaget": ("kaget", ["syok", "terkejut", "hah"], ["surprised", "shock"]),
    "takut": ("takut", ["merinding", "gemetar", "horor"], ["scared", "afraid"]),
    "juara": ("bangga", ["menang", "sukses", "juara"], ["victory", "win", "success"]),
    "jempol": ("senang", ["oke", "setuju", "mantap"], ["thumbs up", "ok", "approve"]),
    "menyerah": ("pasrah", ["nyerah", "ampun", "pasrah"], ["give up", "surrender"]),
    "mengetik_laptop": ("fokus", ["kerja", "tugas", "lembur", "ngetik"], ["work", "typing", "laptop"]),
    "main_hp": ("santai", ["scroll", "chat", "main hp"], ["phone", "scrolling", "texting"]),
    "rebahan_hp": ("santai", ["rebahan", "mager", "scroll"], ["lying down", "phone", "lazy"]),
    "makan": ("senang", ["makan", "lapar", "enak"], ["eat", "food"]),
    "minum_kopi": ("santai", ["ngopi", "pagi", "nyantai"], ["coffee", "drink", "morning"]),
    "baca_buku": ("fokus", ["belajar", "baca", "ujian"], ["read", "study", "book"]),
    "pushup": ("capek", ["olahraga", "diet", "pushup"], ["exercise", "pushup", "fitness"]),
    "angkat_barbel": ("capek", ["gym", "olahraga", "kuat"], ["gym", "lift", "strong"]),
    "menendang": ("marah", ["tendang", "berantem", "aksi"], ["kick", "fight", "action"]),
    "meninju": ("marah", ["tinju", "berantem", "aksi"], ["punch", "fight", "action"]),
    "angkat_kardus": ("capek", ["pindahan", "berat", "kerja"], ["carry", "box", "heavy"]),
    "mengendap": ("waspada", ["diam-diam", "ngendap", "sembunyi"], ["sneak", "stealth"]),
    "mengintip": ("waspada", ["ngintip", "kepo", "sembunyi"], ["peek", "hide", "curious"]),
    "berdoa": ("berharap", ["doa", "mohon", "semoga"], ["pray", "hope", "please"]),
    "naik_motor": ("senang", ["naik motor", "berangkat", "ojek"], ["ride", "scooter", "commute"]),
    "menguap": ("ngantuk", ["ngantuk", "bosan", "bangun tidur"], ["yawn", "sleepy"]),
    "menunggu": ("bosan", ["nunggu", "lama", "bosan"], ["waiting", "bored"]),
}

EXPR_TAGS = {
    "netral": ("netral", ["biasa", "diam"], ["neutral"]),
    "senyum": ("senang", ["senyum", "ramah"], ["smile", "friendly"]),
    "senang_banget": ("senang", ["girang", "bahagia"], ["very happy", "joy"]),
    "tertawa": ("senang", ["ngakak", "lucu"], ["laugh", "funny"]),
    "sedih": ("sedih", ["galau", "kecewa"], ["sad"]),
    "nangis_kejer": ("sedih", ["mewek", "nangis"], ["crying", "sobbing"]),
    "marah": ("marah", ["kesal", "geram"], ["angry"]),
    "murka": ("marah", ["ngamuk", "meledak"], ["furious", "rage"]),
    "kaget": ("kaget", ["terkejut", "hah"], ["surprised"]),
    "syok": ("kaget", ["syok", "nggak percaya"], ["shocked", "terrified"]),
    "bingung": ("bingung", ["hah", "nggak ngerti"], ["confused"]),
    "curiga": ("curiga", ["sinis", "nggak percaya"], ["suspicious", "side eye"]),
    "malu": ("malu", ["salting", "tersipu"], ["embarrassed", "blush"]),
    "jatuh_cinta": ("senang", ["naksir", "bucin", "cinta"], ["in love", "crush"]),
    "ngantuk": ("ngantuk", ["capek", "mager"], ["sleepy", "tired"]),
    "takut": ("takut", ["merinding", "cemas"], ["scared", "nervous"]),
    "jijik": ("jijik", ["ih", "geli"], ["disgusted", "gross"]),
    "sombong": ("percaya_diri", ["songong", "pamer"], ["smug", "arrogant"]),
    "lapar": ("senang", ["ngiler", "lapar"], ["hungry", "drooling"]),
    "pusing": ("bingung", ["mumet", "puyeng"], ["dizzy", "overwhelmed"]),
    "datar": ("netral", ["datar", "garing", "krik krik"], ["deadpan", "unamused"]),
    "licik": ("licik", ["iseng", "ada rencana"], ["sly", "scheming"]),
    "semangat": ("semangat", ["membara", "gas"], ["fired up", "motivated"]),
    "tahan_tawa": ("senang", ["nahan ketawa", "ngikik"], ["holding laugh"]),
}

EXTRA_EMO = {
    "memanggil_sendok": "marah", "angkat_sandal": "marah", "tangan_bersilang_puas": "bangga", "facepalm": "kecewa",
    "tertawa": "senang", "pukul_panci": "marah", "mengaduk_masak": "santai", "makan_pipi_penuh": "senang",
    "mind_blown": "kaget", "melambai": "senang", "jempol": "senang", "kaget": "kaget", "bersilang_marah": "marah",
    "senyum_palsu": "licik", "menunjuk_marah": "marah", "berdiri_tegas": "netral", "tidur": "ngantuk",
    "berdiri_bangku_ngemil": "licik", "duduk_ngemil": "senang", "menasihati": "netral", "pegang_buku": "senang",
    "tidur_selimut": "ngantuk", "bangun_panik": "panik", "lari_roti_tas": "panik", "jalan_zombie": "ngantuk",
    "tidur_meja": "ngantuk", "memanjat": "semangat", "bangkit": "semangat", "minum_panik": "panik",
    "kacamata_kipas_uang": "bangga", "bawa_belanjaan": "capek", "mengendap_senter_sapu": "takut",
}

# props: (cara pakai, tinggi saran dalam piksel skala-Stiko)
PROP_USE = {
    "hp": ("tangan", 90), "laptop": ("meja", 170), "kopi": ("tangan", 85), "mi_instan": ("tangan", 110),
    "nasi": ("meja", 100), "gorengan": ("tangan", 90), "uang": ("tangan", 80), "dompet_kosong": ("tangan", 90),
    "sandal": ("tangan", 90), "jam_weker": ("meja", 120), "tas": ("punggung", 200), "buku": ("tangan", 110),
    "bohlam": ("atas_kepala", 150), "piala": ("tangan", 200), "bola": ("lantai", 120), "kardus": ("tangan", 220),
    "skuter": ("lantai", 480), "kursi": ("lantai", 430), "meja": ("lantai", 360), "sapu": ("tangan", 560),
    "senter": ("tangan", 110), "kalender": ("dinding", 260), "panci_sendok": ("tangan", 170),
    "hp_notif": ("tangan", 100), "belanjaan": ("tangan", 220),
    # tambahan v1.2 / ikon edukasi v2.1 (masuk manifest begitu file gambarnya ada)
    "papan_presentasi": ("lantai", 560),
    "otak": ("atas_kepala", 200), "otak_dopamin": ("atas_kepala", 230), "mesin_slot": ("lantai", 360),
    "magnet": ("tangan", 130), "kail_hp": ("atas_kepala", 260), "kaca_pembesar": ("tangan", 150),
    "baterai_penuh": ("atas_kepala", 110), "baterai_habis": ("atas_kepala", 110), "jam_pasir": ("meja", 170),
    "target": ("dinding", 240), "gembok": ("tangan", 110), "lonceng_notif": ("atas_kepala", 150),
    "grafik_naik": ("atas_kepala", 240), "grafik_turun": ("atas_kepala", 240), "celengan": ("tangan", 140),
    "koin": ("meja", 110), "kartu_kredit": ("tangan", 80), "kalkulator": ("tangan", 130),
    "struk_panjang": ("tangan", 420), "troli_belanja": ("lantai", 330), "tagihan": ("tangan", 150),
    "hadiah": ("tangan", 140), "rumah": ("atas_kepala", 220),
}

# efek: (posisi, lebar saran dalam piksel skala-Stiko)
FX_PLACE = {
    "balon_kata": ("atas_kepala", 420), "balon_pikiran": ("atas_kepala", 420), "balon_teriak": ("atas_kepala", 460),
    "tanda_seru": ("atas_kepala", 110), "tanda_tanya": ("atas_kepala", 110), "tiga_tanya": ("atas_kepala", 220),
    "keringat": ("samping_kepala", 70), "urat_marah": ("pojok_kepala", 90), "uap_marah": ("atas_kepala", 260),
    "garis_gerak": ("belakang_badan", 300), "awan_debu": ("kaki", 360), "ledakan_pow": ("titik_tabrakan", 380),
    "bintang_pusing": ("keliling_kepala", 300), "hati": ("keliling_kepala", 260), "kilau": ("dekat_objek", 160),
    "zzz": ("atas_kepala", 160), "gelembung_tidur": ("samping_kepala", 100), "air_mata": ("mata", 220),
    "petir": ("atas_kepala", 220), "konfeti": ("layar_penuh", 1080), "aura_gelap": ("belakang_badan", 600),
    "api_semangat": ("belakang_badan", 520), "garis_suara": ("samping_mulut", 160), "kepala_meledak": ("atas_kepala", 420),
    "benar_salah": ("samping_tokoh", 200), "panah": ("penunjuk", 220),
    "bayangan_monster": ("belakang_badan", 700),
    "panah_naik": ("samping_tokoh", 300), "panah_turun": ("samping_tokoh", 300), "uang_terbang": ("atas_kepala", 360),
    "tanda_larangan": ("dekat_objek", 260), "lingkaran_sorot": ("dekat_objek", 300), "garis_fokus": ("layar_penuh", 1080),
    "hujan_koin": ("layar_penuh", 1080),
}

ANIM_PLAY = {
    # ms per frame, loop, urutan putar (kalau beda dari 1..n), catatan
    "jalan": dict(ms_per_frame=100, loop=True),
    "lari": dict(ms_per_frame=70, loop=True),
    "lompat": dict(ms_per_frame=110, loop=False),
    "melambai": dict(ms_per_frame=160, loop=True, intro=[1], sequence=[2, 3, 4, 3], outro=[1],
                     note="Gaya garis lebih tebal dari pose (perlu dibuat ulang, prompt A04 v2 di paket prompt)."),
    "bicara_gestur": dict(ms_per_frame=400, loop=True, note="Ganti frame tiap ~0,4 detik selama tokoh bicara."),
    "tinju": dict(ms_per_frame=90, loop=False),
    "jatuh": dict(ms_per_frame=110, loop=False, hold_last_ms=800),
    "duduk": dict(ms_per_frame=140, loop=False),
    "mulut": dict(ms_per_frame=None, loop=False,
                  visemes={"MBP": 1, "diam": 2, "A": 3, "OU": 4, "EI": 5, "FV": 6},
                  note="Lip-sync: pilih frame per bunyi. Ini overlay kepala, tempel di atas ekspresi_01 / pose."),
    "kedip": dict(ms_per_frame=50, loop=False, sequence=[1, 2, 3, 2, 1],
                  note="Kedip tiap 2-4 detik secara acak. Overlay kepala."),
}

# animasi v2.0: ms per frame per slug (kalau tidak ada: default per tipe)
MS_V2 = {
    "jalan": 100, "lari": 70, "mengendap": 120, "jalan_lesu": 140,
    "bicara_gestur": 380, "melambai": 150, "tertawa": 140, "menangis": 220, "marah_hentak": 160,
    "tepuk_tangan": 130, "main_hp_scroll": 350, "mengetik": 110, "makan": 260, "ngomel": 200, "mengaduk": 260,
    "pukul_panci": 150, "makan_lahap": 260, "joget": 220, "ngemil": 260, "tantrum": 150, "menasihati": 380,
    "baca_buku": 700, "balik_badan": 110, "lempar_sandal": 100, "kaget": 90, "bangun_dari_jatuh": 160,
    "berdiri_dari_duduk": 160, "lompat_senang": 100, "mind_blown": 160, "senyum_ke_marah": 300,
}
MS_TIPE = {"siklus": 100, "gestur": 180, "transisi": 110, "sekali": 130}
# boleh ditimpa mulut lip-sync / kedip (wajah depan, mulut & mata tidak tertutup / tidak sedang ekspresi khusus)
MULUT_OK = {"bicara_gestur", "melambai", "menunjuk", "tangan_pinggang", "tangan_bersilang", "jempol", "ngomel",
            "menunjuk_marah", "marah_hentak", "menasihati", "tepuk_tangan", "pukul_panci", "lihat_jam", "joget"}
KEDIP_OK = {"bicara_gestur", "melambai", "menunjuk", "tangan_pinggang", "tangan_bersilang"}
# frame yang dari gambar aslinya tidak punya mata & mulut (dicek manual): mesin menempel mata & mulut netral
WAJAH_KOSONG = {"anim_pakbos_10_tangan_bersilang": [1, 2, 3]}
ID_TOKOH = {"stiko": "ST", "emak": "EM", "bimo": "BI", "pakbos": "PB", "adik": "AD", "mira": "MR"}

# lantai background (kanvas 1080x1920): floor_top_y = awal lantai, stand_y = garis telapak kaki yang disarankan
BG_FLOOR = {
    1: (1240, 1546), 2: (1200, 1524), 3: (1160, 1502), 4: (1300, 1579), 5: (1250, 1552), 6: (1260, 1557),
    7: (1000, 1414), 8: (1200, 1524), 9: (1150, 1496), 10: (1260, 1450), 11: (1250, 1552), 12: (1300, 1579),
    13: (1200, 1524), 14: (1290, 1574), 15: (1300, 1579), 16: (1300, 1579), 17: (1320, 1590), 18: (1320, 1590),
    19: (1290, 1574), 20: (1220, 1535), 21: (1220, 1535), 22: (1230, 1540), 23: (1360, 1520), 24: (1100, 1469),
    25: (1420, 1645), 26: (1100, 1260), 27: (1280, 1568), 28: (None, 1600), 29: (None, 1650), 30: (None, None),
}
BG_REGIONS = {30: [dict(nama="ekspektasi (atas)", y0=0, y1=955, stand_y=900, char_scale=0.5),
                   dict(nama="realita (bawah)", y0=964, y1=1919, stand_y=1860, char_scale=0.5)]}
BG_TIME = {"pagi": [1, 15, 16, 17], "siang": [3, 4, 7, 8, 9, 10, 12, 13, 14, 20, 21, 23, 27],
           "sore": [18, 19], "malam": [2, 5, 11, 22, 24, 25]}
BG_OUTDOOR = {6, 10, 11, 12, 13, 15, 16, 17, 18, 19, 23}


# ------------------------------------------------------------------ helper

def rel(p):
    return str(p.relative_to(OUT)).replace("\\", "/")


def kepala_kira(f, abu=False):
    """Cadangan kalau kepala tidak terdeteksi saat build (fitur wajah besar / wajah terpecah kacamata, kumis).
    abu=True (close-up ekspresi): wajah berwarna/berbayang (merah marah, hijau jijik, abu licik) ikut dihitung."""
    a = np.array(Image.open(OUT / f).convert("RGBA"))
    mask = O.white_mask(a)
    if abu:
        mask = mask | ((a[..., 3] > 200) & (O.luma(a[..., :3].astype(np.float32)) > 100))
    comps = O.label_components(mask, min_area=1500)
    bulat = [c for c in comps if 0.85 < c["aspect"] < 1.18 and c["round"] > 0.6 and c["area"] > 3000]
    if bulat:
        besar = max(c["area"] for c in bulat)
        c = min((c for c in bulat if c["area"] >= 0.5 * besar), key=lambda c: c["bbox"][1])
        x0, y0, x1, y1 = c["bbox"]
    else:
        big = sorted((c for c in comps if c["area"] > 5000), key=lambda c: c["bbox"][1])
        if not big:
            return None
        x0, y0, x1, y1 = big[0]["bbox"]
        for c in big[1:]:
            bx0, by0, bx1, by1 = c["bbox"]
            if (by0 - y1 <= 15 and min(x1, bx1) - max(x0, bx0) > 0.7 * min(x1 - x0, bx1 - bx0)
                    and max(y1, by1) - y0 <= 1.25 * (max(x1, bx1) - min(x0, bx0))):
                x0, y0, x1, y1 = min(x0, bx0), y0, max(x1, bx1), max(y1, by1)
    return dict(cx=round((x0 + x1) / 2, 1), cy=round((y0 + y1) / 2, 1), w=int(x1 - x0 + 1), perkiraan=True)


def head_anchor(meta, f=None, abu=False):
    h = meta.get("head")
    if not h:
        return kepala_kira(f, abu) if f else None
    return dict(cx=round(h["cx"], 1), cy=round(h["cy"], 1), w=h["w"])


def stride_px(files):
    """Perkiraan panjang langkah: sebaran kaki terlebar di 35% bawah badan, dikurangi 1 telapak."""
    best = 0
    for f in files:
        a = np.array(Image.open(f).convert("RGBA"))[..., 3] > 128
        ys, xs = np.where(a)
        y0, y1 = ys.min(), ys.max()
        band = xs[ys >= y1 - 0.35 * (y1 - y0)]
        best = max(best, int(band.max() - band.min()))
    return max(0, best - 60)


def kepala_dari_wajah(a, w):
    """Lingkar kepala luar (kerudung / topi / rambut ikut) dari kotak wajah putih: lebar = baris alpha di
    tengah wajah, atas = alpha teratas di atas wajah (kolom tengah)."""
    al = a[..., 3] > 128
    cx, cy, fw, fh = int(round(w["cx"])), int(round(w["cy"])), w["w"], w["h"]
    row = al[min(max(cy, 0), al.shape[0] - 1)]
    x0 = x1 = cx
    lim0, lim1 = max(0, int(cx - 0.85 * fw)), min(al.shape[1] - 1, int(cx + 0.85 * fw))
    while x0 > lim0 and row[x0 - 1]:
        x0 -= 1
    while x1 < lim1 and row[x1 + 1]:
        x1 += 1
    top = int(cy - fh / 2)
    col = al[:, max(0, cx - 3):cx + 4].any(axis=1)
    gap = 0
    y = top
    while y > 0 and gap <= 3 and top - y < 0.7 * fw:
        y -= 1
        gap = 0 if col[y] else gap + 1
    y_top = y + gap
    bawah = cy + fh / 2
    lebar = max(x1 - x0 + 1, fw)
    return dict(cx=round((x0 + x1) / 2, 1), cy=round((y_top + bawah) / 2, 1), w=int(lebar))


def wajah_file(f):
    a = np.array(Image.open(OUT / f).convert("RGBA"))
    w = O.wajah(a)
    return a, (dict(cx=w["cx"], cy=w["cy"], w=w["w"], h=w["h"]) if w else None)


def area_beda(files, w):
    """Kotak area yang berubah antar frame close-up (mulut / mata), di dalam kotak wajah frame 1."""
    a = [np.asarray(Image.open(f).convert("RGBA")).astype(np.int16) for f in files]
    d = np.zeros(a[0].shape[:2], bool)
    for b in a[1:]:
        d |= np.abs(b[..., :3] - a[0][..., :3]).max(-1) > 70
    m = np.zeros_like(d)
    m[int(w["cy"] - w["h"] / 2):int(w["cy"] + w["h"] / 2), int(w["cx"] - w["w"] / 2):int(w["cx"] + w["w"] / 2)] = True
    comps = O.label_components(d & m, min_area=30)
    if not comps:
        return None
    big = max(c["area"] for c in comps)
    seed = max(comps, key=lambda c: c["area"])
    bx0, by0, bx1, by1 = seed["bbox"]
    for c in sorted(comps, key=lambda c: -c["area"]):  # gabung pecahan di baris yang sama (dua mata)
        if c is seed or c["area"] < 0.08 * big:
            continue
        cx0, cy0, cx1, cy1 = c["bbox"]
        if cy0 <= by1 and cy1 >= by0 and max(cx0 - bx1, bx0 - cx1) <= 0.4 * w["w"]:
            bx0, by0, bx1, by1 = min(bx0, cx0), min(by0, cy0), max(bx1, cx1), max(by1, cy1)
    return [int(bx0), int(by0), int(bx1), int(by1)]


def _gelap(a, box):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    sub = a[max(0, y0):max(0, y1), max(0, x0):max(0, x1)].astype(np.float32)
    if sub.size == 0:
        return 0
    return int(((sub[..., 3] > 128) & (O.luma(sub[..., :3]) < 90)).sum())


def rasio_mata(a, waj, ked):
    """Jumlah piksel gelap di area mata frame ini dibanding close-up mata terbuka (frame 1 kedip).
    < 0.5: mata sedang merem / sipit (ketawa, senyum mata tertutup), jangan ditimpa kedip."""
    ac, (x0, y0, x1, y1) = ked["kepala_acuan"], ked["area_ganti"]
    s = waj["w"] / ac["w"]
    dagu_s, dagu_t = ac["cy"] + ac["h"] / 2, waj["cy"] + waj["h"] / 2
    box = (waj["cx"] + (x0 - ac["cx"]) * s, dagu_t + (y0 - dagu_s) * s,
           waj["cx"] + (x1 - ac["cx"]) * s, dagu_t + (y1 - dagu_s) * s)
    ref = ked.setdefault("_gelap", _gelap(np.array(Image.open(OUT / ked["frames"][0]).convert("RGBA")),
                                           (x0, y0, x1, y1)))
    return round(_gelap(a, box) / max(1, ref * s * s), 2)


def putar_v2(s):
    """Urutan putar dari keterangan frame: '(loops back to frame N)' / '(frames a-b loop ...)' / '(hold pose)'."""
    n, tipe = len(s["frames"]), s["jenis"]
    teks = " ".join(s["frames"])
    ms = MS_V2.get(s["slug"], MS_TIPE.get(tipe, 120))
    if tipe in ("siklus", "gestur"):
        m = re.search(r"frames (\d+)-(\d+) loop", teks)
        k = re.search(r"loops back to frame (\d+)", s["frames"][-1])
        mulai = int(m.group(1)) if m else int(k.group(1)) if k else 1
        akhir = int(m.group(2)) if m else n
        return dict(ms_per_frame=ms, loop=True, intro=list(range(1, mulai)), sequence=list(range(mulai, akhir + 1)))
    return dict(ms_per_frame=ms, loop=False, sequence=list(range(1, n + 1)), tahan_akhir=True)


# ------------------------------------------------------------------ bagian manifest

def characters():
    out = {}
    for key in D.CHARACTER_ORDER:
        ch = D.CHARACTERS[key]
        f = f"karakter/karakter_{key}_master.png"
        m = A[f]
        a, waj = wajah_file(f)
        kep = head_anchor(m, f) if key == "stiko" else (kepala_dari_wajah(a, waj) if waj else head_anchor(m, f))
        out[key] = dict(nama=ch["nama"], peran=ch["peran"], ciri=ch["ciri"], master=f,
                        tinggi_px=m["height_px"], rasio_tinggi_vs_stiko=m["cast_ratio"],
                        kepala=kep, wajah=waj, bbox=m["bbox"])
        out[key]["_a"] = a
        if (OUT / f"karakter/karakter_{key}_turnaround.png").exists():
            out[key]["turnaround"] = f"karakter/karakter_{key}_turnaround.png"
    return out


def poses():
    out = []
    for i, (slug, title, view, desc) in enumerate(D.POSES, start=1):
        f = f"pose/pose_{i:02d}_{slug}.png"
        m = A[f]
        emo, tid, ten = POSE_TAGS[slug]
        item = dict(id=f"P{i:02d}", slug=slug, judul=title, file=f, tokoh="stiko", emosi=emo,
                    tag=tid, tag_en=ten, sudut=view, napak_lantai=m["grounded"],
                    kepala=head_anchor(m, f), bbox=m["bbox"], boleh_dibalik=True)
        if m.get("cut_edge_x"):
            item["catatan"] = (f"Badan terpotong lurus di x={m['cut_edge_x']} (tembok sudah dibuang). "
                               "Tempel tepi itu ke kusen pintu/tembok/benda di background.")
        if not m["grounded"]:
            item["catatan"] = "Pose melayang (kaki tidak di lantai): taruh sedikit di atas garis lantai."
        out.append(item)
    # pose tambahan v1.1 (10_tambahan): masuk otomatis kalau filenya sudah ada
    for n, (key, slug, title, view, desc, fname) in enumerate(D.extra_pose_entries(), 1):
        f = f"pose/{fname}"
        if f not in A:
            continue
        m = A[f]
        item = dict(id=f"X{n:02d}", slug=slug, judul=title, file=f, tokoh=key, emosi=EXTRA_EMO.get(slug, "netral"),
                    tag=slug.split("_"), tag_en=[], sudut=view, napak_lantai=m["grounded"],
                    kepala=head_anchor(m, f), bbox=m["bbox"], boleh_dibalik=True)
        if key != "stiko":
            a, waj = wajah_file(f)
            item["wajah"] = waj
            if waj and not m.get("head"):
                item["kepala"] = kepala_dari_wajah(a, waj)
        out.append(item)
    return out


def expressions():
    out = []
    for i, (slug, title, en, desc) in enumerate(D.EXPRESSIONS, start=1):
        f = f"ekspresi/ekspresi_{i:02d}_{slug}.png"
        m = A[f]
        emo, tid, ten = EXPR_TAGS[slug]
        kep = head_anchor(m, f, abu=True)
        if kep and kep["w"] < 250:  # yang terdeteksi ternyata putih mata (mata melotot), bukan kepala
            kep = kepala_kira(f, abu=True)
        out.append(dict(id=f"E{i:02d}", slug=slug, judul=title, file=f, emosi=emo, tag=tid, tag_en=ten,
                        kepala=kep, bbox=m["bbox"]))
    return out


def _tambahan(jenis):
    """Props/efek tambahan (v1.2, ikon v2.1) yang gambarnya sudah dibuat: (nomor, slug, judul)."""
    out = []
    for j, slug, title, i in D.tambahan_semua():
        f = f"{jenis}/{jenis}_{i:02d}_{slug}.png"
        if j == jenis and f in A and (OUT / f).exists():
            out.append((i, slug, title))
    return out


def props():
    out = []
    for i, slug, title in [(i, s, t) for i, (s, t, _d) in enumerate(D.PROPS, start=1)] + _tambahan("props"):
        f = f"props/props_{i:02d}_{slug}.png"
        m = A[f]
        use, h = PROP_USE[slug]
        out.append(dict(id=f"PR{i:02d}", slug=slug, judul=title, file=f, dipakai=use,
                        tinggi_saran_px=h, bbox=m["bbox"]))
    return out


def effects():
    out = []
    for i, slug, title in [(i, s, t) for i, (s, t, _d) in enumerate(D.EFFECTS, start=1)] + _tambahan("efek"):
        f = f"efek/efek_{i:02d}_{slug}.png"
        m = A[f]
        pos, w = FX_PLACE[slug]
        out.append(dict(id=f"FX{i:02d}", slug=slug, judul=title, file=f, posisi=pos,
                        lebar_saran_px=w, bbox=m["bbox"]))
    return out


def animations():
    out = []
    for i, an in enumerate(D.ANIMATIONS, start=1):
        slug, title, kind = an[0], an[1], an[2]
        d = OUT / "anim" / f"anim_{i:02d}_{slug}"
        files = sorted(d.glob("frame_*.png"))
        play = dict(ANIM_PLAY[slug])
        frames = [rel(f) for f in files]
        item = dict(id=f"A{i:02d}", slug=slug, tokoh="stiko", judul=title,
                    jenis="badan" if kind == "body" else "overlay_kepala",
                    tipe="kepala" if kind == "head" else "siklus" if slug in ("jalan", "lari") else "gestur" if play.get("loop") else "sekali",
                    frames=frames, jumlah_frame=len(frames), keterangan_frame=an[4], **play)
        if kind == "body":  # aturan sama dengan set v2: wajah berekspresi khusus / menyamping tidak ditimpa
            item["mulut_overlay"] = slug in MULUT_OK
            item["kedip_overlay"] = slug in KEDIP_OK
        m0 = A[frames[0]]
        item["skala_dari_mentah"] = m0["scale"]
        item["kepala_per_frame"] = [head_anchor(A[f], f) for f in frames]
        if slug in ("jalan", "lari"):
            st = stride_px(files)
            cycle_s = len(files) * play["ms_per_frame"] / 1000
            item["gerak_px_per_siklus"] = 2 * st
            item["kecepatan_px_per_detik"] = round(2 * st / cycle_s)
            item["arah_hadap"] = "kanan"
            item["catatan_gerak"] = "Animasi di tempat: geser sprite sejauh kecepatan_px_per_detik (perkiraan, boleh disetel)."
        if kind == "head":
            e01 = A["ekspresi/ekspresi_01_netral.png"]["head"]
            item["kepala_acuan"] = dict(file="ekspresi/ekspresi_01_netral.png", cx=round(e01["cx"], 1),
                                        cy=round(e01["cy"], 1), w=e01["w"])
            item["cara_tempel_ke_pose"] = ("skala = kepala_pose.w / kepala_acuan.w; geser supaya "
                                          "(kepala_acuan.cx, kepala_acuan.cy) jatuh di (kepala_pose.cx, kepala_pose.cy)")
        out.append(item)
    return out + animations_v2()


KEDIP = {}


def animations_v2():
    """Set animasi v2.0 (semua tokoh): masuk otomatis kalau folder framenya sudah ada di assets/anim/."""
    out = []
    sheets = sorted(DA.daftar_sheet(), key=lambda s: s["kunci"] != "kepala_close")  # close-up dulu
    for s in sheets:
        d = OUT / "anim" / s["nama"]
        files = sorted(d.glob("frame_*.png"))
        if not files:
            continue
        frames = [rel(f) for f in files]
        assert len(frames) == len(s["frames"]), s["nama"]
        metas = [A[f] for f in frames]
        close = s["kunci"] == "kepala_close"
        item = dict(id=f"{ID_TOKOH[s['tokoh']]}{s['nomor']:02d}", slug=s["slug"], tokoh=s["tokoh"], judul=s["judul"],
                    jenis="overlay_kepala" if close else "badan", tipe=s["jenis"], kunci=s["kunci"], tampak=s["tampak"],
                    prioritas=DA.PRIO_LABEL[s["prioritas"]], frames=frames, jumlah_frame=len(frames),
                    keterangan_frame=s["frames"])
        if close:
            w1 = metas[0]["wajah"]
            acuan = dict(cx=w1["cx"], cy=w1["cy"], w=w1["w"], h=w1["h"])
            item.update(kepala_acuan=acuan, area_ganti=area_beda(files, w1))
            if s["slug"] == "mulut":
                item.update(ms_per_frame=None, loop=False, visemes={"MBP": 1, "diam": 2, "A": 3, "OU": 4, "EI": 5, "FV": 6},
                            note="Lip-sync: overlay area_ganti (kotak mulut) ke wajah pose/frame, diskalakan lewat lebar wajah.")
            else:
                item.update(ms_per_frame=50, loop=False, sequence=[1, 2, 3, 2, 1],
                            note="Kedip tiap 2-4 detik. Overlay area_ganti (kotak mata) ke wajah pose/frame. "
                                 "Dilewati kalau mata_per_frame < 0.5 (mata frame itu sedang merem).")
                KEDIP[s["tokoh"]] = item
            item["cara_tempel"] = ("skala = wajah_target.w / kepala_acuan.w. Mulut: posisi relatif dagu "
                                   "(cy + h/2) wajah; mata: relatif pusat wajah. Potong ke elips kotak wajah target.")
            out.append(item)
            continue
        item.update(putar_v2(s))
        item["skala_dari_mentah"] = metas[0]["scale"]
        wajah = [m.get("wajah") for m in metas]
        item["wajah_per_frame"] = [dict(cx=w["cx"], cy=w["cy"], w=w["w"], h=w["h"]) if w else None for w in wajah]
        kep = []
        for f, m, w in zip(frames, metas, wajah):
            if m.get("head") and s["tokoh"] in ("stiko", "adik"):
                kep.append(head_anchor(m))
            elif w:
                kep.append(kepala_dari_wajah(np.array(Image.open(OUT / f).convert("RGBA")), w))
            else:
                kep.append(None)
        item["kepala_per_frame"] = kep
        ked = KEDIP.get(s["tokoh"])
        if ked and s["tokoh"] != "stiko":
            item["mata_per_frame"] = [rasio_mata(np.array(Image.open(OUT / f).convert("RGBA")), w, ked) if w else None
                                      for f, w in zip(frames, item["wajah_per_frame"])]
        depan = s["tampak"] == DA.DEPAN
        if s["nama"] in WAJAH_KOSONG:
            item["wajah_kosong"] = WAJAH_KOSONG[s["nama"]]
        item["mulut_overlay"] = depan and s["slug"] in MULUT_OK
        item["kedip_overlay"] = depan and s["slug"] in KEDIP_OK
        if s["jenis"] == "siklus":
            st = stride_px(files)
            cycle_s = len(files) * item["ms_per_frame"] / 1000
            item["gerak_px_per_siklus"] = 2 * st
            item["kecepatan_px_per_detik"] = round(2 * st / cycle_s)
            item["arah_hadap"] = "kanan"
            item["catatan_gerak"] = "Animasi di tempat: geser sprite sejauh kecepatan_px_per_detik (perkiraan, boleh disetel)."
        elif s["tampak"] == DA.SAMPING:
            item["arah_hadap"] = "kanan"
        if s["jenis"] in ("transisi", "sekali"):
            item["catatan_putar"] = "Main sekali lalu tahan frame terakhir. 'mundur: true' di naskah = putar balik."
        out.append(item)
    urut = {s["nama"]: i for i, s in enumerate(DA.daftar_sheet())}
    for it in KEDIP.values():
        it.pop("_gelap", None)
    return sorted(out, key=lambda it: urut[it["frames"][0].split("/")[1]])


def backgrounds():
    out = []
    items = {it["nama_file"]: it for it in D.build_background()}
    for i, (slug, title, desc, abstract) in enumerate(D.BACKGROUNDS, start=1):
        f = f"backgrounds/bg_{i:02d}_{slug}.png"
        assert (OUT / f).exists(), f
        top, stand = BG_FLOOR[i]
        waktu = next((k for k, v in BG_TIME.items() if i in v), None)
        it = dict(id=f"B{i:02d}", slug=slug, judul=title, file=f, abstrak=abstract,
                  luar_ruangan=i in BG_OUTDOOR, waktu=waktu, floor_top_y=top, stand_y=stand, char_scale=1.0)
        if i in BG_REGIONS:
            it["wilayah"] = BG_REGIONS[i]
            it["char_scale"] = 0.5
        out.append(it)
    assert len(items) == len(out)
    return out


def main():
    man = dict(
        nama="Aset Mesin Video Shorts Stickman",
        versi="2.0",
        konvensi=dict(
            video=dict(lebar=1080, tinggi=1920, fps=30),
            kanvas_tokoh=dict(lebar=C["canvas"], tinggi=C["canvas"], ground_y=C["ground_y"], center_x=C["center_x"],
                              lebar_kepala_stiko=C["head_w"], tinggi_stiko=C["stiko_h"]),
            koordinat="piksel, (0,0) = kiri atas",
            cara_menaruh_tokoh=("Semua gambar tokoh (karakter, pose, frame animasi badan) berkanvas 1080x1080 dengan "
                                "telapak kaki di y=926 dan badan di tengah x=540. Untuk menaruh di background pada "
                                "titik kaki (X, stand_y) dengan skala k: gambar diperbesar k lalu pojok kiri-atasnya "
                                "di (X - 540*k, stand_y - 926*k). k standar = char_scale background (1.0 = Stiko "
                                "setinggi 718 px di video 1920)."),
            ruang_teks=dict(atas_y0=0, atas_y1=384, catatan="Seperlima atas layar dikosongkan untuk teks/caption."),
            ekspresi="Ekspresi = close-up kepala+bahu, kanvas 1080x1080, untuk shot dekat (zoom).",
            props_efek=("Kanvas 1080x1080 (efek layar penuh 1920x1080). Ukur pakai tinggi_saran_px / lebar_saran_px "
                        "di skala Stiko lalu kalikan char_scale background."),
            balik_kiri_kanan="Pose & frame boleh di-mirror horizontal untuk menghadap kiri.",
        ),
        tokoh=characters(),
        background=backgrounds(),
        pose=poses(),
        ekspresi=expressions(),
        props=props(),
        efek=effects(),
        animasi=animations(),
        belum_ada=[
            "Pose tokoh pendukung (Emak, Bimo, Pak Bos, Adik, Mira) baru 1 master: prompt pose tambahan ada di "
            "paket prompt bagian 10_tambahan.",
            "Animasi melambai (A04) gayanya beda (garis tebal): prompt A04 v2 ada di 10_tambahan.",
            "Latar jalur_gunung (S3), mall & restoran (S4), lorong_rumah (S7), props papan_presentasi (S6), "
            "efek bayangan_monster (S8): prompt ada di 11_tambahan_v12.",
            "Ikon edukasi v2.1 (otak, baterai, grafik, celengan, kartu_kredit, panah_naik, uang_terbang, ...): "
            "prompt di 13_ikon_edukasi. Simpan gambarnya di assets_src/05_props / 05_efek lalu jalankan pipeline; "
            "yang sudah ada otomatis masuk manifest.",
            "Set animasi v2.0 Mira: sheet 01_mulut, 02_kedip, 03_jalan dan turnaround belum ada (prompt di "
            "12_animasi_mira). Sampai ada, Mira belum bisa lip-sync/kedip dan belum punya animasi jalan.",
            "Ekspresi close-up (zoom wajah) baru ada untuk Stiko.",
            "Musik & suara suasana: pustaka ada di assets/suara/ (suara.json); tambah lewat "
            "asset_pipeline/buat_suara.py. 'musik:' juga boleh file milikmu sendiri.",
        ],
        build=dict(sumber="assets_src/", perintah=["python3 asset_pipeline/build_assets.py",
                                                    "python3 asset_pipeline/build_manifest.py"]),
    )
    for key, t in man["tokoh"].items():  # mata master (butuh close-up kedip yang dibaca di animations())
        a = t.pop("_a")
        if key != "stiko" and t["wajah"] and key in KEDIP:
            t["mata"] = rasio_mata(a, t["wajah"], KEDIP[key])
    # cek semua file ada
    missing = []
    for sec in ("pose", "ekspresi", "props", "efek", "background"):
        missing += [it["file"] for it in man[sec] if not (OUT / it["file"]).exists()]
    for an in man["animasi"]:
        missing += [f for f in an["frames"] if not (OUT / f).exists()]
    assert not missing, missing
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    n = sum(len(man[s]) for s in ("pose", "ekspresi", "props", "efek", "background")) + \
        sum(len(a["frames"]) for a in man["animasi"]) + len(man["tokoh"]) + 2
    print(f"manifest: {n} file tercatat")


if __name__ == "__main__":
    main()
