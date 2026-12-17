import unittest
import random
import itertools
import katalog as k

class KatalogTest(unittest.TestCase):
    def test_katalog(self):
        self.assertGreaterEqual(len(k.KATALOG), 250)
        self.assertEqual(len([p for p in k.KATALOG if p["id"] < 151]), 151)
        self.assertGreaterEqual(len(k.STIL_RESMIYET), 60)
        for p in k.KATALOG:
            self.assertTrue(1 <= p['resmiyet'] <= 5)
            self.assertTrue(p['stiller'])
    def test_renk(self):
        for a,b in itertools.product(k.RENK, repeat=2):
            self.assertEqual(k.renk_uyumu(a,b), k.renk_uyumu(b,a))
            self.assertTrue(0 <= k.renk_uyumu(a,b) <= 100)
        self.assertGreater(k.renk_uyumu('Bordo','Krem'), k.renk_uyumu('Bordo','Beyaz'))
        for a in k.NOTRLER:
            self.assertGreaterEqual(k.renk_uyumu(a,'Turuncu'),90)
    def test_stil(self):
        self.assertEqual(k.stil_uyumu(('spor',),('klasik',)),25)
        self.assertEqual(k.stil_uyumu(('minimalist',),('minimalist',)),100)
    def test_resmiyet(self):
        def p(*n): return [{'resmiyet':x,'kategori':'ust'} for x in n]
        self.assertGreater(k.resmiyet_uyumu(p(5,5),'resmi'),k.resmiyet_uyumu(p(1,1),'resmi'))
        self.assertGreater(k.resmiyet_uyumu(p(3,3),'date'),k.resmiyet_uyumu(p(1,5),'date'))
    def test_ceza(self):
        a=next(p for p in k.KATALOG if p['parca']=='kapüşonlu sweatshirt')
        b=next(p for p in k.KATALOG if p['parca']=='klasik ayakkabı')
        self.assertLessEqual(k.kombin_puanla([a,b],12),49)
        self.assertEqual(k.kombin_puanla([],12),0)
    def test_hava(self):
        self.assertEqual([k.hava_bandi(t) for t in (9,10,16,24)],['soguk','serin','ilik','sicak'])
    def test_senaryolar(self):
        for t,a,c,y in itertools.product((0,10,16,24),k.HEDEF,('notr','kadin','erkek'),(0,50)):
            with self.subTest(t=t,a=a,c=c,y=y):
                sonuc=k.kombin_sec(t,a,c,y,rng=random.Random(42))
                self.assertTrue(sonuc)
                self.assertTrue(all(k.hava_bandi(t) in p['hava'] and p['cinsiyet'] in ('hepsi',c) for p in sonuc))
                tur={p['parca'] for p in sonuc}; kat={p['kategori'] for p in sonuc}
                self.assertTrue({'ust','ayakkabi'} <= kat)
                self.assertEqual('alt' in kat,not any(p.get("tek_parca") for p in sonuc))
                self.assertEqual('şemsiye' in tur,y>=50)
                self.assertTrue(0 <= k.kombin_puanla(sonuc,t,a,y) <= 100)
    def test_cesitlilik(self):
        rng=random.Random(7)
        self.assertGreater(len({tuple(p['id'] for p in k.kombin_sec(18,rng=rng)) for _ in range(30)}),10)

    def test_yedi_bant_sinirlari(self):
        bantlar = ("cok_soguk", "soguk", "serin", "ilik", "sicak", "cok_sicak", "asiri_sicak")
        for i, esik in enumerate((0, 10, 16, 24, 30, 35)):
            for fark in (-.01, 0, .01):
                t = esik + fark
                with self.subTest(t=t):
                    bant = bantlar[i + (fark >= 0)]
                    self.assertEqual(k.hava_bandi(t), bant)
                    for amac in k.HEDEF:
                        sonuc = k.kombin_sec(t, amac, "kadin", 75, random.Random(8))
                        self.assertTrue(all(bant in p["hava"] for p in sonuc))
                        self.assertTrue(0 <= k.kombin_puanla(sonuc, t, amac, 75) <= 100)

    @staticmethod
    def parcalar(*turler):
        return [next(p for p in k.KATALOG if p["parca"] == tur) for tur in turler]

    def test_sogukta_koruma(self):
        for amac, cins in itertools.product(k.HEDEF, ("kadin", "erkek", "notr")):
            sonuc = k.kombin_sec(-10, amac, cins, 100, random.Random(42))
            roller = {p.get("aksesuar_rolu") for p in sonuc}
            self.assertTrue({"boyun", "bas", "el", "yagis"} <= roller)
            self.assertTrue({"atki", "bere", "eldiven", "semsiye"} <= {p["tur"] for p in sonuc})
            self.assertTrue(any(p.get("soguk_ayakkabi") for p in sonuc))
            eksik = [p for p in sonuc if p["kategori"] != "aksesuar"]
            self.assertLessEqual(k.kombin_puanla(eksik, -10, amac), 49)

    def test_yagmurda_ayakkabi(self):
        for t, amac, cins, yagmur in itertools.product(
                (0, 12, 20, 32, 40), k.HEDEF, ("kadin", "erkek", "notr"), (50, 100)):
            sonuc = k.kombin_sec(t, amac, cins, yagmur, random.Random(11751))
            turler = {p["parca"] for p in sonuc}
            self.assertIn("şemsiye", turler)
            self.assertFalse(turler & {"sandalet", "babet", "topuklu ayakkabı"})

    def test_semsiye_tek_basina_yetmez(self):
        parcalar = self.parcalar("tişört", "ince pantolon", "sandalet", "şemsiye")
        puanlar = [k.kombin_puanla(parcalar, 32, "gunluk", y) for y in (0, 25, 50, 100)]
        self.assertTrue(all(a > b for a, b in zip(puanlar, puanlar[1:])))
        self.assertLessEqual(puanlar[-1], 49)
        parcalar[2] = self.parcalar("spor ayakkabı")[0]
        self.assertGreater(k.kombin_puanla(parcalar, 32, "gunluk", 100), 49)
        self.assertLessEqual(k.kombin_puanla(parcalar[:-1], 32, "gunluk", 100), 49)

    def test_eksik_kombin_ve_elbise(self):
        tam = self.parcalar("gömlek", "kumaş pantolon", "klasik ayakkabı")
        self.assertLessEqual(k.kombin_puanla(tam[:1], 40, "resmi"), 20)
        for i in range(3):
            self.assertLessEqual(k.kombin_puanla(tam[:i] + tam[i+1:], 24, "resmi"), 39)
        self.assertLessEqual(k.kombin_puanla(tam, -10, "resmi"), 49)
        self.assertGreater(k.kombin_puanla(tam, 30, "resmi"), k.kombin_puanla(tam, 40, "resmi"))
        elbise = self.parcalar("elbise", "klasik ayakkabı")
        self.assertGreater(k.kombin_puanla(elbise, 26, "resmi"), 49)

    def test_agirliklar_ve_rng(self):
        tam = self.parcalar("gömlek", "kumaş pantolon", "klasik ayakkabı")
        renk = sum(k.renk_uyumu(a["renk"], b["renk"]) for a,b in itertools.combinations(tam, 2)) / 3
        beklenen = .30 * renk + .25 * 100 + .20 * k.resmiyet_uyumu(tam, "resmi") + .25 * 100
        self.assertAlmostEqual(k.kombin_puanla(tam, 26, "resmi"), beklenen)
        self.assertEqual(k.kombin_sec(32, rng=random.Random(23)), k.kombin_sec(32, rng=random.Random(23)))

    def test_dar_havuzda_renk_cesitliligi(self):
        from unittest.mock import patch
        with patch.object(k, "KATALOG", [p for p in k.KATALOG if p["id"] <= 150]):
            sonuclar = [k.kombin_sec(40, "resmi", "erkek", 0, random.Random(i)) for i in range(100)]
        self.assertEqual({tuple(p["parca"] for p in c) for c in sonuclar},
                         {("gömlek", "kumaş pantolon", "klasik ayakkabı")})
        self.assertGreaterEqual(len({tuple(p["renk"] for p in c) for c in sonuclar}), 20)
        self.assertTrue(all(k.kombin_puanla(c, 40, "resmi") >= 80 for c in sonuclar))

    def test_aksesuar_ana_kombini_cogaltmaz(self):
        from unittest.mock import patch
        with patch.object(k, "_cesitli_sec", wraps=k._cesitli_sec) as sec:
            k.kombin_sec(0, "resmi", "notr", 100, random.Random(12))
        adaylar = sec.call_args.args[0]
        ana = [tuple(p["id"] for p in aday[1] if p["kategori"] != "aksesuar")
               for aday in adaylar]
        self.assertEqual(len(ana), len(set(ana)))
        self.assertGreaterEqual(len(ana), 20)

    def test_yakin_puan_ve_hava_filtresi(self):
        iyi = self.parcalar("gömlek", "kumaş pantolon", "klasik ayakkabı")
        diger = self.parcalar("tişört", "şort", "spor ayakkabı")
        adaylar = [(91, iyi, 100, 100, 90), (92, diger, 80, 100, 90),
                   (86, diger, 100, 100, 90), (49, diger, 100, 100, 90)]
        for i in range(20):
            self.assertIs(k._cesitli_sec(adaylar, random.Random(i)), iyi)
        self.assertIs(k._cesitli_sec(adaylar[-1:], random.Random(1)), diger)

    def test_tur_ve_renk_sikliklari(self):
        from unittest.mock import Mock
        rng = Mock()
        rng.choices.side_effect = lambda adaylar, **kw: [adaylar[0]]
        def aday(tur, renk):
            return (90, [{"kategori": "ust", "parca": tur, "renk": renk}], 100, 95, 90)
        k._cesitli_sec([aday("kazak", "Gri"), aday("kazak", "Krem"),
                        aday("gömlek", "Gri"), aday("bluz", "Pembe")], rng)
        a, b, c, d = rng.choices.call_args.kwargs["weights"]
        self.assertLess(a, b)
        self.assertLess(a, c)
        self.assertLess(b, d)
        self.assertLess(c, d)

