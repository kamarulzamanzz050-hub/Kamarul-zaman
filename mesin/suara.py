"""Suara: TTS / rekaman sendiri / transkrip file / suara tiruan. Hasilnya selalu waktu.json yang sama bentuknya."""
import base64
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np

from .adegan import AKAR
from .efek_suara import SR, ambil, suasana
from .rig import PEMERAN

API = "https://api.elevenlabs.io/v1"
KUNCI = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "lewat-proxy")}   # di sesi cloud, proxy yang mengisi kunci asli


def _minta(metode, url, **k):
    import requests
    r = requests.request(metode, API + url, headers=KUNCI, timeout=120, **k)
    if r.status_code >= 400:
        raise SystemExit(f"ElevenLabs menolak ({r.status_code}): {r.text[:300]}")
    return r.json()


def baca_audio(f, a=None, b=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a else []) + (["-to", str(b)] if b else []) + ["-i", str(f), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode or not r.stdout:
        raise SystemExit(f"Tidak bisa membaca suara dari {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, "<f4").astype(float)


def tulis_wav(f, x):
    Path(f).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", str(f)], input=x.astype("<f4").tobytes(), check=True)


# ---------- transkrip ----------
def stt(f, pemisah_suara=False):
    """Transkrip dengan waktu per kata."""
    with open(f, "rb") as h:
        d = _minta("POST", "/speech-to-text", files={"file": (Path(f).name, h)},
                   data={"model_id": "scribe_v1", "language_code": "ind", "timestamps_granularity": "word", "diarize": str(pemisah_suara).lower(), "tag_audio_events": "false"})
    return [{"teks": w["text"].strip(), "mulai": w["start"], "akhir": w["end"], "suara": w.get("speaker_id") or "speaker_0"} for w in d["words"] if w.get("type") == "word" and w["text"].strip()]


def dengar(eid):
    """Transkrip video jadi lalu bandingkan dengan naskah: kata mana yang TIDAK terdengar penonton. -> (hilang[], semua kata, terdengar[])"""
    f = next(iter(sorted((AKAR / "keluaran" / eid).glob(f"{eid}_UPLOAD*.mp4"))), None); n = json.loads((AKAR / "episode" / eid / "naskah.json").read_text())
    if not f: raise SystemExit("belum ada video UPLOAD: render dulu")
    w = AKAR / "keluaran" / eid / "_dengar.wav"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(f), "-ac", "1", "-ar", "16000", str(w)], check=True)
    polos = lambda t: re.findall(r"[a-z0-9]+", t.lower()); ada = [k for q in stt(w) for k in polos(q["teks"])]; w.unlink(); hilang, i = [], 0
    from difflib import SequenceMatcher
    for x in n["dialog"]:
        for k in polos(x["teks"]):
            j = next((j for j in range(i, min(len(ada), i + 5)) if SequenceMatcher(None, k, ada[j]).ratio() >= .6), None)
            if j is None: hilang.append(f"{x['id']}:{k}")
            else: i = j + 1
    return hilang, sum(len(polos(x["teks"])) for x in n["dialog"]), ada


def kelompokkan(kata, maks=5, jeda_frasa=.28, jeda_dialog=.6):
    """Kata -> dialog -> frasa. Dialog baru kalau ganti pembicara atau jeda panjang; frasa baru kalau jeda, tanda baca, atau terlalu panjang."""
    dialog = []
    for k in kata:
        lalu = dialog[-1]["frasa"][-1][-1] if dialog else None
        if not dialog or k["suara"] != dialog[-1]["suara"] or k["mulai"] - lalu["akhir"] > jeda_dialog:
            dialog.append({"suara": k["suara"], "frasa": [[k]]})
        elif k["mulai"] - lalu["akhir"] > jeda_frasa or len(dialog[-1]["frasa"][-1]) >= maks or lalu["teks"][-1] in ".!?…":
            dialog[-1]["frasa"].append([k])
        else:
            dialog[-1]["frasa"][-1].append(k)
    return dialog


