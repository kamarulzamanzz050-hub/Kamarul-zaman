# Mesin Warga Kompor

Mesin drama pendek animasi lucu bahasa Indonesia untuk Reels/Shorts: 1080×1920, 15–30 detik, **satu konflik warga per episode**, naskah orisinal.
Channel ini terpisah dari DarkPsychology.

![Pemeran](docs/pemeran.png)

| Pemeran | Peran di drama | Suara |
|---|---|---|
| **Pak RT** | Memimpin, bicara seperti pidato, bawa toa, sebenarnya paling kepo | Bram: berat dan pelan (nada ±107 Hz) |
| **Pakde** | Sok tahu, gampang marah, suka nyuruh | Putra: lebih tinggi dan meledak-ledak (±154 Hz) |
| **Tante Sanggul** | Panik, dramatis, pemilik warung dan gosip | Sari |
| **Jangkung** | Sumber masalah, seribu alasan | Alqis |

Lokasi tetap: **pos ronda, warung, gang**, ditambah kamar Jangkung.

![Lokasi](docs/lokasi.png)

## Mulai

```bash
bash mesin/siapkan.sh
```

## Alur kerja

| Langkah | Perintah | Hasil |
|---|---|---|
| 1. Buat episode | `python3 -m mesin baru ep002` | `episode/ep002/naskah.json` (kerangka drama 3 dialog untuk ditimpa) |
| 2. Isi `drama` dan `dialog` | edit `naskah.json` | konflik → hook → balik → punchline |
| 3. Cek tempo tanpa kredit | `python3 -m mesin suara ep002 --tiruan` | waktu per frasa |
| 4. Suara asli | `python3 -m mesin suara ep002` (TTS) atau `--rekaman FOLDER` | suara, waktu per kata dan per huruf (lip-sync) |
| 5. Adegan + storyboard | `python3 -m mesin storyboard ep002` | `keluaran/ep002/storyboard.png` |
| 6. Periksa gerak dan mulut | `python3 -m mesin lembar ep002 @d1 --muka pakrt` | lembar frame berurutan di `keluaran/ep002/` |
| 7. Render + pemeriksaan | `python3 -m mesin render ep002` | MP4, `caption.txt`, `sampul.png`, `PANDUAN_UPLOAD.txt` |
| 8. Dengarkan otomatis | `python3 -m mesin dengar ep002` | kata mana yang tidak terdengar di video jadi |

Perintah lain: `cek`, `selaras` (setelah mengedit teks hasil transkrip), `jalur` (risiko audio), `daftar` (semua pose, ekspresi, latar, properti, efek), `render --cepat` (pratinjau setengah ukuran).

**Sound viral** sekarang hanya pemicu ide. Kalau tetap mau memakai sound aslinya: `baru ID --tautan URL --jalur pakai_audio`, lalu `transkrip ID FILE` dengan rekaman layar yang kamu berikan.
Mesin tidak mengunduh audio dari tautan; file hanya dianalisis dan tidak ikut ke video upload.

## Isi repo

```
mesin/                 kode mesin
  brand.json           nama channel + handle (ganti di sini saja, lalu render ulang)
  data/pemeran.json    warna, ukuran, suara, panjang langkah tiap pemeran
  gerak.py             keluwesan: pegas per bagian tubuh, langkah kaki, gestur, kedip, rambut menyusul
  bibir.py             lip-sync: huruf Indonesia -> bentuk mulut A-H/X
  rig.py               gambar pemeran, pose, ekspresi
  latar.py properti.py lokasi tetap dan benda-bendanya
  adegan.py teks.py    garis waktu, kamera, transisi, subtitle, loop
  suara.py efek_suara.py jalur.py   TTS, rekaman, transkrip, filter toa/telepon, efek suara, aturan hak cipta
  render.py            render paralel, paket upload, storyboard, lembar gerak
  cek.py mutu.py       pemeriksaan naskah + video: bingkai, lip-sync, gestur, subtitle, hook, irama gambar
episode/<id>/          naskah.json, waktu.json, suara/ (disimpan di repo)
keluaran/ referensi/   hasil render dan file analisis (TIDAK masuk repo)
docs/                  brand + bio + rencana 5 episode, hak cipta audio, cari sound, catatan hasil
.claude/skills/animasi-lucu/SKILL.md + referensi/   panduan untuk Claude di sesi berikutnya
```

Contoh storyboard: [`docs/contoh_storyboard.png`](docs/contoh_storyboard.png)

Dokumen: [Brand, bio & 5 episode](docs/BRAND_DAN_TES.md) · [Hak cipta audio](docs/HAK_CIPTA_AUDIO.md) · [Cari sound](docs/CARI_SOUND.md) · [Sumber GitHub & lisensi](docs/SUMBER_GITHUB.md)
