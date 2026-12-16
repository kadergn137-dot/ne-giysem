import hashlib
import json
import random
import unittest
from pathlib import Path
from unittest.mock import patch

import app
import katalog as k


ROOT = Path(__file__).resolve().parent


class PilotTest(unittest.TestCase):
    def test_onayli_dosyalar_ve_sunum(self):
        veri = json.loads((ROOT / "veri/gorseller.json").read_text(encoding="utf-8"))
        dosyalar = [g for g in veri["gorseller"] if g["durum"] == "onayli"]
        self.assertGreaterEqual(len(dosyalar), 28)
        self.assertEqual(len({g["id"] for g in dosyalar}), len(dosyalar))
        self.assertEqual({g["dosya"] for g in dosyalar},
                         {"/urunler/" + f.name for f in (ROOT / "public/urunler").glob("*.webp")})
        istemci = app.app.test_client()
        for g in dosyalar:
            with self.subTest(uid=g["id"]):
                self.assertTrue(veri["kaynaklar"][g["kaynak"]]["lisans"])
                self.assertTrue(k.URUNLER[g["id"]]["svg"].startswith("<svg"))
                with istemci.get(k.URUNLER[g["id"]]["webp"]) as r:
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(r.mimetype, "image/webp")
                    b = r.data
                self.assertEqual(hashlib.sha256(b).hexdigest(), g["sha256"])
                self.assertEqual((b[:4], b[8:16] + b[20:21]), (b"RIFF", b"WEBPVP8L/"))
                self.assertEqual(int.from_bytes(b[4:8], "little") + 8, len(b))
                n = int.from_bytes(b[21:25], "little")
                self.assertEqual(((n & 16383) + 1, ((n >> 14) & 16383) + 1), (g["width"], g["height"]))
                self.assertTrue(n & (1 << 28))
        self.assertEqual(istemci.get("/urunler/999999.webp").status_code, 404)

    def test_stil_panolar_ve_dolap(self):
        istemci = app.app.test_client()
        hava = {"sehir": "Test", "tema": "bulut", "efekt": "", "hissedilen": 15, "yagmur": 0}
        with patch.object(app, "hava_verisi_al", return_value=(hava, None)):
            for profil in app.PROFILLER:
                html = istemci.get("/kombin?stil=" + profil).get_data(as_text=True)
                self.assertEqual(html.count('<figure class="pano">'), 7)
                self.assertIn("onerror=", html)
                self.assertIn('id="dolap-panel"', html)
                self.assertIn('value="' + profil + '" selected', html)
                for ids in app.STIL_PANOLARI.values():
                    for uid in ids:
                        self.assertIn(k.URUNLER[uid]["webp"], html)
                with istemci.session_transaction() as oturum:
                    ad = next(x for x in oturum if x.startswith("hazir_"))
                    self.assertEqual(len(oturum[ad]), 1)
                r = istemci.post("/dolap-kombin", json={"kapsam": ad[6:], "havuzlar": [[], ["123-4"], [], []]})
                self.assertIn("123-4", r.get_json()["secim"])

    def test_yeni_modeller(self):
        for p in k.KATALOG:
            if p["id"] >= 1000:
                self.assertTrue(p["malzeme"] and p["kesim"])
                for alan in ("yalitim", "nefes_alabilirlik", "su_dayanikliligi"):
                    self.assertIn(p[alan], range(1, 6))
        for profil in app.PROFILLER:
            self.assertTrue(any(profil in p["stiller"] for p in k.KATALOG))
            for t in (-10, 15, 24, 40):
                c = k.gecmisle_sec(t, "gunluk", "notr", 100, [], random.Random(15), profil=profil)
                self.assertTrue(all(k.hava_bandi(t) in p["hava"] and not p.get("yagmur_riski") for p in c))
                self.assertTrue(any(p.get("aksesuar_rolu") == "yagis" for p in c))
                self.assertFalse(any(p.get("su_dayanikliligi") == 1 and p["kategori"] == "dis" for p in c))

    def test_resmi_sicak_havada_genis_havuz(self):
        seri = [k.kombin_sec(40, "resmi", "erkek", 0, random.Random(i)) for i in range(100)]
        self.assertGreaterEqual(len({k.ana_kimlik(c) for c in seri}), 20)
        self.assertTrue(all("resmi" in p["amac"] for c in seri for p in c))
        self.assertGreaterEqual(len({p["model_id"] for c in seri for p in c if p["kategori"] == "ayakkabi"}), 2)
