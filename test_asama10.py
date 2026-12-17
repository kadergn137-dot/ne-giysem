import itertools
import random
import re
import struct
import unittest

import app
import dna
import katalog as k


class Studio10(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_yuzde(self):
        for sec in itertools.product("01", repeat=8):
            cevap = "".join(sec)
            sonuc = dna.profil(cevap)
            self.assertEqual(sum(sonuc.values()), 100)
            self.assertEqual(sonuc, dna.profil(cevap))
        self.assertNotEqual(dna.profil("0"*8), dna.profil("1"*8))
        self.assertFalse(dna.profil("001"))

    def test_oy_siniri(self):
        oy = (1, [dict(kategori="ust", stiller=["streetwear"])])
        def oran(n):
            return dna.profil("01010101", [oy]*n)["streetwear"]
        self.assertLess(oran(0), oran(8))
        self.assertEqual(oran(8), oran(90))
        self.assertLessEqual(oran(90)-oran(0), 5)

    def test_tercihler(self):
        self.client.set_cookie("ng_dna", "01010101")
        with self.client:
            self.assertTrue(self.client.get("/stil-dna").json["oran"])
            self.assertIn("dna", app._sinyal(""))
            self.assertNotIn("dna", app._sinyal("streetwear"))
            self.client.set_cookie("ng_kisisel", "0")
            self.client.get("/stil-dna")
            self.assertFalse(app._sinyal(""))
            self.client.delete_cookie("ng_dna")
            self.assertFalse(self.client.get("/stil-dna").json["oran"])

    def test_koruma(self):
        for grup, t in itertools.product(("kadin", "erkek", "notr"), (-6, 16, 36)):
            c = k.gecmisle_sec(t, "resmi", grup, 90, (), random.Random(10),
                              sinyal={"dna": dna.profil("11111111")})
            self.assertTrue(all(k.koleksiyona_uygun(p, grup) for p in c))
            self.assertFalse(k._hava_degerlendir(c, t, 90)[2])

    def test_pano(self):
        gecmis = []
        for _ in range(2):
            r = self.client.post("/kesfet?cinsiyet=kadin&amac=is&stil=smart_casual&hava=serin",
                                 json={"gecmis": gecmis})
            kartlar = r.text.split("<figure")[1:]
            self.assertTrue(kartlar)
            for kart in kartlar:
                self.assertIn("Smart Casual", kart)
                self.assertIn('loading="lazy"', kart)
                c = [k.URUNLER[int(i)] for i in re.findall(r'data-uid="(\d+)"', kart)]
                self.assertTrue(c)
                for p in c:
                    self.assertTrue(k.koleksiyona_uygun(p, "kadin"))
                    if p["kategori"] != "aksesuar":
                        self.assertIn("is", p["amac"])
                self.assertEqual(set(re.findall(r'<i title="([^"]+)"', kart)), {p["renk"] for p in c})
                ids = sorted(k.ana_kimlik(c))
                self.assertNotIn(ids, gecmis)
                gecmis.append(ids)

    def test_liste(self):
        c = k.gecmisle_sec(15, "gunluk", "erkek", 0, (), random.Random(7))
        data = {"liste": [{"ids": [p["id"] for p in c]}]}
        self.assertIn("<figure", self.client.post("/kesfet?cinsiyet=erkek", json=data).text)
        self.assertNotIn("<figure", self.client.post("/kesfet", json={"liste": []}).text)
        self.assertEqual(self.client.post("/kesfet", json={"gecmis": [[-1]]}).status_code, 400)

    def kaynak(self, yol):
        with self.client.get(yol) as r:
            self.assertEqual(r.status_code, 200)
            return r.data

    def test_manifest(self):
        import json
        m = json.loads(self.kaynak("/static/app.webmanifest"))
        self.assertEqual(m["display"], "standalone")
        boylar = set()
        for icon in m["icons"]:
            w, h = struct.unpack(">II", self.kaynak(icon["src"])[16:24])
            self.assertEqual(icon["sizes"], f"{w}x{h}")
            boylar.add(w)
        self.assertTrue({192, 512} <= boylar)

    def test_offline(self):
        sw = self.kaynak("/sw.js").decode()
        self.assertIn("caches.match('/static/offline.html')", sw)
        for path in set(re.findall(r"'(/static/[^']+)'", sw)):
            self.kaynak(path)
        self.assertIn("internet", self.kaynak("/static/offline.html").decode())
