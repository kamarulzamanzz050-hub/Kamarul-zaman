"""Efek suara kartun dibuat langsung dari rumus (tanpa file), lalu dicampur jadi satu trek."""
import subprocess
import wave

import numpy as np

SR = 44100


def _t(dur):
    return np.arange(int(SR * dur)) / SR


def _env(n, attack=0.005, decay=None):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    if decay:
        a = a * np.exp(-t / decay)
    return a


def _lowpass(x, k):
    """Low-pass sederhana: rata-rata bergerak (k sampel)."""
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([[0.0], x]))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(len(x) - len(y))])


def _sweep(f0, f1, dur, shape="exp"):
    t = _t(dur)
    if shape == "exp":
        f = f0 * (f1 / f0) ** (t / dur)
    else:
        f = f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _noise(dur, seed):
    return np.random.default_rng(seed).uniform(-1, 1, int(SR * dur))


def pop():
    x = _sweep(320, 1100, 0.07)
    return 0.6 * x * _env(len(x), 0.002, 0.03)


def plak():
    n = _noise(0.16, 1)
    n = _lowpass(n, 3) * _env(len(n), 0.001, 0.035)
    thump = np.sin(2 * np.pi * 95 * _t(0.16)) * _env(len(n), 0.001, 0.05)
    return 0.95 * np.tanh(1.8 * (n + thump))


def bonk():
    x = _sweep(520, 180, 0.22)
    return 0.7 * x * _env(len(x), 0.001, 0.07)


def whoosh(dur=0.45):
    n = _noise(dur, 2)
    t = _t(dur)
    shape = np.sin(np.pi * t / dur) ** 2
    lo = _lowpass(n, 18)
    hi = _lowpass(n, 4) - lo
    return 0.9 * (lo * (1 - t / dur) + hi * (t / dur)) * shape


def ding():
    t = _t(1.0)
    x = np.sin(2 * np.pi * 1320 * t) + 0.35 * np.sin(2 * np.pi * 2640 * t) + 0.15 * np.sin(2 * np.pi * 3960 * t)
    return 0.32 * x * _env(len(t), 0.002, 0.25)


def ting():
    a = np.sin(2 * np.pi * 2093 * _t(0.25)) * _env(int(SR * 0.25), 0.001, 0.06)
    b = np.sin(2 * np.pi * 2637 * _t(0.35)) * _env(int(SR * 0.35), 0.001, 0.09)
    out = np.zeros(int(SR * 0.45))
    out[:len(a)] += a
    out[int(SR * 0.08):int(SR * 0.08) + len(b)] += b
    return 0.28 * out


def boing():
    t = _t(0.6)
    f = 180 + 160 * (1 - np.exp(-t * 9)) + 35 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 3)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return 0.55 * x * _env(len(t), 0.003, 0.22)


def alarm(dur=1.6):
    t = _t(dur)
    sq = np.sign(np.sin(2 * np.pi * 980 * t)) * 0.6 + np.sin(2 * np.pi * 1960 * t) * 0.4
    gate = ((t * 1000) % 110) < 65
    return 0.22 * _lowpass(sq, 2) * gate


def gemuruh(dur=1.2):
    n = _lowpass(_noise(dur, 3), 60)
    n /= np.abs(n).max() + 1e-9
    t = _t(dur)
    return 0.6 * n * np.sin(np.pi * t / dur) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))


def cuit():
    out = np.zeros(int(SR * 0.9))
    for i, st in enumerate([0.0, 0.22, 0.45, 0.62]):
        s = _sweep(2400 + 300 * (i % 2), 3600, 0.09)
        s = s * _env(len(s), 0.002, 0.04)
        k = int(SR * st)
        out[k:k + len(s)] += s
    return 0.25 * out


def gedebuk():
    t = _t(0.3)
    x = np.sin(2 * np.pi * 70 * t) * _env(len(t), 0.001, 0.08)
    n = _lowpass(_noise(0.3, 4), 12) * _env(len(t), 0.001, 0.04)
    return 0.9 * np.tanh(2 * (x + 1.5 * n))


def tik():
    x = _noise(0.02, 5) * _env(int(SR * 0.02), 0.0005, 0.004)
    return 0.5 * x


def jreng():
    """Aksen dramatis: akord rendah + desis."""
    t = _t(1.4)
    x = sum(np.sin(2 * np.pi * f * t) for f in (110, 138.6, 164.8, 220)) / 4
    x = np.tanh(2.2 * x) * _env(len(t), 0.004, 0.45)
    return 0.6 * (x + 0.15 * _lowpass(_noise(1.4, 6), 3) * _env(len(t), 0.002, 0.08))


SFX = {"pop": pop, "plak": plak, "bonk": bonk, "whoosh": whoosh, "ding": ding, "ting": ting, "boing": boing,
       "alarm": alarm, "gemuruh": gemuruh, "cuit": cuit, "gedebuk": gedebuk, "tik": tik, "jreng": jreng}
DUR_SFX = {"whoosh", "alarm", "gemuruh"}  # boleh diberi durasi


def buat_sfx(nama, durasi=None):
    f = SFX[nama]
    return f(durasi) if (durasi and nama in DUR_SFX) else f()


def baca_musik(path, total_s):
    """Decode file musik (mp3/wav/...) pakai ffmpeg jadi mono float32, diulang/dipotong sepanjang video."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    n = int(SR * total_s)
    if len(x) == 0:
        return np.zeros(n)
    reps = int(np.ceil(n / len(x)))
    x = np.tile(x, reps)[:n]
    fade = min(n, int(SR * 1.5))
    x[-fade:] *= np.linspace(1, 0, fade)
    return x


def campur(peristiwa, total_s, musik=None, vol_musik=0.22):
    """peristiwa: list (waktu_detik, nama_sfx, volume, durasi). Hasil: array float mono."""
    n = int(SR * total_s) + SR
    track = np.zeros(n)
    for t, nama, vol, dur in peristiwa:
        x = buat_sfx(nama, dur) * vol
        k = int(t * SR)
        if k >= n:
            continue
        m = min(len(x), n - k)
        track[k:k + m] += x[:m]
    if musik is not None:
        mus = baca_musik(musik, total_s)
        # musik mengecil saat ada efek suara (ducking sederhana)
        env = _lowpass(np.abs(track[:len(mus)]), 2000)
        duck = 1 - 0.6 * np.clip(env * 4, 0, 1)
        track[:len(mus)] += mus * vol_musik * duck
    track = np.tanh(track * 1.1) * 0.92
    return track[:int(SR * total_s)]


def simpan_wav(track, path):
    pcm = (np.clip(track, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
