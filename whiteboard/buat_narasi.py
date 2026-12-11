"""Narasi whiteboard: TTS per bagian lewat engine/narasi.py (cache sama dengan engine utama),
lalu disambung jadi satu trek + garis waktu kata global.

  python3 whiteboard/buat_narasi.py            # buat / pakai cache
  python3 whiteboard/buat_narasi.py --cek      # cuma cek cache, tidak memakai kredit
  python3 whiteboard/buat_narasi.py --atur-jeda   # hitung jeda di akhir tiap papan supaya pena sempat selesai

Hasil: <keluaran>/build/narasi.wav + <keluaran>/build/timeline.json (keluaran dari naskah, bawaan output/whiteboard).
Video lain: tambah --naskah whiteboard/naskah_xxx.json (lihat proyek.py).

narator.file + narator.waktu_kata: pakai rekaman voice-over jadi (mis. buatan sendiri di ElevenLabs) dan waktu
kata hasil speech-to-text; rekaman dipotong per bagian di tengah celah antar kalimat. Isi naskah harus sama
dengan yang diucapkan. narator.rapat = null membiarkan jeda di dalam kalimat (helaan napas dll.) utuh.

narator.satu_take = true: seluruh naskah dibacakan dalam SATU permintaan (energi & alur konsisten antar
kalimat), lalu dipotong per bagian memakai waktu per huruf. narator.tempo > 1 mempercepat tanpa ubah nada.
"""
import argparse
import difflib
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "engine"))
import narasi as N  # noqa: E402
import proyek  # noqa: E402


def tulis_wav(path, x, sr=N.SR):
    y = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def potong_take(naskah, cfg, cek, log=print):
    """Satu tarikan untuk seluruh naskah -> list per bagian: dict(teks, x, waktu) (waktu relatif potongan)."""
    teks_bag = [N.pisah_sorot(b["narasi"])[0] for b in naskah["bagian"]]
    full = " ".join(teks_bag)
    take = int(naskah["narator"].get("take", 1))
    N.CACHE.mkdir(parents=True, exist_ok=True)
    key = N._kunci_cache(full, cfg, take)
    audio, meta = N.CACHE / f"{key}.mp3", N.CACHE / f"{key}.json"
    if not (audio.exists() and meta.exists()):
        if cek:
            raise N.NarasiError(f"narasi satu tarikan belum dibuat (cache {key} tidak ada).")
        mp3, waktu, biaya = N.tts_elevenlabs(full, cfg, seed=7 + 1000 * (take - 1))
        audio.write_bytes(mp3)
        meta.write_text(json.dumps(dict(teks=full, suara=cfg["suara"], voice_id=N.voice_id(cfg["suara"]),
                                        model=cfg["model"], kecepatan=cfg["kecepatan"], biaya=biaya,
                                        huruf=[[round(a, 3), round(b, 3)] for a, b in waktu]),
                                   ensure_ascii=False, indent=0))
        log(f"  narasi satu tarikan baru ({cfg['suara']}, {biaya} kredit)")
    waktu = [tuple(w) for w in json.loads(meta.read_text())["huruf"]]
    return _potong(full, teks_bag, N.baca_audio(audio), waktu, N.topeng_tag(full), audio)


def _waktu_dari_kata(full, kata):
    """Waktu per huruf untuk `full` dari waktu per kata (hasil speech-to-text). Kata naskah dicocokkan
    berurutan dengan kata yang terdengar; ejaan beda (nggak/enggak) tetap dipasangkan satu-satu."""
    norm = lambda s: re.sub(r"[^0-9a-z-]", "", s.lower())  # noqa: E731
    tok = [(m.start(), m.end()) for m in re.finditer(r"\S+", full)]
    kw, ks = [norm(full[a:b]) for a, b in tok], [norm(k[0]) for k in kata]
    pas = [None] * len(tok)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, kw, ks, autojunk=False).get_opcodes():
        if op in ("equal", "replace") and i1 - i0 == j1 - j0:
            for d in range(i1 - i0):
                pas[i0 + d] = (kata[j0 + d][1], kata[j0 + d][2])
    hilang = [full[a:b] for (a, b), p in zip(tok, pas) if p is None]
    if hilang:
        raise N.NarasiError(f"kata naskah tidak ketemu di rekaman: {hilang[:8]} (cek ulang teks naskah)")
    waktu = [None] * len(full)
    for (a, b), (t0, t1) in zip(tok, pas):
        huruf = [i for i in range(a, b) if full[i].isalnum()] or list(range(a, b))
        for k, i in enumerate(huruf):
            waktu[i] = (t0 + (t1 - t0) * k / len(huruf), t0 + (t1 - t0) * (k + 1) / len(huruf))
        for i in range(a, b):
            if waktu[i] is None:  # tanda baca: menempel di ujung kata
                waktu[i] = (t1, t1)
    for n, (a, b) in enumerate(tok[:-1]):  # spasi: celah antar kata
        for i in range(b, tok[n + 1][0]):
            waktu[i] = (pas[n][1], pas[n + 1][0])
    return waktu


