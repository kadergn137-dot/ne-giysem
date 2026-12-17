import random
import unittest
from unittest.mock import patch, Mock

import app
import deneyim
import katalog as k


class DeneyimTest(unittest.TestCase):
    def setUp(self):
        self.simdi = dict(time="2026-12-17T08:15", temperature_2m=9, apparent_temperature=8,
                          relative_humidity_2m=60, wind_speed_10m=10, weather_code=2, is_day=1)
        self.saat = dict(time=["2026-12-17T08:00", "2026-12-17T14:00", "2026-12-17T19:00"],
                         temperature_2m=[9, 18, 12], apparent_temperature=[8, 16, 11],
                         precipitation_probability=[10, 80, 20])
        self.hava = dict(current=self.simdi, hourly=self.saat, daily=dict(
            temperature_2m_min=[8], temperature_2m_max=[18], precipitation_probability_max=[80]))
        self.konum = dict(results=[dict(name="Test", latitude=40, longitude=30)])

    def test_gun_ici(self):
        _, gun, notlar, yon = deneyim.saatleri_oku(self.saat, self.simdi)
        self.assertEqual([x["hissedilen"] for x in gun], [8, 16, 11])
        self.assertEqual(yon, "isinma")
        self.assertIn("artıyor", notlar[1])
        self.assertIn("azalıyor", notlar[2])
        self.simdi.update(time="2026-12-17T14:10", apparent_temperature=25)
        _, _, notlar, yon = deneyim.saatleri_oku(self.saat, self.simdi)
        self.assertEqual(yon, "soguma")
        self.assertNotIn("artıyor", " ".join(notlar))

    def test_eksik_veri(self):
        for ham in (None, {}, {"time": [None]}, {"time": self.saat["time"], "temperature_2m": [None]}):
            with patch.object(app, "api_getir", side_effect=[self.konum, dict(self.hava, hourly=ham)]):
                veri, hata = app.hava_verisi_al("Test")
                self.assertFalse(hata)
                self.assertEqual((veri["hissedilen"], veri["yagmur"], veri["uyarilar"]), (8, 80, []))
        for bozuk in (None, {}, dict(self.hava, current={})):
            with patch.object(app, "api_getir", side_effect=[self.konum, bozuk]):
                yanit = app.app.test_client().get("/")
                self.assertEqual(yanit.status_code, 200)
                self.assertIn('role="alert"', yanit.get_data(as_text=True))

    def test_kartlar(self):
        with patch.object(app, "api_getir", side_effect=[self.konum, self.hava]):
            html = app.app.test_client().get("/").get_data(as_text=True)
        self.assertIn("14:00", html)
        self.assertIn("artıyor", html)
        for alan in ("Neden bu kombin?", 'data-oy="p"', 'data-oy="n"', 'class="bookmark"'):
            self.assertEqual(html.count(alan), html.count("<figure "))
        self.assertIn("Yağış ihtimali %80", html)

    def test_aciklama(self):
        c = k.kombin_sec(8, "gunluk", "kadin", 80, random.Random(42))
        aciklama = deneyim.aciklama(c, 8, 80)
        self.assertEqual(aciklama, deneyim.aciklama(c, 8, 80))
        for p in c:
            if p["kategori"] in {"ust", "dis", "ayakkabi"}:
                self.assertIn(p["ad"].replace("İ", "i").lower(), aciklama)
        self.assertNotIn("şemsiye", deneyim.aciklama(c))

    def test_oylar_istege_ozel(self):
        with app.app.test_request_context("/", headers={"Cookie": "ng_oy=p0-1.z99.p99999"}):
            self.assertTrue(app._oylar())
        with app.app.test_request_context("/"):
            self.assertFalse(app._oylar())

    def test_secim_agirligi(self):
        a, b = k.URUNLER[0], k.URUNLER[1055]
        adaylar = [(93, [a], 100, 90, 95), (93, [b], 100, 90, 95),
                   (49, [a], 100, 90, 95), (93, [a], 80, 90, 95)]
        for oy in (1, -1):
            rng = Mock()
            rng.choices.return_value = [([a],)]
            sinyal = deneyim.sinyaller([(oy, [0])], k.URUNLER)
            k._cesitli_sec(adaylar, rng, sinyal=sinyal)
            w = rng.choices.call_args.kwargs["weights"]
            self.assertEqual(len(w), 2)
            self.assertGreater(oy * (w[0]-w[1]), 0)
            for grup in ("kadin", "erkek", "notr"):
                c = k.gecmisle_sec(-8, "is", grup, 90, [], random.Random(5), sinyal=sinyal)
                self.assertTrue(all(k.koleksiyona_uygun(p, grup) for p in c))
                self.assertEqual(k._hava_degerlendir(c, -8, 90)[1:], (0, False))

    def test_katman_tercihi(self):
        self.assertGreater(deneyim.carpan([dict(kategori='ust', yalitim=1)], {}, 'isinma'),
                           deneyim.carpan([dict(kategori='ust', yalitim=4)], {}, 'isinma'))
        self.assertGreater(deneyim.carpan([dict(kategori='dis', yalitim=4)], {}, 'soguma'),
                           deneyim.carpan([dict(kategori='dis', yalitim=1)], {}, 'soguma'))

    def test_resmi_ortak(self):
        for t in (-8, 0, 7, 14, 19, 29, 37):
            for yagis in (0, 100):
                for stil in app.PROFILLER:
                    c = k.gecmisle_sec(t, "resmi", "notr", yagis, [], random.Random(91), profil=stil)
                    self.assertTrue(all(p["cinsiyet"] == "hepsi" for p in c))
                    self.assertTrue(all("resmi" in p["amac"] for p in c if p["kategori"] != "aksesuar"))
                    self.assertEqual(k._hava_degerlendir(c, t, yagis)[1:], (0, False))
                    self.assertTrue(any(p["model_id"] in {"M-0224", "M-0225"} for p in c))
        for amac in ("gunluk", "date"):
            for t in (-7, 14, 28):
                c = k.kombin_sec(t, amac, "notr", 90, random.Random(91))
                self.assertFalse(any(p.get("amac_zorunlu") for p in c))

    def test_oy_silme_ve_kayit_ayrimi(self):
        client = app.app.test_client()
        client.set_cookie("ng_oy", "n0-1")
        with patch.object(app, "hava_verisi_al", return_value=(dict(
                sehir="Test", hissedilen=14, yagmur=20), None)), patch.object(
                k, "gecmisle_sec", wraps=k.gecmisle_sec) as sec:
            html = client.get("/").get_data(as_text=True)
            self.assertIn('id="oy-sil"', html)
            self.assertTrue(sec.call_args.kwargs["sinyal"])
            client.delete_cookie("ng_oy")
            client.get("/")
            self.assertFalse(sec.call_args.kwargs["sinyal"])
            self.assertEqual(client.post("/kayitlar", json=[{"ids": [0, 1]}]).status_code, 200)
