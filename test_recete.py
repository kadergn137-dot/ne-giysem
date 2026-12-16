import random
import unittest

import katalog as k
import moda
import recete


class ReceteTest(unittest.TestCase):
    def test_tum_tariflerin_katalogda_karsiligi_var(self):
        self.assertEqual(set(recete.TARIFLER), set(moda.IMZA))
        for stil, tarifler in recete.TARIFLER.items():
            self.assertTrue(30 <= len(tarifler) <= 50)
            self.assertEqual(len(tarifler), len(set(tarifler)))
            for i, tarif in enumerate(tarifler, 1):
                with self.subTest(stil=stil, no=i):
                    self.assertEqual(len(tarif), 4)
                    self.assertTrue(tarif[1] and tarif[3])
                    ortak = None
                    for kat, modeller in zip(recete.KATLAR, tarif):
                        if not modeller:
                            continue
                        adaylar = [p for p in k.KATALOG if p["kategori"] == kat
                                   and moda.model(p) in modeller and moda.uygun(p)
                                   and recete.uygun(p, stil)]
                        self.assertTrue(adaylar)
                        if kat == "ust":
                            self.assertTrue(all(bool(p.get("tek_parca")) == (not tarif[2])
                                                for p in adaylar))
                        kosullar = {(b, a) for p in adaylar for b in p["hava"] for a in p["amac"]}
                        ortak = kosullar if ortak is None else ortak & kosullar
                    self.assertTrue(ortak)

    def test_ilk_on_tarif_ve_katmanlar(self):
        from araclar.moda_kontrol import ornek
        for stil in recete.TARIFLER:
            secilen = set()
            for i in range(10):
                iz = {}
                t, cins, kombin = ornek(k, stil, i, iz)
                kod = iz["recete"]
                self.assertTrue(kod and kod.startswith(stil + "-"))
                secilen.add(kod)
                tarif = recete.TARIFLER[stil][int(kod.split("-")[-1]) - 1]
                for p in kombin:
                    self.assertIn(p["cinsiyet"], ("hepsi", cins))
                    self.assertIn(k.hava_bandi(t), p["hava"])
                    if p["kategori"] != "aksesuar":
                        self.assertIn("gunluk", p["amac"])
                        self.assertIn(moda.model(p), tarif[recete.KATLAR.index(p["kategori"])])
                        self.assertTrue(recete.uygun(p, stil))
            self.assertGreaterEqual(len(secilen), 3)

    def test_sicakta_ince_alternatif(self):
        for amac in ("gunluk", "is", "date"):
            for yagmur in (0, 100):
                for seed in range(10):
                    c = k.kombin_sec(40, amac, "notr", yagmur, random.Random(seed))
                    self.assertFalse(any("sicaklik_cezasi" in p for p in c))
                    self.assertFalse(yagmur and any(p.get("yagmur_riski") for p in c))

    def test_ayakkabi_renkleri(self):
        ayakkabi = [p for p in k.KATALOG if p["kategori"] == "ayakkabi"]
        self.assertEqual({moda.model(p) for p in ayakkabi}, set(moda.AYAKKABI))
        self.assertEqual({moda.model(p) for p in ayakkabi if moda.uygun(p)}, set(moda.AYAKKABI))
        self.assertFalse(moda.uygun(k.URUNLER[1022]))
        self.assertTrue(moda.uygun(k.URUNLER[1029]))

    def test_ozellik_filtreleri(self):
        p = next(p for p in k.KATALOG if moda.model(p) == 65 and p["renk"] == "Siyah")
        self.assertTrue(recete.uygun(p, "elegant"))
        for degisim in ({"malzeme": "polar"}, {"kesim": "kapüşonlu"},
                        {"resmiyet": 1}, {"renk": "Turkuaz"}):
            self.assertFalse(recete.uygun(dict(p, **degisim), "elegant"))

    def test_tekrar_ve_dar_havuz(self):
        for stil in recete.TARIFLER:
            ilk = k.gecmisle_sec(15, "gunluk", "kadin", 0, [], random.Random(7), profil=stil)
            son = k.gecmisle_sec(15, "gunluk", "kadin", 0, [k.ana_kimlik(ilk)],
                                random.Random(7), profil=stil)
            self.assertNotEqual(k.ana_kimlik(ilk), k.ana_kimlik(son))
        iz = {}
        c = k.gecmisle_sec(-10, "resmi", "erkek", 100, [], random.Random(1),
                           profil="streetwear", iz=iz)
        self.assertIsNone(iz["recete"])
        self.assertTrue(k.KIS_ROLLERI <= {p.get("aksesuar_rolu") for p in c})