def potong_file(naskah, log=print):
    """Rekaman voice-over jadi (narator.file) + waktu kata (narator.waktu_kata) -> list per bagian seperti
    potong_take. Tag emosi di naskah dibuang (sudah dibawakan di rekamannya)."""
    nr = naskah["narator"]
    audio = REPO / nr["file"]
    for p in (audio, REPO / nr["waktu_kata"]):
        if not p.exists():
            raise N.NarasiError(f"file VO belum ada: {p.relative_to(REPO)} (rekam dulu, taruh di whiteboard/vo/, "
                                f"lalu bikin waktu kata pakai speech-to-text); TTS tidak dipakai")
    wk = json.loads((REPO / nr["waktu_kata"]).read_text())
    kata = wk["kata"]
    peristiwa = [(float(e[1]), float(e[2])) for e in wk.get("peristiwa", [])]  # tawa, helaan napas, dll.
    teks_bag = [N.buang_tag(N.pisah_sorot(b["narasi"])[0])[0] for b in naskah["bagian"]]
    full = " ".join(teks_bag)
    log(f"  narasi dari file {nr['file']}")
    return _potong(full, teks_bag, N.baca_audio(audio), _waktu_dari_kata(full, kata), [False] * len(full), audio,
                   peristiwa)


def _titik_sepi(x, a, b, win=0.02):
    """Tengah jendela 20 ms paling sepi di antara detik a dan b."""
    n, i0, i1 = int(win * N.SR), int(a * N.SR), int(b * N.SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), "valid")
    return (i0 + int(np.argmin(e)) + n // 2) / N.SR


def _potong(full, teks_bag, x, waktu, tg, audio, peristiwa=()):
    rentang, off = [], 0
    for t in teks_bag:
        idx = [i for i in range(off, off + len(t)) if not tg[i] and full[i].isalnum()]
        rentang.append((off, off + len(t), waktu[idx[0]][0], max(waktu[i][1] for i in idx)))
        off += len(t) + 1
    # titik potong: tengah celah antara huruf terakhir bagian ini dan huruf pertama bagian berikutnya
    potong = [0.0] + [(rentang[i][3] + rentang[i + 1][2]) / 2 for i in range(len(rentang) - 1)] + [len(x) / N.SR]
    # kalau di celah itu ada suara non-kata (tawa, helaan napas), tengah celah bisa membelah suaranya:
    # potong di titik paling sepi di celah itu saja
    for i in range(len(rentang) - 1):
        a, b = rentang[i][3], rentang[i + 1][2]
        if any(s < b and e > a for s, e in peristiwa):
            potong[i + 1] = _titik_sepi(x, a + 0.02, b - 0.02)
    f = int(N.SR * 0.005)
    out = []
    for i, (a, b, _, _) in enumerate(rentang):
        c0, c1 = potong[i], potong[i + 1]
        seg = x[int(c0 * N.SR):int(c1 * N.SR)].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        w = [(max(0.0, p - c0), max(0.0, q - c0)) for p, q in waktu[a:b]]
        out.append(dict(teks=full[a:b], x=seg, waktu=w, audio=audio))
    return out


def atur_jeda(putaran=4):
    """Jeda antar kalimat dibuat pendek (jeda_antar_bagian); hanya sebelum pergantian papan ditambah seperlunya
    agar pena selesai dan papan jadi terlihat `tahan_papan` detik. Hasil ditulis ke naskah.json (jeda_sesudah)."""
    p = proyek.path_naskah()
    naskah = json.loads(p.read_text())
    bangun = proyek.adegan(naskah).bangun
    for b in naskah["bagian"]:
        b.pop("jeda_sesudah", None)
    p.write_text(json.dumps(naskah, ensure_ascii=False, indent=2) + "\n")
    for _ in range(putaran):
        naskah = json.loads(p.read_text())
        tl = buat(naskah, cek=True, log=lambda *a: None)
        F = bangun(tl, naskah["fps"], naskah.get("pena"))
        base, tahan = float(naskah["jeda_antar_bagian"]), float(naskah.get("tahan_papan", 0.4))
        berubah = False
        for kv in F.kanvas[:-1]:
            selesai = max(g.end for g in kv.goresan)
            ops = [op.t_lepas for op in kv.seret] + [e.t1 for e in kv.edit_teks]
            selesai = max([selesai] + ops)
            kurang = tahan - (kv.t1 - selesai)
            # papan berikutnya mulai di bagian ke-i (bisa di tengah kalimat): jeda masuk sebelum bagian itu
            i = max(j for j, b in enumerate(tl["bagian"]) if b["t0"] <= kv.t1 + 0.05)
            b = naskah["bagian"][i - 1]
            lama = float(b.get("jeda_sesudah", base))
            baru = round(max(base, lama + kurang) / 0.05) * 0.05
            if abs(baru - lama) > 0.02:
                b["jeda_sesudah"] = round(baru, 2)
                berubah = True
        p.write_text(json.dumps(naskah, ensure_ascii=False, indent=2) + "\n")
        if not berubah:
            break
    tl = buat(json.loads(p.read_text()), cek=True)
    for b in json.loads(p.read_text())["bagian"]:
        print(f"  bagian {b['id']}: jeda sesudah {b.get('jeda_sesudah', '-')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cek", action="store_true")
    ap.add_argument("--atur-jeda", action="store_true")
    ap.add_argument("--naskah", help="file naskah (bawaan whiteboard/naskah.json atau $B9_NASKAH)")
    args = ap.parse_args()
    proyek.pakai(args.naskah)
    if args.atur_jeda:
        atur_jeda()
        return
    buat(proyek.baca(), cek=args.cek)


def buat(naskah, cek=False, log=print):
    cfg = dict(N.BAWAAN)
    for k in ("suara", "model", "kecepatan", "rapat"):
        cfg[k] = naskah["narator"].get(k, cfg.get(k))
    jeda = float(naskah["jeda_antar_bagian"])
    lead = 0.35  # papan kosong sebentar sebelum suara pertama
    BUILD = proyek.keluaran(naskah) / "build"
    BUILD.mkdir(parents=True, exist_ok=True)
    potong, bagian, t = [np.zeros(int(lead * N.SR))], [], lead
    if naskah["narator"].get("file"):
        take1 = potong_file(naskah, log)
    elif naskah["narator"].get("satu_take"):
        take1 = potong_take(naskah, cfg, cek, log)
    else:
        take1 = None
    tempo = float(naskah["narator"].get("tempo", 1.0))
    for i, b in enumerate(naskah["bagian"]):
        if take1:
            p = take1[i]
            xs, w = p["x"], p["waktu"]
            if cfg["rapat"]:  # rapat = null: jeda di dalam kalimat dibiarkan apa adanya
                xs, w = N.rapatkan(xs, w, cfg["rapat"])
            xs, w = N.ubah_tempo(xs, w, tempo)
            kt = N.kata_kata(p["teks"], w, [False] * len(p["teks"]))
            n = dict(teks=N.buang_tag(p["teks"])[0], x=xs, kata=kt, durasi=len(xs) / N.SR, audio=p["audio"])
        else:
            n = N.siapkan(b["narasi"], cfg, boleh_buat=not cek, log=log, take=b.get("take", 1))
        kata = [dict(teks=k["teks"], t0=round(t + k["t0"], 3), t1=round(t + k["t1"], 3)) for k in n["kata"]]
        bagian.append(dict(id=b["id"], teks=n["teks"], t0=round(t, 3), t1=round(t + n["durasi"], 3),
                           bicara=[kata[0]["t0"], kata[-1]["t1"]], kata=kata, audio=str(n["audio"].relative_to(REPO))))
        potong.append(n["x"])
        t += n["durasi"]
        if i < len(naskah["bagian"]) - 1:
            j = float(b.get("jeda_sesudah", jeda))
            potong.append(np.zeros(int(j * N.SR)))
            t += j
    ekor = float(naskah.get("ekor", 1.6))  # papan jadi diam sebentar di akhir
    potong.append(np.zeros(int(ekor * N.SR)))
    x = np.concatenate(potong)
    tulis_wav(BUILD / "narasi.wav", x)
    total = len(x) / N.SR
    tl = dict(durasi=round(total, 3), sr=N.SR, bagian=bagian)
    (BUILD / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    for b in bagian:
        log(f"{b['id']}: {b['t0']:6.2f}-{b['t1']:6.2f}  {b['teks']}")
    log(f"total {total:.2f}s")
    return tl


if __name__ == "__main__":
    main()
