# Sumber GitHub yang dipakai skill dan mesin

Diperiksa 24 Desember 2026. Semua repo dibaca dari salinan lokal; **tidak ada kode luar yang dipasang atau dijalankan**, dan tidak ada file mereka yang disalin ke repo ini. Yang diambil adalah aturan dan cara menghitungnya, lalu ditulis ulang untuk pipeline Skia dan bahasa Indonesia.

## Dipakai

| Repo (versi) | Lisensi | Yang diambil | Ada di |
|---|---|---|---|
| [DanielSWolf/rhubarb-lip-sync](https://github.com/DanielSWolf/rhubarb-lip-sync) (`9b9573c`) | MIT © 2015-2016 Daniel Wolf | Bentuk mulut A–H/X, urutan bentuk terdekat, vokal dibentuk lebih dulu, bibir menutup sebelum letupan, lama minimum, aturan jeda, "membuka cepat, menutup pelan" | `mesin/bibir.py` |
| [riponcm/CharAI](https://github.com/riponcm/CharAI) (`a3749ae`) | Apache-2.0 © 2026 riponcm and the CharAI contributors | Gagasan badan ikut bicara: napas sebelum kalimat, berat badan pindah, ayunan mendarat di suku kata yang ditekan | `mesin/gerak.py` |
| [HaochenSHI66/claude-awesome-video-creation](https://github.com/HaochenSHI66/claude-awesome-video-creation) (`c9113a0`) | MIT © 2026 SHI Haochen (HaochenSHI66) | Bentuk mengikuti laju hanya di frame sangat cepat, frame pertama sudah bergerak, batas gambar diam | `mesin/rig.py`, `mesin/mutu.py` |
| [buildwithhanif/claude-animation-skill](https://github.com/buildwithhanif/claude-animation-skill) (`4ddb8c8`) | MIT © 2026 Hanif (@hanifproduktif) | Satu gerak utama pada satu waktu, selisih antar pemeran, hentakan serempak gambar + bunyi | `referensi/gerak.md` |
| [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) (`3f7a55a`) | MIT © 2026 Niaz Morshed | Kurva keramaian gambar, banding lama vs baru di detik yang sama | `mesin/mutu.py`, alur di `SKILL.md` |
| [Edyx0/precise-3d](https://github.com/Edyx0/precise-3d) (`2c3ae1a`) | MIT © 2026 precise-3d contributors | Mengukur kaki meluncur; "lolos angka itu perlu, bukan cukup" | `mesin/mutu.py`, `SKILL.md` |
| [remi-kailli/blender-procedural-animation-skill](https://github.com/remi-kailli/blender-procedural-animation-skill) (`16b6356`) | MIT © 2026 Rémi Carbonne / Kailli | Tabel gejala → penyebab, benturan jangan menimpa kata penting | `referensi/gerak.md` |
| [dylantarre/animation-principles](https://github.com/dylantarre/animation-principles) (`8359713`) | MIT © 2024 Dylan Tarre | Ancang-ancang → bayaran | `referensi/gerak.md` |
| [SpencerRaw/hermes-comedy-writing](https://github.com/SpencerRaw/hermes-comedy-writing) (`f9037df`) | MIT © 2026 SpencerRaw | Mulai dari sikap (aneh/menakutkan/susah/bodoh), solusi absurd, alat besar untuk masalah kecil | `referensi/cerita.md` |
| [TrueShine/cartoon-shorts](https://github.com/TrueShine/cartoon-shorts) (`07b1504`) | MIT © 2026 TrueShine | Lucu dari benturan, salah paham, atau keputusan tokoh; ulangan harus berubah. Preset gayanya **tidak** dipakai (meniru kartun terkenal) | `referensi/cerita.md`, `mesin/mutu.py` |
| [mblode/video-studio](https://github.com/mblode/video-studio) (`3cd95fb`) | MIT © 2026 Matthew Blode | Gambar terakhir dulu, tanam dan bayar, kebetulan tidak boleh menyelesaikan | `referensi/cerita.md`, `drama.tanam` |
| [0xsline/short-drama](https://github.com/0xsline/short-drama) (`8979a42`) | MIT © 2025 0xsline | Pembuka tanpa pengantar, naik-turun tegangan | `referensi/cerita.md`, `mesin/mutu.py` |
| [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (`a2feb21`) | MIT © 2026 Jake Schincariol | Nilai hook yang berat ke bagian paling lemah (60% rata-rata + 40% terendah) | `mutu.hook` |
| [samirhail917-collab/captions-subtitles-skill](https://github.com/samirhail917-collab/captions-subtitles-skill) (`f97106e`) | MIT © 2026 Samir Hail | Batas baca 20 huruf/detik, ±5 kata, 2 baris | `mutu.subtitle` |

[kevinbadi/claude-codes-influencers](https://github.com/kevinbadi/claude-codes-influencers) (`90bad98`, MIT) dibaca sebagai pembanding: mereka juga memakai aturan Rhubarb, tapi tidak ada bagiannya yang diambil.

## Ditolak

| Repo | Lisensi | Alasan |
|---|---|---|
| Program jadi Rhubarb | MIT | Pengenal suaranya bahasa Inggris, dan berarti menjalankan program luar. Aturannya saja yang ditulis ulang |
| Mesin CharAI | Apache-2.0 | Mesin JavaScript tersendiri, tokoh tampak samping; menggantikan mesin kita, bukan menambah |
| hnhparitosh/ParakeetLipSync, Amoner/lipsync-engine | MIT | Butuh model ML / khusus browser; waktu per huruf sudah didapat dari ElevenLabs |
| LottieFiles/motion-design-skill | MIT | Untuk animasi tampilan aplikasi |
| kajisho5/ffmpeg-skill | MIT | Bagus, tapi fungsinya sudah ada di `render.py` dan `suara.py` |
| zenstory-ai/drama-skills | MIT | Untuk video buatan generator AI yang berbayar per klip |
| doorlessai/stickman-video-director | MIT | Sangat besar dan terikat gaya tongkatnya sendiri; baru sebagian dibaca, tidak ada yang diambil |
| vkorost/claude-standup-skills | MIT | Meniru gaya tujuh komedian sungguhan |
| Vincentwei1021/video-shotcraft dan repo berbasis Remotion | Apache-2.0 / lisensi Remotion | Mesin render lain; Remotion punya syarat lisensi sendiri untuk perusahaan |
| Automate-Animation/synctoon, Charley3d/lip-sync | GPL-3.0 | Kode turunannya wajib ikut GPL |
| yapayzekamuhendisiai-bit/viral-animation-shorts, talsraviv/comedy-writers-room, M7FX-1/ink-logic-longform-engine, tachikomared/character-animation-creator-skill, scaredyfish/blender-rhubarb-lipsync, bilalkhan360/tuzi-cartoon-writers-room | **Tidak ada lisensi** | Tanpa lisensi berarti tidak ada izin memakai |
| patch-gg/pixelfx, EL4CTEO/blender-skills | Tidak diperiksa lebih jauh | Pixel art / Blender 3D; tidak cocok dengan gaya channel |

## Teks lisensi MIT

`mesin/bibir.py` adalah adaptasi dari Rhubarb Lip Sync, jadi teks lisensinya disertakan:

> Copyright (c) 2015-2016 Daniel Wolf
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Repo MIT lain di tabel memakai teks yang sama dengan nama pemegang hak ciptanya masing-masing. CharAI: Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0 (kode ditulis ulang, tidak ada file CharAI yang disertakan).

## Bukti pada ep001 (audio dan naskah sama, hanya mesinnya yang berubah)

| Ukuran | Revisi sebelumnya | Sekarang |
|---|---|---|
| Bibir menutup di bunyi P/B/M | 5 dari 15 | **15 dari 15** |
| Bentuk mulut cocok dengan vokalnya (±1 frame) | 21 dari 45 | **41 dari 45** |
| Dialog yang mulutnya beku | 3 dari 8 (d1, d4, d7) | **0** |
| Kata tekan yang punya ayunan tangan | 10 dari 18 | **16 dari 18** |
| Selisih ayunan dengan suara terkeras (median) | 58 md | **18 md** |
| Waktu pemeran tampak beku | 0,9% | **0,1%** |

Pembandingnya waktu per huruf dari ElevenLabs forced alignment, diukur di frame 30 fps. Angka ini mengukur ketepatan, bukan kelucuan.

![Bentuk mulut](bentuk_mulut.png)
