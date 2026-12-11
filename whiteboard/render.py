"""Render film whiteboard B9 -> MP4 1080x1920 (gambar + narasi + musik + efek + caption tertanam).

  python3 whiteboard/render.py                 # render penuh
  python3 whiteboard/render.py --lembar 1.0    # lembar kontak (1 frame tiap 1 detik), tanpa video
  python3 whiteboard/render.py --frame 12.3    # satu frame PNG

Keluaran: folder `keluaran` di naskah, bawaan output/whiteboard/ (video, strokes.json, captions.srt, sfx.json, lembar kontak)
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import cairo  # noqa: E402

import lagu  # noqa: E402
import proyek  # noqa: E402
from pena import LH, LW, SKALA, Watermark  # noqa: E402

AUDIO = REPO / "output" / "whiteboard" / "audio" / "audio"  # musik & SFX, dipakai bersama semua video
SR = 44100
OUT = BUILD = None  # diisi muat() dari naskah (proyek.keluaran)


def muat(naskah_path=None):
    global OUT, BUILD
    naskah = proyek.baca(naskah_path)
    OUT = proyek.keluaran(naskah)
    BUILD = OUT / "build"
    tl = json.loads((BUILD / "timeline.json").read_text())
    A = proyek.adegan(naskah)
    F = A.bangun(tl, naskah["fps"], naskah.get("pena"))
    F.caption = A.buat_caption(tl, F.durasi)
    if naskah.get("watermark"):
        F.wm = Watermark(**naskah["watermark"]).siapkan()
    return naskah, tl, F


def ke_array(surface):
    W, H = surface.get_width(), surface.get_height()
    buf = np.frombuffer(surface.get_data(), np.uint8).reshape(H, surface.get_stride() // 4, 4)[:, :W, :3]
    return buf[:, :, ::-1]  # BGRx -> RGB


def simpan_png(F, t, path):
    F.frame(t).write_to_png(str(path))


def lembar(F, langkah, path, kolom=8, skala=0.25):
    from PIL import Image, ImageDraw
    ts = np.arange(0, F.durasi, langkah)
    w, h = int(LW * SKALA * skala), int(LH * SKALA * skala)
    baris = int(np.ceil(len(ts) / kolom))
    img = Image.new("RGB", (kolom * w, baris * (h + 18)), (200, 200, 200))
    d = ImageDraw.Draw(img)
    for i, t in enumerate(ts):
        fr = Image.fromarray(ke_array(F.frame(float(t)))).resize((w, h), Image.LANCZOS)
        x, y = (i % kolom) * w, (i // kolom) * (h + 18)
        img.paste(fr, (x, y))
        d.text((x + 4, y + h + 2), f"{t:.2f}s", fill=(0, 0, 0))
    img.save(path, quality=88)


# ------------------------------------------------------------------ audio

def baca(path, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


def halus(x, detik):
    n = max(1, int(detik * SR / 100))
    k = np.ones(n) / n
    lo = x[::100]
    lo = np.convolve(lo, k, mode="same")
    return np.interp(np.arange(len(x)), np.arange(len(lo)) * 100, lo)


# rantai "suara nendang": buang dengung rendah, kurangi boomy, tambah presence, kompresi rapat
OLAH_SUARA = ("highpass=f=85,equalizer=f=260:t=q:w=1.0:g=-2.5,equalizer=f=3400:t=q:w=1.2:g=3.5,"
              "equalizer=f=9000:t=q:w=1.0:g=1.5,acompressor=threshold=0.079:ratio=3.5:attack=4:release=70:makeup=1.6")


def olah_suara(x):
    pr = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                         "-af", OLAH_SUARA, "-f", "f64le", "-ar", str(SR), "-ac", "1", "-"],
                        input=x.astype(np.float64).tobytes(), check=True, capture_output=True)
    y = np.frombuffer(pr.stdout, np.float64)
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]


def campur(F, naskah, tl):
    total = int(F.durasi * SR)
    narr = baca(BUILD / "narasi.wav")[:total]
    if naskah["narator"].get("olah_suara"):
        narr = olah_suara(narr)
    narr = np.pad(narr, (0, total - len(narr)))
    # selubung suara (buat ducking musik)
    env = np.abs(narr)
    aktif = halus((halus(env, 0.05) > 0.01).astype(float), 0.35)
    aktif = np.clip(aktif * 1.6, 0, 1)
    L = lagu.pilih(naskah)  # lagu dari katalog rotasi (whiteboard/musik.json)
    musik = baca(L["file"], ch=2)
    off = int(L["mulai_detik"] * SR)
    musik = musik[off:off + total]
    if len(musik) < total:
        raise SystemExit(f"Lagu {L['judul']} cuma {(len(musik) + off) / SR:.1f} s (mulai {L['mulai_detik']} s), "
                         f"video {F.durasi:.1f} s: pilih lagu yang lebih panjang di naskah musik.lagu")
    if L["gain_db"]:
        musik = musik * 10 ** (L["gain_db"] / 20)
    vol = naskah["musik"].get("vol_bawah_suara", 0.13) * aktif + naskah["musik"].get("vol_jeda", 0.24) * (1 - aktif)
    fin = np.clip(np.arange(total) / (0.5 * SR), 0, 1)
    fout = np.clip((total - np.arange(total)) / (2.2 * SR), 0, 1)
    musik = musik * (vol * fin * fout)[:, None]
    sfx = np.zeros(total)
    log = []
    for t, nama, v in sorted(F.sfx):
        x = baca(AUDIO / "kenney-interface" / f"{nama}.ogg")
        i = int(t * SR)
        n = min(len(x), total - i)
        if n > 0:
            sfx[i:i + n] += x[:n] * v
        log.append(dict(t=round(t, 3), sfx=nama, vol=v))
    mono = narr + sfx
    mix = musik + mono[:, None]
    return mix, log


def tulis_wav(path, x):
    import wave
    y = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(y.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def loudnorm(src, dst, target=-14.0, batas=0.74):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af",
                        f"loudnorm=I={target}:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
          f"linear=true:print_format=summary,alimiter=limit={batas:.4f}:attack=1:release=40:level=false")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), str(dst)], check=True)


def true_peak(path):
    """True peak (dBTP) audio di file jadi (sesudah encode AAC), dari ebur128."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r[r.rindex("Peak:"):].split()[1])


