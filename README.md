<div align="center">

<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />

  <h1>Built with AI Studio</h2>

  <p>The fastest path from prompt to production with Gemini.</p>

  <a href="https://aistudio.google.com/apps">Start building</a>

</div>

---

# Mesin Video Shorts Animasi Stickman

## Tahap 1 — Paket prompt gambar Gemini ✅

**Download:** [`output/stickman-gemini-prompts.zip`](output/stickman-gemini-prompts.zip)

391 prompt gambar siap copy-paste (+15 prompt perbaikan) untuk Gemini:
6 tokoh original (Stiko, Mira, Bimo, Emak, Pak Bos, Adik), 44 pose, 24 ekspresi,
30 latar 9:16, 25 props, 26 efek, 10 sprite sheet animasi, 8 cerita storyboard
(50 adegan), 6 thumbnail, (v1.1) 35 prompt tambahan: pose tokoh pendukung,
pose cerita Stiko, dan animasi melambai v2, serta (v1.2) 6 prompt latar, props,
dan efek yang masih kurang untuk cerita S1-S8, serta (v2.0) 97 prompt set animasi
lengkap untuk keenam tokoh: turnaround 4 sisi, siklus jalan/lari 8 frame, gestur,
transisi masuk ke tiap pose penting, aksi khas tiap tokoh, serta mulut lip-sync
dan kedip untuk semua tokoh (`12_animasi_<tokoh>.txt`, berlabel WAJIB/PENTING/BONUS),
serta (v2.1) 30 ikon edukasi & keuangan buat video penjelasan: otak, dopamin,
baterai, jam pasir, grafik naik/turun, celengan, koin, kartu, tagihan, panah
tren, uang terbang, tanda larangan, garis fokus (`13_ikon_edukasi.txt`).
Mulai dari `00_MULAI_DISINI.txt` di dalam ZIP.

Semua prompt dirakit dari satu sumber data, `prompt_pack/data.py`. Kalau ingin
mengubah tokoh, gaya, atau cerita, edit file itu lalu bangun ulang paketnya:

```bash
python3 prompt_pack/build.py
```

Hasilnya ada di `output/stickman-gemini-prompts/` (file `.txt`, `prompts.json`,
`prompts.csv`) dan `output/stickman-gemini-prompts.zip`.

## Tahap 2 — Aset siap mesin ✅

Gambar hasil Gemini sudah dirapikan dan dikumpulkan di [`assets/`](assets/):
6 tokoh (sudah diskalakan sesuai tinggi masing-masing), 44 pose Stiko,
24 ekspresi, 25 props, 26 efek, 99 animasi untuk 6 tokoh (473 frame, lihat
Tahap 4), dan 30 background 9:16.
Semuanya tercatat di [`assets/manifest.json`](assets/manifest.json): judul, tag
emosi/aksi, posisi kepala, garis lantai tiap background, ukuran saran props/efek,
dan kecepatan putar animasi.

Konvensi utama (detailnya di bagian `konvensi` manifest):

- Video 1080×1920, 30 fps. Seperlima atas layar untuk teks.
- Gambar tokoh berkanvas 1080×1080, telapak kaki di y=926, badan di tengah x=540.
  Kepala Stiko 190 px, tinggi Stiko 718 px.
- Background punya `stand_y` (garis telapak kaki) dan `char_scale`.

Gambar mentah ada di `assets_src/`. Perbaikan yang dijalankan pipeline:
bolongan putih di sela lengan/kaki jadi transparan, halo putih di tepi garis
dibuang dan tepi dihaluskan, pose ditapakkan ke lantai dan disamakan ukurannya,
frame animasi dikunci posisinya supaya tidak goyang, dan frame mulut/kedip
dijadikan overlay kepala. Bangun ulang setelah menambah atau mengganti gambar:

```bash
python3 asset_pipeline/build_assets.py     # assets_src/ -> assets/ (+-4 menit)
python3 asset_pipeline/build_manifest.py   # assets/manifest.json
```

