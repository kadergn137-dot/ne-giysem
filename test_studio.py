import re
import unittest
from pathlib import Path
from unittest.mock import patch

import app
import katalog


class StudioTest(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        hava = dict(sehir="Bursa", sicaklik=4, hissedilen=-3, ruzgar=28, yagmur=80,
                    durum="Karlı", tema="kar", saatlik=[])
        mock = patch.object(app, "hava_verisi_al", return_value=(hava, None))
        self.mock = mock.start()
        self.addCleanup(mock.stop)

    def test_akis_ve_tek_gecmis_kaydi(self):
        with patch.object(katalog, "gecmisle_sec", wraps=katalog.gecmisle_sec) as sec:
            yanit = self.client.get("/?sehir=Bursa&stil=vintage&amac=date&cinsiyet=kadin")
        self.mock.assert_called_once_with("Bursa")
        self.assertTrue(yanit.cache_control.no_store)
        self.assertGreater(len(sec.call_args_list), 1)
        for cagri in sec.call_args_list:
            self.assertEqual(cagri.args[:4], (-3, "date", "kadin", 80))
            self.assertEqual(cagri.kwargs["profil"], "vintage")
            self.assertEqual(cagri.kwargs["ruzgar"], 28)
        html = yanit.get_data(as_text=True)
        self.assertNotIn("koleksiyon.js", html)
        kartlar = re.findall(r'<figure .*?</figure>', html, re.S)
        self.assertGreater(len(kartlar), 1)
        ana = []
        for kart in kartlar:
            urunler = [katalog.URUNLER[int(i)] for i in re.findall(r'data-uid="(\d+)"', kart)]
            self.assertTrue(all("cok_soguk" in p["hava"] for p in urunler))
            self.assertTrue(katalog.KIS_ROLLERI <= {p.get("aksesuar_rolu") for p in urunler})
            self.assertIn("yagis", {p.get("aksesuar_rolu") for p in urunler})
            ana.append(katalog.ana_kimlik(urunler))
        self.assertEqual(len(ana), len(set(ana)))
        with self.client.session_transaction() as oturum:
            self.assertEqual(next(v for ad,v in oturum.items() if ad.startswith("hazir_")), [list(ana[0])])

    def test_kayitlar_katalogdan_acilir(self):
        r = self.client.post("/kayitlar", json=[{"ad":"Vintage", "ids":[42,85,103]}])
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for uid in (42,85,103):
            self.assertIn(katalog.URUNLER[uid]["webp"], html)
        self.assertNotIn("<script>", html)
        self.assertEqual(self.client.post("/kayitlar", json=[{"ids":["<script>"]}]).status_code,400)
        with self.client.session_transaction() as oturum:
            self.assertFalse(oturum)

    def test_tema_ve_erisilebilirlik(self):
        html = self.client.get("/").get_data(as_text=True)
        self.assertLess(html.index("/static/tema.js"), html.index("/static/stil.css"))
        for mode in ("light", "dark", "system"):
            self.assertIn(f'data-theme="{mode}"', html)
        for hedef in ("akis", "kesfet", "kayitlar", "dolap-panel"):
            self.assertIn(f'href="#{hedef}"', html)
            self.assertIn(f'id="{hedef}"', html)
        self.assertIn('aria-label="Ürün detayları"', html)

    def test_tema_kontrastlari(self):
        css = (Path(app.app.root_path)/"static/stil.css").read_text(encoding="utf8")
        def parlaklik(renk):
            if len(renk) == 3:
                renk = "".join(c * 2 for c in renk)
            kanal = [int(renk[i:i+2],16)/255 for i in (0,2,4)]
            return sum(w * (c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)
                       for c,w in zip(kanal, (.2126,.7152,.0722)))
        for secici in (":root",":root[data-mode=dark]"):
            blok = css.split(secici + "{")[1].split("}")[0]
            ton = {k:parlaklik(v)+.05 for k,v in re.findall(r"--(\w+):#([0-9a-f]{6}|[0-9a-f]{3})",blok)}
            for on in ("ink","muted","focus"):
                for zemin in ("bg","soft","panel"):
                    oran = max(ton[on],ton[zemin])/min(ton[on],ton[zemin])
                    self.assertGreaterEqual(oran, 3 if on=="focus" else 4.5)
