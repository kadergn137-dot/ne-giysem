"""Onaylı parti kayıtları ve gerçek koleksiyon havuzları."""
import hashlib
import json
import random
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

import katalog as k
import moda
import recete


ROOT = Path(__file__).resolve().parent
GRUPLAR = ("kadin", "erkek", "notr")


class EntegrasyonTest(unittest.TestCase):
    def test_kimlik_ve_dagilim(self):
        self.assertEqual(Counter(m["cinsiyet"] for m in k.MODELLER.values()),
                         {"kadin": 87, "erkek": 77, "hepsi": 57})
        self.assertEqual(Counter(p["cinsiyet"] for p in k.KATALOG),
                         {"kadin": 438, "erkek": 369, "hepsi": 249})
        self.assertEqual(len({p["id"] for p in k.KATALOG}), 1056)
        eski = [(u["id"], u["model_id"], u["renk"], u["webp"])
                for u in k.KATALOG if u["id"] <= 1515]
        self.assertEqual(hashlib.sha256(json.dumps(eski).encode()).hexdigest(),
                         "64b4ece86cccd79fa2901428bc968963debbebb5cd067e2cff533215a55b287e")
        self.assertTrue(all(moda.uygun(p) for p in k.KATALOG if p["id"] > 1515))

    def test_ayri_kalip(self):
        for kadin, erkek in [(148, 39), (150, 42), (147, 55), (138, 15), (144, 183)]:
            def renkler(no):
                return {p["renk"]: p for p in k.KATALOG if moda.model(p) == no}
            a, b = renkler(kadin), renkler(erkek)
            self.assertTrue(a.keys() & b.keys())
            for renk in a.keys() & b.keys():
                x, y = a[renk], b[renk]
                self.assertEqual((x["cinsiyet"], y["cinsiyet"]), ("kadin", "erkek"))
                self.assertNotEqual(x["kesim"], y["kesim"])
                def dosya(p):
                    return (ROOT / "public" / p["webp"].split("?")[0][1:]).read_bytes()
                self.assertNotEqual(dosya(x), dosya(y))

    def test_225_recete_ayni_koleksiyonda(self):
        kodlar = set()
        for grup, t, amac in product(GRUPLAR, (-5, 6, 10, 15, 20, 26, 32, 40), k.HEDEF):
            havuz = {kat: [] for kat in recete.KATLAR}
            for p in k.KATALOG:
                if (p["kategori"] in havuz and p["cinsiyet"] in ("hepsi", grup)
                        and amac in p["amac"] and k.hava_bandi(t) in p["hava"]
                        and moda.uygun(p) and not p.get("yagis_ayakkabisi")):
                    if t <= 2 and p["kategori"] == "ayakkabi" and not (
                            p.get("soguk_ayakkabi") == "genel" or
                            amac == "gunluk" and p.get("soguk_ayakkabi")):
                        continue
                    havuz[p["kategori"]].append(p)
            for kod, katlar in k.RECETELER.havuz(havuz, None, amac, t, grup):
                ornek = [kat[0] for kat in katlar]
                self.assertTrue(all(p["cinsiyet"] in ("hepsi", grup) for p in ornek))
                self.assertFalse(k._hava_degerlendir(ornek, t, 0)[1])
                kodlar.add(kod)
        self.assertEqual(len(kodlar), 225)

    def test_stiller_ve_hava(self):
        for grup, stil, amac, (t, yagis) in product(
                GRUPLAR, recete.TARIFLER, k.HEDEF, [(-8, 90), (15, 0), (38, 80)]):
            c = k.gecmisle_sec(t, amac, grup, yagis, [], random.Random(905), profil=stil)
            self.assertTrue(all(p["cinsiyet"] in ("hepsi", grup) and
                                k.hava_bandi(t) in p["hava"] and p["webp"] for p in c))
            self.assertEqual(k._hava_degerlendir(c, t, yagis)[1:], (0, False))
            if yagis:
                self.assertFalse(any(p.get("yagmur_riski") for p in c))
                self.assertTrue(any(p.get("aksesuar_rolu") == "yagis" for p in c))

    def test_studio_eski_ve_yeni_kayitlar(self):
        from app import app
        istemci = app.test_client()
        ids = [0, 1055, 1515, 1516, 1932]
        yanit = istemci.post("/kayitlar", json=[{"ids": ids}])
        self.assertEqual(yanit.status_code, 200)
        html = yanit.get_data(as_text=True)
        for i in ids:
            self.assertIn(k.URUNLER[i]["webp"], html)
        with istemci.session_transaction() as oturum:
            oturum["hazir_test"] = [[0, 1516]]
        yanit = istemci.post("/dolap-kombin", json={
            "kapsam": "test", "havuzlar": [[], ["123-1"], ["123-2"], []]})
        self.assertEqual(yanit.get_json()["secim"], [0, "123-1", "123-2", 1516])
