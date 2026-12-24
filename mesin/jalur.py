"""Empat jalur audio yang aman + risikonya. Dipakai oleh cek, render, dan paket."""

JALUR = {
    "pakai_audio": {
        "judul": "Tombol 'Gunakan audio' di Facebook/Instagram/YouTube Shorts",
        "video": "TANPA SUARA. Sound dipasang di aplikasi saat upload, sehingga tercatat resmi di halaman sound itu.",
        "wajib": ["judul_sound"],
        "risiko": "SEDANG. Sound bisa hilang/di-mute kalau pemiliknya menghapus atau membatasi; akun bisnis/Page sering tidak "
                  "mendapat semua lagu; video bisa tidak menghasilkan uang; sound yang diunggah orang lain bisa saja bukan milik pengunggahnya.",
    },
    "musik_platform": {
        "judul": "Musik dari library resmi platform",
        "video": "Berisi dialog + efek suara kita. Musiknya ditambahkan di aplikasi (volume 10-15%).",
        "wajib": ["judul_sound"],
        "risiko": "RENDAH di platform asalnya. Lisensi TIDAK ikut pindah: musik library Facebook tidak otomatis boleh di YouTube. "
                  "Lagu populer bisa membatasi monetisasi atau diblokir di negara tertentu.",
    },
    "rekam_ulang": {
        "judul": "Rekam sendiri / TTS: dialog orisinal atau parodi yang diubah",
        "video": "Lengkap dengan suara. Siap upload di semua platform.",
        "wajib": ["asal_naskah"],
        "risiko": "RENDAH kalau dialognya orisinal; tidak ada rekaman orang yang bisa dicocokkan sistem. SEDANG kalau kalimatnya dijiplak "
                  "persis: naskah juga punya hak cipta dan pemiliknya bisa melapor manual. Jangan meniru suara orang terkenal.",
    },
    "bebas_lisensi": {
        "judul": "Sound bebas lisensi / berlisensi dengan bukti",
        "video": "Lengkap dengan suara. Siap upload di semua platform.",
        "wajib": ["file", "sumber", "lisensi"],
        "risiko": "RENDAH, tapi klaim salah tetap bisa terjadi (ada orang mendaftarkan sound gratis ke Content ID). Simpan bukti lisensi untuk banding. "
                  "Hindari lisensi NC (non-komersial) kalau video dimonetisasi.",
    },
}


def periksa(audio):
    """Kembalikan daftar masalah; kosong = lolos."""
    j = audio.get("jalur")
    if j not in JALUR:
        return [f"audio.jalur '{j}' tidak dikenal. Pilih: {', '.join(JALUR)}"]
    m = [f"jalur {j}: isi audio.{k} dulu" for k in JALUR[j]["wajib"] if not str(audio.get(k, "")).strip()]
    asal = str(audio.get("asal_naskah", "")).lower()
    if j == "rekam_ulang" and asal and not asal.startswith(("orisinal", "parodi:")):
        m.append("audio.asal_naskah harus 'orisinal' atau 'parodi: <apa yang diubah dari sumbernya>'")
    if j == "rekam_ulang" and asal.startswith("parodi:") and len(asal) < 20:
        m.append("audio.asal_naskah: jelaskan apa yang diubah (minimal ganti situasi DAN punchline, jangan salin kalimatnya)")
    if j == "bebas_lisensi" and "nc" in str(audio.get("lisensi", "")).lower().replace("-", " ").split():
        m.append("lisensi NC (non-komersial) tidak boleh dipakai untuk video yang dimonetisasi")
    return m
