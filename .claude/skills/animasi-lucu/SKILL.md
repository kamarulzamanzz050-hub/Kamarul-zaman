---
name: animasi-lucu
description: Produksi drama pendek animasi lucu channel Warga Kompor (Pak RT, Pakde, Tante Sanggul, Jangkung) untuk Reels/Shorts bahasa Indonesia. Pakai saat diminta membuat atau merevisi episode, naskah drama warga, joke, hook, punchline, storyboard, gerak, lip-sync, subtitle, suara, render, caption, mengolah sound viral jadi ide, atau rencana konten untuk channel ini. Bukan untuk channel DarkPsychology.
---

# Warga Kompor — drama pendek warga

Balas pengguna dalam bahasa Indonesia santai. Mulai sesi dengan `bash mesin/siapkan.sh`. Contoh jadi yang bisa ditiru strukturnya: `episode/ep001_otw/naskah.json`.

Baca berkas ini dulu, lalu buka referensi saat sampai di tahapnya:
| Sedang mengerjakan | Buka |
|---|---|
| ide, naskah, hook, punchline | `referensi/cerita.md` |
| aksi, pose, lip-sync, kamera | `referensi/gerak.md` |
| tata letak, subtitle, suara, sound viral | `referensi/bingkai-teks-suara.md` |
| asal aturan dan lisensinya | `docs/SUMBER_GITHUB.md` |

## Aturan tetap
1. **Naskah orisinal adalah tulang punggung.** Sound viral cuma pemicu ide: ambil polanya, ganti situasi DAN punchline-nya. Jangan pernah mengunduh atau menempel audio orang (`python3 -m mesin jalur`).
2. **Pemeran tidak berubah.** Siluet, warna, dan suara di `mesin/data/pemeran.json` adalah identitas channel. Jangan meniru karakter atau gaya kreator lain, suara orang terkenal, atau logat daerah lewat TTS.
3. **Satu konflik per episode, 15–30 detik.** Kalau butuh dua kalimat untuk menjelaskan lucunya, ganti konfliknya.
4. **Ganti lokasi, jenis konflik, dan siapa yang kena tiap episode.** Jangan sampai dua episode terasa satu cetakan.
5. Suara harus energik. Kredit ElevenLabs dipakai bersama channel lain: cek tempo dengan `--tiruan` dulu, buat suara asli sekali. Mengubah gambar tidak memakai kredit.
6. Jangan bilang "sudah enak didengar" atau "sudah lucu": kamu tidak bisa mendengar dan QC tidak bisa tertawa. Laporkan yang terukur, lalu minta pengguna menilai.
7. Caption jangan menyuruh orang nge-tag, like, atau share. Jangan membuat akun atau mengunggah apa pun tanpa diminta.

## Alur dan gerbangnya
Jangan lanjut ke tahap berikutnya kalau gerbangnya belum lolos.

| Tahap | Perintah | Gerbang |
|---|---|---|
| 1. Cerita | `baru ID`, isi `drama` + `dialog` | Gambar terakhir sudah jelas **sebelum** dialog ditulis. Ada yang ditanam di awal dan dibayar di akhir. Tunjukkan naskah ke pengguna kalau belum disetujui |
| 2. Tempo | `suara ID --tiruan`, susun `shot` | `cek ID`: hook ≥ 6,5, tidak ada `SALAH` |
| 3. Gambar | `storyboard ID`, lalu **buka gambarnya** | Cerita terbaca tanpa suara. Tidak ada muka, papan, atau subtitle yang tertutup |
| 4. Suara | `suara ID` | Semua dialog punya waktu per huruf; beda keras < 2 LU |
| 5. Gerak | `lembar ID @d1:kata --n 24` dan `lembar ID @d1 --muka pakrt` | Lihat tiap aksi besar dan satu dialog per pemeran frame demi frame: ada ancang-ancang, benda tidak meloncat, bibir menutup di P/B/M |
| 6. Jadi | `render ID`, `dengar ID` | NASKAH LOLOS, VIDEO LOLOS, semua kata terdengar |
| 7. Kirim | MP4 + caption + cara upload | Commit `episode/<id>/`, bukan `keluaran/`. Laporkan angka dan kekurangannya |

Semua perintah diawali `python3 -m mesin`. Baris `SALAH` wajib beres; baris `-` hanya saran, tapi kalau diabaikan sebutkan alasannya.

**Angka lolos bukan bukti bagus.** QC cuma menangkap yang jelek. Tetap buka `lembar`, `storyboard`, dan `sampul.png` dengan mata sendiri. Kalau merevisi, bandingkan versi lama dan baru di detik yang sama: perbaikan satu hal sering merusak hal lain.

## Isi naskah.json
- `drama`: `konflik`, `hook`, `tanam`, `balik`, `punchline`.
- `dialog[]`: `id`, `siapa`, `teks` (pisahkan frasa dengan `|`, maks. ±5 kata), `sorot` (kata kuning; ayunan badan mendarat di kata ini), `arah` (tag akting TTS bahasa Inggris), `ucap` (kalau yang diucapkan beda dari yang tampil), `jeda`, `kecepatan` (Pak RT ±1.2), `efek` (`toa` / `telepon`).
- **Waktu selalu pakai jangkar**: `@d1`, `@d1:hilang` (saat kata itu diucapkan), `@d2.2` (frasa ke-2), `@d1.akhir`, `@suara`, boleh `+0.3`/`-0.1`. Kalau suara diganti, animasinya ikut bergeser.
- `shot[]`: `mulai`, `latar{nama, tanpa[], papan, malam}`, `masuk` (`potong`/`geser`/`lingkar`/`tembus`), `kamera`, `kamera_aksi[]`, `aktor{}`, `properti[]`, `aksi[]`, `efek[]`. `z` mengatur tumpukan (properti 0, pemeran 10, `depan` 20).
- `caption` maks. 60 huruf, `hashtag` tepat 2. Semua nama pilihan: `python3 -m mesin daftar`.

## Yang diperiksa otomatis
`cek` dan `render` menolak (`SALAH`): pembuka berupa sapaan; hook mulai > 0,4 detik; pemeran terpotong di kiri/kanan/atas; subtitle menutupi mata; bibir tidak menutup di P/B/M; mulut beku saat bicara; kaki meluncur; gerak patah; hening > 0,35 detik; keras dialog beda > 2 LU; suara di luar −14 LUFS ±1,5; frame pertama diam; loop kasar; jalur audio tanpa bukti hak.
Saran (`-`): hook lemah dan bagian mana yang paling lemah, kata punchline bocor lebih awal, punchline tanpa reaksi, kebanyakan omong, subtitle terlalu cepat, gestur kurang, gambar diam terlalu lama, puncak cuma di awal, pemeran atau properti terlalu ramai.
Yang **tidak** bisa diperiksa mesin: lucu atau tidak, suara enak atau tidak, dan apakah sound viral itu benar milik pengunggahnya.

## Setelah tayang
Catat angka 24 dan 72 jam di `docs/hasil_batch.csv`, bandingkan dengan `docs/BRAND_DAN_TES.md`, ubah **satu** hal saja di batch berikutnya.
