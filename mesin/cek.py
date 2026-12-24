"""Pemeriksaan sebelum render (naskah) dan sesudah render (video jadi)."""
import json
import re
import subprocess

import numpy as np
import skia

from . import FPS, H, W
from .adegan import AKAR, Episode
from .efek_suara import SFX, SR
from .jalur import periksa
from . import mutu
from .suara import baca_audio, lufs


def cek_naskah(eid):
    """-> (salah[], saran[]). 'salah' harus dibereskan; 'saran' boleh diabaikan dengan alasan."""
    ep = Episode(eid); n = ep.n; salah = periksa(n["audio"]); saran = []
    if not 15 <= ep.durasi <= 30:
        (salah if not 7 <= ep.durasi <= 35 else saran).append(f"durasi {ep.durasi:.1f} dtk (drama pendek: 15-30)")
    kosong = [k for k in ("konflik", "hook", "balik", "punchline") if not str(n.get("drama", {}).get(k, "")).strip()]
    if kosong: (salah if n["audio"]["jalur"] == "rekam_ulang" else saran).append("isi dulu drama." + ", drama.".join(kosong) + " di naskah.json (satu konflik per episode)")
    if len({x["siapa"] for x in n["dialog"]}) < 2: saran.append("cuma satu warga yang bicara; drama butuh minimal dua")
    d = [ep.w["dialog"][x["id"]] for x in n["dialog"] if x["id"] in ep.w["dialog"]]
    if len(d) != len(n["dialog"]):
        salah.append("dialog di naskah.json tidak sama dengan waktu.json: jalankan ulang suara/transkrip")
        return salah, saran
    for x, w in zip(n["dialog"], d):
        if x["teks"].replace("|", " ").split() != " ".join(f["teks"] for f in w["frasa"]).split():
            salah.append(f"teks {x['id']} berubah setelah suara dibuat: jalankan ulang 'suara' (atau 'selaras' kalau dari transkrip)")
    if d[0]["mulai"] > .4: salah.append(f"dialog pertama baru mulai di {d[0]['mulai']:.2f} dtk; hook harus langsung (< 0.4)")
    if d[0]["akhir"] > 3.4: saran.append(f"hook selesai di {d[0]['akhir']:.1f} dtk; idealnya 2-3 dtk")
    tahan = ep.durasi - ep.akhir_suara
    if not .7 <= tahan <= 2.5: saran.append(f"jeda setelah punchline {tahan:.1f} dtk; enaknya 0.8-2.3 (waktu untuk ketawa + loop)")
    for w in d:
        for f in w["frasa"]:
            if len(f["teks"].split()) > 6 or len(f["teks"]) > 32: saran.append(f"frasa terlalu panjang untuk subtitle: \"{f['teks']}\" (pecah dengan |)")
    for i, s in enumerate(ep.shot):
        tt = sorted([max(0, s["_t"]), s["_akhir"], *[a["_t"] for a in s["aksi"] + s["kamera_aksi"] + s.get("efek", []) if s["_t"] < a["_t"] < s["_akhir"]]])
        g = max(b - a for a, b in zip(tt, tt[1:])) if len(tt) > 1 else 0
        if g > 2.8: saran.append(f"shot {i + 1} diam {g:.1f} dtk tanpa aksi baru")
    salah += bingkai(ep)
    for f in (mutu.subtitle, mutu.cerita): x = f(ep); salah += x[0]; saran += x[1]
    salah += mutu.kaki(ep); t, j, mati, asli = mutu.bibir_pas(ep); ada, jg, geser = mutu.gestur(ep); h, bagian = mutu.hook(ep); lemah = min(bagian, key=bagian.get)
    if j and t < .9 * j: salah.append(f"lip-sync: bibir menutup hanya di {t} dari {j} bunyi p/b/m")
    if mati: salah.append(f"lip-sync: mulut beku sepanjang dialog {', '.join(mati)}")
    if asli < len(d) and ep.w.get("sumber") != "tiruan": saran.append(f"{len(d) - asli} dialog belum punya waktu per huruf (lip-sync memakai perkiraan): jalankan 'suara' lagi saat ada internet")
    if jg and ada < .7 * jg: saran.append(f"hanya {ada} dari {jg} kata kunci yang diberi gestur: beri pose yang tangannya bebas")
    if h < 6.5: saran.append(f"hook lemah ({h:.1f}/10), paling lemah: {lemah}")
    ukur = [f"lip-sync: bibir menutup {t}/{j} bunyi p/b/m, waktu per huruf asli {asli}/{len(d)} dialog", f"gestur/anggukan di kata kunci {ada}/{jg}, meleset {geser * 1000:.0f} md dari suara terkeras", f"subtitle tercepat {mutu.subtitle(ep)[2]:.0f} huruf/dtk", f"hook {h:.1f}/10 (paling lemah: {lemah} {bagian[lemah]:.0f})"]
    b = luwes(ep)
    if b["diam"] > 8: saran.append(f"{b['diam']:.0f}% waktu ada pemeran yang tampak beku")
    if b["loncat"]: salah.append("gerak patah (berpindah terlalu jauh dalam 1 frame): " + "; ".join(b["loncat"][:3]))
    if len(n.get("hashtag", [])) != 2: salah.append("hashtag harus tepat 2")
    if not 1 <= len(n.get("caption", "")) <= 60: salah.append("caption wajib ada dan maksimal 60 huruf")
    for e in n.get("efek_suara", []):
        ep.waktu(e["t"])
        if e["nama"] not in SFX: salah.append(f"efek suara '{e['nama']}' tidak ada. Pilihan: {', '.join(SFX)}")
    if ep.brand["nama"] == "NAMA CHANNEL": saran.append("nama channel masih placeholder (mesin/brand.json)")
    return salah, saran + ["(ukuran) " + x for x in ukur]