# ------------------------------------------------------------------ srt & ledger

def srt(F, path):
    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows = [f"{i + 1}\n{ts(c.t0)} --> {ts(c.t1)}\n{c.teks}\n" for i, c in enumerate(F.caption)]
    path.write_text("\n".join(rows), encoding="utf-8")


def ledger(F, path):
    rows = F.ledger()
    ketik = [dict(scene=kv.nama, gid=k.gid, t=k.t, kind="typed_glyph") for kv in F.kanvas for k in kv.ketikan]
    seret = [dict(scene=kv.nama, owner=op.gid, approach=op.t_dekat, select=op.t_pilih, move=[op.t_gerak0, op.t_gerak1],
                  release=op.t_lepas, delta=op.delta, reason=op.alasan, source_bounds=kv.bbox_gid(op.gid),
                  destination_bounds=[a + b for a, b in zip(kv.bbox_gid(op.gid), list(op.delta) * 2)])
             for kv in F.kanvas for op in kv.seret]
    rencana = [dict(scene=kv.nama, start=kv.t0, end=kv.t1, objects=kv.catatan) for kv in F.kanvas]
    path.write_text(json.dumps(dict(strokes=rows, typed=ketik, drags=seret, canvases=rencana), ensure_ascii=False,
                               indent=1))


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lembar", type=float)
    ap.add_argument("--frame", type=float, nargs="*")
    ap.add_argument("--dari", type=float, default=0.0)
    ap.add_argument("--sampai", type=float)
    ap.add_argument("--nama")
    ap.add_argument("--naskah", help="file naskah (bawaan whiteboard/naskah.json atau $B9_NASKAH)")
    args = ap.parse_args()
    proyek.pakai(args.naskah)
    naskah, tl, F = muat()
    OUT.mkdir(parents=True, exist_ok=True)
    rev = OUT / "review"
    rev.mkdir(exist_ok=True)
    if args.lembar:
        p = rev / f"lembar_{args.lembar:g}s.jpg"
        lembar(F, args.lembar, p)
        print(p)
        return
    if args.frame:
        for t in args.frame:
            p = rev / f"frame_{t:06.2f}.png"
            simpan_png(F, t, p)
            print(p)
        return
    L = lagu.pilih(naskah)  # cek lagu dulu, sebelum render lama
    if L["durasi"] and L["durasi"] - L["mulai_detik"] < F.durasi:
        raise SystemExit(f"Lagu {L['judul']} ({L['durasi']} s, mulai {L['mulai_detik']} s) lebih pendek dari video "
                         f"{F.durasi:.1f} s: ganti musik.lagu di naskah (lihat python3 whiteboard/seri.py)")
    ledger(F, OUT / "strokes.json")
    srt(F, OUT / "captions-id.srt")
    fps = F.fps
    t0, t1 = args.dari, args.sampai or F.durasi
    n = int(round((t1 - t0) * fps))
    W, H = int(LW * SKALA), int(LH * SKALA)
    video_tmp = BUILD / "video_tanpa_suara.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-tune", "animation", str(video_tmp)], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mulai = time.time()
    for i in range(n):
        t = t0 + i / fps
        F.frame(t, s)
        enc.stdin.write(bytes(s.get_data()))
        if i % 150 == 0:
            print(f"  frame {i}/{n}  ({time.time() - mulai:.0f}s)", flush=True)
    enc.stdin.close()
    enc.wait()
    mix, log = campur(F, naskah, tl)
    a = int(t0 * SR)
    tulis_wav(BUILD / "mix.wav", mix[a:a + int((t1 - t0) * SR)])
    (OUT / "sfx.json").write_text(json.dumps(log, indent=1))
    out = OUT / f"{args.nama or proyek.nama_video(naskah)}.mp4"
    # AAC bisa melewati batas limiter (transien tajam, plosif VO): ukur true peak file jadi; kalau > -2 dBTP,
    # turunkan batas limiter sebesar kelebihannya (+0.2 dB) lalu encode ulang (maks 3 kali)
    batas = 0.74
    for _ in range(4):
        loudnorm(BUILD / "mix.wav", BUILD / "mix_norm.wav", batas=batas)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video_tmp), "-i", str(BUILD / "mix_norm.wav"),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{t1 - t0:.3f}", "-movflags",
                        "+faststart", str(out)],
                       check=True)
        tp = true_peak(out)
        if tp <= -2.0:
            break
        batas *= 10 ** (-(tp + 2.0 + 0.2) / 20)
        print(f"  true peak {tp:+.1f} dBTP > -2: batas limiter jadi {batas:.3f}, encode ulang", flush=True)
    kredit = lagu.tulis_kredit(naskah, OUT)
    print(out, f"{time.time() - mulai:.0f}s", f"(lagu: {L['judul']}; kredit di {kredit.name})")


if __name__ == "__main__":
    main()
