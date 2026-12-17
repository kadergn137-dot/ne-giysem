import random
import unittest
from itertools import combinations, product

import katalog as k
import koleksiyon
import moda
import recete


class KoleksiyonTest(unittest.TestCase):
    tercihler = ("kadin", "erkek", "notr")

    def sec(self, profil, tercih, t, seed, yagmur=0, gecmis=()):
        return k.gecmisle_sec(t, "gunluk", tercih, yagmur, gecmis,
                              random.Random(seed), profil=profil)

    def test_stil_bazinda_kesim_ve_model(self):
        for stil in recete.TARIFLER:
            with self.subTest(stil=stil):
                fark = 0
                for t, seed in product((15, 21), range(6)):
                    imzalar = []
                    for tercih in self.tercihler:
                        c = self.sec(stil, tercih, t, seed)
                        imzalar.append(tuple((p["model_id"], p["kesim"]) for p in c
                                             if p["kategori"] in ("ust", "dis", "alt")))
                    fark += len(set(imzalar)) == 3
                self.assertGreaterEqual(fark, 6)

    def test_koleksiyon_model_yuvalari(self):
        self.assertEqual(set(koleksiyon.ODAK), set(recete.TARIFLER))
        for stil, tarifler in recete.TARIFLER.items():
            self.assertEqual(set(koleksiyon.ODAK[stil]), set(self.tercihler))
            for tarif in tarifler:
                for kat, modeller in zip(recete.KATLAR, tarif):
                    for numara in modeller:
                        self.assertEqual(k.MODELLER[f"M-{numara:04}"]["kategori"], kat)

    def test_ortak_parcalar_ve_tercih_sinirlari(self):
        modeller = {}
        for tercih in self.tercihler:
            seri = [self.sec(s, tercih, t, seed) for s,t,seed in
                    product(recete.TARIFLER, (15, 27), range(3))]
            parcalar = [p for c in seri for p in c if p["kategori"] != "aksesuar"]
            self.assertTrue(all(p["cinsiyet"] in ("hepsi", tercih) for p in parcalar))
            modeller[tercih] = {moda.model(p) for p in parcalar}
        self.assertTrue(set.intersection(*modeller.values()))
        self.assertTrue(modeller["kadin"] & {97, 98, 99, 100, 101, 110})
        self.assertTrue(modeller["erkek"] & {23, 105, 106, 112})

    def test_gecmis_ve_hava(self):
        for tercih in self.tercihler:
            ilk = self.sec("streetwear", tercih, -5, 42, 100)
            yeni = self.sec("streetwear", tercih, -5, 42, 100, [k.ana_kimlik(ilk)])
            self.assertNotEqual(k.ana_kimlik(ilk), k.ana_kimlik(yeni))
            for c in (ilk, yeni):
                self.assertTrue(k.KIS_ROLLERI | {"yagis"} <= {p.get("aksesuar_rolu") for p in c})
                self.assertTrue(all("cok_soguk" in p["hava"] for p in c))
                self.assertTrue(any(p.get("soguk_ayakkabi") for p in c))

    def test_onbellek_tercihleri_karistirmaz(self):
        for a,b in combinations(self.tercihler, 2):
            ilk = self.sec("smart_casual", a, 15, 12)
            self.sec("smart_casual", b, 15, 12)
            tekrar = self.sec("smart_casual", a, 15, 12)
            self.assertEqual(k.ana_kimlik(ilk), k.ana_kimlik(tekrar))
