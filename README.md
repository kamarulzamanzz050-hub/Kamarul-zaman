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

258 prompt gambar siap copy-paste (+15 prompt perbaikan) untuk Gemini:
6 tokoh original (Stiko, Mira, Bimo, Emak, Pak Bos, Adik), 44 pose, 24 ekspresi,
30 latar 9:16, 25 props, 26 efek, 10 sprite sheet animasi, 8 cerita storyboard
(50 adegan), 6 thumbnail, dan (v1.1) 35 prompt tambahan: pose tokoh pendukung,
pose cerita Stiko, dan animasi melambai v2. Mulai dari `00_MULAI_DISINI.txt`
di dalam ZIP.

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
24 ekspresi, 25 props, 26 efek, 10 animasi (49 frame), dan 30 background 9:16.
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
2. Sprite sheet animasi dipotong dulu:
   `python3 asset_pipeline/slice_sheet.py <sheet.png> anim_04_melambai 4`
3. Cek bolongan putih: `python3 asset_pipeline/gaps.py review`, lalu catat nomor
   yang memang bolongan: `python3 asset_pipeline/gaps.py add <file> <nomor...>`.
4. Jalankan dua perintah build di atas.
