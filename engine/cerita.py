"""Baca naskah cerita (YAML), cek isinya terhadap manifest, dan rapikan jadi data siap render."""
from pathlib import Path

import yaml

import narasi as N
import suara as S
from aset import AsetError, saran

POSISI_EFEK = {"atas_kepala", "samping_kepala", "pojok_kepala", "keliling_kepala", "mata", "samping_mulut",
               "belakang_badan", "kaki", "titik_tabrakan", "dekat_objek", "penunjuk", "samping_tokoh",
               "layar_penuh", "tangan", "depan"}
ANIMASI_EFEK = {"pop", "putar", "melayang", "kedip", "denyut", "getar", "tidak"}
SUASANA = {"normal", "gelap", "merah", "senja", "malam"}
TRANSISI = {"potong", "hitam", "putih"}
GAYA_TEKS = {"biasa", "besar", "kecil"}
MASUK = {"tidak", "pop", "kiri", "kanan", "bawah"}


class NaskahError(ValueError):
    pass


def _list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def _num(v, nama, where, default=None):
    if v is None:
        if default is None:
            raise NaskahError(f"{where}: '{nama}' wajib diisi.")
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        raise NaskahError(f"{where}: '{nama}' harus angka, bukan '{v}'.")


def _pilih(v, boleh, nama, where):
    if v not in boleh:
        raise NaskahError(f"{where}: {nama} '{v}' tidak dikenal.{saran(v, boleh)} (pilihan: {', '.join(sorted(boleh))})")
    return v


def _waktu(d, dur, where):
    mulai = _num(d.get("mulai"), "mulai", where, 0.0)
    selesai = _num(d.get("selesai"), "selesai", where, dur)
    if not (0 <= mulai < dur + 1e-6):
        raise NaskahError(f"{where}: mulai={mulai} di luar durasi adegan ({dur} detik).")
    return mulai, max(mulai, min(selesai, dur))


def _visual(A, tokoh, d, where):
    """Satu tampilan tokoh: pose / animasi / ekspresi."""
    n = sum(k in d for k in ("pose", "animasi", "ekspresi"))
    if n > 1:
        raise NaskahError(f"{where}: pilih salah satu: pose, animasi, atau ekspresi.")
    if "animasi" not in d and any(k in d for k in ("mundur", "ulang", "kecepatan")):
        raise NaskahError(f"{where}: mundur / ulang / kecepatan hanya untuk 'animasi'.")
    try:
        if "animasi" in d:
            a = A.cari_anim(tokoh, d["animasi"])
            kec = _num(d.get("kecepatan"), "kecepatan", where, 1.0)
            if kec <= 0:
                raise NaskahError(f"{where}: kecepatan harus lebih dari 0 (1 = normal, 2 = dua kali lebih cepat).")
            ulang = d.get("ulang")
            return dict(jenis="animasi", ref=a, kecepatan=kec, mundur=bool(d.get("mundur", False)),
                        ulang=None if ulang is None else bool(ulang))
        if "ekspresi" in d:
            if tokoh != "stiko":
                raise AsetError("ekspresi close-up baru tersedia untuk stiko.")
            return dict(jenis="ekspresi", ref=A.cari("ekspresi", d["ekspresi"]))
        return dict(jenis="pose", ref=A.cari_pose(tokoh, d.get("pose", "master" if tokoh != "stiko" else "berdiri")))
    except AsetError as e:
        raise NaskahError(f"{where}: {e}")