def luwes(ep):
    """Ukur keluwesan dari lintasan sebenarnya: berapa % frame kepala+tangan beku, dan adakah bagian tubuh yang 'teleport'."""
    beku = total = 0; patah = []
    for s in ep.shot:
        for k in s.get("aktor", {}):
            t = np.arange(max(0, s["_t"]), s["_akhir"], 1 / FPS)
            if len(t) < 3:
                continue
            q = [ep._keadaan(s, k, x)[1] for x in t]
            P = np.array([[[d["x"] + d["skala"] * (d["p"]["px"] + d["p"][h + "x"]), d["y"] + d["skala"] * (d["p"]["py"] + d["p"][h + "y"])] for h in ("h", "lh", "rh")] for d in q])
            g = np.hypot(*np.moveaxis(np.diff(P, axis=0), 2, 0)); beku += int((g.max(1) < .25).sum()); total += len(g)
            i = np.unravel_index(g.argmax(), g.shape)
            if g[i] > 130 * q[0]["skala"]: patah.append(f"{k} di {t[i[0]]:.2f} dtk ({g[i]:.0f} px)")
    return {"diam": 100 * beku / max(1, total), "loncat": patah}


def bingkai(ep, tiap=.12):
    """Adakah pemeran yang terpotong tepi layar? Tiap pemeran digambar sendiri di kanvas yang lebih lebar, lalu dihitung bagian yang jatuh di luar.
    Kaki yang keluar di bawah boleh (setengah badan); kiri, kanan, atas tidak."""
    k0 = .1; hasil = {}
    for s in ep.shot:
        for t in np.arange(max(0, s["_t"]) + (.16 if s["_no"] else 0), s["_akhir"] - .16, tiap):
            x, y, z = ep._kamera(s, t); beku = next((e["_t"] for e in s.get("efek", []) if e["nama"] == "beku" and t >= e["_t"]), t)
            for k in s.get("aktor", {}):
                sf = skia.Surface(int(W * 3 * k0), int(H * 2 * k0)); c = sf.getCanvas(); c.clear(0); c.scale(k0, k0); c.translate(W * 1.5, H); c.scale(z, z); c.translate(-x, -y); ep.gambar_pemeran(c, s, k, beku)
                a = sf.makeImageSnapshot().toarray()[..., 3] > 128; tot = max(1, a.sum()); l, r, at, bw = int(W * k0), int(2 * W * k0), int(H * .5 * k0), int(H * 1.5 * k0)
                for sisi, v, batas in (("kiri", a[:, :l].sum(), .003), ("kanan", a[:, r:].sum(), .003), ("atas", a[:at].sum(), .01), ("bawah", a[bw:].sum(), .4)):
                    if v / tot > batas: q = hasil.setdefault((s["_no"] + 1, k, sisi), [t, 0]); q[1] = max(q[1], 100 * v / tot)
    return [f"shot {n}: {k} terpotong di {sisi} ({p:.0f}% badannya, mulai {t:.1f} dtk)" for (n, k, sisi), (t, p) in hasil.items()]


