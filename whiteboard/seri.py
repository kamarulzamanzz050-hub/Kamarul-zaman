"""Catatan seri srulix tv: kerangka + lagu tiap video, dan saran buat video berikutnya.

  python3 whiteboard/seri.py                      # tabel seri + saran kerangka & lagu berikutnya
  python3 whiteboard/seri.py --kerangka K3        # saran lagu kalau kerangkanya sudah kamu pilih
  python3 whiteboard/seri.py lagu                 # daftar lagu rotasi + suasananya
  python3 whiteboard/seri.py kredit --naskah whiteboard/naskah_nunda.json   # tulis ulang music-credits.md

Aturan saran: kerangka dan lagu tidak sama dengan video sebelumnya, dan yang paling jarang dipakai didahulukan.
Penjelasan tiap kerangka: whiteboard/KERANGKA.md.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lagu  # noqa: E402
import proyek  # noqa: E402

KERANGKA = {
    "K1": "Kenapa + 3 cara",
    "K2": "Mitos vs Fakta",
    "K3": "Cerita tokoh (sebelum-sesudah)",
    "K4": "Kuis: kamu tipe yang mana?",
    "K5": "Timeline sehari",
}


def daftar_video():
    out = []
    for p in sorted(HERE.glob("naskah*.json")):
        d = json.loads(p.read_text())
        out.append({"file": p.name, "seri_ke": d.get("seri_ke", 999), "judul": d.get("judul", p.stem),
                    "kerangka": d.get("kerangka", "?"), "lagu": lagu.id_lagu(d)})
    return sorted(out, key=lambda v: (v["seri_ke"], v["file"]))


def _paling_jarang(pilihan, hitung, hindari):
    calon = [p for p in pilihan if p != hindari] or list(pilihan)
    return min(calon, key=lambda p: (hitung[p], list(pilihan).index(p)))


def saran(video, kerangka=None):
    kat = lagu.katalog()["lagu"]
    akhir = video[-1] if video else {}
    hk = Counter(v["kerangka"] for v in video)
    hl = Counter(v["lagu"] for v in video)
    if not kerangka:
        kerangka = _paling_jarang(list(KERANGKA), hk, akhir.get("kerangka"))
    cocok = [i for i, k in kat.items() if kerangka in k.get("cocok_kerangka", [])] or list(kat)
    pilih = _paling_jarang(cocok, hl, akhir.get("lagu"))
    if pilih == akhir.get("lagu"):  # semua yang cocok sama dengan video terakhir: ambil dari seluruh katalog
        pilih = _paling_jarang(list(kat), hl, akhir.get("lagu"))
    return kerangka, pilih


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("perintah", nargs="?", default="status", choices=["status", "lagu", "kredit"])
    ap.add_argument("--kerangka", choices=list(KERANGKA))
    ap.add_argument("--naskah")
    a = ap.parse_args()
    kat = lagu.katalog()["lagu"]
    if a.perintah == "lagu":
        for i, k in kat.items():
            print(f"{i:24s} {k['judul']:16s} {k['suasana']}")
            print(f"{'':24s} kerangka {', '.join(k['cocok_kerangka'])}; topik: {k['cocok_topik']}")
        return
    if a.perintah == "kredit":
        proyek.pakai(a.naskah)
        n = proyek.baca()
        print(lagu.tulis_kredit(n, proyek.keluaran(n)))
        return
    video = daftar_video()
    print(f"{'#':>3}  {'kerangka':28s} {'lagu':22s} judul")
    for v in video:
        print(f"{v['seri_ke']:>3}  {v['kerangka'] + ' ' + KERANGKA.get(v['kerangka'], ''):28s} {v['lagu']:22s} {v['judul']}")
    k, l_ = saran(video, a.kerangka)
    nomor = max([v["seri_ke"] for v in video if v["seri_ke"] != 999] or [0]) + 1
    print(f"\nSaran video #{nomor}: kerangka {k} ({KERANGKA[k]}), lagu {l_} ({kat[l_]['judul']}: {kat[l_]['suasana']})")
    print(f'Di naskah baru: "seri_ke": {nomor}, "kerangka": "{k}", "musik": {{"lagu": "{l_}"}}')


if __name__ == "__main__":
    main()
