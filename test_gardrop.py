import time
import unittest

import app
import dna
import gardrop as g
import katalog as k

DOLAP = {32, 58, 82, 92, 1025, 1632}


def hesap(ids, kapali=(), **kw):
    return g.analiz(ids, kapali, 16, 10, "notr", "gunluk", **kw)


class DolapTest(unittest.TestCase):
    def test_fark(self):
        a = hesap(DOLAP)
        ilk = {tuple(sorted(ids)) for ids in a["kombinler"]}
        self.assertEqual(len(ilk), a["sayi"])
        self.assertGreaterEqual(len(a["oneriler"]), 5)
        for o in a["oneriler"]:
            i = o["id"]
            b = hesap(DOLAP | {i}, sadece=True)
            yeni = {tuple(sorted(ids)) for ids in b["kombinler"]} - ilk
            self.assertEqual(len(yeni), o["sayi"])
            self.assertTrue(yeni)
            for ids in o["ornek"]:
                self.assertIn(tuple(sorted(ids)), yeni)
                self.assertIn(i, ids)

    def test_kapali(self):
        r = hesap(DOLAP, [58])
        self.assertFalse(r["kombinler"])
        self.assertTrue(r["oneriler"])
        for o in r["oneriler"]:
            self.assertNotEqual(o["id"], 58)
            for ids in o["ornek"]:
                self.assertNotIn(58, ids)
        self.assertTrue(hesap(DOLAP)["sayi"])

    def test_sadece(self):
        self.assertFalse(hesap([])["sayi"])
        for ids in hesap(DOLAP)["kombinler"]:
            self.assertLessEqual(set(ids), DOLAP)

    def test_benzer(self):
        self.assertGreater(g.benzer(1105, {1106}), g.benzer(1105, DOLAP))
        modeller = [g.U[o["id"]]["model_id"] for o in hesap(DOLAP)["oneriler"]]
        self.assertEqual(len(modeller), len(set(modeller)))

    def test_dna(self):
        a = hesap(DOLAP)
        b = hesap(DOLAP, sinyal={"dna": dna.profil("11111111")})
        self.assertEqual(a["sayi"], b["sayi"])
        self.assertNotEqual([o["deger"] for o in a["oneriler"]], [o["deger"] for o in b["oneriler"]])

    def test_kapsul(self):
        for grup, t, y, n in [("notr",-5,85,10), ("kadin",16,10,12), ("erkek",32,5,15)]:
            r = g.kapsul(DOLAP, {58}, t, y, grup, "gunluk", "", {"dna":dna.profil("10101010")}, n)
            self.assertTrue(10 <= len(r["ids"]) <= n)
            self.assertNotIn(58, r["ids"])
            self.assertTrue(r["sayi"])
            for ids in r["kombinler"]:
                self.assertLessEqual(set(ids), set(r["ids"]))
                c = [g.U[i] for i in ids]
                self.assertTrue(all(k.koleksiyona_uygun(p, grup) for p in c))
                self.assertFalse(any(k._hava_degerlendir(c,t,y)[1:]))

    def test_http(self):
        c = app.app.test_client()
        self.assertEqual({p["id"] for p in c.get("/dolap-urunler").json}, set(g.U))
        data = dict(ids=list(DOLAP), kapali=[], t=16, y=10)
        r = c.post("/dolap-analiz",json=data)
        self.assertTrue(r.cache_control.no_store)
        self.assertEqual(r.json["sayi"], 2)
        for d in [dict(ids=[-1]),dict(kapali=[True]),dict(hedef=16),dict(y=101)]:
            self.assertEqual(c.post("/dolap-analiz",json=data|d).status_code,400)

    def test_sure(self):
        start = time.perf_counter()
        hesap(DOLAP)
        self.assertLess(time.perf_counter()-start, 2)
