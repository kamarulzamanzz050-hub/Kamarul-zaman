# Kerangka naskah srulix tv (B9 whiteboard)

Biar channel nggak kebaca "satu cetakan", tiap video ganti **kerangka** (alur cerita) dan **lagu**.
Gaya gambar, font, watermark dan suara narator boleh tetap: itu identitas channel.

Aturan gampangnya:

- Kerangka dan lagu **tidak sama dengan video sebelumnya**. `python3 whiteboard/seri.py` kasih saran otomatis.
- Satu video ±40–55 detik = **90–130 kata** (kecepatan VO kamu ±2,5 kata/detik), 6–8 papan. Lebih pendek biasanya lebih ditonton sampai habis.
- Tiap video tetap punya **1 seret objek** dan **1 sisipan ketikan** (aturan B9). Bentuk editnya diganti-ganti,
  jangan selalu nyisipin "nggak".
- Angka dan hasil riset cuma dipakai kalau sumbernya sudah dicek. Sebut secukupnya ("ada penelitian...").

## Ringkasan

| Kode | Kerangka | Cocok buat | Lagu yang pas | Penutup |
| --- | --- | --- | --- | --- |
| K1 | Kenapa + 3 cara | kebiasaan yang mau diubah | Easy Lemon, Morning, BossaBossa, Impact Moderato | slogan pendek |
| K2 | Mitos vs Fakta | kepercayaan umum yang salah | Investigations, Sneaky Snitch | pertanyaan ke penonton |
| K3 | Cerita tokoh (sebelum–sesudah) | jebakan uang, belanja, sosial | Carefree, Sneaky Snitch | aturan baru si tokoh |
| K4 | Kuis: kamu tipe yang mana? | kebiasaan dengan beberapa "tipe" | BossaBossa, Carefree | "kamu tipe apa? komen" |
| K5 | Timeline sehari | tubuh, energi, tidur | Morning, Impact Moderato | pertanyaan jam/kebiasaan |

## Variasi kecil yang juga bikin beda

- **Hook:** pertanyaan, adegan ("Ini Srul..."), angka mengejutkan, salah kaprah ("Katanya..."), kuis.
- **Penutup:** slogan, pertanyaan buat komen, balik ke adegan pembuka, atau teaser video berikutnya.
- **Papan:** jangan selalu "3 cara" bernomor. Pakai juga timbangan, timeline, pilihan A/B/C, sebelum–sesudah, kalender.

---

## K1 · Kenapa + 3 cara (yang sudah dipakai di video 1 dan 2)

Hook masalah → "bukan salahmu" → cara kerja otak → contoh perilaku → akibatnya → 3 cara → slogan.
Paling gampang dibuat, tapi **pakai paling banyak 1 dari 3 video** biar polanya nggak kebaca.

---

## K2 · Mitos vs Fakta

**Alur (±100 kata):**

1. Hook mitos: "Katanya ... Bener nggak?" (±12 kata)
2. Vonis: "Mitos!" + dari mana kita tahu (penelitian / logika) (±12 kata)
3. Fakta 1: apa yang sebenarnya terjadi, pakai satu hasil konkret (±25 kata)
4. Fakta 2: kenapa kita tetap percaya mitosnya (±15 kata)
5. Kenapa secara tubuh/otak (±20 kata)
6. "Jadi yang bener..." + satu kalimat tegas (±20 kata)
7. Pertanyaan ke penonton (±10 kata)

**Papan:** kartu MITOS besar → cap merah ✗ → grafik/angka fakta → orang yang "ngerasa baik-baik aja" →
gambar otak → kartu FAKTA ✓.
**Seret:** kartu mitos diseret masuk kotak "MITOS", atau satu label dipindah ke gambar yang benar
(di video begadang: label "terbiasa" diseret dari otak ke hati).
**Sisipan:** syarat yang bikin mitos kedengeran masuk akal, misal "tidur 4 jam = cukup" → "tidur 4 jam **+ terbiasa** = cukup".

### Contoh: begadang (topik #2)

```
[curious] Katanya, tidur empat jam itu cukup, asal udah terbiasa. [mischievously] Bener nggak?
[excited] Mitos! Ada penelitian yang ngetes ini selama dua minggu penuh.
[curious] Yang tidur enam jam atau kurang tiap malam, makin hari hasil tes fokusnya makin turun.
[excited] Setelah dua minggu, hasilnya bisa sejelek orang yang nggak tidur sampai dua malam!
[mischievously] Anehnya, mereka sendiri cuma ngerasa agak ngantuk. Ngerasa masih aman!
[curious] Pas tidur, otak ngerapihin ingatan hari itu dan nyiapin fokus buat besok. [excited] Kalau tidurnya dipotong, kerjaannya nggak selesai.
[happy] Jadi yang bener: yang terbiasa itu cuma perasaanmu, bukan otakmu. [excited] Kamu cuma makin nggak sadar kalau lagi lemot!
[curious] Kamu biasanya tidur jam berapa? [excited] Tulis di komen!
```

