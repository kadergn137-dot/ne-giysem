import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import app
import katalog
import recete


class AdayTest(unittest.TestCase):
    def test_envanter(self):
        kaynak = json.loads(Path("veri/gorseller.json").read_text(encoding="utf8"))
        urunler = katalog.URUNLER
        self.assertEqual(len(urunler), 1056)
        self.assertEqual(len({p["model_id"] for p in urunler.values()}), 221)
        self.assertEqual(sum(map(len,recete.TARIFLER.values())), 225)
        self.assertEqual(set(urunler), {x["id"] for x in kaynak["gorseller"]})
        self.assertEqual({p.name for p in Path("public/urunler").iterdir()},
                         {f"{i}.webp" for i in urunler})
        hashes = set()
        for x in kaynak["gorseller"]:
            kayit = kaynak["kaynaklar"][x["kaynak"]]
            self.assertTrue(kayit["lisans"] and kayit["kosullar"] and kayit["kaynak_kimligi"])
            h = hashlib.sha256(Path("public"+x["dosya"]).read_bytes()).hexdigest()
            self.assertEqual(h,x["sha256"])
            self.assertNotIn(h,hashes)
            hashes.add(h)

    def test_kesinti(self):
        with patch("app.api_getir",return_value=None):
            html = app.app.test_client().get("/")
            self.assertEqual(html.status_code,200)
            self.assertIn('role="alert"',html.text)
            self.assertNotIn('id="sonuc"',html.text)
            self.assertTrue(html.cache_control.no_store)

    def test_kabuk(self):
        client = app.app.test_client()
        with patch("app.hava_verisi_al",return_value=(
                dict(sehir="Test",hissedilen=16,yagmur=0,tema="bulut"),None)):
            r = client.get("/")
        self.assertIn("script-src 'self';",r.headers["Content-Security-Policy"])
        self.assertIn("object-src 'none'",r.headers["Content-Security-Policy"])
        self.assertNotIn("<script>",r.text)
        self.assertNotIn("Demo araçları",r.text)
        with client.get("/sw.js") as sw:
            for p in Path("static").iterdir():
                if p.suffix in (".css",".js") and p.name!="sw.js":
                    self.assertIn("/static/"+p.name,sw.text)
            self.assertIn("cache:'no-cache'",sw.text)