def _frame(f, ss):
    a = ["-sseof", "-0.05"] if ss == "akhir" else ["-ss", str(ss)]
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *a, "-i", str(f), "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(480, 270, 3).astype(float)


def cek_video(eid):
    ep = Episode(eid); salah, info = [], []
    vs = sorted((AKAR / "keluaran" / eid).glob(f"{eid}_UPLOAD*.mp4"))
    if not vs:
        return ["belum ada video UPLOAD"], []
    f = vs[0]; j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    dv, da = float(v["duration"]), float(a[0]["duration"]) if a else 0
    info.append(f"{f.name}: {v['width']}x{v['height']} {v['r_frame_rate']} {v['codec_name']}/{v['pix_fmt']} {dv:.2f} dtk, {int(j['format']['size']) / 1e6:.1f} MB")
    if (v["width"], v["height"]) != (1080, 1920): salah.append("ukuran bukan 1080x1920")
    if v["pix_fmt"] != "yuv420p" or v["codec_name"] != "h264": salah.append("codec bukan h264/yuv420p")
    if int(v["nb_frames"]) != ep.jml: salah.append(f"jumlah frame {v['nb_frames']} != {ep.jml}")
    if abs(dv - da) > .06: salah.append(f"panjang suara {da:.2f} != video {dv:.2f}")
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", r)[-1]); P = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r)[-1]
    if ep.n["audio"]["jalur"] == "pakai_audio":
        if I > -60: salah.append("jalur pakai_audio tapi video berisi suara! Jangan upload.")
        info.append("suara: bisu (benar untuk jalur pakai_audio)")
    else:
        info.append(f"suara: {I} LUFS, puncak {P} dBTP")
        r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-af", "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
        sn = [(float(a), float(b)) for a, b in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", r)]
        if sn: salah.append("ada hening mati: " + ", ".join(f"{a:.1f}-{b:.1f} dtk" for a, b in sn) + " (rapatkan 'jeda'/'sela', atau isi 'suasana')")
        x = baca_audio(f); L = {k: lufs(x[int(d["mulai"] * SR):int(d["akhir"] * SR)]) for k, d in ep.w["dialog"].items()}; m = float(np.median(list(L.values())))
        info.append("keras tiap dialog: " + " ".join(f"{k} {v:.1f}" for k, v in L.items()) + f" (selisih {max(L.values()) - min(L.values()):.1f} LU)")
        jauh = [k for k, v in L.items() if abs(v - m) > 2]
        if jauh: salah.append(f"keras suara dialog {', '.join(jauh)} beda lebih dari 2 LU dari yang lain")
        if abs(I + 14) > 1.5: salah.append(f"keras suara {I} LUFS (target -14)")
        if float(P) > -.5: salah.append(f"puncak {P} dBTP terlalu tinggi")
    b = np.abs(_frame(f, 0) - _frame(f, "akhir")).mean(); info.append(f"loop: beda frame awal/akhir {b:.1f} dari 255")
    if ep.loop.get("mode") in ("geser", "lingkar") and b > 9: salah.append("loop tidak mulus")
    x = mutu.irama(f, ep); salah += x[0]; info += x[2] + x[1]
    l = np.mean([(_frame(f, dv * u) @ [.2126, .7152, .0722]).mean() for u in (.1, .3, .5, .7, .9)]); info.append(f"terang rata-rata {l:.0f}/255")
    if l < 70: salah.append("gambar terlalu gelap untuk HP")
    return salah, info
