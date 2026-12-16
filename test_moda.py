"""Editoryal karşı örnekler ve motorun çıktısı için bağımsız kontroller."""
import random
import unittest

import katalog as k
import moda


def parcalar(*numaralar):
    return [next(p for p in k.KATALOG if moda.model(p) == n) for n in numaralar]


class ModaTest(unittest.TestCase):
    def karsilastir(self, profil, iyi, zayif):
        self.assertLess(moda.ceza(parcalar(*iyi), 18, profil),
                        moda.ceza(parcalar(*zayif), 18, profil))

    def test_old_money(self):
        self.karsilastir("old_money", (47, 52, 55, 42), (72, 85, 104, 116))

    def test_streetwear(self):
        self.karsilastir("streetwear", (48, 84, 54, 43), (48, 84, 54, 45))

    def test_smart_casual(self):
        self.karsilastir("smart_casual", (7, 51, 55, 39), (7, 85, 104, 39))

    def test_minimalist(self):
        self.karsilastir("minimalist", (5, 14, 20, 44), (72, 88, 20, 44))

    def test_vintage(self):
        self.karsilastir("vintage", (49, 14, 100, 44), (9, 14, 104, 120))

    def test_elegant(self):
        self.karsilastir("elegant", (67, 57, 108, 30), (79, 57, 104, 116))

    def test_paleti_olmayan_model_yok(self):
        self.assertEqual(set(k.MODEL_PALETLERI), set(k.MODELLER))
        self.assertTrue(all(k.MODEL_PALETLERI.values()))
        for p in parcalar(26, 40, 42, 45, 115):
            self.assertFalse(moda.uygun(dict(p, renk="Turuncu")))
            self.assertTrue(moda.uygun(dict(p, renk="Kahverengi")))

    def test_boyun_korumasi(self):
        acik, kapali = parcalar(86), parcalar(11)
        self.assertLess(moda.atki(9, 0, kapali, None), moda.atki(9, 0, acik, None))
        self.assertGreater(moda.atki(12, 34, acik, None), moda.atki(12, 0, acik, None))
        self.assertEqual(moda.atki(-5, 0, kapali, "minimalist"), 1)

    def test_uretilen_kombinler(self):
        for profil in moda.IMZA:
            seri = [k.gecmisle_sec(18, "gunluk", "notr", 0, [], random.Random(i), profil=profil)
                    for i in range(20)]
            with self.subTest(profil=profil):
                self.assertTrue(any(all(p["kategori"] != "aksesuar" for p in c) for c in seri))
                self.assertFalse(any(p.get("aksesuar_rolu") == "boyun" for c in seri for p in c))
                self.assertGreaterEqual(sum(any(profil in p["stiller"] for p in c
                                                if p["kategori"] != "aksesuar") for c in seri), 12)