Dipakai di video #3: `naskah_begadang.json` (rencana papannya ada di kolom `gambar` tiap bagian).

Sumber fakta: Van Dongen dkk. 2003 (jurnal *Sleep*): tidur 6 jam atau kurang selama 14 hari →
penurunan fokus setara sampai 2 malam tanpa tidur, padahal rasa ngantuk yang dilaporkan cuma naik sedikit.
Hook-nya nyebut 4 jam, faktanya "6 jam atau kurang": kalau 6 jam aja udah turun, 4 jam jelas nggak cukup.

---

## K3 · Cerita tokoh (sebelum–sesudah)

Pakai satu stickman bernama yang muncul lagi di video-video berikutnya (contoh di bawah pakai **Srul**,
namanya bebas kamu ganti). Tokoh tetap begini jadi ciri khas channel.

**Alur (±110 kata):**

1. Kenalan + situasi: "Ini Srul. ..." (±15 kata)
2. Srul ngelakuin kebiasaannya, kelihatan enak (±15 kata)
3. Akibatnya datang belakangan (±15 kata)
4. Pertanyaan: "Kenapa Srul ...?" (±6 kata)
5. Penjelasan otak + satu bukti (±40 kata)
6. Srul bikin aturan baru (±20 kata)
7. Kalimat penutup yang bisa ditiru penonton (±12 kata)

**Papan:** Srul + barang incaran → tombol/aksi → kalender loncat sebulan + tagihan → tanda tanya →
timbangan "sakit bayar" → Srul dengan aturan barunya.
**Seret:** label harga diseret dari "hari ini" ke halaman kalender "bulan depan" (biayanya dipindah ke nanti).
**Sisipan:** tagihan "Rp700rb" disisipi jadi "Rp700rb **+ biaya**".

### Contoh: paylater (topik #3)

```
[curious] Ini Srul. Dia liat sepatu tujuh ratus ribu, [mischievously] padahal duitnya tinggal dua ratus.
[excited] Eh, ada tombol bayar nanti! [happy] Klik! Rasanya enteng banget.
[curious] Sebulan kemudian, tagihannya dateng. [gasps] Ada biayanya, kalau telat ada dendanya juga!
[curious] Kenapa Srul gampang banget checkout?
[excited] Buat otak, bayar itu ada rasa sakitnya. Pas bayar tunai, rasa kehilangannya langsung kerasa.
[mischievously] Kalau bayarnya nanti, sakitnya ditunda, jadi rem di otak nggak ketarik.
[curious] Ada penelitian: orang yang bayar pakai kartu kredit, berani nawar tiket sampai dua kali lipat dibanding yang bayar tunai!
[excited] Sekarang Srul punya aturan: sebelum klik bayar nanti, tanya dulu, kalau harus bayar tunai hari ini, masih mau beli?
[happy] Kalau jawabannya nggak, yang kamu pengen cuma rasa entengnya.
```

Sumber fakta: Prelec & Simester 2001 (lelang tiket basket: tawaran rata-rata yang bayar kartu kredit
±2× yang bayar tunai). Itu riset kartu kredit, jadi paylater disebut sebagai contoh yang mirip, bukan hasil risetnya langsung.

---

## K4 · Kuis: kamu tipe yang mana?

**Alur (±100 kata):**

1. Kuis: situasi + pilihan A / B / C (±25 kata)
2. "Kebanyakan dari kita ..." + jebakannya (±12 kata)
3. Bukti / riset singkat (±25 kata)
4. Kenapa begitu (±20 kata)
5. Jawaban terbaik + satu cara praktis (±20 kata)
6. "Kamu tipe yang mana? Jawab jujur di komen" (±10 kata)

**Papan:** HP bunyi + tiga kotak A/B/C → tanda ✓ di B → orang kerja dengan garis fokus yang putus →
jam "23 menit" → kotak C dicentang → ikon mode jangan ganggu.
**Seret:** tanda ✓ diseret dari jawaban B ke jawaban C.
**Sisipan:** "B: cek bentar" disisipi jadi "B: cek bentar **(23 menit)**".

### Contoh: notifikasi (topik #6)

