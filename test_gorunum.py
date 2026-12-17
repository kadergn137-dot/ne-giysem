import unittest
from collections import Counter

import gardrop as g
from test_gardrop import DOLAP, hesap


class GorunumTest(unittest.TestCase):
    def test_kimlik(self):
        a = g.iskelet([32, 58, 92, 1025])
        self.assertEqual(a, g.iskelet([1632, 92, 58, 32, 1504]))
        self.assertEqual(a, g.iskelet([31, 58, 92, 1632]))
        self.assertNotEqual(a, g.iskelet([1168, 58, 92, 1025]))

    def test_tamamlayici(self):
        for a, adet in [(DOLAP-{1632},1), (DOLAP,2), (DOLAP|{1504},4)]:
            r = hesap(a)
            self.assertEqual((r["ana"],r["sayi"]), (1,adet))

    def test_marjinal(self):
        a = hesap(DOLAP)
        once = {g.iskelet(c) for c in a["kombinler"]}
        for o in a["oneriler"]:
            b = hesap(DOLAP|{o["id"]}, sadece=True)
            sonra = {g.iskelet(c) for c in b["kombinler"]}
            self.assertEqual(len(sonra-once),o["ana"])
            self.assertEqual(sum(x["adet"] for x in o["gruplar"]),o["sayi"])
            for x in o["gruplar"]:
                for ids in x["ids"]:
                    self.assertIn(o["id"],ids)
                    self.assertLessEqual(set(ids)-{o["id"]},DOLAP)
                    self.assertFalse(any(g.k._hava_degerlendir([g.U[i] for i in ids],16,10)[1:]))

    def test_tum_dolap(self):
        a = DOLAP|{1168,37,1613}
        r = hesap(a)
        o = next(o for o in r["oneriler"] if o["id"] == 1106)
        self.assertGreater(o["cesit"]["dis"],1)
        self.assertGreater(len({ids[0] for ids in o["ornek"][:2]}),1)
        self.assertEqual(len({g.iskelet(c) for c in r["kombinler"][:r["ana"]]}),r["ana"])

    def test_katmansiz(self):
        r = g.analiz(DOLAP|{1106},[],20,10,"notr","gunluk")
        self.assertEqual({32 in c for c in r["kombinler"] if 1106 in c},{False,True})

    def test_kapali(self):
        r = hesap(DOLAP|{1106,1168},[58,32])
        self.assertTrue(r["ana"])
        for ids in r["kombinler"]:
            self.assertFalse({58,32}.intersection(ids))
            self.assertTrue({1106,1168}.issubset(ids))

    def test_sira(self):
        x = hesap(DOLAP)["oneriler"]
        self.assertEqual(x[0]["id"],1106)
        self.assertEqual((x[0]["ana"],x[0]["sayi"]),(2,4))
        self.assertEqual(x[0]["cesit"]["ayakkabi"],1)
        self.assertLessEqual(max(Counter(g.U[o["id"]]["kategori"] for o in x[:5]).values()),2)

    def test_kapsul(self):
        r = g.kapsul(DOLAP,set(),16,10,"notr","gunluk","",{},12)
        self.assertGreater(r["ana"],10)
        self.assertLess(sum(g.U[i]["tur"]=="sneaker" for i in r["ids"]),3)
        self.assertEqual(r["ana"],hesap(r["ids"],sadece=True)["ana"])
