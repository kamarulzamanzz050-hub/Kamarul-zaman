"""python3 -m mesin <perintah>   (lihat README.md / .claude/skills/animasi-lucu/SKILL.md)"""
import argparse
import json
import re
import sys

from .adegan import AKAR
from .jalur import JALUR


def info_tautan(url):
    """Judul + pemilik lewat oEmbed resmi (YouTube/TikTok). Tidak mengunduh video/suara apa pun."""
    import requests
    from urllib.parse import quote
    h = re.sub(r"^https?://(www\.|m\.|vt\.|vm\.)?", "", url)
    ep = "https://www.youtube.com/oembed?format=json&url=" if h.startswith(("youtube.com", "youtu.be")) else "https://www.tiktok.com/oembed?url=" if h.startswith("tiktok.com") else None
    if not ep:
        return {}
    try:
        r = requests.get(ep + quote(url, safe=""), timeout=20); r.raise_for_status(); d = r.json()
        return {"judul": d.get("title", ""), "pemilik": d.get("author_name", "")}
    except Exception as e:
        print(f"  (info tautan tidak bisa diambil: {type(e).__name__})"); return {}


def baru(a):
    d = AKAR / "episode" / a.id
    if d.exists():
        raise SystemExit(f"{d} sudah ada")
    n = json.loads((AKAR / "mesin/data/template_naskah.json").read_text())
    n["judul"] = a.judul or a.id; n["audio"]["jalur"] = a.jalur
    if a.tautan:
        i = info_tautan(a.tautan); n["audio"].update(tautan=a.tautan, judul_sound=i.get("judul", ""), pemilik=i.get("pemilik", ""))
        print(f"Sound   : {i.get('judul') or '(isi sendiri di naskah.json)'}\nPemilik : {i.get('pemilik') or '(isi sendiri)'}")
    d.mkdir(parents=True); (d / "naskah.json").write_text(json.dumps(n, ensure_ascii=False, indent=2))
    print(f"Dibuat: {d / 'naskah.json'}\nJalur : {JALUR[a.jalur]['judul']}\nRisiko: {JALUR[a.jalur]['risiko']}")
    if a.tautan:
        print("\nTautan hanya dicatat; mesin tidak mengunduh audio orang.\n"
              f"  - Mau pakai sound aslinya  : pastikan ada tombol 'Gunakan audio', lalu beri rekaman layarnya untuk dianalisis: python3 -m mesin transkrip {a.id} FILE\n"
              f"  - Mau dibuat ulang/parodi  : tulis dialog versimu di naskah.json, jalur rekam_ulang, lalu: python3 -m mesin suara {a.id}")


def cetak(salah, lain, judul):
    print(f"== {judul} ==")
    for x in salah: print("  SALAH :", x)
    for x in lain: print("  -", x)
    if not salah: print("  LOLOS")
    return not salah