def _rapi(w):
    """waktu.json yang masih enak dibaca: satu baris per dialog bagian."""
    return re.sub(r"\[\s+([\d.,\s]+?)\s+\]", lambda m: "[" + " ".join(m[1].split()) + "]", json.dumps(w, ensure_ascii=False, indent=1))


def _bungkus(frasa, kata=None):
    bersih = lambda k: {**{z: (round(k[z], 3) if z != "teks" else k[z]) for z in ("teks", "mulai", "akhir")}, **({"h": [round(x, 3) for x in k["h"]]} if k.get("h") else {})}
    fr = [{"teks": " ".join(k["teks"] for k in f), "mulai": round(f[0]["mulai"], 3), "akhir": round(f[-1]["akhir"], 3)} for f in frasa]
    return {"mulai": fr[0]["mulai"], "akhir": fr[-1]["akhir"], "frasa": fr, "kata": [bersih(k) for k in (kata or [k for f in frasa for k in f])]}


def transkrip(eid, berkas, a=0.0, b=None, pemetaan=None):
    """File audio/video (yang KAMU berikan) -> waktu.json + isian dialog di naskah.json. File hanya dianalisis, tidak masuk video upload."""
    d = AKAR / "episode" / eid; naskah = json.loads((d / "naskah.json").read_text())
    ref = AKAR / "referensi" / f"{eid}.wav"
    tulis_wav(ref, baca_audio(berkas, a, b))
    kata = stt(ref, True)
    if not kata:
        raise SystemExit("Tidak ada ucapan yang terdengar. Kalau sound-nya hanya musik, tulis dialog sendiri dan pakai jalur musik_platform.")
    dg = kelompokkan(kata); suara = []; gel = baca_audio(ref)
    for x in dg:
        if x["suara"] not in suara:
            suara.append(x["suara"])
    peran = pemetaan or list(PEMERAN)
    waktu = {"sumber": "transkrip", "dialog": {}}; naskah["dialog"] = []
    for i, x in enumerate(dg, 1):
        w = waktu["dialog"][f"d{i}"] = _bungkus(x["frasa"]); w["keras"] = keras(gel[int(w["mulai"] * SR):int(w["akhir"] * SR) + 1])
        naskah["dialog"].append({"id": f"d{i}", "siapa": peran[suara.index(x["suara"]) % len(peran)], "teks": " | ".join(" ".join(k["teks"] for k in f) for f in x["frasa"]), "sorot": []})
    naskah["audio"]["mulai_detik"] = a
    (d / "waktu.json").write_text(_rapi(waktu))
    (d / "naskah.json").write_text(json.dumps(naskah, ensure_ascii=False, indent=2))
    return naskah["dialog"], waktu


# ---------- suara per dialog ----------
def _kata_dari_huruf(al):
    """Penanda waktu per huruf (TTS) -> per kata; tag arahan [..] dibuang."""
    kata, kini, tag = [], None, False
    for h, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if h == "[": tag = True
        if tag:
            tag = h != "]"; kini = None; continue
        if h.isspace():
            kini = None; continue
        if kini is None:
            kini = {"teks": "", "mulai": a, "akhir": b, "h": []}; kata.append(kini)
        kini["teks"] += h; kini["akhir"] = b
        if h.isalnum(): kini["h"].append(a)                     # waktu mulai tiap huruf: dasar lip-sync
    return [k for k in kata if re.search(r"\w", k["teks"])]


