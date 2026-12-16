import unittest
from unittest.mock import patch

import app
import katalog


class ArayuzTest(unittest.TestCase):
    def setUp(self):
        veri = dict(sehir="İzmir", tema="bulut", durum="Bulutlu", hissedilen=16,
                    sicaklik=18, ruzgar=14, yagmur=25, saatlik=[])
        self.hava = patch.object(app, "hava_verisi_al", return_value=(veri, None))
        self.hava.start()
        self.addCleanup(self.hava.stop)
        self.client = app.app.test_client()

    def test_hava_ve_stil_kartlari(self):
        html = self.client.get("/?sehir=Izmir&stil=vintage").get_data(as_text=True)
        for bilgi in ("İzmir", "18°", "Hissedilen 16°", "%25", "14 km/sa"):
            self.assertIn(bilgi, html)
        self.assertEqual(html.count('class="kart"'), 6)
        self.assertIn('value="vintage" checked', html)
        self.assertNotIn("<canvas", html)

    def test_hata_ve_guvenli_sehir(self):
        with patch.object(app, "hava_verisi_al", return_value=(None, "Şehir bulunamadı")):
            for yol in ("/", "/kombin"):
                html = self.client.get(yol, query_string={"sehir": "<script>1</script>"}).get_data(as_text=True)
                self.assertIn("Şehir bulunamadı", html)
                self.assertNotIn("<script>1</script>", html)

    def test_detay_ve_dolap(self):
        url = "/kombin?amac=date&cinsiyet=kadin&stil=elegant"
        for _ in range(2):
            html = self.client.get(url).get_data(as_text=True)
            with self.client.session_transaction() as oturum:
                ids = next(d[-1] for ad,d in oturum.items() if ad.startswith("hazir_"))
            for uid in ids:
                p = katalog.URUNLER[uid]
                self.assertIn('data-uid="%s"' % uid, html)
                self.assertIn(p["ad"], html)
            self.assertIn('id="detay"', html)
            for alan in ("kategori", "renk", "stil"):
                self.assertIn('id="filtre-' + alan + '"', html)
        with self.client.session_transaction() as oturum:
            gecmis = next(d for ad,d in oturum.items() if ad.startswith("hazir_"))
            self.assertNotEqual(gecmis[-1], gecmis[-2])

    def test_tek_parca_ve_aksesuar(self):
        parcalar = [next(p for p in katalog.KATALOG if p["parca"] == ad)
                    for ad in ("elbise", "babet", "şemsiye")]
        with patch.object(katalog, "gecmisle_sec", return_value=parcalar):
            html = self.client.get("/kombin?cinsiyet=kadin").get_data(as_text=True)
        self.assertIn("duzen n2 tek", html)
        self.assertIn('class="aksesuarlar"', html)
        self.assertIn('data-malzeme=""', html)
