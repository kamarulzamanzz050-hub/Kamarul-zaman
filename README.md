# Mesin Animasi Lucu — Karikatur Warga

Mesin untuk membuat Reels/Shorts animasi lucu bahasa Indonesia: 1080×1920, 10–20 detik, satu joke per video.
Pemeran tetap: **Pakde** (buncit), **Jangkung** (anak WFH), **Tante Sanggul**. Channel ini terpisah dari DarkPsychology.

![Pemeran](docs/pemeran.png)

## Mulai

```bash
bash mesin/siapkan.sh
```

## Alur kerja

| Langkah | Perintah | Hasil |
|---|---|---|
| 1. Buat episode dari tautan sound | `python3 -m mesin baru ep002 --tautan URL --jalur rekam_ulang` | `episode/ep002/naskah.json` |
| 2a. Sound asli platform: analisis file yang kamu punya | `python3 -m mesin transkrip ep002 FILE --peran pakde,jangkung` | dialog + waktu per frasa |
| 2b. Dialog sendiri: TTS | `python3 -m mesin suara ep002` | suara + waktu per frasa |
| 2c. Dialog sendiri: rekaman HP | `python3 -m mesin suara ep002 --rekaman FOLDER` | sama; isi folder `d1.m4a`, `d2.m4a`, … |
| 3. Tulis adegan | edit `naskah.json` | satu joke: hook → balik → punchline |
| 4. Storyboard | `python3 -m mesin storyboard ep002` | `keluaran/ep002/storyboard.png` |
| 5. Render + pemeriksaan | `python3 -m mesin render ep002` | MP4, `caption.txt`, `sampul.png`, `PANDUAN_UPLOAD.txt` |

Perintah lain: `cek`, `selaras` (setelah mengedit teks hasil transkrip), `jalur` (risiko audio), `daftar` (semua pose, ekspresi, latar, efek).
Tes timing tanpa memakai kredit suara: `suara ep002 --tiruan`. Pratinjau setengah ukuran: `render ep002 --cepat`.

**Tautan saja tidak cukup untuk transkrip.** Mesin sengaja tidak mengunduh audio dari Facebook/TikTok/YouTube. Tautan dipakai untuk mencatat
judul dan pemilik sound (otomatis untuk YouTube/TikTok). Untuk transkrip, berikan file, misalnya rekaman layar HP. File itu hanya dianalisis.

## Isi repo

```
mesin/                 kode mesin
  brand.json           NAMA CHANNEL + handle (placeholder, ganti di sini saja)
  data/pemeran.json    warna, ukuran, suara tiap pemeran
  rig.py latar.py      pemeran, pose, ekspresi, latar, properti
  adegan.py teks.py    garis waktu, kamera, gerak mulut, subtitle, loop
  suara.py efek_suara.py jalur.py   transkrip, TTS, rekaman, efek suara, aturan hak cipta
  render.py cek.py     render paralel, paket upload, pemeriksaan
episode/<id>/          naskah.json, waktu.json, suara/ (disimpan di repo)
keluaran/ referensi/   hasil render dan file analisis (TIDAK masuk repo)
docs/                  hak cipta audio, cara cari sound, brand + rencana tes, catatan hasil
.claude/skills/animasi-lucu/SKILL.md   panduan untuk Claude di sesi berikutnya
```

Contoh storyboard: [`docs/contoh_storyboard.png`](docs/contoh_storyboard.png)

Dokumen: [Hak cipta audio](docs/HAK_CIPTA_AUDIO.md) · [Cara cari sound](docs/CARI_SOUND.md) · [Brand & rencana 5 video](docs/BRAND_DAN_TES.md)