def _isi_huruf(f, js):
    """Lengkapi waktu PER HURUF untuk suara yang baru punya waktu per kata (rekaman sendiri, file lama). Sekali saja, hasilnya disimpan di js.
    Gagal (tidak ada internet, dll.) bukan masalah: bibir.py membagi waktu kata menurut lazimnya panjang bunyi."""
    d = json.loads(js.read_text())
    if all("h" in k for k in d["kata"]) or d.get("tanpa_huruf"):
        return d["kata"]
    try:
        with open(f, "rb") as h:
            r = _minta("POST", "/forced-alignment", files={"file": (Path(f).name, h)}, data={"text": " ".join(k["teks"] for k in d["kata"])})
        al = _kata_dari_huruf({"characters": [c["text"] for c in r["characters"]], "character_start_times_seconds": [c["start"] for c in r["characters"]], "character_end_times_seconds": [c["end"] for c in r["characters"]]})
    except (SystemExit, Exception) as e:
        print(f"  waktu per huruf {js.stem} tidak didapat ({str(e)[:80]}); lip-sync memakai perkiraan"); return d["kata"]
    if len(al) == len(d["kata"]):
        for k, q in zip(d["kata"], al): k["h"] = q["h"]
    else: d["tanpa_huruf"] = True
    js.write_text(json.dumps(d, ensure_ascii=False)); return d["kata"]


def tts(d, folder, model):
    """Satu dialog -> mp3 + waktu per kata. Disimpan, jadi kredit hanya terpakai kalau teks/suara berubah."""
    sv = {**PEMERAN[d["siapa"]]["suara"], **d.get("suara", {})}
    ucap = d.get("ucap") or d["teks"].replace("|", " ")
    teks = " ".join(((d.get("arah", "") + " ") if "v3" in model else "").split() + ucap.split())
    set_ = {"stability": d.get("stabil", .5 if "v3" in model else .32), "similarity_boost": .8, "style": .45, "use_speaker_boost": True}
    kunci = hashlib.sha1(json.dumps([teks, sv["id"], model, set_]).encode()).hexdigest()[:12]
    mp3, js = folder / f"{d['id']}.mp3", folder / f"{d['id']}.json"
    if not (js.exists() and json.loads(js.read_text()).get("kunci") == kunci):       # dialog cuma pindah nomor? pakai suara yang sudah ada
        lama = next((q for q in sorted(folder.glob("*.json")) if json.loads(q.read_text()).get("kunci") == kunci and q.with_suffix(".mp3").exists()), None)
        if lama:
            a, b = lama.with_suffix(".mp3").read_bytes(), lama.read_text(); mp3.write_bytes(a); js.write_text(b)
    if js.exists() and mp3.exists() and json.loads(js.read_text()).get("kunci") == kunci:
        return mp3, _isi_huruf(mp3, js)
    r = _minta("POST", f"/text-to-speech/{sv['id']}/with-timestamps?output_format=mp3_44100_128", json={"text": teks, "model_id": model, "voice_settings": set_})
    folder.mkdir(parents=True, exist_ok=True); mp3.write_bytes(base64.b64decode(r["audio_base64"]))
    kata = _kata_dari_huruf(r["alignment"]); js.write_text(json.dumps({"kunci": kunci, "suara": sv["nama"], "model": model, "kata": kata}, ensure_ascii=False))
    print(f"  {d['id']} {sv['nama']}: {len(teks)} huruf")
    return mp3, kata


EFEK = {"toa": "highpass=f=560:p=2,lowpass=f=3100:p=2,equalizer=f=1700:t=q:w=1.1:g=7,acompressor=threshold=-24dB:ratio=6:attack=2:release=60,volume=2.2,asoftclip=type=tanh,aecho=.85:.7:46|92:.26|.12",
        "telepon": "highpass=f=380,lowpass=f=3300,acompressor=threshold=-18dB:ratio=4"}


def _beri_efek(x, nama):
    if nama not in EFEK:
        raise SystemExit(f"efek dialog '{nama}' tidak ada. Pilihan: {', '.join(EFEK)}")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", EFEK[nama], "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").astype(float)[:len(x)]


