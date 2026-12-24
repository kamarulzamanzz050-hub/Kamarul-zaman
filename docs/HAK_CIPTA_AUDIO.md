# Jalur audio yang aman dan risikonya

Ringkasan praktis, bukan nasihat hukum. Aturan platform sering berubah; diperiksa 24 Desember 2026.

| Jalur (`audio.jalur`) | Video dari mesin | Risiko mute/klaim | Uang (monetisasi) | Cocok untuk |
|---|---|---|---|---|
| `pakai_audio` — tombol **Gunakan audio** | Bisu, sound dipasang di aplikasi | **Sedang.** Sound bisa hilang atau di-mute kalau pemilik menghapus/membatasi | Tidak pasti, terutama kalau berisi lagu | Ikut tren sound dialog |
| `musik_platform` — library resmi | Dialog + efek kita, musik ditambah di aplikasi | **Rendah** di platform asal, **tinggi** kalau videonya dipindah ke platform lain | Lagu populer bisa membatasi | Joget, latar musik |
| `rekam_ulang` — suara sendiri/TTS | Lengkap | **Rendah** kalau orisinal, **sedang** kalau kalimatnya dijiplak | Paling aman | Format utama channel |
| `bebas_lisensi` — ada bukti lisensi | Lengkap | **Rendah**, klaim salah tetap mungkin | Aman kecuali lisensi NC | Musik latar tetap |

## Yang perlu diingat
- **Facebook menurunkan jangkauan konten yang tidak orisinal.** Mengunggah ulang atau mengubah sedikit karya orang (bingkai, caption, kecepatan) dihitung tidak orisinal; akun yang terus begitu bisa tidak direkomendasikan dan tidak dimonetisasi. Animasi yang kita buat sendiri aman di sisi gambar, tapi panduan itu tidak menjelaskan khusus soal pakai ulang *audio saja*. ([Meta, Maret 2026](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/))
- **YouTube:** "Use this sound" di aplikasi memberi kredit ke sumber. Kalau video dibuat di luar lalu memuat audio berhak cipta, bisa kena klaim Content ID atau penghapusan + teguran. ([Bantuan YouTube](https://support.google.com/youtube/answer/10623810?hl=en))
- **Sound viral sering bukan milik pengunggahnya** (potongan podcast, film, siaran langsung). Tombol "Gunakan audio" mengurangi risiko, tidak menghapusnya.
- **Efek suara mesin** (dum, boing, jangkrik, dll.) dibuat dari rumus, jadi bukan rekaman siapa pun.

## Yang ditolak mesin
Render dibatalkan kalau jalur tidak diisi, bukti lisensi kosong, lisensinya NC, atau asal naskah tidak dijelaskan. Untuk `pakai_audio`, pemeriksaan gagal kalau file UPLOAD ternyata bersuara.
