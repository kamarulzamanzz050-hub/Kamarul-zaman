# Nama channel dan rencana tes

## Opsi nama

| Nama | Kenapa cocok | Kelemahan |
|---|---|---|
| **RT Sebelah** (saran utama) | Semua kejadian "di RT sebelah": bebas menyindir tanpa menunjuk siapa pun. Pendek, enak disebut, bisa dipakai di papan pos ronda | "RT" juga berarti retweet |
| **Warga Kompor** | "Kompor" = tukang manas-manasin; langsung terasa lucu, kuat untuk Tante | Bisa dikira channel masak |
| **Pos Ronda Ngakak** | Paling jelas ini konten lucu, latarnya sudah ada di mesin | Paling panjang, agak umum |

Pencarian web tidak menemukan channel animasi bernama "RT Sebelah" atau "Warga Kompor". Itu **belum** memastikan namanya kosong: cek username di Facebook, YouTube, TikTok, dan Instagram, serta merek di situs pencarian DJKI. Setelah dipilih, ganti dua baris di `mesin/brand.json`.

## Batch tes: 5 video
Tiap video menguji satu jenis joke. Waktu tayang, panjang (10–15 detik), dan gaya gambar dibuat sama supaya hasilnya bisa dibandingkan.

| # | Judul | Yang diuji | Naskah |
|---|---|---|---|
| 1 | **Udah di Jalan** (contoh sudah dirender) | Dialog 2 orang + bocor lewat gambar | Pakde: "Kamu di mana?! Kerja bakti udah mulai!" → Jangkung: "Udah di jalan, Pakde!" *(di kasur, kena kipas)* → "Coba klakson." → "...Tin tin." |
| 2 | **Kita Udahan Aja** | Hook ambigu + drama | Jangkung, lampu sorot: "Kita udahan aja ya... Aku udah nggak kuat." *(ternyata bicara ke gorengan)* → Tante: "Udahan sih udahan. Bayar dulu." |
| 3 | **Akhirnya Datang** | Momen gajian | Jangkung, mata berbinar: "Akhirnya kamu datang. Sebulan aku nungguin..." *(saldo Rp3.200.000 → Rp12.400)* → "Lho, mau ke mana?" → Pakde: "Gaji mah gitu. Numpang lewat." |
| 4 | **Bukan Gosip** | Sifat tokoh, tag teman | Tante, berbisik: "Saya nggak mau gosip, ya..." *(jeda)* → Pakde dan Jangkung sudah duduk bawa kopi → Tante: "...tapi ini panjang." |
| 5 | **Sound platform** | Pakai sound viral vs suara sendiri | Dipilih dari `CARI_SOUND.md` setelah tombol "Gunakan audio" dipastikan ada |

Jadwal: 1 video per hari, jam sama, 5 hari berturut-turut. Nomor 3 paling pas di sekitar tanggal gajian; nomor 2 cocok untuk resolusi diet awal Januari.

## Ukuran keberhasilan
Pembanding: Reel "So Bagitu" ±1,05 share dan ±34 reaksi per 1.000 tayangan (4,3 rb share, 139 rb reaksi, 4,1 jt tayangan). Itu video viral dari akun besar, jadi angkanya patokan tinggi. Target di bawah adalah perkiraan kerja saya, bukan standar platform; sesuaikan setelah batch pertama.

| Metrik | Rumus | Lemah | Layak lanjut | Kuat |
|---|---|---|---|---|
| Bertahan 3 detik | dari Insight | < 55% | 55–70% | > 70% |
| Rata-rata tonton | detik tonton ÷ durasi | < 60% | 60–90% | > 90% (loop bekerja) |
| Share per 1.000 | share ÷ tayangan × 1.000 | < 0,5 | 0,5–1 | > 1 |
| Komentar per 1.000 | komentar ÷ tayangan × 1.000 | < 0,3 | 0,3–1 | > 1, apalagi kalau isinya nge-tag teman |

**Cara memutuskan (setelah 72 jam, minimal 1.000 tayangan):**
- Bertahan 3 detik rendah → perbaiki hook, bukan animasinya.
- Bertahan bagus tapi tontonan jatuh di tengah → jeda terlalu lama atau punchline sudah tertebak.
- Tontonan bagus tapi share rendah → joke-nya lucu tapi tidak "gue banget"; cari situasi yang lebih umum.
- Share di atas 1 → buat 3 video berikutnya dengan jenis joke itu, situasi berbeda.
- Di bawah 1.000 tayangan → jangan ambil kesimpulan dulu.

Catat di [`hasil_batch.csv`](hasil_batch.csv).
