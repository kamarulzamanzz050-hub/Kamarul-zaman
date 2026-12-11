"""Narasi whiteboard: TTS per bagian lewat engine/narasi.py (cache sama dengan engine utama),
lalu disambung jadi satu trek + garis waktu kata global.

  python3 whiteboard/buat_narasi.py            # buat / pakai cache
  python3 whiteboard/buat_narasi.py --cek      # cuma cek cache, tidak memakai kredit

Hasil: output/whiteboard/build/narasi.wav  +  output/whiteboard/build/timeline.json
"""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "engine"))
import narasi as N  # noqa: E402

BUILD = REPO / "output" / "whiteboard" / "build"


def tulis_wav(path, x, sr=N.SR):
    y = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cek", action="store_true")
    args = ap.parse_args()
    naskah = json.loads((HERE / "naskah.json").read_text())
    cfg = dict(N.BAWAAN)
    for k in ("suara", "model", "kecepatan", "rapat"):
        cfg[k] = naskah["narator"][k]
    jeda = float(naskah["jeda_antar_bagian"])
    lead = 0.35  # papan kosong sebentar sebelum suara pertama
    BUILD.mkdir(parents=True, exist_ok=True)
    potong, bagian, t = [np.zeros(int(lead * N.SR))], [], lead
    for i, b in enumerate(naskah["bagian"]):
        n = N.siapkan(b["narasi"], cfg, boleh_buat=not args.cek, take=b.get("take", 1))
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
    (BUILD / "timeline.json").write_text(json.dumps(dict(durasi=round(total, 3), sr=N.SR, bagian=bagian),
                                                    ensure_ascii=False, indent=1))
    for b in bagian:
        print(f"{b['id']}: {b['t0']:6.2f}-{b['t1']:6.2f}  {b['teks']}")
    print(f"total {total:.2f}s")


if __name__ == "__main__":
    main()
