"""Baca naskah cerita (YAML), cek isinya terhadap manifest, dan rapikan jadi data siap render."""
from pathlib import Path

import yaml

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
                animasi=anim, suara=d.get("suara"), balik=bool(d.get("balik", False)), putar=float(d.get("putar", 0)))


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
                masuk=d.get("masuk", "pop"), gerak=gerak, suara=d.get("suara"))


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


def _suara(d, where):
    from suara import SFX
    out = []
    for x in _list(d):
        if isinstance(x, str):
            nama, _, t = x.partition("@")
            x = {"nama": nama.strip(), "t": t or 0}
        nama = x.get("nama")
        if nama not in SFX:
            raise NaskahError(f"{where}: suara '{nama}' tidak ada.{saran(nama, SFX)} (pilihan: {', '.join(SFX)})")
        out.append(dict(nama=nama, t=float(x.get("t", 0)), vol=float(x.get("vol", 1.0)), durasi=x.get("durasi")))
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


def muat(path, A):
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise NaskahError(f"Format YAML salah di {path.name}: {e}")
    if not isinstance(data, dict) or not data.get("adegan"):
        raise NaskahError(f"{path.name}: butuh 'judul' dan daftar 'adegan'.")
    musik = data.get("musik")
    if musik:
        mp = (path.parent / musik) if not Path(musik).is_absolute() else Path(musik)
        if not mp.exists():
            raise NaskahError(f"File musik '{musik}' tidak ditemukan.")
        musik = mp
    out = dict(judul=data.get("judul", path.stem), musik=musik, vol_musik=float(data.get("vol_musik", 0.22)),
               fps=int(data.get("fps", 30)), adegan=[])
    for i, s in enumerate(data["adegan"], 1):
        where = f"Adegan {i}"
        dur = _num(s.get("durasi"), "durasi", where)
        bg_slug = s.get("background", s.get("latar"))
        try:
            bg = A.cari_bg(bg_slug)
        except AsetError as e:
            raise NaskahError(f"{where}: {e}")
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
                  suara=_suara(s.get("suara"), where))
        for j, b in enumerate(_list(s.get("balon")), 1):
            w = f"{where} balon #{j}"
            if b.get("tokoh") not in ids:
                raise NaskahError(f"{w}: balon butuh 'tokoh' yang ada di adegan ini.")
            mulai, selesai = _waktu(b, dur, w)
            jenis = _pilih(b.get("jenis", "kata"), {"kata", "teriak", "pikiran"}, "jenis", w)
            sc["balon"].append(dict(tokoh=b["tokoh"], teks=str(b.get("teks", "")), jenis=jenis, mulai=mulai,
                                    selesai=selesai, lebar=float(b.get("lebar", 600)),
                                    sisi=b.get("sisi", "auto"), suara=b.get("suara")))
        out["adegan"].append(sc)
    return out
