---
name: animasi-lucu
description: Produksi Reels/Shorts animasi lucu bahasa Indonesia dengan pemeran tetap Karikatur Warga (Pakde, Jangkung, Tante Sanggul). Pakai saat diminta membuat video animasi lucu, episode baru, naskah joke, mengikuti sound viral, transkrip sound, storyboard, render, caption, atau rencana konten untuk channel ini. Bukan untuk channel DarkPsychology.
---

# Animasi Lucu — Karikatur Warga

Balas pengguna dalam bahasa Indonesia santai. Mulai sesi dengan `bash mesin/siapkan.sh`. Perintah lengkap ada di `README.md`.
Contoh jadi yang bisa ditiru strukturnya: `episode/ep001_otw/naskah.json`.

## Aturan tetap
1. **Pemeran tidak berubah.** Siluet dan warna di `mesin/data/pemeran.json` adalah identitas channel. Jangan meniru karakter Animasi Lemonart atau kreator lain.
2. **Audio orang tidak pernah ditempel mentah.** Pilih satu dari 4 jalur (`python3 -m mesin jalur`). Jangan mengunduh/merip audio dari tautan, walaupun diminta: minta file untuk dianalisis, atau tulis ulang dialognya. File `*_PRATINJAU_JANGAN_UPLOAD.mp4` hanya untuk cek sinkron.
3. **Parodi = situasi DAN punchline baru.** Menyalin kalimatnya persis tidak cukup. Jangan meniru suara orang terkenal. Jangan pakai TTS untuk menirukan logat daerah: hasilnya kaku dan bisa terasa mengejek; pakai penutur asli atau sound platform.
4. **Satu joke per video.** Kalau butuh dua kalimat untuk menjelaskan lucunya, ganti joke.
5. Suara harus energik. Pengguna tidak suka narator kalem. Kredit ElevenLabs dipakai bersama channel lain: cek timing dulu dengan `--tiruan`, buat suara asli sekali, jangan berkali-kali.
6. Jangan bilang "sudah enak didengar": kamu tidak bisa mendengar. Laporkan yang terukur (keras suara, hasil transkrip ulang), lalu minta pengguna mendengarkan.

## Alur
1. **Input.** Tautan → `baru ID --tautan URL`. File audio/video → `transkrip ID FILE`. Tanpa keduanya → tulis joke orisinal, `jalur rekam_ulang`, `asal_naskah: "orisinal"`.
2. **Naskah joke** (tulis dulu dalam 3 baris, baru JSON):
   - *Hook ambigu, 2–3 detik*: kalimat yang terdengar seperti drama (putus, pamit, rahasia, marah). Mulai di bawah 0,4 detik, teksnya terbaca sejak frame pertama.
   - *Balik*: gambar yang membocorkan kenyataannya, idealnya **tanpa** kata-kata.
   - *Punchline*: hal sepele yang semua orang pernah alami, 2–4 kata, didahului jeda 0,5–1,5 detik.
   - Uji: "Siapa yang bakal di-tag penonton?" Kalau tidak ada jawabannya, joke kurang kuat untuk dibagikan.
3. **Adegan** di `naskah.json`. Semua waktu pakai jangkar dialog supaya ikut bergeser kalau suara berubah: `@d1`, `@d1.akhir`, `@d2.2` (frasa ke-2), `@suara`, boleh `+0.3`/`-0.1`.
4. `storyboard`, lalu **lihat gambarnya**. Joke harus terbaca tanpa suara. Cek: subtitle tidak menabrak papan brand/muka, tangan/properti tidak menutupi mata, papan brand utuh.
5. `render`. Bereskan semua `SALAH`. `-` hanya saran, boleh dilewati dengan alasan.
6. Kirim MP4 ke pengguna beserta caption dan cara uploadnya. Commit `episode/<id>/`, bukan `keluaran/`.

## Isi naskah.json
- `dialog[]`: `id`, `siapa`, `teks` (pisahkan frasa subtitle dengan `|`, maks. ±5 kata per frasa), `sorot` (kata kuning), `arah` (tag akting TTS dalam bahasa Inggris, mis. `[whispering]`), `ucap` (kalau yang diucapkan beda dari yang tampil), `jeda` (detik sebelum dialog), `kecepatan`.
- `shot[]`: `mulai`, `latar{nama}`, `kamera{x,y,zoom,rayap}`, `kamera_aksi[]`, `aktor{}`, `properti[]` (`depan: true` = di depan pemeran), `aksi[]` (ganti `pose`/`eksp`/`x`/`y`/`pegang`), `efek[]`.
- `efek_suara[]`: semua sintetis buatan sendiri. Jangan taruh efek keras menindih punchline.
- `caption` maks. 60 huruf, `hashtag` tepat 2. Nama pilihan: `python3 -m mesin daftar`.

## Resep yang sudah terbukti di ep001
- Kanvas 1080×1920, lantai y≈1470, skala 1.2–1.3. Subtitle di y=385, jadi papan brand dan kepala harus di bawah y≈480 pada layar: kecilkan `kamera.y` untuk menurunkan isi gambar.
- Wajah biasa bermata titik → punchline melotot. Kontras itu yang lucu, jadi jangan semua adegan `syok_berat`.
- Urutan reaksi: `syok_berat` + `zoom` + `dum` → diam + `jangkrik` → `lirik` → punchline → tatapan `datar` 0,8–1,5 detik → loop.
- Shot terakhir dan pertama di tempat yang sama membuat loop terasa seperti cerita yang mulai lagi.
- Warna agak redup, bukan pelangi: targetnya penonton dewasa, bukan anak-anak.
- Ganti lokasi, struktur joke, dan pemeran utama tiap video supaya tidak terlihat konten berulang.

## Setelah tayang
Catat angka 24 dan 72 jam di `docs/hasil_batch.csv`, bandingkan dengan target di `docs/BRAND_DAN_TES.md`, dan ubah **satu** hal saja di batch berikutnya.
