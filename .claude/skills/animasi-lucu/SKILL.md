---
name: animasi-lucu
description: Produksi drama pendek animasi lucu channel Warga Kompor (Pak RT, Pakde, Tante Sanggul, Jangkung) untuk Reels/Shorts bahasa Indonesia. Pakai saat diminta membuat episode baru, naskah drama warga, joke, storyboard, render, caption, mengolah sound viral jadi ide, atau rencana konten untuk channel ini. Bukan untuk channel DarkPsychology.
---

# Warga Kompor — drama pendek warga

Balas pengguna dalam bahasa Indonesia santai. Mulai sesi dengan `bash mesin/siapkan.sh`. Perintah lengkap ada di `README.md`.
Contoh jadi yang bisa ditiru strukturnya: `episode/ep001_otw/naskah.json`.

## Aturan tetap
1. **Naskah orisinal adalah tulang punggung.** Sound viral cuma pemicu ide: ambil polanya, ganti situasi DAN punchline-nya. Jangan pernah menempel atau mengunduh audio orang (`python3 -m mesin jalur`).
2. **Pemeran tidak berubah.** Siluet, warna, dan suara di `mesin/data/pemeran.json` adalah identitas channel. Jangan meniru karakter kreator lain atau suara orang terkenal. Jangan pakai TTS untuk menirukan logat daerah.
3. **Satu konflik per episode, 15–30 detik.** Kalau butuh dua kalimat untuk menjelaskan lucunya, ganti konfliknya.
4. Suara harus energik. Kredit ElevenLabs dipakai bersama channel lain: cek tempo dengan `--tiruan` dulu, buat suara asli sekali.
5. Jangan bilang "sudah enak didengar": kamu tidak bisa mendengar. Laporkan yang terukur, lalu minta pengguna mendengarkan.
6. Caption jangan menyuruh orang nge-tag, like, atau share: Facebook menurunkan jangkauan kiriman pemancing interaksi.

## Pola drama
| Bagian | Waktu | Isi |
|---|---|---|
| Hook | 0–3 dtk | Pengumuman, pengakuan, atau tuduhan yang bikin salah paham. Mulai < 0,4 detik |
| Reaksi | 3–6 dtk | Warga lain panik berlebihan |
| Balik | 6–15 dtk | Ternyata sepele. Idealnya bocor lewat **gambar**, bukan penjelasan |
| Punchline | detik terakhir | Kalimat atau gambar yang memutar balik hook, lalu tahan 1,5–2 detik dengan `beku` + zoom ringan ke muka |

- Tiap pemeran punya fungsi: Pak RT memberi wibawa pada hal sepele, Pakde mengompori, Tante panik/menuduh, Jangkung ketahuan.
- Lelucon terkuat: orang yang paling galak ternyata pelakunya sendiri.
- Uji: "Siapa yang langsung kepikiran waktu nonton ini?" Tidak ada jawabannya = joke kurang kuat.
- Kalimat terakhir yang menyambung ke kalimat pertama membuat loop terasa seperti cerita baru.
- Ganti lokasi, jenis konflik, dan siapa yang kena tiap episode.

## Isi naskah.json
- `drama`: `konflik`, `hook`, `balik`, `punchline`. Wajib diisi, render ditolak kalau kosong.
- `dialog[]`: `id`, `siapa`, `teks` (pisahkan frasa dengan `|`, maks. ±5 kata), `sorot` (kata kuning; badan dan tangan otomatis menghentak di kata ini), `arah` (tag akting TTS bahasa Inggris), `ucap` (kalau yang diucapkan beda dari yang tampil), `jeda`, `kecepatan` (Pak RT ±1.2), `efek` (`toa` / `telepon`).
- **Waktu selalu pakai jangkar**: `@d1`, `@d1:hilang` (saat kata itu diucapkan), `@d2.2` (frasa ke-2), `@d1.akhir`, `@suara`, boleh `+0.3`/`-0.1`.
- `shot[]`: `mulai`, `latar{nama, tanpa[], papan, malam}`, `masuk` (`potong`/`geser`/`lingkar`/`tembus`), `kamera`, `kamera_aksi[]`, `aktor{}`, `properti[]`, `aksi[]`, `efek[]`. `z` mengatur tumpukan (properti 0, pemeran 10, `depan` 20).
- `caption` maks. 60 huruf, `hashtag` tepat 2. Semua nama pilihan: `python3 -m mesin daftar`.

