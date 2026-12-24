"""python3 -m unittest tes.tes_mesin   -- tanpa internet, tanpa kredit, < 1 menit."""
import json
import shutil
import unittest

import numpy as np
import skia

from mesin.adegan import AKAR, Episode
from mesin.cek import cek_naskah
from mesin.efek_suara import SFX, ambil
from mesin.jalur import JALUR, periksa
from mesin.latar import LATAR, PROP
from mesin.rig import EKSP, PEMERAN, POSE, eksp, gambar, gerak_pose, pose
from mesin.suara import _pasangkan, buat, campur, kelompokkan, selaras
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

    def test_episode_contoh(self):
        ep = Episode("ep001_otw"); self.assertEqual(cek_naskah("ep001_otw")[0], [])
        self.assertAlmostEqual(ep.waktu("@d1.2.akhir+0.5"), ep.w["dialog"]["d1"]["frasa"][1]["akhir"] + .5)
        for x in ("@d9", "@d1.7", "besok"):
            self.assertRaises(ValueError, ep.waktu, x)
        a, b = (ep.gambar_frame(t, .25).makeImageSnapshot().toarray().astype(float) for t in (0, ep.durasi - 1 / 30))
        self.assertLess(np.abs(a - b).mean(), 4)
        t = ep.w["dialog"]["d1"]["kata"][0]; self.assertGreater(max(ep.bicara("pakde", t["mulai"] + i * .02)[0] for i in range(9)), .3)
        self.assertEqual(ep.bicara("jangkung", t["mulai"])[0], 0)

    def test_episode_baru_dan_jalur_bisu(self):
        d, o = AKAR / "episode/_tes", AKAR / "keluaran/_tes"
        try:
            d.mkdir(); n = json.loads((AKAR / "mesin/data/template_naskah.json").read_text()); n["audio"]["asal_naskah"] = "orisinal"
            (d / "naskah.json").write_text(json.dumps(n)); w = buat("_tes", "tiruan"); Episode("_tes").gambar_frame(1, .2)
            self.assertGreater(w["dialog"]["d2"]["mulai"], w["dialog"]["d1"]["akhir"])
            n["dialog"][0]["teks"] = "Kalimat hook | yang sudah diedit."; (d / "naskah.json").write_text(json.dumps(n))
            self.assertTrue(any("berubah" in x for x in cek_naskah("_tes")[0])); selaras("_tes")
            self.assertFalse(any("berubah" in x for x in cek_naskah("_tes")[0]))
            n["audio"].update(jalur="pakai_audio", judul_sound="x"); (d / "naskah.json").write_text(json.dumps(n))
            self.assertIsNone(campur(Episode("_tes"), o / "x.wav")); self.assertRaises(SystemExit, buat, "_tes")
        finally:
            shutil.rmtree(d, ignore_errors=True); shutil.rmtree(o, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