def rapatkan(x, kata, maks=.16):
    """Pendekkan hening DI DALAM satu dialog (TTS suka berhenti 0,4-0,7 detik di titik/koma). Kembalikan suara + waktu kata yang ikut digeser."""
    n = SR // 100; r = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, 1)); sepi = np.append(r < r.max() * .035, False)
    buang, a = [], None
    for i, q in enumerate(sepi):
        if q and a is None: a = i
        elif not q and a is not None:
            if a > 0 and (i - a) / 100 > maks: buang.append(((a / 100 + maks / 2), (i / 100 - maks / 2)))
            a = None
    y, lalu, m = [], 0, int(.004 * SR)
    for a, b in buang:
        p = x[int(lalu * SR):int(a * SR)].copy(); p[-m:] *= np.linspace(1, 0, m); y.append(p); lalu = b
    y.append(x[int(lalu * SR):])
    geser = lambda t: t - sum(min(max(t, a), b) - a for a, b in buang)
    return np.concatenate(y), [{**k, "mulai": geser(k["mulai"]), "akhir": max(geser(k["akhir"]), geser(k["mulai"]) + .04), **({"h": [geser(z) for z in k["h"]]} if "h" in k else {})} for k in kata]


def lufs(x):
    """Keras suara menurut telinga (EBU R128)."""
    x = np.pad(x, (0, max(0, SR - len(x)))) if len(x) < SR // 2 else x
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode()
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); return float(v[-1]) if v else -70.0


def samakan(x, target=-20.0):
    return x * 10 ** ((target - lufs(x)) / 20)


