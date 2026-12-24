"""Ukuran mutu yang bisa dihitung: lip-sync, gestur, kaki, subtitle, struktur lucu, dan irama gambar video jadi.

Angka di sini menangkap yang JELEK, bukan menjamin yang bagus: lucu atau tidak tetap dinilai manusia.
Gagasannya dari beberapa repo GitHub berlisensi MIT/Apache-2.0; rinciannya di docs/SUMBER_GITHUB.md.
"""
import re
import subprocess

import numpy as np

from . import FPS, bibir
from .gerak import REBAH, puncak
from .rig import PEMERAN
from .teks import _bersih, susun


def _shot(ep, t):
    return next((s for s in ep.shot if max(0, s["_t"]) <= t < s["_akhir"]), None)


def _titik(ep, s, k, t, dx=0.0, dy=0.0):
    """Titik di muka pemeran (dx, dy dari pusat kepala) -> koordinat layar"""
    q = ep._keadaan(s, k, t)[1]; p, z0, P = q["p"], q["skala"], PEMERAN[k]; x, y, z = ep._kamera(s, t); r = np.radians(p["rot"])
    a, b = p["px"] + p["hx"] + dx, p["py"] + p["hy"] + P["leher"] - P["kepala"][1] * .9 + dy; a, b = a * np.cos(r) - b * np.sin(r), a * np.sin(r) + b * np.cos(r)
    return 540 + (q["x"] + z0 * q["hadap"] * a - x) * z, 960 + (q["y"] + z0 * b - y) * z, z0 * z


def bibir_pas(ep):
    """Lip-sync diperiksa di waktu frame video yang sebenarnya. -> (bibir menutup di p/b/m, jumlah p/b/m, dialog yang mulutnya beku, dialog yang berhuruf waktu asli)"""
    tutup = jumlah = asli = 0; beku = []
    for did, d in ep.w["dialog"].items():
        k = ep.dialog[did]["siapa"]; T = np.arange(int(np.ceil(d["mulai"] * FPS)) - 2, int(d["akhir"] * FPS) + 1) / FPS; O = []
        for t in T:
            s = _shot(ep, t); O.append(bibir.terlihat(ep._keadaan(s, k, t)[1]["e"], ep.bicara(k, t))[0] if s and k in s.get("aktor", {}) else np.nan)
        O = np.array(O); asli += all("h" in w for w in d["kata"])
        if np.isfinite(O).sum() < 4:
            continue
        if np.nanstd(O) < .05: beku.append(did)
        for f, a, _ in bibir.bunyi(d):
            q = O[(T >= a - .075) & (T <= a + .06)]
            if f in "pbm" and np.isfinite(q).any(): jumlah += 1; tutup += np.nanmin(q) < .08
    return tutup, jumlah, beku, asli


def gestur(ep):
    """Berapa kata tekan yang ditekan ayunan tangan atau anggukan, dan seberapa tepat jatuhnya di suara paling keras. -> (ada, jumlah, meleset median detik)"""
    ada = jumlah = 0; beda = []
    for did, d in ep.w["dialog"].items():
        k = ep.dialog[did]["siapa"]; so = {_bersih(z) for q in ep.dialog[did].get("sorot", []) for z in q.split()}
        for w in d["kata"]:
            tp = puncak(d, w); s = _shot(ep, tp)
            if _bersih(w["teks"]) not in so or not s or k not in s.get("aktor", {}) or ep._keadaan(s, k, tp)[0]["pose"] in REBAH or ep._keadaan(s, k, tp)[0].get("gestur", 1) < .5: continue          # gestur sengaja dikecilkan di naskah
            t = np.arange(max(s["_t"], tp - .3), min(s["_akhir"], tp + .3), 1 / 60); q = [ep._keadaan(s, k, x)[1]["p"] for x in t]; jumlah += 1; m = []
            for h, ambang in (("lhy", 12), ("rhy", 12), ("hy", 15)):
                y = np.array([z[h] for z in q]); m += [t[i] - tp for i in range(1, len(y) - 1) if y[i - 1] <= y[i] > y[i + 1] and y[i] - y[max(0, i - 14):i].min() > ambang]
            if m: ada += 1; beda.append(min(map(abs, m)))
    return ada, jumlah, float(np.median(beda)) if beda else 0.0