def _tokoh(A, d, dur, where, ids):
    if not isinstance(d, dict) or "id" not in d:
        raise NaskahError(f"{where}: tiap tokoh butuh 'id' (contoh: id: stiko).")
    tid = d["id"]
    if tid not in A.tokoh:
        raise NaskahError(f"{where}: tokoh '{tid}' tidak ada.{saran(tid, A.tokoh)}")
    if tid in ids:
        raise NaskahError(f"{where}: tokoh '{tid}' muncul dua kali di adegan yang sama.")
    ids.add(tid)
    w = f"{where} ({tid})"
    t = dict(id=tid, visual=[(0.0, _visual(A, tid, d, w))],
             x=_num(d.get("x"), "x", w, 540), y=d.get("y"), skala=_num(d.get("skala"), "skala", w, 1.0),
             hadap=_pilih(d.get("hadap", "kanan"), {"kanan", "kiri"}, "hadap", w),
             masuk=_pilih(d.get("masuk", "tidak"), MASUK, "masuk", w),
             goyang=bool(d.get("goyang", False)), napas=bool(d.get("napas", True)),
             kedip=bool(d.get("kedip", True)), lapisan=int(d.get("lapisan", 0)),
             mulai=_waktu(d, dur, w)[0], gerak=[], loncat=[], bicara=[], hadap_ganti=[])
    for g in _list(d.get("ganti")):
        tg = _num(g.get("t"), "t", w + " ganti")
        t["visual"].append((tg, _visual(A, tid, g, w + f" ganti t={tg}")))
        if "hadap" in g:
            t["hadap_ganti"].append((tg, _pilih(g["hadap"], {"kanan", "kiri"}, "hadap", w)))
    t["visual"].sort(key=lambda v: v[0])
    for g in _list(d.get("gerak")):
        t["gerak"].append(dict(ke_x=_num(g.get("ke_x"), "ke_x", w + " gerak", t["x"]),
                               ke_y=g.get("ke_y"), mulai=_num(g.get("mulai"), "mulai", w + " gerak", 0),
                               durasi=_num(g.get("durasi"), "durasi", w + " gerak", 1.0),
                               gaya=g.get("gaya", "halus")))
    for g in _list(d.get("loncat")):
        t["loncat"].append(dict(t=_num(g.get("t"), "t", w + " loncat", 0), tinggi=_num(g.get("tinggi"), "tinggi", w, 120),
                                durasi=_num(g.get("durasi"), "durasi", w, 0.45)))
    b = d.get("bicara")
    if b is True:
        t["bicara"].append((0.0, dur))
    elif isinstance(b, list) and b and not isinstance(b[0], list):
        t["bicara"].append((float(b[0]), float(b[1])))
    elif isinstance(b, list):
        t["bicara"] += [(float(x[0]), float(x[1])) for x in b]
    return t


def _efek(A, d, dur, where, ids):
    if isinstance(d, str):
        d = {"nama": d}
    try:
        ref = A.cari("efek", d.get("nama"))
    except AsetError as e:
        raise NaskahError(f"{where}: {e}")
    mulai, selesai = _waktu(d, dur, where)
    nempel = d.get("nempel")
    if nempel is not None and nempel not in ids:
        raise NaskahError(f"{where}: efek '{ref['slug']}' nempel ke '{nempel}', tapi tokoh itu tidak ada di adegan ini.")
    posisi = d.get("posisi", ref["posisi"])
    _pilih(posisi, POSISI_EFEK, "posisi", where)
    anim = d.get("animasi")
    if anim is not None:
        _pilih(anim, ANIMASI_EFEK, "animasi", where)
    return dict(ref=ref, nempel=nempel, posisi=posisi, x=d.get("x"), y=d.get("y"), dx=float(d.get("dx", 0)),
                dy=float(d.get("dy", 0)), ukuran=float(d.get("ukuran", 1.0)), mulai=mulai, selesai=selesai,
                animasi=anim, suara=_nama_suara(d.get("suara"), where), balik=bool(d.get("balik", False)),
                putar=float(d.get("putar", 0)))