class RenkDengesiTest(unittest.TestCase):
    @staticmethod
    def ornek(renkler):
        # Sırasıyla dış giyim, üst, alt, ayakkabı ve aksesuar.
        kategoriler = ("dis", "ust", "alt", "ayakkabi", "aksesuar")
        return [dict(renk=r, kategori=kat, parca=kat)
                for r, kat in zip(renkler.split(), kategoriler)]

    def test_tum_renk_ciftleri(self):
        ciftler = list(itertools.combinations(k.RENK, 2))
        self.assertEqual(len(ciftler), 171)
        for a, b in ciftler:
            c = self.ornek(a + " " + b)
            self.assertEqual(k.renk_dengesi(c), k.renk_dengesi(c[::-1]))
            self.assertTrue(0 <= k.renk_dengesi(c)[0] <= 100)

    def test_sabit_ton_iliskileri(self):
        for a, b in [("Mavi", "Lacivert"), ("Kırmızı", "Turuncu"),
                     ("Kırmızı", "Turkuaz"), ("Mavi", "Turuncu"),
                     ("Krem", "Kahverengi"), ("Gri", "Beyaz")]:
            self.assertGreater(k.renk_uyumu(a, b), 80)
        self.assertGreater(k.renk_uyumu("Kahverengi", "Krem"), k.renk_uyumu("Kahverengi", "Beyaz"))
        self.assertGreater(k.renk_uyumu("Bordo", "Bej"), k.renk_uyumu("Bordo", "Sarı"))
        self.assertEqual(k.renk_dengesi([]), (0, 0))
        for renkler in ("Bordo Krem Bej Beyaz", "Siyah Gri Beyaz", "Mavi Mavi Mavi"):
            self.assertGreater(k.renk_dengesi(self.ornek(renkler))[0], 90)

    def test_yaratici_ucluler(self):
        for renkler, tur in [("Kırmızı Yeşil Mor", "uclu"), ("Mavi Kırmızı Sarı", "ayrik")]:
            self.assertEqual(k._uclu_iliskisi(renkler.split()), tur)
            puan, ceza = k.renk_dengesi(self.ornek(renkler))
            self.assertGreater(puan, 80)
            self.assertEqual(ceza, 0)
        self.assertIsNone(k._uclu_iliskisi(["Kırmızı", "Turuncu", "Sarı"]))

    def test_ana_renk_ve_vurgu(self):
        ana = self.ornek("Kırmızı Sarı Siyah Beyaz Gri")
        vurgu = self.ornek("Kırmızı Gri Siyah Beyaz Sarı")
        ortalama = sum(k.renk_uyumu(a["renk"], b["renk"])
                       for a, b in itertools.combinations(ana, 2)) / 10
        self.assertLess(k.renk_dengesi(ana)[0], ortalama)
        self.assertGreater(k.renk_dengesi(vurgu)[0], k.renk_dengesi(ana)[0])
        self.assertEqual(k.renk_dengesi(ana), k.renk_dengesi(ana[::-1]))

    def test_ciddi_catisma_butunde_degerlendirilir(self):
        c = [next(p for p in k.KATALOG if p["ad"] == ad)
             for ad in ("Turkuaz rüzgarlık", "Kırmızı uzun kollu tişört",
                        "Mavi kot pantolon", "Sarı yağmur botu", "Siyah şemsiye")]
        self.assertEqual(k.renk_dengesi(c)[1], 1)
        self.assertLessEqual(k.kombin_puanla(c, 17, "gunluk", 90), 49)
        self.assertEqual(k.renk_dengesi(self.ornek("Kırmızı Sarı"))[1], 0)


if __name__=='__main__': unittest.main()