def main():
    p = argparse.ArgumentParser(prog="python3 -m mesin", description="Mesin drama pendek Warga Kompor"); s = p.add_subparsers(dest="p", required=True)
    q = s.add_parser("baru", help="buat episode kosong"); q.add_argument("id"); q.add_argument("--judul"); q.add_argument("--tautan"); q.add_argument("--jalur", default="rekam_ulang", choices=JALUR)
    q = s.add_parser("transkrip", help="file audio/video -> dialog + waktu per frasa"); q.add_argument("id"); q.add_argument("file"); q.add_argument("--dari", type=float, default=0.0); q.add_argument("--sampai", type=float); q.add_argument("--peran", help="urutan pemeran per suara, mis. pakde,jangkung")
    q = s.add_parser("suara", help="buat suara dialog (TTS / rekaman / tiruan)"); q.add_argument("id"); q.add_argument("--rekaman", help="folder berisi d1.m4a, d2.m4a, ... (rekaman suara sendiri)"); q.add_argument("--tiruan", action="store_true", help="tanpa kredit, untuk cek timing")
    for k, h in (("selaras", "pasang ulang teks yang diedit ke waktu hasil transkrip"), ("cek", "periksa naskah + video"), ("storyboard", "lembar gambar per adegan"), ("dengar", "transkrip video jadi: kata mana yang tidak terdengar")):
        s.add_parser(k, help=h).add_argument("id")
    q = s.add_parser("lembar", help="lembar frame berurutan: periksa gerak, atau mulut dengan --muka"); q.add_argument("id"); q.add_argument("dari", nargs="?", default="0", help="detik atau jangkar, mis. @d1:hilang"); q.add_argument("--n", type=int, default=24); q.add_argument("--langkah", type=float, default=1 / 30); q.add_argument("--muka", choices=("pakrt", "pakde", "tante", "jangkung"))
    q = s.add_parser("render", help="render + paket upload"); q.add_argument("id"); q.add_argument("--cepat", action="store_true", help="setengah ukuran, untuk pratinjau")
    s.add_parser("jalur", help="jelaskan 4 jalur audio dan risikonya"); s.add_parser("daftar", help="daftar pose, ekspresi, latar, properti, efek")
    a = p.parse_args()
    if a.p == "baru": baru(a)
    elif a.p == "transkrip":
        from .suara import transkrip
        dg, w = transkrip(a.id, a.file, a.dari, a.sampai, a.peran.split(",") if a.peran else None)
        for d in dg:
            for f in w["dialog"][d["id"]]["frasa"]: print(f"{f['mulai']:6.2f} - {f['akhir']:5.2f}  {d['id']} {d['siapa']:9} {f['teks']}")
    elif a.p == "suara":
        from .suara import buat
        w = buat(a.id, "rekaman" if a.rekaman else "tiruan" if a.tiruan else "tts", a.rekaman)
        for k, d in w["dialog"].items():
            for f in d["frasa"]: print(f"{f['mulai']:6.2f} - {f['akhir']:5.2f}  {k}  {f['teks']}")
    elif a.p == "selaras":
        from .suara import selaras
        selaras(a.id); print("waktu.json diselaraskan")
    elif a.p == "cek":
        from .cek import cek_naskah, cek_video
        ok = cetak(*cek_naskah(a.id), "NASKAH")
        if (AKAR / "keluaran" / a.id).exists() and list((AKAR / "keluaran" / a.id).glob("*_UPLOAD*.mp4")): ok = cetak(*cek_video(a.id), "VIDEO") and ok
        sys.exit(0 if ok else 1)
    elif a.p == "storyboard":
        from .render import storyboard
        print(storyboard(a.id))
    elif a.p == "lembar":
        from .render import lembar
        print(lembar(a.id, a.dari, a.n, a.langkah, a.muka))
    elif a.p == "dengar":
        from .suara import dengar
        h, n, ada = dengar(a.id); print(f"terdengar {n - len(h)}/{n} kata" + (f"; tidak terdengar: {', '.join(h)}" if h else "")); print("  " + " ".join(ada)); sys.exit(1 if len(h) > n * .1 else 0)
    elif a.p == "render":
        from .cek import cek_naskah, cek_video
        from .render import render
        if not cetak(*cek_naskah(a.id), "NASKAH"): sys.exit("Render dibatalkan: bereskan yang SALAH dulu.")
        for f in render(a.id, a.cepat): print(f)
        if not a.cepat and not cetak(*cek_video(a.id), "VIDEO"): sys.exit(1)
    elif a.p == "jalur":
        for k, j in JALUR.items(): print(f"\n[{k}] {j['judul']}\n  Video : {j['video']}\n  Risiko: {j['risiko']}")
    else:
        from .efek_suara import SFX
        from .adegan import TRANSISI
        from .latar import LATAR
        from .properti import PEGANG, PROP
        from .suara import EFEK
        from .rig import EKSP, PEMERAN, POSE
        for n, x in (("pemeran", PEMERAN), ("pose", POSE), ("ekspresi", EKSP), ("latar", LATAR), ("properti", PROP), ("pegang", PEGANG), ("efek_suara", SFX), ("efek gambar", ["zoom", "getar", "beku", "garis_kejut", "teks", "tanya", "seru"]), ("transisi", TRANSISI), ("efek dialog", EFEK)): print(f"{n:12}: {', '.join(x)}")


if __name__ == "__main__":
    main()