def _props(A, d, dur, where, ids):
    if isinstance(d, str):
        d = {"nama": d}
    try:
        ref = A.cari("props", d.get("nama"))
    except AsetError as e:
        raise NaskahError(f"{where}: {e}")
    mulai, selesai = _waktu(d, dur, where)
    nempel = d.get("nempel")
    if nempel is not None and nempel not in ids:
        raise NaskahError(f"{where}: props '{ref['slug']}' nempel ke '{nempel}', tapi tokoh itu tidak ada di adegan ini.")
    g = d.get("gerak")
    gerak = None
    if g:
        ke = g.get("ke")
        if not (isinstance(ke, list) and len(ke) == 2):
            raise NaskahError(f"{where}: gerak props butuh 'ke: [x, y]'.")
        gerak = dict(ke=[float(ke[0]), float(ke[1])], mulai=_num(g.get("mulai"), "mulai", where, mulai),
                     durasi=_num(g.get("durasi"), "durasi", where, 1.0), lengkung=float(g.get("lengkung", 0)),
                     putar=float(g.get("putar", 0)), gaya=g.get("gaya", "linear"))
    return dict(ref=ref, x=d.get("x"), y=d.get("y"), tinggi=d.get("tinggi"), putar=float(d.get("putar", 0)),
                mulai=mulai, selesai=selesai, nempel=nempel, posisi=d.get("posisi", "atas_kepala"),
                lapisan=d.get("lapisan", "depan"), balik=bool(d.get("balik", False)), goyang=bool(d.get("goyang", False)),
                masuk=d.get("masuk", "pop"), gerak=gerak, suara=_nama_suara(d.get("suara"), where))


def _teks(d, dur, where):
    out = []
    for i, x in enumerate(_list(d)):
        if isinstance(x, (str, int, float)):
            x = {"isi": str(x)}
        if not x.get("isi"):
            continue
        mulai, selesai = _waktu(x, dur, where + " teks")
        out.append(dict(isi=str(x["isi"]), gaya=_pilih(x.get("gaya", "biasa"), GAYA_TEKS, "gaya", where),
                        mulai=mulai if "mulai" in x else 0.1, selesai=selesai, y=float(x.get("y", 300))))
    return out


KUNCI_NARATOR = {"penyedia", "suara", "model", "kecepatan", "stabil", "mirip", "gaya", "pembicara", "jeda", "rapat"}


def _narator(d):
    d = d or {}
    if not isinstance(d, dict):
        raise NaskahError("'narator' harus berisi pengaturan, contoh: narator: {suara: denas}")
    salah = set(d) - KUNCI_NARATOR
    if salah:
        k = next(iter(salah))
        raise NaskahError(f"narator: '{k}' tidak dikenal.{saran(k, KUNCI_NARATOR)}")
    cfg = dict(N.BAWAAN)
    for k in ("penyedia", "suara", "model"):
        if k in d:
            cfg[k] = str(d[k])
    if "stabil" not in d and not N.v3(cfg["model"]):
        cfg["stabil"] = 0.5  # model lama terlalu liar di 0
    for k in ("kecepatan", "stabil", "mirip", "gaya"):
        if k in d:
            cfg[k] = _num(d[k], k, "narator")
    if "rapat" in d:
        cfg["rapat"] = False if d["rapat"] in (False, None, 0) else _num(d["rapat"], "rapat", "narator")
    _pilih(cfg["penyedia"], N.PENYEDIA, "penyedia", "narator")
    if not 0.7 <= cfg["kecepatan"] <= 1.2:
        raise NaskahError("narator: kecepatan suara harus antara 0.7 dan 1.2 (1 = normal).")
    return cfg, d.get("pembicara"), _num(d.get("jeda"), "jeda", "narator", 0.2)


def _narasi_mentah(s, base, where):
    """Potongan narasi satu adegan (belum ada audionya)."""
    v = s.get("narasi")
    if v is None:
        return []
    out = []
    for j, x in enumerate(_list(v), 1):
        if isinstance(x, str):
            x = {"teks": x}
        w = f"{where} narasi #{j}"
        if not isinstance(x, dict) or not str(x.get("teks", "")).strip():
            raise NaskahError(f"{w}: narasi butuh 'teks'.")
        f = x.get("file")
        if f is not None:
            f = (base / f) if not Path(f).is_absolute() else Path(f)
        take = int(x.get("take", 1))
        if take < 1:
            raise NaskahError(f"{w}: take mulai dari 1.")
        out.append(dict(teks=str(x["teks"]).strip(), file=f, suara=x.get("suara"), w=w, take=take,
                        pembicara=x.get("pembicara", s.get("pembicara", "_bawaan")),
                        mulai=None if x.get("mulai") is None else _num(x["mulai"], "mulai", w)))
    return out


