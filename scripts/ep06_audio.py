"""Procedural soundtrack for Ep6 "What do your words build?" (24s, 48kHz stereo WAV).
Synced to the beat grid in engine/ep06_words_build.html. 100% synthesized, no samples."""
import sys, wave
import numpy as np

SR = 48000
DUR = 24.0
T0, BEAT, N = 1.2, 1.5, 8
n = int(SR * DUR)
t = np.arange(n) / SR
L = np.zeros(n); R = np.zeros(n)


def env(t0, a, d, length=None):
    """attack a, exponential decay d, starting t0."""
    x = t - t0
    e = np.where(x < 0, 0, np.where(x < a, x / max(a, 1e-4), np.exp(-(x - a) / d)))
    return e


def win(t0, t1, fade):
    return np.clip((t - t0) / fade, 0, 1) * np.clip((t1 - t) / fade, 0, 1)


def add(sig, pan=0.0, g=1.0):
    global L, R
    L += sig * g * (1 - pan) * 0.5 * 2 ** 0.5
    R += sig * g * (1 + pan) * 0.5 * 2 ** 0.5


def onepole(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def pad(freqs, t0, t1, fade, g):
    w = win(t0, t1, fade)
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.12):
            ph = 2 * np.pi * (f + det) * t
            s += np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    s *= (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t))
    add(s * w / len(freqs), 0, g)


def pluck(f, t0, g, d=0.5, pan=0.0, bright=1.0):
    x = t - t0
    e = env(t0, 0.004, d)
    s = np.sin(2 * np.pi * f * x) + bright * 0.35 * np.sin(4 * np.pi * f * x) * np.exp(-np.clip(x, 0, None) * 6)
    add(s * e, pan, g)


def thump(t0, g):
    x = np.clip(t - t0, 0, None)
    f = 48 + 60 * np.exp(-x * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t0, 0.003, 0.16)
    add(s, 0, g)


# pads: dark drone -> warm reveal -> tension -> resolve
pad([55, 110, 164.81, 261.63], 0.0, 13.6, 0.8, 0.10)
pad([87.31, 130.81, 220.0, 329.63], 15.2, 18.6, 0.6, 0.10)
pad([55, 110, 164.81, 261.63], 18.2, 19.9, 0.4, 0.06)
pad([65.41, 98.0, 164.81, 293.66, 392.0], 19.7, 24.0, 0.5, 0.10)

topf = [440, 523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1318.5]
botf = [220, 196, 174.61, 164.81, 146.83, 130.81, 123.47, 110]
for k in range(N):
    b = T0 + k * BEAT
    thump(b + 0.24, 0.55)
    pluck(topf[k], b + 0.6, 0.20, 0.7, pan=-0.25)
    pluck(botf[k], b + 0.6, 0.16, 0.35, pan=0.25, bright=0.1)
    # soft footstep ticks
    for dt in (0.76 * BEAT, 0.96 * BEAT):
        add(np.random.default_rng(k).standard_normal(n) * env(b + dt, 0.001, 0.02), 0, 0.03)

# riser into the zoom-out
rng = np.random.default_rng(7)
noise = onepole(rng.standard_normal(n), 2500)
add(noise * win(13.2, 15.5, 1.8) ** 2, 0, 0.12)
# gold chimes as each block lights up
chime = [880, 1046.5, 1174.66, 1318.5, 1567.98, 1760, 2093, 2349.3]
for i, f in enumerate(chime):
    pluck(f, 15.4 + i * 0.18, 0.08, 1.2, pan=-0.6 + i * 0.15)
thump(15.4, 0.6)
# punchline: gold step + resolve
thump(19.84, 0.7)
pluck(523.25, 20.2, 0.16, 0.9, pan=0.2)
for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
    pluck(f, 20.75 + i * 0.12, 0.13, 1.6, pan=-0.3 + i * 0.2)

mix = np.stack([L, R], 1)
mix *= np.clip(t / 0.35, 0, 1)[:, None] * np.clip((DUR - t) / 0.5, 0, 1)[:, None]
mix /= np.abs(mix).max() / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else 'ep06_audio.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', out)