def keras(x, fps=30):
    """Keras suara per 1/30 detik (0..1.2): dipakai untuk besar bukaan mulut."""
    n = SR // fps; q = x[:max(1, len(x) // n) * n]
    r = np.sqrt(np.mean(np.resize(q, (max(1, len(q) // n), n)) ** 2, 1)); return [round(float(v), 2) for v in np.clip(r / max(1e-6, np.percentile(r, 85)), 0, 1.2)]


def _pasangkan(teks, kata):
    """Cocokkan kata yang TAMPIL dengan kata yang TERDENGAR (boleh beda jumlah kalau pakai 'ucap' atau hasil STT)."""
    frasa = [f.split() for f in teks.split("|") if f.strip()]; semua = [k for f in frasa for k in f]
    if len(kata) != len(semua):
        a, b = kata[0]["mulai"], kata[-1]["akhir"]; tot = sum(len(k) for k in semua); x = 0; baru = []
        for k in semua:
            baru.append({"mulai": a + (b - a) * x / tot, "akhir": a + (b - a) * (x + len(k)) / tot}); x += len(k)
        kata = baru
    out, i = [], 0
    for f in frasa:
        out.append([{**{a: b for a, b in kata[i + n].items() if a != "h" or len(b) == sum(map(str.isalnum, k))}, "teks": k} for n, k in enumerate(f)]); i += len(f)
    return out


def _tiruan(d):
    """Tanpa kredit: durasi dikira-kira dari suku kata, bunyinya gumaman. Untuk cek storyboard/timing."""
    t, kata = 0.0, []
    for f in d["teks"].split("|"):
        for k in f.split():
            suku = max(1, len(re.findall(r"[aiueo]+", k.lower()))); kata.append({"teks": k, "mulai": t, "akhir": t + suku * .15}); t += suku * .15 + .03
        t += .12
    n = np.arange(int((kata[-1]["akhir"] + .05) * SR)) / SR; f0 = {"pakde": 130, "jangkung": 170, "tante": 240, "pakrt": 95}[d["siapa"]]
    x = np.zeros_like(n)
    for k in kata:
        m = (n >= k["mulai"]) & (n < k["akhir"]); u = n[m] - k["mulai"]; x[m] = np.sin(2 * np.pi * f0 * u) * np.sin(np.pi * u / (k["akhir"] - k["mulai"]))
    return x * .3, kata


def _simpan_rekaman(f, tujuan):
    """Rekaman ikut disimpan di folder episode, supaya sesi berikutnya bisa render ulang."""
    tujuan.mkdir(parents=True, exist_ok=True); g = tujuan / f.name
    if f.resolve() != g.resolve():
        g.write_bytes(f.read_bytes())
    return g


def _stt_simpan(f):
    js = f.with_suffix(".json"); kunci = hashlib.sha1(f.read_bytes()).hexdigest()[:12]
    if js.exists() and json.loads(js.read_text()).get("kunci") == kunci:
        return _isi_huruf(f, js)
    kata = stt(f)
    if not kata:
        raise SystemExit(f"Tidak ada ucapan terdengar di {f}")
    js.write_text(json.dumps({"kunci": kunci, "kata": kata}, ensure_ascii=False)); return _isi_huruf(f, js)


def selaras(eid):
    """Setelah teks hasil transkrip diedit (ejaan, tanda |): pasang ulang ke waktu yang sudah ada, tanpa transkrip ulang."""
    d = AKAR / "episode" / eid; n = json.loads((d / "naskah.json").read_text()); w = json.loads((d / "waktu.json").read_text())
    if [x["id"] for x in n["dialog"]] != list(w["dialog"]):
        raise SystemExit("Jumlah/urutan dialog berubah. Selaras hanya untuk edit teks; jalankan ulang transkrip/suara.")
    for x in n["dialog"]:
        lama = w["dialog"][x["id"]]; w["dialog"][x["id"]] = {**_bungkus(_pasangkan(x["teks"], lama["kata"])), **({"keras": lama["keras"]} if "keras" in lama else {})}
    (d / "waktu.json").write_text(_rapi(w)); return w


def _geser(k, f):
    return {**k, "mulai": f(k["mulai"]), "akhir": f(k["akhir"]), **({"h": [f(z) for z in k["h"]]} if "h" in k else {})}


def buat(eid, cara="tts", rekaman=None):
    d_ep = AKAR / "episode" / eid; n = json.loads((d_ep / "naskah.json").read_text())
    if n["audio"]["jalur"] == "pakai_audio":
        raise SystemExit("Jalur 'pakai_audio' memakai sound platform; waktunya dari: python3 -m mesin transkrip " + eid + " FILE")
    waktu = {"sumber": cara, "dialog": {}}; t = 0.0; klip = []
    if cara == "tts":                              # ambil dua suara sekaligus; yang sudah tersimpan tidak diminta ulang
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2) as p:
            list(p.map(lambda d: tts(d, d_ep / "suara", n["audio"].get("model", "eleven_v3")), n["dialog"]))
    for i, d in enumerate(n["dialog"]):
        if cara == "tts":
            f, kata = tts(d, d_ep / "suara", n["audio"].get("model", "eleven_v3")); x = baca_audio(f)
        elif cara == "rekaman":
            rekaman = Path(rekaman or d_ep / "rekaman")
            f = next((p for p in sorted(Path(rekaman).glob(d["id"] + ".*")) if p.suffix.lower() in (".wav", ".mp3", ".m4a", ".ogg", ".aac", ".opus", ".mp4")), None)
            if not f:
                raise SystemExit(f"Rekaman untuk {d['id']} tidak ada di {rekaman} (nama file harus {d['id']}.m4a/.wav/.mp3)")
            f = _simpan_rekaman(f, d_ep / "rekaman"); x = baca_audio(f); kata = _stt_simpan(f)
        else:
            x, kata = _tiruan(d)
        v = d.get("kecepatan", n["audio"].get("kecepatan", 1.0 if cara != "tts" else 1.06))
        a, b = max(0, kata[0]["mulai"] - .04), min(len(x) / SR, kata[-1]["akhir"] + .12)
        x, kata = rapatkan(x[int(a * SR):int(b * SR)], [_geser(k, lambda z: z - a) for k in kata], d.get("sela", .16))
        if abs(v - 1) > .01:
            x = _tempo(x, v)
        if d.get("efek"):
            x = _beri_efek(x, d["efek"])
        x = samakan(x); m = min(len(x), int(.01 * SR)); x[:m] *= np.linspace(0, 1, m); m = min(len(x), int(.06 * SR)); x[-m:] *= np.linspace(1, 0, m)
        t += d.get("jeda", .08 if i == 0 else .2)
        geser = [_geser(k, lambda z: t + z / v) for k in kata]
        w = waktu["dialog"][d["id"]] = _bungkus(_pasangkan(d["teks"], geser)); w["keras"] = keras(x[int(max(0, w["mulai"] - t) * SR):int((w["akhir"] - t) * SR) + 1]); klip.append((t, x)); t += len(x) / SR
    y = np.zeros(int((t + .5) * SR))
    for a, x in klip:
        i = int(a * SR); y[i:i + len(x)] += x
    tulis_wav(AKAR / "keluaran" / eid / "suara.wav", y)
    (d_ep / "waktu.json").write_text(_rapi(waktu))
    return waktu


def _tempo(x, v):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={v}", "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").astype(float)


def _rata(x, target=-18):
    """Samakan keras suara antar pemeran (dihitung dari bagian yang berbunyi saja)."""
    n = SR // 50; r = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, 1)); r = r[r > r.max() * .1]
    return x * 10 ** (target / 20) / np.sqrt(np.mean(r ** 2))


# ---------- campuran akhir ----------
def campur(ep, keluar):
    """Dialog + efek suara (+ musik berlisensi) -> wav -14 LUFS. Untuk jalur pakai_audio: None (video sengaja bisu)."""
    au = ep.n["audio"]; j = au["jalur"]; N = ep.jml * SR // 30
    if j == "pakai_audio":
        return None
    y = np.zeros(N + SR * 3)

    def taruh(x, t):
        i = int(t * SR)
        if i < 0: x, i = x[-i:], 0
        x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    if j == "bebas_lisensi" and au.get("peran_file", "dialog") == "dialog":
        taruh(_rata(baca_audio(AKAR / au["file"], au.get("mulai_detik", 0))), 0)
    else:
        f = AKAR / "keluaran" / ep.id / "suara.wav"
        if not f.exists():
            if ep.w.get("sumber") not in ("tts", "tiruan", "rekaman"):
                raise SystemExit("Suara dialog belum ada: jalankan 'suara' dulu.")
            buat(ep.id, ep.w["sumber"])
        taruh(baca_audio(f), 0)
        if j == "bebas_lisensi":
            taruh(_rata(baca_audio(AKAR / au["file"], au.get("mulai_detik", 0)), -34), 0)
    if ep.n.get("suasana"):                        # suasana tempat, sangat pelan: jeda komedi tetap hidup, tidak senyap mati
        for i, s in enumerate(ep.shot):
            nm = ep.n["suasana"].get(s["latar"]["nama"])
            if nm:
                a, b = max(0, s["_t"]), s["_akhir"]; taruh(suasana(nm, b - a + .1), a)
    for e in ep.n.get("efek_suara", []):
        taruh(ambil(e["nama"], e.get("db")), ep.waktu(e["t"]))
    if ep.loop.get("mode") in ("geser", "lingkar"):
        taruh(ambil("wus"), ep.durasi - ep.loop.get("durasi", .3))
    y = y[:N]; m = int(.03 * SR); y[-m:] *= np.linspace(1, 0, m)
    mentah = keluar.with_suffix(".mentah.wav"); tulis_wav(mentah, np.clip(y, -1, 1))
    f = "acompressor=threshold=-20dB:ratio=2:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=9"
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(mentah), "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    u = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    f += f":measured_I={u['input_i']}:measured_TP={u['input_tp']}:measured_LRA={u['input_lra']}:measured_thresh={u['input_thresh']}:offset={u['target_offset']}"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(mentah), "-af", f + ",alimiter=limit=0.84:level=false", "-ar", "48000", "-ac", "2", str(keluar)], check=True); mentah.unlink()
    return keluar