def _siapkan_narasi(data, base, cfg, boleh_buat, log):
    """Buat / ambil dari cache semua narasi naskah, berurutan (teks sebelum & sesudahnya dikirim ke TTS
    supaya intonasi antar adegan nyambung)."""
    per = [_narasi_mentah(s, base, f"Adegan {i}") for i, s in enumerate(data["adegan"], 1)]
    semua = [n for p in per for n in p]
    for k, n in enumerate(semua):
        c = dict(cfg, suara=str(n["suara"])) if n["suara"] else cfg
        if n["file"] is None and c["penyedia"] == "file":
            raise NaskahError(f"{n['w']}: penyedia 'file' butuh 'file: path/audio.mp3' di tiap narasi.")
        sebelum = N.teks_konteks(semua[k - 1]["teks"]) if k else ""
        sesudah = N.teks_konteks(semua[k + 1]["teks"]) if k + 1 < len(semua) else ""
        try:
            n.update(N.siapkan(n["teks"], c, sebelum, sesudah, file=n["file"], boleh_buat=boleh_buat, log=log,
                               take=n["take"]))
        except N.NarasiError as e:
            raise NaskahError(f"{n['w']}: {e}")
    return per


def _subtitle_cfg(v):
    if v is False:
        return None
    d = v if isinstance(v, dict) else {}
    kotak = d.get("kotak", "#E8352E")  # kotak di belakang kata yang sedang diucapkan (warna syal Stiko)
    return dict(y=float(d.get("y", 1300)), ukuran=int(d.get("ukuran", 84)), kapital=bool(d.get("kapital", False)),
                maks_kata=int(d.get("maks_kata", 3)), maks_huruf=int(d.get("maks_huruf", 18)),
                kotak=_warna(kotak) if kotak else None)


def _warna(v):
    v = str(v).lstrip("#")
    if len(v) != 6:
        raise NaskahError(f"warna '{v}' harus format #RRGGBB.")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def _kamera_otomatis(tokoh, sc, no, benda=()):
    """Kamera untuk adegan bernarasi tanpa 'kamera': framing lebih dekat ke tokoh, pelan maju / mundur
    bergantian tiap adegan supaya gambar tidak diam."""
    if not tokoh:
        return dict(zoom=[1.0, 1.06] if no % 2 else [1.06, 1.0], fokus=None, goyang=[], miring=0.0, gaya="halus")
    xs = [t["x"] for t in tokoh] + [g["ke_x"] for t in tokoh for g in t["gerak"]]
    xs += [float(x) for x in benda if x is not None and 0 <= float(x) <= 1080]  # props / efek berposisi tetap
    tinggi = 718 * sc["char_scale"] * max(t["skala"] for t in tokoh)
    lebar = max(xs) - min(xs) + 0.55 * tinggi
    z = max(1.0, min(1.35, 0.9 * 1080 / lebar))
    if any(v["jenis"] == "ekspresi" for t in tokoh for _, v in t["visual"]):
        z = min(z, 1.06)
    zoom = [max(1.0, z * 0.9), z] if no % 2 else [z, max(1.0, z * 0.9)]
    y_kaki = min(float(t["y"]) if t["y"] is not None else sc["stand_y"] for t in tokoh)
    fokus = [(max(xs) + min(xs)) / 2, y_kaki - 0.5 * tinggi + 80]
    return dict(zoom=zoom, fokus=fokus, goyang=[], miring=0.0, gaya="halus")


