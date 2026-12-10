# Format naskah cerita (YAML)

Satu file `.yaml` = satu video. Isinya daftar **adegan**. Tiap adegan punya
background, tokoh, efek, props, balon kata, teks layar, kamera, dan suara.
Mesin menghitung sendiri posisi kepala, ukuran tokoh, animasi masuk, kedip
mata, gerak mulut, dan sebagian besar efek suara.

```bash
python3 engine/render.py cerita/naskahku.yaml --cek      # cek naskah (cepat, tanpa render)
python3 engine/render.py cerita/naskahku.yaml --lembar   # lembar kontak PNG: 3 cuplikan per adegan
python3 engine/render.py cerita/naskahku.yaml --cepat    # pratinjau: 15 fps, setengah resolusi
python3 engine/render.py cerita/naskahku.yaml            # video final 1080x1920 -> output/video/
python3 engine/render.py --daftar                        # semua nama background/pose/efek/props/suara
```

Kalau ada salah ketik, `--cek` memberi tahu adegan mana yang salah dan
menyarankan nama yang mirip (contoh: `background 'dapurr' tidak ada. Mungkin
maksudnya: dapur.`).

Contoh lengkap: [`s1_alarm_pagi.yaml`](s1_alarm_pagi.yaml) dan
[`s2_sandal_emak.yaml`](s2_sandal_emak.yaml). Contoh bernarasi (voice-over +
subtitle): [`e1_susah_berhenti_scroll.yaml`](e1_susah_berhenti_scroll.yaml).

## Kerangka

```yaml
judul: Judul Video
musik: musik/lagu.mp3     # opsional, path relatif dari file naskah. Diulang & di-fade otomatis
vol_musik: 0.22           # opsional (0-1). Musik otomatis mengecil saat ada efek suara / narasi
fps: 30                   # opsional
narator: {suara: denas}   # opsional, pengaturan suara narasi (lihat "Narasi & subtitle")
vol_narasi: 1.0           # opsional
subtitle: true            # opsional; false = tanpa subtitle, atau {y: 1300, ukuran: 84, ...}

adegan:
  - durasi: 3.0           # detik. Wajib, kecuali adegan punya narasi (otomatis ikut narasi)
    narasi: "Teks yang dibacakan, **kata kunci** jadi kuning."   # opsional
    pembicara: stiko      # opsional: mulut tokoh ini ikut narasi
    background: dapur     # wajib, lihat --daftar
    tokoh: [...]
    efek: [...]
    props: [...]
    balon: [...]
    teks: ...
    kamera: {...}
    suasana: normal       # normal | gelap | merah | senja | malam
    transisi: potong      # potong | hitam (fade dari hitam) | putih (kilat putih)
    suara: [...]
```

Semua waktu (`mulai`, `selesai`, `t`) dihitung **dari awal adegan itu**, bukan
dari awal video.

Koordinat layar: `x` 0 (kiri) sampai 1080 (kanan), `y` 0 (atas) sampai 1920
(bawah). Seperlima atas layar (y 0–384) disediakan untuk teks.

## Tokoh

```yaml
tokoh:
  - id: stiko             # stiko | mira | bimo | emak | pakbos | adik
    pose: main_hp         # ATAU animasi: lari   ATAU ekspresi: kaget (close-up)
    x: 540                # posisi telapak kaki (default 540 = tengah)
    y: 1500               # opsional; default = garis lantai background
    skala: 1.0            # opsional; tinggi tokoh sudah otomatis sesuai pemeran
    hadap: kanan          # kanan | kiri (gambar dibalik)
    masuk: tidak          # tidak | pop | kiri | kanan | bawah
    mulai: 0              # muncul mulai detik ke-
    lapisan: 0            # angka lebih besar digambar di depan
    goyang: false         # gemetar (takut/marah)
    napas: true           # gerak napas halus saat diam
    kedip: true           # kedip otomatis (wajah depan)
    bicara: [0.4, 2.0]    # mulut bergerak di rentang ini. true = sepanjang adegan.
                          # Beberapa rentang: [[0.2, 1.0], [1.8, 2.5]]
    ganti:                # ganti pose di tengah adegan
      - {t: 1.0, pose: terkapar}
      - {t: 2.0, animasi: lompat, hadap: kiri}
      - {t: 3.0, animasi: tangan_pinggang, mundur: true}   # transisi diputar balik
    gerak:                # pindah tempat
      - {ke_x: 900, mulai: 0.5, durasi: 1.2, gaya: halus}   # gaya: halus | linear | cepat
    loncat:
      - {t: 1.0, tinggi: 120, durasi: 0.45}
```