def kaki(ep):
    """Kaki yang sedang menapak tidak boleh bergeser. -> [shot, siapa, px]"""
    out = []
    for s in ep.shot:
        for k in s.get("aktor", {}):
            t = np.arange(max(0, s["_t"]), s["_akhir"], 1 / FPS); q = [ep._keadaan(s, k, x)[1] for x in t]; H = np.array([z["hadap"] for z in q])
            for h in ("lf", "rf"):
                X = np.array([z["x"] + z["skala"] * z["hadap"] * z["p"][h + "x"] for z in q]); Y = np.array([z["p"][h + "y"] for z in q])
                g = np.abs(np.diff(X))[(Y[1:] > -2) & (Y[:-1] > -2) & (np.abs(np.diff(H)) < .01)].sum()
                if g > 14: out.append(f"shot {s['_no'] + 1}: kaki {k} meluncur {g:.0f} px")
    return out


def subtitle(ep):
    """Kecepatan baca, lama tampil, dan apakah subtitle menutupi mata. -> (salah, saran, cps tertinggi)"""
    from .adegan import Y_SUB
    salah, saran, cps = [], [], 0
    for a, b, tx, did in ep.frasa:
        a = max(0, a); lama = b - a; v = len(tx) / max(.05, lama); cps = max(cps, v)
        if v > 20: saran.append(f"subtitle \"{tx}\" terlalu cepat dibaca ({v:.0f} huruf/dtk, batas 20)")
        if lama < .4: saran.append(f"subtitle \"{tx}\" cuma tampil {lama:.2f} dtk")
        s = next((q for q in reversed(ep.shot) if q["_t"] <= a), ep.shot[0]); baris, uk = susun(tx, ep.n.get("sub_uk", 92), 930, {_bersih(z) for q in ep.dialog[did].get("sorot", []) for z in q.split()}); bawah = s.get("sub_y", Y_SUB) + (len(baris) - 1) * uk * 1.1 + uk * .45; lb = 465 * min(1, max(len(" ".join(x)) for x in baris) / 17)
        for t in np.arange(a + .15, b - .05, .2):
            s = _shot(ep, t)
            for k in (s or {}).get("aktor", {}):
                if ep._keadaan(s, k, t)[0]["pose"] in REBAH: continue
                x, y, z = _titik(ep, s, k, t, 0, -48)
                if y < bawah and abs(x - 540) < lb + 30 and y > 0: salah.append(f"subtitle \"{tx}\" menutupi mata {k} ({t:.1f} dtk)"); break
            else: continue
            break
    return salah, saran, cps


SAPAAN = r"^(halo|hai|hi|hey guys|assalam|selamat (pagi|siang|sore|malam|datang)|kali ini|di video|pada suatu|suatu hari|perkenalkan|jadi gini|cerita ini)\b"


def hook(ep):
    """Nilai 0-10 untuk lima hal yang bisa dihitung. Nilai akhir berat ke yang paling lemah (60% rata-rata + 40% terendah): satu bagian yang gagal memang menjatuhkan hook."""
    d = ep.w["dialog"][ep.n["dialog"][0]["id"]]; f = d["frasa"][0]; s = ep.shot[0]; kata = len(f["teks"].split()); mata = max([ep._keadaan(s, k, .1)[1]["e"]["pop"] for k in s.get("aktor", {})] or [0])
    ramai = sum(1 for x in s["aksi"] + s["kamera_aksi"] + s.get("efek", []) if x["_t"] < 1.6)
    n = {"ringkas": 10 - 2 * max(0, kata - 4), "langsung bunyi": 10 - 25 * max(0, d["mulai"] - .12), "tegang": 10 if re.search(r"[!?]", f["teks"]) else 6 if ep.n["dialog"][0].get("sorot") else 3,
         "gambar kaget": min(10, 4 + 6 * mata + (2 if ep.n["dialog"][0].get("sorot") else 0)), "ada kejadian": min(10, 2 + 2.7 * ramai)}
    if re.search(SAPAAN, f["teks"].lower()): n["tegang"] = 0
    n = {k: max(0.0, min(10.0, v)) for k, v in n.items()}; v = list(n.values()); return .6 * sum(v) / len(v) + .4 * min(v), n