def _subtitle(segs, dur, cfg):
    """Potongan subtitle adegan (waktu lokal adegan)."""
    pot = []
    for n in segs:
        for c in N.potong_subtitle(n["kata"], cfg["maks_kata"], cfg["maks_huruf"]):
            pot.append(dict(t0=n["mulai"] + c[0]["t0"], akhir_kata=n["mulai"] + c[-1]["t1"],
                            kata=tuple((k["teks"], k["sorot"]) for k in c),
                            waktu=tuple(n["mulai"] + k["t0"] for k in c)))
    pot.sort(key=lambda p: p["t0"])
    for i, p in enumerate(pot):
        nxt = pot[i + 1]["t0"] if i + 1 < len(pot) else dur
        # tampil sampai potongan berikutnya muncul, kecuali ada jeda panjang
        p["t1"] = min(dur, nxt if nxt - p["akhir_kata"] < 0.6 else p["akhir_kata"] + 0.35)
    return pot


def _nama_suara(v, where):
    """Nama efek suara (rumus atau stinger pustaka); None = bawaan, False = tanpa suara."""
    if v is None or v is False:
        return v
    if not S.ada_efek(str(v)):
        pil = S.nama_efek()
        raise NaskahError(f"{where}: suara '{v}' tidak ada.{saran(str(v), pil)} (pilihan: {', '.join(pil)})")
    return str(v)


def _suara(d, where):
    out = []
    for x in _list(d):
        if isinstance(x, str):
            nama, _, t = x.partition("@")
            x = {"nama": nama.strip(), "t": t or 0}
        nama = _nama_suara(x.get("nama"), where)
        if not nama:
            raise NaskahError(f"{where}: suara butuh 'nama'.")
        out.append(dict(nama=nama, t=float(x.get("t", 0)), vol=float(x.get("vol", 1.0)), durasi=x.get("durasi")))
    return out


_BELUM_PUSTAKA = " Pustaka suara belum dibuat: python3 asset_pipeline/buat_suara.py"


def _musik(v, base, where):
    """Nama musik pustaka (lucu, tegang, ...) atau path file sendiri -> Path. False / 'tidak' = hening."""
    if v in (None, False, "tidak"):
        return None
    v = str(v)
    f = S.file_pustaka("musik", v)
    if f:
        return f
    mp = Path(v) if Path(v).is_absolute() else base / v
    if mp.exists():
        return mp
    pil = list(S.pustaka()["musik"])
    raise NaskahError(f"{where}: musik '{v}' tidak ada di pustaka dan file-nya tidak ditemukan.{saran(v, pil)}"
                      + (f" (pilihan: {', '.join(pil)})" if pil else _BELUM_PUSTAKA))


def _latar_suara(v, bg_slug, where):
    """Suara latar tempat (ambience): nama pustaka, 'otomatis' (ikut background), atau False."""
    if v in (None, False, "tidak"):
        return None
    v = str(v)
    if v == "otomatis":
        nama = S.pustaka()["latar_background"].get(bg_slug)
        return S.file_pustaka("latar", nama) if nama else None
    f = S.file_pustaka("latar", v)
    if not f:
        pil = list(S.pustaka()["latar"])
        raise NaskahError(f"{where}: latar_suara '{v}' tidak ada.{saran(v, pil)}"
                          + (f" (pilihan: otomatis, {', '.join(pil)})" if pil else _BELUM_PUSTAKA))
    return f


def _segmen(isi):
    """[(durasi, file|None), ...] per adegan -> segmen (t0, t1, file, vol); adegan berurutan dengan file sama
    digabung supaya musik tidak mulai ulang."""
    out, t = [], 0.0
    for dur, f in isi:
        if f is not None and out and out[-1][2] == f and abs(out[-1][1] - t) < 1e-6:
            out[-1] = (out[-1][0], t + dur, f, 1.0)
        elif f is not None:
            out.append((t, t + dur, f, 1.0))
        t += dur
    return out


