import random
import unittest
from unittest.mock import patch

import app
import katalog


class OturumTest(unittest.TestCase):
    def setUp(self):
        self.veri = {"sehir": "Test", "hissedilen": 40, "yagmur": 0}
        hava = patch.object(app, "hava_verisi_al", return_value=(self.veri, None))
        hava.start()
        self.addCleanup(hava.stop)
        self.a = app.app.test_client()
        self.b = app.app.test_client()

    def hazir(self, istemci, amac="resmi", cinsiyet="erkek"):
        yanit = istemci.get("/kombin", query_string={"amac": amac, "cinsiyet": cinsiyet})
        self.assertEqual(yanit.status_code, 200)
        return self.gecmis(istemci, "hazir")

    def gecmis(self, istemci, tur):
        with istemci.session_transaction() as oturum:
            return next((v for ad, v in oturum.items() if ad.startswith(tur + "_")), [])

    def dolap(self, istemci, ust):
        with istemci.session_transaction() as oturum:
            kapsam = next(ad[6:] for ad in oturum if ad.startswith("hazir_"))
        return istemci.post("/dolap-kombin", json={
            "kapsam": kapsam, "havuzlar": [[], ust, ["123-3"], []]})

    def test_iki_oturum_ve_iki_gecmis(self):
        ilk = self.hazir(self.a)
        self.assertFalse(self.gecmis(self.b, "hazir"))
        self.assertEqual(self.dolap(self.a, ["123-1"]).status_code, 200)
        kayit = self.gecmis(self.a, "dolap")
        self.assertEqual(ilk, self.gecmis(self.a, "hazir"))
        self.hazir(self.b)
        self.assertFalse(self.gecmis(self.b, "dolap"))
        self.dolap(self.b, ["123-2"])
        self.hazir(self.a)
        self.assertEqual(kayit, self.gecmis(self.a, "dolap"))
        self.assertNotEqual(kayit, self.gecmis(self.b, "dolap"))
        self.assertEqual(len(self.gecmis(self.b, "hazir")), 1)

    def test_besli_yenileme(self):
        for i in range(15):
            onceki = self.gecmis(self.a, "hazir")
            yeni = self.hazir(self.a)
            self.assertNotIn(yeni[-1], onceki)
            self.assertEqual(len(yeni), min(5, i + 1))
        self.veri.update(hissedilen=-8, yagmur=100)
        ids = self.hazir(self.a)[-1]
        self.assertTrue(all(isinstance(i, int) and katalog.URUNLER[i]["kategori"] != "aksesuar"
                            for i in ids))

    def test_filtreler(self):
        self.hazir(self.a)
        for t, amac, cins, yagmur in [(39, "resmi", "erkek", 0), (39, "is", "erkek", 0),
                                      (39, "is", "kadin", 0), (39, "is", "kadin", 80)]:
            self.dolap(self.a, ["123-1"])
            self.veri.update(hissedilen=t, yagmur=yagmur)
            self.assertEqual(len(self.hazir(self.a, amac, cins)), 1)
            self.assertFalse(self.gecmis(self.a, "dolap"))

    def test_dar_dolap_ve_silinen_parca(self):
        self.hazir(self.a)
        ust = ["123-1", "123-2"]
        diziler = [self.dolap(self.a, ust).get_json()["secim"] for _ in range(6)]
        self.assertNotEqual(diziler[0], diziler[1])
        self.assertEqual(diziler, diziler[:2] * 3)
        self.assertTrue(all("123-3" in d for d in diziler))
        for _ in range(2):
            tek = self.dolap(self.a, ust[:1]).get_json()["secim"]
            self.assertIn(ust[0], tek)
            self.assertNotIn(ust[1], tek)

    def test_dolap_besli_ve_veri_siniri(self):
        self.hazir(self.a)
        for _ in range(12):
            eski = self.gecmis(self.a, "dolap")
            yanit = self.dolap(self.a, ["123-" + str(i) for i in range(10, 16)])
            self.assertNotIn(yanit.get_json()["secim"], eski)
        self.assertEqual(len(self.gecmis(self.a, "dolap")), 5)
        self.assertEqual(self.dolap(self.a, ["data:image/jpeg;base64,abc"]).status_code, 400)
        self.assertEqual(self.dolap(self.a, ["123-1", "123-1"]).status_code, 400)
        self.assertEqual(self.b.post("/dolap-kombin", json={"kapsam": "", "havuzlar": []}).status_code, 409)

    def test_hazir_en_eski_ve_aksesuar(self):
        a, b = katalog.KATALOG[:2]
        aks = next(p for p in katalog.KATALOG if p["kategori"] == "aksesuar")
        adaylar = [(90, [a, aks], 100, 90, 90), (91, [b], 100, 90, 90)]
        rng = random.Random(1)
        self.assertEqual(katalog._cesitli_sec(adaylar, rng, [[a["id"]]]), [b])
        gecmis = [[b["id"]], [a["id"]]]
        self.assertIsNone(katalog._cesitli_sec(adaylar, rng, gecmis, genislet=True))
        self.assertEqual(katalog._cesitli_sec(adaylar, rng, gecmis), [b])

    def test_https_cerezi(self):
        yanit = self.a.get("/kombin", base_url="https://localhost")
        for bayrak in ("Secure", "HttpOnly", "SameSite=Lax"):
            self.assertIn(bayrak, yanit.headers["Set-Cookie"])
