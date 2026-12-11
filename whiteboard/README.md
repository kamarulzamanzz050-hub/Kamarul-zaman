# Mesin B9 · Whiteboard

Gambar tangan di papan putih: satu pena menggambar garis demi garis, teks
ditulis huruf demi huruf, ada satu gerakan "seret objek" gaya editor dan satu
sisipan ketikan. Subtitle abu-abu tulisan tangan, satu baris.

## File

| File | Isi |
| --- | --- |
| `naskah.json` | Naskah 8 bagian (teks + tag emosi), suara, jeda, musik |
| `buat_narasi.py` | Bikin narasi ElevenLabs per bagian (pakai cache `output/narasi/`), tulis `timeline.json` |
| `adegan.py` | 6 kanvas; tiap objek mulai di kata narasinya (`Waktu.kata`) |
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

Butuh `pycairo` (`pip install pycairo`) dan `ffmpeg`.

## Biar narasi semangat (setelan di `naskah.json`)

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
di `output/whiteboard/music-credits.md` ditempel di deskripsi video.

## Watermark

Tanda channel **srulix tv** (ikon TV coretan + tulisan abu-abu, "tv" merah) di
pojok kiri atas, statis di semua frame. Atur di `naskah.json` bagian
`"watermark"`: `teks`, `aksen`, posisi `x`/`y` (koordinat logis 360×640),
ukuran `cap`, transparansi `alpha`. Hapus bagian itu kalau nggak mau pakai
watermark.
