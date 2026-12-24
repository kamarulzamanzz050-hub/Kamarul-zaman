"""Efek suara buatan sendiri (disintesis dari rumus), jadi tidak ada urusan hak cipta."""
import numpy as np

SR = 44100
_r = np.random.default_rng(7)


def _t(d): return np.arange(int(SR * d)) / SR
def _env(t, a=.005, k=8): return np.minimum(1, t / a) * np.exp(-k * t)
def _nada(t, f): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)


def _bising(d, lo, hi):
    n = int(SR * d); X = np.fft.rfft(_r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((np.log(f + 1) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(X, n); return x / np.abs(x).max()


def pop(): t = _t(.12); return _nada(t, 420 + 900 * t / .12) * _env(t, .003, 30)
def boing(): t = _t(.55); return _nada(t, 180 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-4 * t) + 160 * t) * _env(t, .004, 6)
def wus(): t = _t(.32); return _bising(.32, 500, 4000)[:len(t)] * np.sin(np.pi * t / .32) ** 2
def dum(): t = _t(.9); return np.tanh(2.2 * _nada(t, 52 + 90 * np.exp(-22 * t)) * _env(t, .002, 4.2)) + .12 * _bising(.9, 100, 900)[:len(t)] * _env(t, .001, 28)
def ting(): t = _t(.9); return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318, .6), (2637, .3), (3951, .12))) * _env(t, .002, 5)
def bletak(): t = _t(.22); return (_nada(t, 320 * np.exp(-9 * t) + 90) + .4 * _bising(.22, 700, 5000)[:len(t)]) * _env(t, .001, 24)


def jangkrik():
    t = _t(1.3); g = ((t % .42) < .2) * (np.sin(2 * np.pi * 32 * t) > 0); g = np.convolve(g, np.ones(60) / 60, "same")
    return .5 * np.sin(2 * np.pi * 4350 * t) * g * np.minimum(1, (1.3 - t) / .1)


def gagal():
    x = [];
    for i, f in enumerate((311, 293, 277, 261)):
        t = _t(.75 if i == 3 else .26); v = f * (1 + .012 * np.sin(2 * np.pi * 6 * t) * (i == 3)) * (1 - .05 * t * (i == 3))
        s = sum(_nada(t, v * h) / h for h in range(1, 7)); x.append(s * np.minimum(1, t / .02) * np.minimum(1, (t[-1] - t) / .05) * .35)
    return np.concatenate(x)


def klakson():
    def tin(d): t = _t(d); return np.tanh(1.6 * (_nada(t, 415) + _nada(t, 523) + .5 * _nada(t, 830))) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .02)
    return np.concatenate([tin(.16), np.zeros(int(.09 * SR)), tin(.34)])


def angin(): t = _t(2.4); return _bising(2.4, 200, 1500)[:len(t)] * (.7 + .3 * np.sin(2 * np.pi * .9 * t)) * np.minimum(1, t / .15) * np.minimum(1, (2.4 - t) / .25)
def kipas(): t = _t(2.4); return (.5 * _bising(2.4, 120, 700)[:len(t)] + .2 * np.sin(2 * np.pi * 96 * t)) * (.75 + .25 * np.sin(2 * np.pi * 11 * t)) * np.minimum(1, t / .1) * np.minimum(1, (2.4 - t) / .3)
def dering(): t = _t(.8); return .4 * (_nada(t, 850) + _nada(t, 1100)) * (np.sin(2 * np.pi * 14 * t) > 0) * np.minimum(1, (.8 - t) / .05)

def tapak(): t = _t(.1); return (_nada(t, 130 * np.exp(-14 * t) + 60) + .35 * _bising(.1, 300, 1800)[:len(t)]) * _env(t, .002, 42)
def denging(): t = _t(.42); return (_nada(t, 2350 + 260 * t) + .3 * _nada(t, 4700)) * np.minimum(1, t / .16) * np.minimum(1, (.42 - t) / .06)      # toa mendenging


def _burung(d, r):
    x = np.zeros(int(SR * d)); t = .25
    while t < d - .3:                              # cuitan pendek acak, jauh
        f = r.uniform(3000, 4300)
        for j in range(r.integers(2, 5)):
            u = _t(.055); q = np.sin(2 * np.pi * np.cumsum(f + 900 * np.sin(np.pi * u / .055)) / SR) * np.sin(np.pi * u / .055) ** 2 * r.uniform(.3, 1); i = int((t + j * .085) * SR); q = q[:max(0, len(x) - i)]; x[i:i + len(q)] += q
        t += r.uniform(.7, 1.5)
    return x


def suasana(nama, d):
    """Suasana tempat sepanjang d detik (buatan rumus): 'pagi' = kampung pagi, 'kipas' = kamar dengan kipas."""
    r = np.random.default_rng(11); t = np.arange(int(SR * d)) / SR; n = r.standard_normal(len(t)); X = np.fft.rfft(n); f = np.fft.rfftfreq(len(t), 1 / SR)
    pita = lambda lo, hi: (lambda q: q / (np.abs(q).max() + 1e-9))(np.fft.irfft(X * np.exp(-((np.log(f + 1) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2), len(t)))
    if nama == "pagi": x = .035 * pita(250, 2200) + .028 * _burung(d, r)[:len(t)]
    elif nama == "kipas": x = .05 * pita(160, 1100) * (.8 + .2 * np.sin(2 * np.pi * 11 * t)) + .006 * np.sin(2 * np.pi * 98 * t)
    else: raise KeyError(f"suasana '{nama}' tidak ada. Pilihan: pagi, kipas")
    m = min(len(x) // 2, int(.06 * SR)); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m); return x


SFX = {f.__name__: f for f in (pop, boing, wus, dum, ting, bletak, jangkrik, gagal, klakson, angin, kipas, dering, tapak, denging)}
# tingkat keras bawaan (dB) supaya tidak menutupi dialog
DB = dict(pop=-15, boing=-13, wus=-15, dum=-8, ting=-15, bletak=-10, jangkrik=-20, gagal=-14, klakson=-13, angin=-22, kipas=-24, dering=-18, tapak=-20, denging=-25)


def ambil(nama, db=None):
    if nama not in SFX:
        raise KeyError(f"efek suara '{nama}' tidak ada. Pilihan: {', '.join(SFX)}")
    x = SFX[nama](); return x / np.abs(x).max() * 10 ** ((DB[nama] if db is None else db) / 20)