def _kamera(d, ids, where):
    d = d or {}
    z = d.get("zoom", 1.0)
    z = [float(z), float(z)] if not isinstance(z, list) else [float(z[0]), float(z[-1])]
    if min(z) < 1.0:
        raise NaskahError(f"{where}: zoom minimal 1.0.")
    fokus = d.get("fokus")
    if isinstance(fokus, str) and fokus not in ids:
        raise NaskahError(f"{where}: kamera fokus ke '{fokus}', tapi tokoh itu tidak ada di adegan ini.")
    goyang = []
    for g in _list(d.get("goyang")):
        if isinstance(g, (int, float)):
            g = {"t": g}
        goyang.append(dict(t=float(g.get("t", 0)), kuat=float(g.get("kuat", 28)), durasi=float(g.get("durasi", 0.45))))
    return dict(zoom=z, fokus=fokus, goyang=goyang, miring=float(d.get("miring", 0)), gaya=d.get("gaya", "halus"))


def muat(path, A, boleh_buat=True, log=print):
    """boleh_buat=False: narasi harus sudah ada di cache (dipakai proses render paralel)."""
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise NaskahError(f"Format YAML salah di {path.name}: {e}")
    if not isinstance(data, dict) or not data.get("adegan"):
        raise NaskahError(f"{path.name}: butuh 'judul' dan daftar 'adegan'.")
    musik = _musik(data.get("musik"), path.parent, "musik")
    latar_bawaan = data.get("latar_suara", False)
    cfg, pembicara_bawaan, jeda_bawaan = _narator(data.get("narator"))
    narasi = _siapkan_narasi(data, path.parent, cfg, boleh_buat, log)
    ada_narasi = any(narasi)
    sub = _subtitle_cfg(data.get("subtitle", True)) if ada_narasi else None
    dinamis = bool(data.get("dinamis", ada_narasi))
    out = dict(judul=data.get("judul", path.stem), musik=[], vol_musik=float(data.get("vol_musik", 0.22)),
               latar=[], vol_latar=float(data.get("vol_latar", 0.25)),
               vol_narasi=float(data.get("vol_narasi", 1.0)), fps=int(data.get("fps", 30)), adegan=[],
               narator=cfg, subtitle=sub, dinamis=dinamis)
    isi_musik, isi_latar = [], []
    for i, s in enumerate(data["adegan"], 1):
        where = f"Adegan {i}"
        segs = narasi[i - 1]
        t = 0.03
        for n in segs:  # potongan narasi berurutan, kecuali diberi 'mulai'
            n["mulai"] = t if n["mulai"] is None else n["mulai"]
            t = n["mulai"] + n["bicara_akhir"] + 0.2
        akhir = max((n["mulai"] + n["bicara_akhir"] for n in segs), default=0.0)
        if s.get("durasi") in (None, "auto"):
            if not segs:
                raise NaskahError(f"{where}: 'durasi' wajib diisi (adegan tanpa narasi).")
            dur = round(akhir + _num(s.get("jeda"), "jeda", where, jeda_bawaan), 2)
        else:
            dur = _num(s.get("durasi"), "durasi", where)
            if dur < akhir - 0.05:
                raise NaskahError(f"{where}: narasinya {akhir:.1f} detik, durasi adegan cuma {dur}. "
                                  "Hapus 'durasi' biar ngikut narasi, atau perbesar.")
        bg_slug = s.get("background", s.get("latar"))
        try:
            bg = A.cari_bg(bg_slug)
        except AsetError as e:
            raise NaskahError(f"{where}: {e}")
        if "musik" in s:  # ganti suasana musik mulai adegan ini (berlaku ke adegan berikutnya)
            musik = _musik(s["musik"], path.parent, f"{where} musik")
        isi_musik.append((dur, musik))
        isi_latar.append((dur, _latar_suara(s.get("latar_suara", latar_bawaan), bg["slug"], f"{where} latar_suara")))
        stand_y, char_scale = bg["stand_y"], bg["char_scale"]
        if bg.get("wilayah"):
            wi = int(s.get("wilayah", 0))
            reg = bg["wilayah"][wi]
            stand_y, char_scale = reg["stand_y"], reg["char_scale"]
        ids = set()
        tokoh = [_tokoh(A, t, dur, f"{where} tokoh #{j}", ids) for j, t in enumerate(_list(s.get("tokoh")), 1)]
        sc = dict(no=i, durasi=dur, bg=bg, stand_y=stand_y or 1550, char_scale=char_scale,
                  tokoh=tokoh,
                  efek=[_efek(A, e, dur, f"{where} efek #{j}", ids) for j, e in enumerate(_list(s.get("efek")), 1)],
                  props=[_props(A, p, dur, f"{where} props #{j}", ids) for j, p in enumerate(_list(s.get("props")), 1)],
                  balon=[], teks=_teks(s.get("teks"), dur, where),
                  kamera=_kamera(s.get("kamera"), ids, where),
                  suasana=_pilih(s.get("suasana", "normal"), SUASANA, "suasana", where),
                  transisi=_pilih(s.get("transisi", "potong"), TRANSISI, "transisi", where),
                  suara=_suara(s.get("suara"), where), narasi=[], subtitle=[], subtitle_cfg=sub,
                  dinamis=dinamis and s.get("dinamis", True) is not False, sorot_t=[])
        if sc["dinamis"] and "kamera" not in s:
            benda = [b["x"] for b in sc["props"] + sc["efek"] if not b["nempel"] and b.get("posisi") != "layar_penuh"]
            sc["kamera"] = _kamera_otomatis(tokoh, sc, i, benda)
        for n in segs:
            pb = n["pembicara"]
            if pb == "_bawaan":
                pb = pembicara_bawaan if pembicara_bawaan in ids else None
            elif pb in (None, False, "tidak"):
                pb = None
            elif pb not in ids:
                raise NaskahError(f"{n['w']}: pembicara '{pb}' tidak ada di adegan ini.{saran(pb, ids)}")
            if pb and (pb, "mulut") not in A.anim:
                log(f"  catatan: {where}: {pb} belum punya sheet mulut, narasinya jalan tanpa lip-sync.")
            sc["narasi"].append(dict(mulai=n["mulai"], durasi=n["durasi"], x=n["x"], vis=n["vis"],
                                     kata=n["kata"], pembicara=pb, teks=n["teks"]))
        if sub and s.get("subtitle", True) is not False and segs:
            sc["subtitle"] = _subtitle(segs, dur, sub)
            sc["subtitle_y"] = sub["y"]
            if isinstance(s.get("subtitle"), dict) and "y" in s["subtitle"]:
                sc["subtitle_y"] = _num(s["subtitle"]["y"], "subtitle y", where)
            elif any(v["jenis"] == "ekspresi" for t in tokoh for _, v in t["visual"]):
                sc["subtitle_y"] = max(sub["y"], 1610)  # close-up: jangan menutupi mulut
        for n in segs:  # awal tiap kelompok kata **sorotan**: kamera 'nendang' sedikit
            for a, b in zip([None] + n["kata"][:-1], n["kata"]):
                if b["sorot"] and not (a and a["sorot"]):
                    sc["sorot_t"].append(n["mulai"] + b["t0"])
        for j, b in enumerate(_list(s.get("balon")), 1):
            w = f"{where} balon #{j}"
            if b.get("tokoh") not in ids:
                raise NaskahError(f"{w}: balon butuh 'tokoh' yang ada di adegan ini.")
            mulai, selesai = _waktu(b, dur, w)
            jenis = _pilih(b.get("jenis", "kata"), {"kata", "teriak", "pikiran"}, "jenis", w)
            sc["balon"].append(dict(tokoh=b["tokoh"], teks=str(b.get("teks", "")), jenis=jenis, mulai=mulai,
                                    selesai=selesai, lebar=float(b.get("lebar", 600)),
                                    sisi=b.get("sisi", "auto"), suara=_nama_suara(b.get("suara"), w)))
        sc["musik"], sc["latar_suara"] = musik, isi_latar[-1][1]
        out["adegan"].append(sc)
    out["musik"], out["latar"] = _segmen(isi_musik), _segmen(isi_latar)
    return out
