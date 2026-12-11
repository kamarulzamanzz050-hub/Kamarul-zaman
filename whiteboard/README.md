# Mesin B9 · Whiteboard

Gambar tangan di papan putih: satu pena menggambar garis demi garis, teks
ditulis huruf demi huruf, ada satu gerakan "seret objek" gaya editor dan satu
sisipan ketikan. Subtitle abu-abu tulisan tangan, satu baris.

Satu mesin, banyak video. Tiap video punya file naskah sendiri yang menentukan modul
adegan, folder keluaran dan nama file MP4-nya:

| Video | Naskah | Adegan | Keluaran |
| --- | --- | --- | --- |
| Kenapa susah berhenti scroll (42 s) | `naskah.json` | `adegan.py` (6 kanvas) | `output/whiteboard/b9_susah_berhenti_scroll.mp4` |
| Kenapa kita suka nunda-nunda (55 s) | `naskah_nunda.json` | `adegan_nunda.py` (8 kanvas) | `output/whiteboard/nunda/b9_kenapa_suka_nunda.mp4` |

## File

| File | Isi |
| --- | --- |
| `naskah.json`, `naskah_nunda.json` | Naskah per video: bagian (teks + tag emosi), narator, jeda, musik, plus `adegan`, `keluaran`, `nama_video` |
| `proyek.py` | Pilih naskah (`--naskah` atau env `B9_NASKAH`, default `naskah.json`) dan baca modul adegan + folder keluarannya |
| `buat_narasi.py` | Narasi dari rekaman VO (`narator.file`) atau TTS ElevenLabs (cache `output/narasi/`), tulis `timeline.json` |
| `vo/` | Voice-over buatan user + waktu per kata (speech-to-text) |
| `adegan.py`, `adegan_nunda.py` | Kanvas tiap video; tiap objek mulai di kata narasinya (`Waktu.kata`) |
| `pena.py` | Mesin goresan: jalur tumbuh, angkat pena, seret, ketik, caption |
| `huruf.py` + `fonts/` | Font garis tunggal EMS (SIL OFL) |
| `render.py` | Render video + campur audio + subtitle `.srt` + `strokes.json` |

## Cara pakai

```bash
python3 whiteboard/buat_narasi.py          # narasi (pakai kredit ElevenLabs kalau teks berubah)
python3 whiteboard/buat_narasi.py --cek    # cek pakai cache saja, tanpa kredit
python3 whiteboard/buat_narasi.py --atur-jeda   # jeda sebelum ganti papan dihitung otomatis (tanpa kredit)
python3 whiteboard/render.py               # render penuh ke output/whiteboard/
python3 whiteboard/render.py --frame 23.1  # simpan satu frame buat dicek
python3 whiteboard/render.py --lembar 1    # lembar kontak tiap 1 detik
```

Tanpa `--naskah` yang dipakai `naskah.json` (video pertama). Untuk video lain:

```bash
python3 whiteboard/buat_narasi.py --naskah whiteboard/naskah_nunda.json --atur-jeda
python3 whiteboard/render.py --naskah whiteboard/naskah_nunda.json
```

Video baru: salin `naskah_nunda.json`, ganti `adegan`/`keluaran`/`nama_video` dan bagiannya,
lalu bikin modul adegan baru dengan fungsi `bangun(...)` dan `buat_caption(tl, durasi)`.

Butuh `pycairo` (`pip install pycairo`) dan `ffmpeg`.

## Pakai voice-over sendiri (rekaman jadi)

Narasi kedua video = VO buatan sendiri di ElevenLabs (`vo/vo_dopamin_scrolling.wav`,
`vo/vo_menunda_tugas.wav`). Langkahnya kalau mau ganti atau nambah VO:

1. Taruh file WAV/MP3 di `whiteboard/vo/`. Isi kata-katanya harus sama dengan teks `bagian` di
   file naskahnya (tag emosi boleh tetap ada, otomatis dibuang).
2. Bikin waktu per kata (ElevenLabs speech-to-text, `scribe_v1`) → simpan sebagai
   `vo/<nama>.kata.json` dengan isi `{"kata": [[teks, mulai, selesai], ...]}`.
3. Di file naskah: `narator.file` = path WAV, `narator.waktu_kata` = path JSON tadi,
   `narator.rapat: null` (jeda & helaan napas di dalam kalimat tidak dipotong), `narator.tempo: 1.0`.
4. `python3 whiteboard/buat_narasi.py --naskah <naskah> --atur-jeda` lalu
   `python3 whiteboard/render.py --naskah <naskah>`.

Rekaman dipotong per bagian di tengah celah diam antar kalimat; kalau ada kata naskah yang
tidak ketemu di rekaman, `buat_narasi.py` berhenti dan menyebut katanya.

## Biar narasi semangat (setelan TTS lama di `naskah.json`)

- `narator.satu_take: true` — seluruh naskah dibaca dalam satu tarikan (energi nyambung antar
  kalimat), lalu dipotong otomatis di jeda antar kalimat.
- Tag emosi eleven_v3 di tiap kalimat (`[excited]`, `[curious]`, ...) + tanda seru; hindari `[sighs]`
  dan banyak "..." (bikin pelan).
- `narator.tempo` — percepat tanpa ubah nada (1.18 = ±3,3 kata/detik).
- `narator.olah_suara: true` — EQ + kompresi biar suara lebih nendang.
- `jeda_antar_bagian` — jeda antar kalimat (0.35 s). Jeda sebelum ganti papan diisi otomatis oleh
  `--atur-jeda` supaya pena selesai dan papan jadi kelihatan `tahan_papan` detik.
- `pena` — kecepatan pena: `gambar`, `huruf`, `angkat` (waktu angkat-pindah pena).

## Catatan musik

Musik "Easy Lemon" (Kevin MacLeod, CC BY 4.0): boleh dimonetisasi asal kredit
di `output/whiteboard/music-credits.md` (video nunda: `output/whiteboard/nunda/music-credits.md`,
isinya sama) ditempel di deskripsi video.

## Watermark

Tanda channel **srulix tv** (ikon TV coretan + tulisan abu-abu, "tv" merah) di
pojok kiri atas, statis di semua frame. Atur di `naskah.json` bagian
`"watermark"`: `teks`, `aksen`, posisi `x`/`y` (koordinat logis 360×640),
ukuran `cap`, transparansi `alpha`. Hapus bagian itu kalau nggak mau pakai
watermark.