- **pose**: semua tokoh punya `master` (pose berdiri). Stiko punya 44 pose
  (`--daftar`). Pose tokoh pendukung lainnya bisa dibuat dari prompt
  `10_tambahan` di paket prompt; begitu gambarnya dimasukkan ke pipeline aset,
  namanya langsung bisa dipakai di sini.
- **animasi**: semua tokoh punya set animasi sendiri; nama lengkap per tokoh
  ada di `python3 engine/render.py --daftar`. Ringkasnya:

  | Tokoh | Animasi |
  |---|---|
  | stiko | jalan, lari, lompat, melambai, bicara_gestur, tinju, jatuh, duduk, balik_badan, kaget, menunjuk, berpikir, tangan_pinggang, tangan_bersilang, facepalm, jempol, tertawa, menangis, marah_hentak, tepuk_tangan, bangun_dari_jatuh, berdiri_dari_duduk, mengendap, jalan_lesu, main_hp_scroll, mengetik, makan |
  | emak | jalan, lari, bicara_gestur, melambai, balik_badan, kaget, tertawa, facepalm, tangan_pinggang, marah_hentak, ngomel, lempar_sandal, ambil_sandal, mengaduk, pukul_panci |
  | bimo | jalan, lari, bicara_gestur, melambai, balik_badan, kaget, tertawa, jempol, menunjuk, makan_lahap, mind_blown, joget |
  | pakbos | jalan, lari, bicara_gestur, melambai, balik_badan, kaget, tertawa, tangan_bersilang, berpikir, menunjuk_marah, senyum_ke_marah, lihat_jam, marah_hentak |
  | adik | jalan, lari, bicara_gestur, melambai, balik_badan, kaget, tertawa, menangis, lompat_senang, ngemil, tantrum |
  | mira | lari, bicara_gestur, melambai, balik_badan, kaget, tertawa, berpikir, tepuk_tangan, jempol, menasihati, baca_buku |

  Cara putarnya sudah diatur per animasi: **siklus** (jalan, lari, mengendap,
  jalan_lesu) dan **gestur** (ngomel, joget, tertawa, ...) berulang terus;
  **transisi** (kaget, facepalm, tangan_pinggang, ...) dan **sekali**
  (balik_badan, lempar_sandal, mind_blown, ...) main sekali lalu menahan frame
  terakhir. Siklus jalan/lari berjalan di tempat, jadi pasangkan dengan `gerak`
  supaya tokoh berpindah. Animasi samping menghadap kanan; `hadap: kiri` membaliknya.
  Opsi tambahan di sebelah `animasi:` (juga di dalam `ganti`):

  ```yaml
  animasi: tangan_pinggang
  mundur: true      # putar terbalik: transisi jadi "kembali ke pose netral"
  ulang: true       # paksa berulang (true) atau sekali lalu tahan (false)
  kecepatan: 0.5    # 0.5 = setengah kecepatan, 2 = dua kali lebih cepat
  ```
- **ekspresi** (khusus Stiko): wajah close-up (kepala dan bahu) yang otomatis
  ditaruh di bawah layar. Cocok untuk reaksi.
- **Gerak mulut** (`bicara`, atau `pembicara` di narasi) dan **kedip** otomatis jalan untuk Stiko, Emak,
  Bimo, Pak Bos, dan Adik: di pose master dan di animasi yang wajahnya
  menghadap depan (bicara_gestur, melambai, menunjuk, ngomel, marah_hentak,
  pukul_panci, ...). Di animasi yang wajahnya sudah punya ekspresi khusus
  (tertawa, menangis, mind_blown) atau menyamping, mulut tidak ditimpa. Mira
  belum bisa lip-sync/kedip sampai sheet `01_mulut` & `02_kedip`-nya ada.

## Narasi & subtitle

Narasi = suara narator (voice-over) per adegan. Mesin membuat suaranya lewat
ElevenLabs, lalu otomatis:

