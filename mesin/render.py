"""Render paralel -> MP4 siap upload, storyboard, caption, panduan upload."""
import json
import os
import re
import subprocess
from multiprocessing import get_context
from pathlib import Path

import skia

from . import FPS, H, W
from .adegan import AKAR, Episode
from .jalur import JALUR
from .mutu import _titik
from .rig import GARIS, isi
from .suara import campur
from .teks import font, tulis

X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def _potong(a):
    eid, i0, i1, f, sk = a
    ep = Episode(eid); w, h = int(W * sk), int(H * sk)
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-threads", "1", *X264, str(f)], stdin=subprocess.PIPE)
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)); c = s.getCanvas(); c.scale(sk, sk)
    for i in range(i0, i1):
        c.clear(0xFF000000); ep.lukis(c, i / FPS); p.stdin.write(s.makeImageSnapshot().tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg gagal")
    return f


def render(eid, cepat=False):
    ep = Episode(eid); out = AKAR / "keluaran" / eid; out.mkdir(parents=True, exist_ok=True)
    sk = .5 if cepat else 1.0; n = max(1, os.cpu_count() or 1)
    batas = [ep.jml * i // n for i in range(n + 1)]
    kerja = [(eid, a, b, out / f"_{i}.mp4", sk) for i, (a, b) in enumerate(zip(batas, batas[1:])) if b > a]
    with get_context("spawn").Pool(n) as p:
        bagian = p.map(_potong, kerja)
    daftar = out / "_daftar.txt"; daftar.write_text("".join(f"file '{f.name}'\n" for f in bagian)); bisu = out / "_bisu.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(daftar), "-c", "copy", str(bisu)], check=True)
    for f in out.glob(f"{eid}_*.mp4"):
        f.unlink()
    j = ep.n["audio"]["jalur"]; tag = "CEPAT" if cepat else "UPLOAD"; hasil = []
    gabung = lambda a, f, dur: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(bisu), *a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{dur:.3f}", "-movflags", "+faststart", str(f)], check=True)
    if j == "pakai_audio":
        f = out / f"{eid}_{tag}_TANPA_SUARA.mp4"; gabung(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"], f, ep.durasi); hasil.append(f)
        ref = AKAR / "referensi" / f"{eid}.wav"
        if ref.exists():
            f = out / f"{eid}_PRATINJAU_JANGAN_UPLOAD.mp4"; gabung(["-i", str(ref), "-af", "apad"], f, ep.durasi); hasil.append(f)
    else:
        a = campur(ep, out / "campuran.wav"); f = out / f"{eid}_{tag}.mp4"; gabung(["-i", str(a)], f, ep.durasi); hasil.append(f)
    for f in [*bagian, daftar, bisu]:
        Path(f).unlink()
    paket(ep)
    return hasil


def storyboard(eid, kolom=5):
    ep = Episode(eid); t = {0.0}
    for a, b, *_ in ep.frasa:
        t.add(round((max(0, a) + b) / 2, 2))
    for s in ep.shot:
        t.add(round(min(max(0, s["_t"]) + .3, ep.durasi - .35), 2)); t |= {round(a["_t"] + .3, 2) for a in s["aksi"] if a["_t"] + .3 < ep.durasi}
    t.add(round(ep.durasi - .4, 2)); w = []
    for x in sorted(t):
        if x < ep.durasi - .31 and (not w or x - w[-1] > .3):
            w.append(x)
    sk, lb, tg = .3, int(W * .3), int(H * .3) + 74; br = -(-len(w) // kolom)
    s = skia.Surface(kolom * (lb + 16) + 16, br * (tg + 10) + 80); c = s.getCanvas(); c.clear(0xFFF4EFE4)
    c.drawString(f"{ep.n['judul']}  |  {ep.durasi:.1f} dtk  |  jalur: {ep.n['audio']['jalur']}", 18, 52, font(36), isi(GARIS))
    for i, x in enumerate(w):
        X, Y = 16 + (i % kolom) * (lb + 16), 76 + (i // kolom) * (tg + 10)
        c.save(); c.translate(X, Y); c.clipRect(skia.Rect.MakeWH(lb, tg - 74)); c.scale(sk, sk); ep.lukis(c, x); c.restore()
        si = next(q for q in range(len(ep.shot) - 1, -1, -1) if ep.shot[q]["_t"] <= x)
        c.drawString(f"{x:.1f}s  shot {si + 1}", X, Y + tg - 44, font(26), isi(GARIS))
        c.drawString(ep.shot[si].get("catatan", "")[:36], X, Y + tg - 18, font(18, 600), isi("#6B5054"))
    f = AKAR / "keluaran" / eid / "storyboard.png"; f.parent.mkdir(parents=True, exist_ok=True); s.makeImageSnapshot().save(str(f), skia.kPNG)
    return f


def lembar(eid, dari="0", n=24, langkah=1 / FPS, siapa=None, kolom=12):
    """Lembar frame berurutan untuk memeriksa gerak (atau mulut, kalau 'siapa' diisi) tanpa memutar video."""
    from .rig import PEMERAN
    ep = Episode(eid); t0 = ep.waktu(float(dari) if re.fullmatch(r"[\d.]+", dari) else dari); lb = 170; tg = lb if siapa else int(lb * H / W)
    s = skia.Surface(kolom * lb, -(-n // kolom) * (tg + 24)); c = s.getCanvas(); c.clear(0xFFFFFFFF)
    for i in range(n):
        t = min(ep.durasi - .01, t0 + i * langkah); X, Y = (i % kolom) * lb, (i // kolom) * (tg + 24); c.save(); c.translate(X, Y); c.clipRect(skia.Rect.MakeWH(lb - 4, tg - 2))
        sh = next(z for z in reversed(ep.shot) if z["_t"] <= t)
        if siapa and siapa in sh.get("aktor", {}):
            x, y, z = _titik(ep, sh, siapa, t, 0, 20); r = PEMERAN[siapa]["kepala"][1] * 1.3 * z; c.translate(lb / 2, tg / 2); c.scale(tg / 2 / r, tg / 2 / r); c.translate(-x, -y); ep.lukis(c, t)
        elif not siapa: c.scale(lb / W, lb / W); ep.lukis(c, t)
        c.restore(); c.drawString(f"{t:.2f}", X + 4, Y + tg + 16, font(18), isi(GARIS))
    f = AKAR / "keluaran" / eid / f"lembar_{siapa or 'gerak'}.png"; f.parent.mkdir(parents=True, exist_ok=True); s.makeImageSnapshot().save(str(f), skia.kPNG); return f


def paket(ep):
    out = AKAR / "keluaran" / ep.id; n, au = ep.n, ep.n["audio"]; j = JALUR[au["jalur"]]
    (out / "caption.txt").write_text(n["caption"].strip() + "\n" + " ".join("#" + h.lstrip("#") for h in n["hashtag"]) + "\n")
    ep.gambar_frame(ep.waktu(n.get("sampul", 0.6))).makeImageSnapshot().save(str(out / "sampul.png"), skia.kPNG)
    L = [f"PANDUAN UPLOAD - {n['judul']}", "", f"Jalur audio : {j['judul']}", f"Isi video   : {j['video']}", f"Risiko      : {j['risiko']}", ""]
    if au["jalur"] == "pakai_audio":
        L += ["1. Buka sound-nya di aplikasi: " + au["judul_sound"] + (f"  ({au['tautan']})" if au.get("tautan") else ""),
              "2. Pastikan ada tombol 'Gunakan audio'. Kalau tidak ada / dibatasi: BERHENTI, pindah ke jalur rekam_ulang.",
              f"3. Tekan 'Gunakan audio', pilih file {ep.id}_UPLOAD_TANPA_SUARA.mp4.",
              f"4. Geser titik mulai sound ke detik {au.get('mulai_detik', 0):g}, supaya kata pertama jatuh di detik {min(d['mulai'] for d in ep.w['dialog'].values()):.2f}.",
              "5. Putar sekali: cocokkan gerak mulut dan subtitle. Volume audio asli video = 0.",
              f"JANGAN upload {ep.id}_PRATINJAU_JANGAN_UPLOAD.mp4: isinya rekaman sound orang, hanya untuk mengecek sinkron."]
    elif au["jalur"] == "musik_platform":
        L += [f"1. Upload {ep.id}_UPLOAD.mp4.", f"2. Tambah musik dari library aplikasi: {au['judul_sound']}. Volume 10-15%, dialog 100%.",
              "3. Ulangi per platform: pilih musik dari library platform itu sendiri, jangan pindahkan video hasil unduhan."]
    else:
        L += [f"1. Upload {ep.id}_UPLOAD.mp4 apa adanya. Tidak perlu tambah sound."]
        if au["jalur"] == "bebas_lisensi":
            L += [f"2. Bukti lisensi: {au['sumber']} - {au['lisensi']}. Simpan halaman/PDF-nya untuk banding."]
        if ep.w.get("sumber") == "tts":
            L += ["2. Suara memakai TTS (buatan AI). Kalau platform menanyakan penggunaan AI saat upload, jawab sesuai kenyataan dan ikuti aturannya saat itu."]
    L += ["", "Caption & hashtag: caption.txt    Sampul: sampul.png", "Catat 24 jam & 72 jam kemudian di docs/hasil_batch.csv."]
    (out / "PANDUAN_UPLOAD.txt").write_text("\n".join(L) + "\n")