Menambah gambar baru dari paket prompt (misalnya `10_tambahan.txt`):

1. Simpan PNG dari Gemini ke `assets_src/02_pose/` dengan nama dari "Simpan sebagai".
   Latar putih atau hijau dibuang otomatis.
2. Sprite sheet animasi disimpan di `assets_src/06_sheets/` (nama dari "Simpan
   sebagai"), lalu dipotong sekaligus: `python3 asset_pipeline/slice_sheet.py --semua`.
   Jumlah frame tiap sheet diambil dari paket prompt; nama yang salah dilaporkan.
3. Cek bolongan putih: `python3 asset_pipeline/gaps.py review`, lalu catat nomor
   yang memang bolongan: `python3 asset_pipeline/gaps.py add <file> <nomor...>`.
4. Jalankan dua perintah build di atas.

## Tahap 3 — Mesin video: naskah → MP4 ✅

Tulis cerita sebagai naskah YAML, mesin yang menyusun semuanya jadi video
Shorts 1080×1920 30 fps lengkap dengan efek suara:

```bash
python3 engine/render.py cerita/s2_sandal_emak.yaml            # video final -> output/video/
python3 engine/render.py cerita/s2_sandal_emak.yaml --cepat    # pratinjau cepat
python3 engine/render.py cerita/s2_sandal_emak.yaml --lembar   # lembar kontak PNG
python3 engine/render.py cerita/s2_sandal_emak.yaml --cek      # cek naskah saja
python3 engine/render.py --daftar                              # semua nama yang bisa dipakai
```

Potongan naskah:

```yaml
- durasi: 3.2
  background: ruang_tamu
  tokoh:
    - id: stiko
      pose: rebahan_hp
      ganti: [{t: 1.0, pose: terkapar}]
  props:
    - nama: sandal
      x: -120
      y: 820
      gerak: {ke: [680, 1220], durasi: 1.0, lengkung: 260, putar: 1440}
  efek:
    - {nama: ledakan_pow, nempel: stiko, mulai: 1.0}
  kamera:
    goyang: [{t: 1.0, kuat: 34}]
  teks: {isi: "Tepat sasaran.", gaya: besar, mulai: 1.8}
```

Format lengkap: [`cerita/FORMAT.md`](cerita/FORMAT.md). Contoh (hasilnya di `output/video/`):

- [`cerita/s1_alarm_pagi.yaml`](cerita/s1_alarm_pagi.yaml) — Alarm Pagi (18 detik)
- [`cerita/s2_sandal_emak.yaml`](cerita/s2_sandal_emak.yaml) — Kekuatan Sandal Emak (22 detik)
- [`cerita/s5_main_hp_subuh.yaml`](cerita/s5_main_hp_subuh.yaml) — Main HP Sampai Subuh (21 detik)
- [`cerita/s7_sahur_kesiangan.yaml`](cerita/s7_sahur_kesiangan.yaml) — Sahur Kesiangan (19 detik)
- [`cerita/e1_susah_berhenti_scroll.yaml`](cerita/e1_susah_berhenti_scroll.yaml) — Kenapa Kamu Susah Berhenti Scroll (44 detik, 17 shot, bernarasi, lihat Tahap 5)

Yang dikerjakan mesin otomatis:

- Tokoh ditaruh di garis lantai background dengan tinggi sesuai pemeran.
- Napas halus, kedip mata, dan gerak mulut saat `bicara` (Stiko, Emak, Bimo,
  Pak Bos, Adik). Mulut Stiko ikut bergeser di wajah tiga perempat.
- Efek dan props menempel ke kepala/tangan tokoh dan ikut bergerak.
- Balon kata dengan teks yang otomatis pas, tidak menutupi caption.
- Kamera zoom, fokus, miring, dan guncang. Suasana gelap/merah/senja/malam.
- Efek suara dibuat sendiri oleh mesin (tanpa file, tanpa lisensi), plus musik
  opsional yang otomatis mengecil saat ada efek suara.
- Tiap adegan dirender paralel. Video 20 detik selesai sekitar 40 detik.

Kebutuhan: Python 3 dengan `pip install -r requirements.txt`, plus `ffmpeg`.

## Tahap 4 — Animasi semua tokoh (set v2.0) ✅

Sheet animasi v2.0 dari paket prompt sudah dipotong, dirapikan, dan
disambungkan ke mesin: 89 animasi baru (424 frame) untuk Stiko, Emak, Bimo,
Pak Bos, Adik, dan Mira. Di naskah tinggal tulis `animasi: <nama>` untuk tokoh
mana pun (daftar lengkap: `python3 engine/render.py --daftar`).

- Ukuran tiap frame disamakan dengan master tokohnya, kaki tetap di lantai.
- Cara putar sudah diatur per animasi: siklus & gestur berulang, transisi &
  sekali main lalu menahan pose terakhir. Di naskah bisa ditambah
  `mundur: true`, `ulang: true/false`, dan `kecepatan: 0.5`.
- Close-up mulut & kedip tiap tokoh dipakai untuk lip-sync dan kedip otomatis.
  Mesin hanya menempel bagian yang berubah (mulut / mata), diskalakan lewat
  lebar wajah, dan melewati frame yang matanya sedang merem atau menoleh.
- Frame Pak Bos `tangan_bersilang` dari Gemini tidak punya mata & mulut; mesin
  menempelkan wajah dari master Pak Bos di frame itu.

Masih kurang: Mira `01_mulut`, `02_kedip`, `03_jalan`, dan turnaround Mira
(prompt ada di `12_animasi_mira.txt`). Begitu sheet-nya masuk
`assets_src/06_sheets/`, jalankan:

```bash
python3 asset_pipeline/slice_sheet.py --semua
python3 asset_pipeline/gaps.py otomatis anim_mira
python3 asset_pipeline/build_assets.py --v2
python3 asset_pipeline/build_manifest.py
```
Font Inter (lisensi OFL) sudah ada di `engine/fonts/`.

## Tahap 5 — Narasi suara (voice-over) + subtitle ✅

Tulis kalimat narasi di tiap adegan, mesin yang bikin suaranya (ElevenLabs,
suara bahasa Indonesia), mengatur durasi adegan sesuai panjang suara, memasang
subtitle gaya Shorts, dan menggerakkan mulut tokoh yang bicara sesuai huruf yang
sedang diucapkan.

```yaml
narator:
  suara: denas          # denas | dera | saos | beeard (atau voice_id ElevenLabs)
  kecepatan: 1.1

adegan:
  - background: polos_edukasi
    narasi: "[excited] Otak kamu emang lagi **dikerjain**!"   # [tag emosi], **kata** = kuning
    pembicara: stiko                                # mulut Stiko ikut narasi
    tokoh:
      - {id: stiko, animasi: bicara_gestur}
```

- `durasi` boleh dikosongkan: adegan otomatis selama narasinya + jeda 0.2 detik.
- Suara pakai model `eleven_v3` yang paling ekspresif, plus tag emosi
  `[excited]`, `[gasps]`, `[sighs]`, `[laughs]`, `[whispers]` di depan kalimat.
  Diam yang kepanjangan di tengah kalimat dipotong otomatis (`rapat`), jadi
  narasi nggak ngantuk.
- Subtitle 1–3 kata per potong, putih bergaris hitam, kata `**kunci**` kuning
  (#FFD600), kotak merah di belakang kata yang lagi diucapkan, di y 1300 (turun
  ke 1610 di shot close-up biar mulut kelihatan).
- Mode dinamis (otomatis di video bernarasi): kamera membingkai tokoh dan
  pelan-pelan zoom masuk/keluar, *punch zoom* di tiap potongan adegan & tiap
  kata kunci, *whoosh* pelan di tiap potongan. Matikan dengan `dinamis: false`.
- Lip-sync per huruf (A, I/E, O/U, M/B/P, F/V), mulut menutup saat jeda.
  Jalan untuk Stiko, Emak, Bimo, Pak Bos, Adik. Mira menyusul begitu sheet
  mulutnya ada.
- Musik otomatis turun saat ada narasi, efek suara sedikit dikecilkan, dan
  keras suara akhir disamakan ke -14 LUFS (standar Shorts/TikTok).
- Hasil TTS disimpan di `output/narasi/`. Render ulang tidak memakai kuota
  lagi; ubah satu kalimat, cuma kalimat itu yang dibuat ulang.
- Mau pakai rekaman sendiri / suara dari tempat lain (misalnya AI Studio):
  `narasi: {teks: "...", file: vo/01.wav}`. Waktu subtitle & mulut
  dikira-kira dari bagian yang bersuara.

Contoh: [`cerita/e1_susah_berhenti_scroll.yaml`](cerita/e1_susah_berhenti_scroll.yaml)
— "Kenapa Kamu Susah Berhenti Scroll" (44 detik, 17 shot pendek 1,6–4,5 detik
dengan close-up ekspresi, 106 kata, ±280 kredit ElevenLabs).

```bash
python3 engine/narasi.py --kuota                          # sisa kuota ElevenLabs
python3 engine/narasi.py --tes "[excited] Halo semua!" --suara dera # coba suara
```

API key ElevenLabs: di sesi cloud Claude sudah tersimpan di pengaturan
environment. Di komputer sendiri isi env `ELEVENLABS_API_KEY`.

## Tahap 6 — Musik & suara suasana ✅

Pustaka 44 suara pemancing suasana di `assets/suara/`, dibuat lewat ElevenLabs
Sound Effects (bebas royalti di paket berbayar):

- **9 musik latar** yang bisa diulang mulus: `lucu`, `penasaran`, `tegang`,
  `sedih`, `semangat`, `santai`, `horor`, `epik`, `panik`. Bisa ganti per
  adegan (`musik: tegang`), disilang halus, otomatis mengecil saat narasi.
- **15 suara latar tempat**: jangkrik malam, burung pagi, lalu lintas, macet,
  hujan, dapur, kantor, kelas, keramaian, alam, pantai, rumah sakit, gym, rumah
  angker, sore di kampung. `latar_suara: otomatis` memilih sesuai background.
- **20 efek pemancing suasana**: riser tegang, "dun dun duuun", krik-krik
  garing, terompet gagal, ta-da, aha, ka-ching, detak jantung, jam berdetak,
  glitch, notifikasi HP, penonton ketawa / "ooh", piringan berhenti, boom, drum
  roll, perut keroncongan, ngorok, ketuk pintu.

Contoh: e1 sekarang pakai musik `penasaran` → `tegang` (bagian "otak
dikerjain") → `semangat` (bagian tips), jangkrik di adegan kamar, burung di
taman, dan efek di kata kunci (notif di "HP", dun-dun di "satu jam!", ketawa +
krik-krik di "lucu... garing", ka-ching di "mesin slot", piringan berhenti di
"berhenti"). Narasi tetap ±17 dB di atas musik. Cara pakai lengkap:
[`cerita/FORMAT.md`](cerita/FORMAT.md) bagian "Musik & suasana".

## Tahap 7 — Gaya B9 whiteboard (papan tulis) ✅

Video pertama gaya **B9 · Whiteboard** dari skill *directing-stickman-videos*:
"Kenapa susah berhenti scroll", 9:16, 47,9 detik, narasi Denas.

- Hasil: `output/whiteboard/b9_susah_berhenti_scroll.mp4`
- Kredit musik siap tempel: `output/whiteboard/music-credits.md`
  ("Easy Lemon" Kevin MacLeod, CC BY 4.0, wajib dicantumkan)
- Mesin gambar pena tunggal: folder `whiteboard/` (lihat
  [`whiteboard/README.md`](whiteboard/README.md))
