import hashlib
import json
import unittest
from pathlib import Path

import app
import katalog as k

ROOT = Path(__file__).resolve().parent


def oku(ad):
    return json.loads((ROOT / "veri" / (ad + ".json")).read_text(encoding="utf8"))


class TamKatalogTest(unittest.TestCase):
    def test_onceki_urunler(self):
        eski = sorted((u for u in oku("urunler") if u["id"] <= 1119), key=lambda u: u["id"])
        self.assertEqual(len(eski), 271)
        veri = json.dumps(eski, ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(veri).hexdigest(),
                         "9a02174d8b730aecda3cef739f37fb82c3c7c0deca40932764eeb8baa2df62c3")

    def test_pilot_pikselleri(self):
        ids = [1000, 1005, 1010, 1015, 1020, 1025, 1030, 1035, 1040, 1045, 1050, 25,
               1055, 42, 48, 50, 1060, 1065, 1070, 58, 1075, 1080, 1085, 85, 2, 21, 27, 6,
               1090, 1095, 1100, 123]
        ozet = "".join(hashlib.sha256((ROOT / f"public/urunler/{i}.webp").read_bytes()).hexdigest()
                       for i in ids)
        self.assertEqual(hashlib.sha256(ozet.encode()).hexdigest(),
                         "9245579a1b7919bec9ec4d93f3c296844ba449c6c2a2a8f98a9bc39cecf0a8d9")

    def test_model_renk_ve_kapsam(self):
        veri = oku("gorseller")
        self.assertGreaterEqual(len(k.URUNLER), 640)
        self.assertEqual(set(k.URUNLER), {g["id"] for g in veri["gorseller"]})
        modeller = {}
        for g in veri["gorseller"]:
            u = k.URUNLER[g["id"]]
            self.assertEqual(u["webp"], g["dosya"] + "?v=" + g["sha256"][:10])
            if "temel_model" in g:
                self.assertEqual((u["model_id"], u["renk"]), (g["temel_model"], g["renk"]))
            else:
                self.assertIn(g["kaynak"], ("atlas-1", "atlas-2"))
            self.assertTrue(veri["kaynaklar"][g["kaynak"]]["kosullar"])
            hucre = (g["kaynak"], g["cell"])
            self.assertEqual(modeller.setdefault(u["model_id"], hucre), hucre)
        self.assertGreaterEqual(len(modeller), 120)
        self.assertEqual(len(set(modeller.values())), len(modeller))

    def test_teknik_yedek(self):
        istemci = app.app.test_client()
        for u in {u["model_id"]: u for u in k.KATALOG}.values():
            with istemci.get(f'/yedek/{u["id"]}.svg') as cevap:
                self.assertEqual(cevap.mimetype, "image/svg+xml")
                self.assertTrue(cevap.data.startswith(b"<svg"))
        self.assertEqual(istemci.get("/yedek/999999.svg").status_code, 404)