## Gerak: yang sudah otomatis dan yang perlu ditulis
Otomatis untuk semua episode: ancang-ancang, lewat sedikit lalu mengendap, squash & stretch, rambut/sanggul/peci/perut/rok menyusul, napas, goyang badan, kedip acak, mata dan kepala menoleh ke yang bicara, gestur tangan per frasa, mulut mengikuti huruf dan keras suara, langkah kaki saat `x` berubah.

Yang perlu kamu tulis di `aksi`:
- Reaksi besar: `"loncat": 40–70` + `kaget_mundur` + `syok_berat`. Beri selisih 0,08–0,15 detik antar pemeran supaya tidak serentak.
- Pindah tempat: `"pose": "jalan"` atau `"lari"` dengan `x` baru dan `"lalu": "<pose sesudah sampai>"`. Jangan pakai `geser: true` kecuali dia memang terbawa benda.
- Satu aksi baru tiap 1–2 detik. `"gestur": 0` untuk tatapan kosong; `0.5` untuk bicara pelan.
- Selingi wajah tenang (mata titik) dan melotot. Kontrasnya yang lucu.

## Tata letak yang aman
- Kanvas 1080×1920, lantai y≈1455–1500. Tiga orang: x≈214 / 480 / 862, skala ±1.02 (Pak RT 1.1–1.14, `z: 12`), zoom maks. 1.0. Dua orang: zoom maks. ±1.2.
- **Tidak ada pemeran yang terpotong** di kiri, kanan, atau atas. `cek` menolaknya; perbaiki dengan zoom lebih kecil atau geser `x`. Setengah badan (terpotong di bawah) boleh.
- Papan WARGA KOMPOR hanya di pos ronda dan gang. Di kamar, kantor, dan lokasi dalam ruangan lain cukup watermark.
- Kamar: Jangkung setengah badan (`tanpa_kaki: true`, skala ±1.7, y 1845) di antara `ranjang` belakang dan `ranjang` `bagian: "depan"` (`z: 15`). Jangan pakai latar kosong bergaris kecepatan untuk muka; tetap di lokasinya.
- **Frame pertama sudah konflik**: warga sudah kaget, tidak ada "Perhatian, warga!" atau salam pembuka.
- Subtitle di y=392: papan nama dan kepala harus di bawah y≈470 pada layar. Papan nama tidak boleh tertutup tangan, sapu, atau peci.
- Toa Pak RT mengarah ke kanan layar: beri jarak ±430 dari pemeran di kanannya.
- `kaget_mundur` condong ke kiri layar; pemeran di kanan perlu `"hadap": -1` supaya mundur menjauh, bukan menabrak toa.
- Hening: antar-dialog `jeda` ±0.05–0.2 detik (jeda komedi maks. ±1 detik); hening di dalam rekaman TTS dirapatkan otomatis (`sela`, bawaan 0.16). Isi `suasana` per lokasi (`pagi`, `kipas`) supaya jeda komedi tidak senyap mati. `cek` menolak hening > 0,35 detik dan dialog yang kerasnya beda > 2 LU.
- `loop: {"mode": "lingkar", "x", "y"}` membuka hook dari satu titik (mis. corong toa); `geser` dan `potong` juga ada.
- Selalu buka `sampul.png` ukuran penuh: pastikan tidak ada tangan atau properti menutupi mata.
- Latar sudah berisi benda secukupnya. Tambah **maksimal 1–2 properti** yang dipakai cerita, dan buang yang mengganggu lewat `tanpa`.

## Alur
1. `baru ID` → tulis `drama` dan `dialog`, tunjukkan naskahnya ke pengguna kalau belum disetujui.
2. `suara ID --tiruan` → susun adegan → `storyboard ID`, lalu **lihat gambarnya**. Cerita harus terbaca tanpa suara.
3. `suara ID` → `render ID`. Bereskan semua `SALAH`; `-` hanya saran.
4. Kirim MP4 + caption + cara upload. Commit `episode/<id>/`, bukan `keluaran/`.
5. Setelah tayang: catat angka 24 dan 72 jam di `docs/hasil_batch.csv`, bandingkan dengan `docs/BRAND_DAN_TES.md`, ubah **satu** hal saja di batch berikutnya.