```
[curious] Kuis cepat! Lagi belajar, HP bunyi ting. Kamu: A, langsung cek. B, cek bentar, janji balik lagi. C, cuekin.
[mischievously] Kebanyakan dari kita pilih A atau B. [excited] Dan B itu jebakan!
[curious] Ada peneliti yang ngamatin orang kerja di kantor.
[excited] Setelah kepotong, rata-rata butuh dua puluh tiga menit buat balik ke kerjaan yang tadi!
[mischievously] Soalnya kita jarang langsung balik. Biasanya mampir ngerjain dua hal lain dulu.
[curious] Pas akhirnya balik, sebagian pikiran masih nyangkut di notif tadi.
[happy] Jadi jawaban terbaik: C. [excited] Biar gampang, nyalain mode jangan ganggu pas belajar, cek HP pas istirahat aja!
[curious] Kamu tipe A, B, atau C? Jawab jujur di komen!
```

Sumber fakta: Gloria Mark (UC Irvine), wawancara Gallup: kerjaan yang terpotong dilanjutkan rata-rata
setelah 23 menit 15 detik, dengan ±2 tugas lain di antaranya. Itu rata-rata waktu balik ke tugas, bukan "23 menit buat pulih fokus".

---

## K5 · Timeline sehari

**Alur (±95 kata):**

1. Jam pagi: kondisi bagus (±10 kata)
2. Jam masalah: kondisi drop (±8 kata)
3. Tebakan umum yang keliru (±10 kata)
4. Penyebab sebenarnya (jam tubuh) (±20 kata)
5. Faktor yang bikin makin parah (±15 kata)
6. Kelanjutan timeline (±12 kata)
7. Trik praktis (±25 kata)
8. Pertanyaan ke penonton (±8 kata)

**Papan:** garis waktu 07.00 → 10.00 → 13.00 → 16.00 dengan grafik energi yang digambar bertahap →
piring nasi "gara-gara makan?" → jam tubuh → piring besar bikin lembah makin dalam → orang jalan kaki + bantal "15–20 menit".
**Seret:** kartu "gara-gara makan siang?" diseret ke pinggir, jam tubuh jadi penyebab utama.
**Sisipan:** label "makan siang" disisipi jadi "makan siang **besar + karbo**".

### Contoh: ngantuk habis makan siang (topik #9)

```
[curious] Jam tujuh pagi, kamu semangat. Jam sepuluh, fokus penuh.
[gasps] Jam satu siang... [sighs] mata berat banget.
[curious] Pasti gara-gara makan siang, kan? [mischievously] Nggak sepenuhnya!
[excited] Tubuh punya jam sendiri. Di siang hari, kewaspadaan memang turun sendiri, walaupun kamu nggak makan.
[curious] Makan siang yang besar dan banyak karbo bikin turunannya makin dalem.
[excited] Nanti sore, energi biasanya naik lagi dengan sendirinya. [mischievously] Jadi ngantuk jam satu itu normal, bukan berarti kamu males!
[happy] Triknya: makan secukupnya, jalan bentar habis makan, [excited] dan kalau mau tidur siang, cukup lima belas sampai dua puluh menit!
[curious] Kamu biasanya paling ngantuk jam berapa?
```

Sumber fakta: Monk 2005 (ulasan "post-lunch dip"): penurunan siang hari tetap terjadi walau tanpa makan siang,
dan makan siang tinggi karbo memperparahnya. Saran tidur siang singkat 15–20 menit adalah saran umum, bukan dari ulasan itu.

---

## Contoh urutan seri (topik dari daftar 10)

| # | Topik | Kerangka | Lagu |
| --- | --- | --- | --- |
| 1 | Susah berhenti scroll | K1 | Easy Lemon (sudah) |
| 2 | Suka nunda-nunda | K1 | Easy Lemon (sudah) |
| 3 | Begadang bikin lemot | K2 | Investigations |
| 4 | Paylater bikin boros | K3 | Sneaky Snitch |
| 5 | Notifikasi bikin susah fokus | K4 | BossaBossa |
| 6 | Ngantuk habis makan siang | K5 | Morning |
| 7 | Susah nabung | K1 | Impact Moderato |
| 8 | Diskon bikin beli barang nggak perlu | K2 | Investigations |
| 9 | FOMO / ikut-ikutan | K3 | Carefree |
| 10 | Omongan jelek lebih nempel | K4 | BossaBossa |
| 11 | Bangun pagi susah | K5 | Morning |

Urutan ini cuma contoh. Kalau kamu bikin di luar urutan, `seri.py` tetap ngasih saran berdasarkan video yang sudah ada.
Bikin video baru: salin `naskah_nunda.json` jadi `naskah_<topik>.json`, isi `seri_ke`, `kerangka`, `musik.lagu`
dan bagian naskahnya, lalu ikuti langkah VO di `README.md`.
