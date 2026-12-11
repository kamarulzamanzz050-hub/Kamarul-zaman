"""Narasi (voice-over) per adegan: TTS ElevenLabs atau file audio sendiri, plus waktu per huruf & kata
untuk subtitle dan lip-sync.

Hasil TTS disimpan di output/narasi/ (mp3 + json waktu). Kunci cache = teks + suara + model + setelan,
jadi render ulang naskah yang sama tidak memakai kuota lagi; ubah satu adegan = cuma adegan itu dibuat ulang.

API key ElevenLabs dibaca dari env ELEVENLABS_API_KEY. Di sesi cloud Claude key-nya disuntik proxy
(header xi-api-key), jadi env itu tidak perlu diisi.

Pakai langsung (tes suara / cek kuota):
  python3 engine/narasi.py --kuota
  python3 engine/narasi.py --tes "Kamu pernah nggak, buka HP cuma mau lihat jam?" --suara dera
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CACHE = REPO / "output" / "narasi"
SR = 44100
API = "https://api.elevenlabs.io/v1"

# suara bahasa Indonesia dari Voice Library (butuh paket berbayar, Starter sudah cukup)
SUARA = {
    "denas": "arwfiAiEfIHHZCwcYYx2",   # cowok muda, storyteller catchy
    "dera": "ojz6ro9PB1xDu44lymdM",    # cowok muda, ekspresif halus
    "saos": "R86jddkroI9bJwXFfjsr",    # cowok muda, hangat sinematik (Saos Cocol)
    "beeard": "1k39YpzqXZn52BgyLyGO",  # cowok dewasa, jelas edukatif (agak lambat)
    "liam": "TX3LPaxmHKxFdv7VOQHJ",    # premade (bisa di paket gratis), logat bule
}
# eleven_v3: paling ekspresif, paham tag emosi [excited] [laughs] [whispers] [gasps] ... di dalam teks.
# eleven_multilingual_v2: lebih datar tapi stabil (tag dibuang otomatis supaya tidak ikut dibaca).
BAWAAN = dict(penyedia="elevenlabs", suara="denas", model="eleven_v3", kecepatan=1.0,
              stabil=0.0, mirip=0.75, gaya=0.0, rapat=0.2)
PENYEDIA = {"elevenlabs", "file"}


class NarasiError(RuntimeError):
    pass


# ------------------------------------------------------------------ teks

def pisah_sorot(teks):
    """'Ini **dopamin** murahan' -> ('Ini dopamin murahan', [False]*4 + [True]*7 + ...): penanda per huruf."""
    polos, sorot, on = [], [], False
    i = 0
    while i < len(teks):
        if teks.startswith("**", i):
            on = not on
            i += 2
            continue
        polos.append(teks[i])
        sorot.append(on)
        i += 1
    # rapikan spasi ganda / baris baru tanpa merusak penanda (spasi tidak pernah disorot)
    out_s, out_m, prev_sp = [], [], True
    for c, m in zip(polos, sorot):
        sp = c.isspace()
        if sp and prev_sp:
            continue
        out_s.append(" " if sp else c)
        out_m.append(m and not sp)
        prev_sp = sp
    while out_s and out_s[-1] == " ":
        out_s.pop()
        out_m.pop()
    return "".join(out_s), out_m


def topeng_tag(teks):
    """True untuk huruf yang termasuk tag emosi [ ... ] (dibacakan sebagai ekspresi, tidak tampil di subtitle)."""
    out, di = [], False
    for c in teks:
        if c == "[":
            di = True
        out.append(di)
        if c == "]":
            di = False
    return out


def buang_tag(teks, sorot=None):
    """Hapus tag [ ... ] (dan spasi sisanya). Kalau sorot diberikan, penandanya ikut dirapikan."""
    sorot = sorot if sorot is not None else [False] * len(teks)
    tg = topeng_tag(teks)
    s = [(c, m) for c, m, t in zip(teks, sorot, tg) if not t]
    out_s, out_m, prev_sp = [], [], True
    for c, m in s:
        sp = c.isspace()
        if sp and prev_sp:
            continue
        out_s.append(c)
        out_m.append(m)
        prev_sp = sp
    while out_s and out_s[-1].isspace():
        out_s.pop()
        out_m.pop()
    return "".join(out_s), out_m


def teks_konteks(teks):
    """Teks polos tanpa ** dan tag, untuk dikirim sebagai konteks (kalimat sebelum / sesudah)."""
    return buang_tag(pisah_sorot(teks)[0])[0]


def kata_kata(teks, waktu, sorot):
    """Pecah teks jadi kata + waktu (dari waktu per huruf). Tanda baca ikut ke kata di depannya.
    Tag emosi [ ... ] dilewati."""
    tg = topeng_tag(teks)
    out = []
    for m in re.finditer(r"\S+", teks):
        idx = [i for i in range(m.start(), m.end()) if not tg[i]]
        if not idx:
            continue
        huruf = [i for i in idx if teks[i].isalnum()] or idx
        t0 = waktu[huruf[0]][0]
        t1 = max(waktu[i][1] for i in huruf)
        out.append(dict(teks="".join(teks[i] for i in idx), t0=float(t0), t1=float(max(t1, t0 + 0.05)),
                        sorot=any(sorot[i] for i in huruf)))
    return out


# ------------------------------------------------------------------ audio

def baca_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def amplop(x, hop=0.01):
    """RMS tiap 10 ms."""
    n = int(SR * hop)
    m = len(x) // n
    if m == 0:
        return np.zeros(1)
    return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1))


def ambang_diam(env):
    """Batas 'diam' relatif terhadap suara paling keras klip ini."""
    return 0.1 * np.percentile(env, 95)


def waktu_perkiraan(teks, x):
    """Untuk file audio tanpa data waktu: bagi huruf rata ke bagian yang ada suaranya.
    Jeda bicara (diam) jatuh ke spasi / tanda baca terdekat."""
    env = amplop(x)
    aktif = env > ambang_diam(env)
    # isi lubang pendek (< 80 ms) di tengah kata
    idx = np.where(aktif)[0]
    if len(idx) == 0:
        dur = len(x) / SR
        return [(dur * i / len(teks), dur * (i + 1) / len(teks)) for i in range(len(teks))]
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= 8:
            aktif[a:b] = True
    bobot = np.array([1.0 if c.isalnum() else 0.35 for c in teks])
    kum = np.concatenate([[0.0], np.cumsum(bobot)]) / bobot.sum()
    langkah = np.where(aktif)[0]  # slot 10 ms yang bersuara, berurutan
    n = len(langkah)

    def ke_detik(p):
        k = min(n - 1, int(p * n))
        return langkah[k] * 0.01

    return [(ke_detik(kum[i]), ke_detik(kum[i + 1]) + 0.01) for i in range(len(teks))]


def rapatkan(x, waktu=(), maks=0.2, awal=0.02, akhir=0.15):
    """Potong diam yang lebih panjang dari `maks` detik di tengah narasi (gaya jump-cut editor Shorts),
    diam di awal jadi `awal`, diam di ujung jadi `akhir`. Waktu per huruf ikut digeser.
    Return (sampel baru, waktu baru)."""
    env = amplop(x)
    diam = env < ambang_diam(env)
    dur = len(x) / SR
    potong, i, n = [], 0, len(env)
    while i < n:
        if not diam[i]:
            i += 1
            continue
        j = i
        while j < n and diam[j]:
            j += 1
        a, b = i * 0.01, (dur if j >= n else j * 0.01)
        if i == 0:
            if b - a > awal and j < n:
                potong.append((a, b - awal))
        elif j >= n:
            if b - a > akhir:
                potong.append((a + akhir, b))
        elif b - a > maks:
            potong.append((a + maks / 2, b - maks / 2))
        i = j
    if not potong:
        return x, list(waktu)
    bagian, k0, f = [], 0, int(SR * 0.004)
    for a, b in potong:
        seg = x[k0:int(a * SR)].copy()
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f) if k0 else 1
            seg[-f:] *= np.linspace(1, 0, f)
        bagian.append(seg)
        k0 = int(b * SR)
    seg = x[k0:].copy()
    if len(seg) > f:
        seg[:f] *= np.linspace(0, 1, f)
    bagian.append(seg)

    def peta(t):
        geser = 0.0
        for a, b in potong:
            if t >= b:
                geser += b - a
            elif t > a:
                return a - geser
            else:
                break
        return t - geser

    return np.concatenate(bagian), [(peta(a), peta(b)) for a, b in waktu]


def ubah_tempo(x, waktu, k):
    """Percepat / perlambat tanpa mengubah nada (ffmpeg atempo). Waktu per huruf ikut dibagi k."""
    if abs(k - 1) < 1e-3:
        return x, list(waktu)
    pr = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                         "-af", f"atempo={k}", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                        input=x.astype(np.float32).tobytes(), check=True, capture_output=True)
    return np.frombuffer(pr.stdout, dtype=np.float32).astype(np.float64), [(a / k, b / k) for a, b in waktu]


# ------------------------------------------------------------------ ElevenLabs

def _kunci():
    return os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"


def _minta(metode, url, data=None, coba=4, biner=False):
    """biner=True: kembalikan isi mentah (mis. audio) alih-alih JSON."""
    body = json.dumps(data).encode() if data is not None else None
    for i in range(coba):
        req = urllib.request.Request(url, data=body, method=metode,
                                     headers={"xi-api-key": _kunci(), "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                isi = r.read()
                return (isi if biner else json.loads(isi)), dict(r.headers)
        except urllib.error.HTTPError as e:
            pesan = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503) and i < coba - 1:
                time.sleep(2 * 2 ** i)
                continue
            if e.code == 401:
                raise NarasiError("ElevenLabs menolak API key (401). Cek key di pengaturan environment, "
                                  "atau isi env ELEVENLABS_API_KEY kalau jalan di komputer sendiri.")
            if e.code == 402:
                raise NarasiError(f"ElevenLabs: butuh paket berbayar / kuota habis (402). {pesan}")
            raise NarasiError(f"ElevenLabs error {e.code}: {pesan}")
        except urllib.error.URLError as e:
            if i < coba - 1:
                time.sleep(2 * 2 ** i)
                continue
            raise NarasiError(f"Tidak bisa menghubungi ElevenLabs: {e.reason}")


def voice_id(nama):
    return SUARA.get(nama, nama)


def v3(model):
    return "v3" in model


def tts_elevenlabs(teks, cfg, sebelum="", sesudah="", seed=7):
    """Return (bytes mp3, waktu per huruf [(t0, t1)], biaya karakter)."""
    vs = dict(stability=cfg["stabil"], speed=cfg["kecepatan"])
    if not v3(cfg["model"]):
        vs.update(similarity_boost=cfg["mirip"], style=cfg["gaya"])
    data = dict(text=teks, model_id=cfg["model"], language_code="id", seed=seed, voice_settings=vs)
    if not v3(cfg["model"]):  # v3 belum menerima teks konteks
        if sebelum:
            data["previous_text"] = sebelum[-600:]
        if sesudah:
            data["next_text"] = sesudah[:600]
    url = f"{API}/text-to-speech/{voice_id(cfg['suara'])}/with-timestamps?output_format=mp3_44100_128"
    d, hdr = _minta("POST", url, data)
    al = d.get("alignment") or {}
    ch, st, en = al.get("characters", []), al.get("character_start_times_seconds", []), \
        al.get("character_end_times_seconds", [])
    if "".join(ch) == teks:
        waktu = list(zip(st, en))
    else:  # jaga-jaga kalau teks dinormalisasi: cocokkan huruf demi huruf, sisanya dikira-kira
        waktu, j = [], 0
        for c in teks:
            k = j
            while k < len(ch) and ch[k] != c:
                k += 1
            if k < len(ch):
                waktu.append((st[k], en[k]))
                j = k + 1
            else:
                waktu.append(waktu[-1] if waktu else (0.0, 0.05))
    biaya = hdr.get("Character-Cost") or hdr.get("character-cost")
    return base64.b64decode(d["audio_base64"]), waktu, int(biaya) if biaya and str(biaya).isdigit() else len(teks)


def kuota():
    d, _ = _minta("GET", f"{API}/user/subscription")
    return d


# ------------------------------------------------------------------ satu potong narasi

def _kunci_cache(teks, cfg, take=1):
    d = dict(p=cfg["penyedia"], v=voice_id(cfg["suara"]), m=cfg["model"], s=cfg["kecepatan"],
             st=cfg["stabil"], mi=cfg["mirip"], g=cfg["gaya"], t=teks)
    if take != 1:
        d["take"] = take
    k = json.dumps(d, sort_keys=True)
    return hashlib.sha1(k.encode()).hexdigest()[:16]


def siapkan(teks, cfg, sebelum="", sesudah="", file=None, boleh_buat=True, log=print, take=1):
    """Pastikan audio + waktu untuk satu potong narasi ada. Return dict: audio (Path), teks (polos),
    huruf (waktu per huruf), kata (list), durasi, x (sampel mono, sudah dirapatkan), vis (viseme 60 Hz).
    take: ganti angkanya (2, 3, ...) untuk minta versi baca yang lain dari kalimat yang sama."""
    polos, sorot = pisah_sorot(teks)
    if file is not None or not v3(cfg["model"]):  # tag emosi cuma dipahami eleven_v3
        polos, sorot = buang_tag(polos, sorot)
    if not buang_tag(polos)[0]:
        raise NarasiError("teks narasi kosong.")
    rapat = cfg.get("rapat")
    if file is not None:
        path = Path(file)
        if not path.exists():
            raise NarasiError(f"file audio narasi '{file}' tidak ditemukan.")
        x = baca_audio(path)
        if rapat:
            x = rapatkan(x, (), rapat)[0]
        waktu = waktu_perkiraan(polos, x)
        audio = path
    else:
        CACHE.mkdir(parents=True, exist_ok=True)
        key = _kunci_cache(polos, cfg, take)
        audio, meta = CACHE / f"{key}.mp3", CACHE / f"{key}.json"
        if not (audio.exists() and meta.exists()):
            if not boleh_buat:
                raise NarasiError(f"narasi '{polos[:40]}...' belum dibuat (cache {key} tidak ada).")
            mp3, waktu, biaya = tts_elevenlabs(polos, cfg, sebelum, sesudah, seed=7 + 1000 * (take - 1))
            audio.write_bytes(mp3)
            meta.write_text(json.dumps(dict(teks=polos, suara=cfg["suara"], voice_id=voice_id(cfg["suara"]),
                                            model=cfg["model"], kecepatan=cfg["kecepatan"], biaya=biaya,
                                            huruf=[[round(a, 3), round(b, 3)] for a, b in waktu]),
                                       ensure_ascii=False, indent=0))
            log(f"  narasi baru ({cfg['suara']}, {biaya} kredit): {polos[:60]}{'...' if len(polos) > 60 else ''}")
        waktu = [tuple(w) for w in json.loads(meta.read_text())["huruf"]]
        x = baca_audio(audio)
        if rapat:
            x, waktu = rapatkan(x, waktu, rapat)
    kata = kata_kata(polos, waktu, sorot)
    if not kata:
        raise NarasiError("narasi cuma berisi tag, tidak ada kata yang diucapkan.")
    durasi = len(x) / SR
    return dict(audio=audio, teks=polos, huruf=waktu, kata=kata, durasi=durasi, x=x,
                bicara_akhir=max(k["t1"] for k in kata), vis=jalur_viseme(polos, waktu, x))


# ------------------------------------------------------------------ lip-sync

def viseme_huruf(c):
    """Bentuk mulut (urutan sheet mulut): 1 tutup (m b p), 2 sedikit buka, 3 A, 4 O/U, 5 E/I, 6 F/V."""
    c = c.lower()
    if c == "a":
        return 3
    if c in "ouw":
        return 4
    if c in "eiy":
        return 5
    if c in "mbp":
        return 1
    if c in "fv":
        return 6
    if c.isalnum():
        return 2
    return 0


def jalur_viseme(teks, waktu, x, hz=60, tahan=1 / 15):
    """Bentuk mulut tiap 1/60 detik. Bentuk diganti paling cepat tiap `tahan` detik (gaya kartun,
    tidak kedip-kedip), vokal didahulukan; saat audio diam mulut kembali ke gambar aslinya (0)."""
    dur = len(x) / SR
    n = int(dur * hz) + 1
    env = amplop(x)
    thr = ambang_diam(env)
    vis = np.zeros(n, dtype=np.int8)
    slot = max(1, round(tahan * hz))
    tg = topeng_tag(teks)
    for s in range(0, n, slot):
        t0, t1 = s / hz, (s + slot) / hz
        e = env[int(t0 * 100):max(int(t0 * 100) + 1, int(t1 * 100))]
        if len(e) == 0 or e.max() < thr:
            continue
        terbaik, skor = 0, 0.0
        for c, (a, b), tag in zip(teks, waktu, tg):
            if tag or b <= t0 or a >= t1:
                continue
            v = viseme_huruf(c)
            if not v:
                continue
            lap = min(b, t1) - max(a, t0)
            sk = lap * (2.0 if v in (3, 4, 5) else 1.0)
            if sk > skor:
                terbaik, skor = v, sk
        if terbaik == 0:
            terbaik = 2  # ada suara tapi di sela huruf: mulut sedikit terbuka
        vis[s:s + slot] = terbaik
    # jeda di tengah narasi: mulut tertutup (bukan kembali ke gambar asli, yang bisa saja sedang mangap)
    isi = np.nonzero(vis)[0]
    if len(isi):
        tengah = vis[isi[0]:isi[-1] + 1]
        tengah[tengah == 0] = 1
    return vis


# ------------------------------------------------------------------ subtitle

def potong_subtitle(kata, maks_kata=3, maks_huruf=18, celah=0.45):
    """Kelompokkan kata jadi potongan 1-4 kata gaya Shorts. Potong di akhir kalimat / koma / jeda."""
    out, cur = [], []
    for k in kata:
        if cur:
            panjang = sum(len(c["teks"]) for c in cur) + len(cur) + len(k["teks"])
            if len(cur) >= maks_kata or panjang > maks_huruf or k["t0"] - cur[-1]["t1"] > celah:
                out.append(cur)
                cur = []
        cur.append(k)
        if k["teks"][-1] in ".,!?;:":
            out.append(cur)
            cur = []
    if cur:
        # kata yatim di ujung digabung ke potongan sebelumnya kalau masih muat
        if len(cur) == 1 and out and len(out[-1]) < 4 and out[-1][-1]["teks"][-1] not in ".!?" \
                and sum(len(c["teks"]) + 1 for c in out[-1]) + len(cur[0]["teks"]) <= maks_huruf + 4:
            out[-1] += cur
        else:
            out.append(cur)
    return out


# ------------------------------------------------------------------ CLI

def main():
    ap = argparse.ArgumentParser(description="Tes suara narasi / cek kuota ElevenLabs.")
    ap.add_argument("--kuota", action="store_true")
    ap.add_argument("--tes", help="teks yang mau dibacakan")
    ap.add_argument("--suara", default=BAWAAN["suara"], help=f"{', '.join(SUARA)} atau voice_id")
    ap.add_argument("--model", default=BAWAAN["model"])
    ap.add_argument("--kecepatan", type=float, default=BAWAAN["kecepatan"])
    a = ap.parse_args()
    try:
        if a.kuota or not a.tes:
            d = kuota()
            print(f"Paket: {d.get('tier')} ({d.get('status')}), terpakai {d.get('character_count')} / "
                  f"{d.get('character_limit')} kredit, reset {time.strftime('%d %b %Y', time.gmtime(d.get('next_character_count_reset_unix', 0)))}")
        if a.tes:
            cfg = dict(BAWAAN, suara=a.suara, model=a.model, kecepatan=a.kecepatan,
                       stabil=BAWAAN["stabil"] if v3(a.model) else 0.5)
            n = siapkan(a.tes, cfg)
            print(f"{n['audio'].relative_to(REPO)}  ({n['durasi']:.2f} detik)")
            print(" ".join(f"{k['teks']}[{k['t0']:.2f}]" for k in n["kata"]))
    except NarasiError as e:
        print(f"Gagal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
