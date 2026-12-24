"""python3 -m unittest tes.tes_mesin   -- tanpa internet, tanpa kredit, < 1 menit."""
import json
import shutil
import unittest

import numpy as np
import skia

from mesin.adegan import AKAR, Episode
from mesin import bibir, mutu
from mesin.cek import bingkai, cek_naskah, luwes
from mesin.efek_suara import SFX, ambil
from mesin.jalur import JALUR, periksa
from mesin.gerak import berjalan, pegas
from mesin.latar import DEPAN, LATAR
from mesin.properti import PEGANG, PROP
from mesin.rig import EKSP, PEMERAN, POSE, eksp, gambar, gerak_pose, pose, di_muka
from mesin.suara import SR, _pasangkan, buat, campur, kelompokkan, lufs, rapatkan, samakan, selaras
from mesin.teks import font, susun

K = lambda t, a, b, s="A": {"teks": t, "mulai": a, "akhir": b, "suara": s}


class Tes(unittest.TestCase):
    def test_semua_pose_ekspresi_latar_tergambar(self):
        for k in PEMERAN:
            for a, n in [(p, "netral") for p in POSE] + [("diam", e) for e in EKSP]:
                s = skia.Surface(270, 480); c = s.getCanvas(); c.clear(0xFFFFFFFF); c.scale(.25, .25)
                gambar(c, k, gerak_pose(a, pose(a, k), .3), eksp(n), .3, 540, 1300)
                self.assertGreater((s.makeImageSnapshot().toarray()[..., :3] < 250).mean(), .02, (k, a, n))
        for f in [*LATAR.values()]:
            f(skia.Surface(10, 10).getCanvas(), 1.0, {"nama": "X"})
        for f in PROP.values():
            f(skia.Surface(10, 10).getCanvas(), 1.0)
        for f in [*DEPAN.values(), *PEGANG.values()]:
            f(skia.Surface(10, 10).getCanvas(), 1.0)

    def test_kaki_menapak_tidak_meluncur(self):
        T = np.arange(0, 3, 1 / 60)
        for x0, x1, m in ((100, 700, 6), (900, 500, 3), (0, 90, 2)):
            x, a, b, _, _ = berjalan(T, .3, 1.8, x0, x1, m, 30); A, B = a[:, 0] + x, b[:, 0] + x
            self.assertAlmostEqual(x[-1], x1, places=3); self.assertAlmostEqual(A[-1], x1, places=3); self.assertAlmostEqual(B[-1], x1, places=3)
            for dunia, tinggi in ((A, a[:, 1]), (B, b[:, 1])):                     # kaki di tanah = posisinya di dunia tetap
                g = np.abs(np.diff(dunia)); napak = (tinggi[1:] == 0) & (tinggi[:-1] == 0); self.assertLess(g[napak].max(), 1e-6)
            self.assertLess(np.abs(np.diff(x)).max(), abs(x1 - x0) / 60)           # tidak ada lompatan

    def test_pegas_punya_antisipasi_dan_lewat(self):
        X = np.zeros((180, 1)); X[30:] = 100.0; y = pegas(X, np.array([3.0]), np.array([.5]), np.array([-1.3]))[:, 0]
        self.assertLess(y.min(), -2); self.assertGreater(y.max(), 104); self.assertAlmostEqual(y[-1], 100, delta=1)

    def test_drama_wajib_punya_konflik(self):
        d = AKAR / "episode/_tes2"
        try:
            d.mkdir(); n = json.loads((AKAR / "mesin/data/template_naskah.json").read_text()); n["audio"]["asal_naskah"] = "orisinal"; n["drama"]["punchline"] = ""
            (d / "naskah.json").write_text(json.dumps(n)); buat("_tes2", "tiruan"); self.assertTrue(any("drama.punchline" in x for x in cek_naskah("_tes2")[0]))
        finally:
            shutil.rmtree(d, ignore_errors=True); shutil.rmtree(AKAR / "keluaran/_tes2", ignore_errors=True)

    def test_jalur_hak_cipta(self):
        self.assertTrue(periksa({"jalur": "unduh_saja"}))
        for j in JALUR:
            self.assertTrue(periksa({"jalur": j}), j)
        self.assertEqual(periksa({"jalur": "rekam_ulang", "asal_naskah": "orisinal"}), [])
        self.assertTrue(periksa({"jalur": "rekam_ulang", "asal_naskah": "dari video orang"}))
        self.assertTrue(periksa({"jalur": "rekam_ulang", "asal_naskah": "parodi: ya"}))
        b = {"jalur": "bebas_lisensi", "file": "x.mp3", "sumber": "s"}
        self.assertTrue(periksa({**b, "lisensi": "CC BY-NC 4.0"})); self.assertEqual(periksa({**b, "lisensi": "CC0"}), [])

    def test_transkrip_jadi_frasa(self):
        d = kelompokkan([K("Kamu", 0, .2), K("di", .25, .3), K("mana?", .35, .6), K("Cepat", .7, .9), K("Iya", 1.0, 1.2, "B"), K("bentar", 2.5, 2.8, "B")])
        self.assertEqual([[" ".join(k["teks"] for k in f) for f in x["frasa"]] for x in d], [["Kamu di mana?", "Cepat"], ["Iya"], ["bentar"]])

    def test_pasangkan_beda_jumlah_kata(self):
        f = _pasangkan("Oh ya? | Coba klakson.", [K("Oh", 0, .5), K("iya", .5, 1), K("coba", 1, 2)])
        self.assertEqual([len(x) for x in f], [2, 2]); w = [k for x in f for k in x]
        self.assertTrue(all(a["akhir"] <= b["mulai"] + 1e-6 for a, b in zip(w, w[1:]))); self.assertAlmostEqual(w[-1]["akhir"], 2)

    def test_subtitle_selalu_muat(self):
        for t in ("Tin", "Pertanggungjawabannya mengkhawatirkan", "Kalau besok gajian saya traktir semua ya"):
            b, uk = susun(t, 92, 900); self.assertLessEqual(len(b), 2)
            self.assertTrue(all(font(uk).measureText(" ".join(x)) <= 905 for x in b), t)

    def test_efek_suara(self):
        for n in SFX:
            x = ambil(n); self.assertTrue(np.isfinite(x).all() and 0 < np.abs(x).max() < 1, n)

    def test_hening_dirapatkan_dan_keras_disamakan(self):
        nada = lambda d, a: a * np.sin(2 * np.pi * 300 * np.arange(int(d * SR)) / SR)
        x = np.concatenate([nada(.5, .3), np.zeros(int(.7 * SR)), nada(.5, .3)])
        y, k = rapatkan(x, [K("satu", 0, .5), K("dua", 1.2, 1.7)])
        self.assertAlmostEqual(len(y) / SR, 1.16, delta=.03); self.assertAlmostEqual(k[1]["mulai"], .66, delta=.03); self.assertAlmostEqual(k[1]["akhir"], 1.16, delta=.03)
        self.assertAlmostEqual(lufs(samakan(nada(1, .02))), lufs(samakan(nada(1, .6))), delta=.3)

    def test_bingkai_menangkap_pemeran_terpotong(self):
        ep = Episode("ep001_otw"); s = ep.shot[0]; ep.shot = [s]; self.assertEqual(bingkai(ep), [])
        s["kamera_aksi"] = []; s["kamera"] = {"x": 540, "y": 985, "zoom": 1.4}
        self.assertTrue(any("pakde terpotong di kiri" in x for x in bingkai(ep)))

    def test_bibir_menutup_dan_tidak_bergetar(self):
        self.assertEqual(["".join(c for c, _ in bibir.eja(k)) for k in ("RT!", "OTW", "5", "...Pak", "HILANG!")], ["erte", "otewe", "lima", "pak", "hilang"])
        d = {"mulai": 0.0, "akhir": 1.4, "keras": [1.0] * 42, "kata": [K("bapak", 0, .5), K("mampu", .55, 1.0), K("pindah", 1.0, 1.4)]}
        G = bibir.bentuk(d); self.assertTrue(all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(G, G[1:])))                       # tanpa celah
        self.assertTrue(all(q[2] - q[1] > .06 for q in G[:-1]), G); self.assertGreaterEqual(sum(q[0] == "A" for q in G), 5)     # b p m p p
        J = bibir.lintasan(d); O = np.array([bibir.pada(J, i / 30)[0] for i in range(43)])
        for f, a, _ in bibir.bunyi(d):                                                                                    # di frame 30 fps, bukan cuma di atas kertas
            if f in "pbm": self.assertLess(O[max(0, int(a * 30) - 2):int(a * 30) + 3].min(), .08, (f, a))
        self.assertGreater(O.max(), .8); self.assertEqual(bibir.pada(J, 5), bibir.DIAM)

    def test_bicara_menang_atas_ekspresi(self):
        ng = {**eksp("ngamuk")}; A, D = (*bibir.BENTUK["A"], 1, 1), (*bibir.BENTUK["D"], 1, 1)
        self.assertLess(bibir.terlihat(ng, A)[0], .05); self.assertGreater(bibir.terlihat(ng, D)[0], .9); self.assertEqual(bibir.terlihat(ng, bibir.DIAM)[0], ng["mo"])

    def test_waktu_huruf_ikut_digeser(self):
        f = _pasangkan("...Tin tin.", [{**K("Tin,", 0, .4), "h": [0, .1, .2]}, {**K("tin!", .5, .9), "h": [.5, .6, .7]}])
        self.assertEqual([k["h"] for k in f[0]], [[0, .1, .2], [.5, .6, .7]]); self.assertNotIn("h", _pasangkan("Tiin", [{**K("Tin", 0, .4), "h": [0, .1, .2]}])[0][0])

    def test_qc_menangkap_yang_jelek(self):
        ep = Episode("ep001_otw"); self.assertEqual(mutu.cerita(ep), ([], [])); self.assertEqual(mutu.subtitle(ep)[0], []); self.assertEqual(mutu.kaki(ep), [])
        t, j, mati, asli = mutu.bibir_pas(ep); self.assertEqual((t, mati, asli), (j, [], 8)); a, n, geser = mutu.gestur(ep); self.assertGreaterEqual(a, .8 * n); self.assertLess(geser, .05); bagus = mutu.hook(ep)[0]
        ep.n["sub_uk"] = 150; ep.shot[0]["sub_y"] = 820; self.assertTrue(any("menutupi mata" in x for x in mutu.subtitle(ep)[0])); del ep.n["sub_uk"]
        ep.n["dialog"][0]["teks"] = "Halo semuanya, kali ini kita mau cerita soal Jangkung yang hilang kemarin sore di kampung"; ep.w["dialog"]["d1"]["frasa"][0]["teks"] = "Halo semuanya, kali ini kita mau cerita"
        self.assertTrue(any("sapaan" in x for x in mutu.cerita(ep)[0])); self.assertLess(mutu.hook(ep)[0], bagus - 3)
        ep.n["dialog"][-1]["sorot"] = ["Jangkung"]; self.assertTrue(any("punchline" in x and "Jangkung".lower() in x for x in mutu.cerita(ep)[1]))
        ep.bicara = lambda k, t: (*bibir.BENTUK["D"], 1, 1); self.assertEqual(len(mutu.bibir_pas(ep)[2]), 8)                # mulut menganga terus = beku

    def test_benda_di_tangan_tidak_bolak_balik_depan_belakang(self):
        ep = Episode("ep001_otw")
        for s in ep.shot:
            for k in s["aktor"]:
                f = [di_muka(k, q["p"], 1, True) for st, q in (ep._keadaan(s, k, t) for t in np.arange(max(0, s["_t"]), s["_akhir"], 1 / 30)) if st["pegang"]]
                self.assertLessEqual(sum(a != b for a, b in zip(f, f[1:])), 1, (s["_no"], k))

    def test_episode_contoh(self):
        ep = Episode("ep001_otw"); self.assertEqual(cek_naskah("ep001_otw")[0], [])
        self.assertAlmostEqual(ep.waktu("@d2.2.akhir+0.5"), ep.w["dialog"]["d2"]["frasa"][1]["akhir"] + .5)
        self.assertEqual(ep.waktu("@d1:hilang"), ep.w["dialog"]["d1"]["kata"][-1]["mulai"])
        q = luwes(ep); self.assertLess(q["diam"], 10); self.assertEqual(q["loncat"], [])
        for x in ("@d9", "@d1.7", "@d1:motor", "besok"):
            self.assertRaises(ValueError, ep.waktu, x)
        a, b = (ep.gambar_frame(t, .25).makeImageSnapshot().toarray().astype(float) for t in (0, ep.durasi - 1 / 30))
        self.assertLess(np.abs(a - b).mean(), 4)
        t = ep.w["dialog"]["d1"]["kata"][0]; self.assertGreater(max(ep.bicara("pakrt", t["mulai"] + i * .02)[0] for i in range(9)), .3)
        self.assertEqual(ep.bicara("jangkung", t["mulai"])[0], 0)

    def test_episode_baru_dan_jalur_bisu(self):
        d, o = AKAR / "episode/_tes", AKAR / "keluaran/_tes"
        try:
            d.mkdir(); n = json.loads((AKAR / "mesin/data/template_naskah.json").read_text()); n["audio"]["asal_naskah"] = "orisinal"
            (d / "naskah.json").write_text(json.dumps(n)); w = buat("_tes", "tiruan"); Episode("_tes").gambar_frame(1, .2)
            self.assertGreater(w["dialog"]["d2"]["mulai"], w["dialog"]["d1"]["akhir"])
            n["dialog"][0]["teks"] = "Ada yang | hilang lagi."; (d / "naskah.json").write_text(json.dumps(n))
            self.assertTrue(any("berubah" in x for x in cek_naskah("_tes")[0])); selaras("_tes")
            self.assertFalse(any("berubah" in x for x in cek_naskah("_tes")[0]))
            n["audio"].update(jalur="pakai_audio", judul_sound="x"); (d / "naskah.json").write_text(json.dumps(n))
            self.assertIsNone(campur(Episode("_tes"), o / "x.wav")); self.assertRaises(SystemExit, buat, "_tes")
        finally:
            shutil.rmtree(d, ignore_errors=True); shutil.rmtree(o, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