- **durasi adegan** = panjang narasi + `jeda` (bawaan 0.35 detik), kalau
  `durasi` tidak ditulis. Kalau `durasi` ditulis tapi lebih pendek dari
  narasinya, `--cek` memberi tahu.
- **subtitle** gaya Shorts: 1–3 kata per potong, muncul pas katanya diucapkan,
  putih bergaris hitam. Kata yang diapit `**...**` jadi kuning (#FFD600).
- **lip-sync**: mulut `pembicara` mengikuti huruf yang sedang diucapkan dan
  menutup saat jeda. Tanpa `pembicara`, narasi jadi suara latar (tokoh tidak
  bicara).
- **musik** turun saat narasi bicara; keras suara akhir disamakan ke -14 LUFS.

```yaml
narator:                  # pengaturan untuk seluruh video (semua opsional)
  suara: denas            # denas | dera | saos | beeard | liam, atau voice_id ElevenLabs
  model: eleven_multilingual_v2
  kecepatan: 1.0          # 0.7 - 1.2
  stabil: 0.5             # 0-1: kecil = lebih ekspresif, besar = lebih datar & konsisten
  pembicara: stiko        # tokoh bawaan yang mulutnya ikut narasi (kalau dia ada di adegan)
  jeda: 0.35              # jeda bawaan sesudah narasi tiap adegan

subtitle:                 # atau subtitle: false
  y: 1300                 # posisi tengah subtitle
  ukuran: 84              # ukuran huruf
  kapital: false          # true = HURUF BESAR SEMUA
  maks_kata: 3            # kata per potong
  maks_huruf: 18

adegan:
  - background: polos_edukasi
    narasi: "Tenang, itu bukan karena kamu lemah. Otak kamu emang lagi **dikerjain**."
    pembicara: stiko      # null = narasi adegan ini suara latar saja
    jeda: 0.5             # jeda sesudah narasi adegan ini
    subtitle: false       # opsional: sembunyikan subtitle di adegan ini
    tokoh:
      - {id: stiko, animasi: bicara_gestur}

  - background: dapur     # beberapa potong narasi dalam satu adegan
    narasi:
      - teks: "Kata Emak, nasi harus habis."
      - teks: "Kalau nggak, nasinya nangis."
        pembicara: emak
        suara: <voice_id> # opsional: suara lain khusus potongan ini (misalnya suara cewek untuk Emak)
        mulai: 2.4        # opsional; bawaan: 0.25 detik sesudah potongan sebelumnya
    tokoh: [...]

  - background: kamar_malam   # pakai rekaman sendiri (mp3/wav), misalnya dari AI Studio
    narasi: {teks: "Isi kalimat yang diucapkan di rekaman.", file: vo/adegan3.wav}
```

Semua waktu efek/props/balon di adegan bernarasi tetap dihitung dari awal
adegan. Durasi tiap adegan dicetak waktu `--cek`.

Kata sorotan `**...**` boleh lebih dari satu kata (`**mesin slot**`). Tanda
baca ikut potongan subtitle; koma, titik, dan tanda tanya memotong subtitle.

Suara dibuat sekali lalu disimpan di `output/narasi/` (mp3 + waktu per huruf).
Render ulang tidak memakai kuota; mengubah satu kalimat (atau suara /
kecepatannya) hanya membuat ulang kalimat itu. Kalimat sebelum & sesudahnya
ikut dikirim ke ElevenLabs supaya intonasi antar adegan nyambung. Biaya
kasarnya ±0.4 kredit per huruf (video 45 detik ≈ 300 kredit).

Untuk rekaman sendiri (`file:`), waktu subtitle dan mulut dikira-kira dari
bagian rekaman yang bersuara (meleset rata-rata ±0.1 detik). Teks harus sama
dengan yang diucapkan.

```bash
python3 engine/narasi.py --kuota                                  # sisa kuota ElevenLabs
python3 engine/narasi.py --tes "Halo semua!" --suara saos         # dengar contoh suara -> output/narasi/
```

## Efek

```yaml
efek:
  - hati                       # bentuk singkat: nama saja, di posisi bawaan
  - nama: tanda_seru
    nempel: stiko              # ikut kepala tokoh ini
    posisi: atas_kepala        # opsional, default dari manifest
    dx: 0                      # geser (piksel)
    dy: 0
    ukuran: 1.0                # pengali ukuran
    mulai: 0.3
    selesai: 2.0
    animasi: pop               # pop | putar | melayang | kedip | denyut | getar | tidak
    suara: ding                # opsional; false = tanpa suara. Default otomatis per efek
    putar: 0                   # derajat
    balik: false
  - nama: ledakan_pow          # tanpa 'nempel': taruh di titik layar
    x: 150
    y: 1440
```

Posisi yang bisa dipakai saat `nempel`: `atas_kepala`, `samping_kepala`,
`pojok_kepala`, `keliling_kepala`, `mata`, `samping_mulut`, `belakang_badan`
(digambar di belakang tokoh), `kaki`, `titik_tabrakan`, `dekat_objek`,
`penunjuk`, `samping_tokoh`, `tangan`, `depan`, `layar_penuh`.

## Props

```yaml
props:
  - nama: sandal
    nempel: emak               # ikut tokoh (pakai 'posisi' seperti efek, default atas_kepala)
    posisi: tangan
    tinggi: 120                # piksel; default = ukuran saran di manifest
    putar: -25
    mulai: 1.4
    selesai: 3.0
    masuk: pop                 # pop | tidak
    lapisan: depan             # depan | belakang (di belakang tokoh)
    goyang: false              # bergetar (contoh: jam weker bunyi)
  - nama: sandal               # benda terbang
    x: -120
    y: 820
    masuk: tidak
    gerak: {ke: [680, 1220], mulai: 0.0, durasi: 1.0, lengkung: 260, putar: 1440, gaya: linear}
    suara: false               # default: benda yang bergerak berbunyi 'whoosh'
```

Tanpa `nempel` dan tanpa `y`, props diletakkan di lantai.

## Balon kata

```yaml
balon:
  - tokoh: stiko
    teks: "Bentar, Mak... 5 menit lagi."
    jenis: kata                # kata | teriak | pikiran
    mulai: 0.3
    selesai: 2.5
    lebar: 600                 # piksel
    sisi: auto                 # auto | kiri | kanan (arah balon dari kepala)
    suara: pop                 # false = tanpa suara
```

Balon otomatis ditaruh di atas kepala tokoh, teksnya otomatis dikecilkan
supaya muat, dan balon dikecilkan atau digeser supaya tidak menutupi teks layar
yang sedang tampil.

## Teks layar (caption)

```yaml
teks: "Hari Minggu. Mode rebahan: ON."          # bentuk singkat
# atau
teks:
  - isi: "09.47"
    gaya: besar        # biasa (putih) | besar (kuning, besar) | kecil
    mulai: 0.3
    selesai: 3.0
  - isi: "(5 menit = 4 jam 47 menit)"
    gaya: kecil
    y: 470             # posisi tengah teks; default 300
    mulai: 1.2
```

Teks panjang dipecah otomatis. Baris baru manual: tulis `\n` di dalam teks
bertanda kutip dua, contoh `"Baris satu\nBaris dua"`.

## Kamera

```yaml
kamera:
  zoom: [1.0, 1.3]     # dari - ke (sepanjang adegan). Angka tunggal = zoom tetap. Minimal 1.0
  fokus: emak          # id tokoh, atau [x, y]
  gaya: halus          # halus | linear | cepat
  miring: 3            # derajat (Dutch angle)
  goyang:              # guncangan, misal saat benturan
    - {t: 1.0, kuat: 34, durasi: 0.5}
```

Balon kata digambar setelah kamera, jadi tidak ikut terpotong saat zoom.

## Suara

```yaml
suara:
  - "ding@0.5"                         # nama@detik
  - {nama: alarm, t: 0.8, durasi: 1.2, vol: 1.0}
```

Pilihan: `pop`, `plak`, `bonk`, `whoosh`, `ding`, `ting`, `boing`, `alarm`,
`gemuruh`, `cuit`, `gedebuk`, `tik`, `jreng`. Semua dibuat langsung oleh mesin,
jadi tidak ada masalah lisensi.

Suara otomatis (tidak perlu ditulis):

- efek muncul: sesuai efeknya (`ledakan_pow` → plak, `tanda_seru` → ding, dst.)
- balon kata muncul → pop
- props bergerak → whoosh, props muncul dengan pop → pop
- tokoh masuk dengan pop → pop; dari samping/bawah → whoosh; loncat → boing
- teks gaya `besar` → pop