def cerita(ep):
    """Aturan lucu & drama yang bisa dicek dari naskah. -> (salah, saran)"""
    n = ep.n; dg = n["dialog"]; dr = n.get("drama", {}); salah, saran = [], []; polos = lambda t: [_bersih(k) for k in t.replace("|", " ").split() if _bersih(k)]
    if re.search(SAPAAN, dg[0]["teks"].lower()): salah.append("dibuka dengan sapaan/pengantar: mulai langsung dari kejadiannya")
    for x in dg:
        if len(polos(x["teks"])) > 12: saran.append(f"{x['id']} {len(polos(x['teks']))} kata: pecah jadi dua orang atau potong (maks 12)")
    sebelum = {k for x in dg[:-1] for k in polos(x["teks"])}; bocor = [k for q in dg[-1].get("sorot", []) for k in polos(q) if k in sebelum]
    if bocor and len(dg) > 2: saran.append(f"kata punchline '{', '.join(bocor)}' sudah diucapkan sebelumnya: simpan untuk akhir")
    if len(polos(dg[-1]["teks"])) > 9: saran.append("kalimat terakhir lebih dari 9 kata: punchline jangan menjelaskan")
    if dr.get("balik") and str(dr["balik"]).strip() == str(dr.get("punchline", "")).strip(): saran.append("drama.balik sama dengan drama.punchline: punchline harus menambah satu akibat lagi")
    if n["audio"]["jalur"] == "rekam_ulang" and not str(dr.get("tanam", "")).strip(): saran.append("isi drama.tanam: benda/kalimat yang ditaruh di awal lalu dibayar di akhir")
    a = ep.shot[-1]; mulai = ep.w["dialog"][dg[-1]["id"]]["mulai"]
    if len(a.get("aktor", {})) > 1 and not any(x["_t"] >= mulai and x.get("siapa") not in (None, dg[-1]["siapa"]) for x in a["aksi"]): saran.append("punchline tanpa reaksi: beri aksi/ekspresi ke korban leluconnya")
    kpm = sum(len(polos(x["teks"])) for x in dg) / ep.durasi
    if kpm > 2.6: saran.append(f"kebanyakan omong ({kpm:.1f} kata/dtk): ganti sebagian dengan gambar/reaksi")
    for s in ep.shot:
        o, p = len(s.get("aktor", {})), len([x for x in s.get("properti", []) if not x.get("kecil")])
        if o > 3: saran.append(f"shot {s['_no'] + 1}: {o} pemeran, penonton bingung lihat siapa (maks 3)")
        if p > 4: saran.append(f"shot {s['_no'] + 1}: {p} properti tambahan, terlalu ramai (maks 4)")
    return salah, saran


def irama(f, ep):
    """Seberapa ramai gambar tiap saat, diukur dari video jadi. -> (salah, saran, info)"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(f), "-an", "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    g = np.frombuffer(r, np.uint8).reshape(-1, 160, 90).astype(np.int16); d = np.abs(np.diff(g, axis=0)).mean((1, 2)); salah, saran = [], []
    sunyi = d < .22; beku = np.zeros(len(d), bool)
    for s in ep.shot:
        for e in s.get("efek", []):
            if e["nama"] == "beku": beku[max(0, int(e["_t"] * FPS) - 2):] = True          # pose akhir yang sengaja ditahan
    pj = kini = ak = 0
    for i, q in enumerate(sunyi & ~beku):
        kini = kini + 1 if q else 0
        if kini > pj: pj, ak = kini, i
    if pj / FPS > .8: saran.append(f"gambar nyaris diam {pj / FPS:.1f} dtk (sampai detik {ak / FPS:.1f})")
    awal = next((i for i, x in enumerate(d) if x > .22), len(d)) / FPS
    if awal > .15: salah.append(f"gambar baru bergerak di detik {awal:.2f}: frame pertama harus sudah hidup")
    det = [float(d[i:i + FPS].mean()) for i in range(0, len(d) - FPS // 2, FPS)]; mx = np.percentile(det, 95); garis = "".join("▁▂▃▄▅▆▇█"[min(7, int(x / mx * 7.5))] for x in det)
    if np.argmax(det) < len(det) * .25 and max(det[len(det) // 2:]) < .6 * max(det): saran.append("puncak keramaian cuma di awal: adegan akhir perlu lebih kuat")
    return salah, saran, [f"irama gambar per detik {garis} (mulai bergerak {awal:.2f} dtk, diam terpanjang {pj / FPS:.1f} dtk)"]
