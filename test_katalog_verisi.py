import hashlib
import json
import random
import unittest
from unittest.mock import patch

import katalog as k
from katalog_verisi import VERI, katalog_yukle


class KatalogVerisiTest(unittest.TestCase):
    def setUp(self):
        self.veri = {dosya.stem: json.loads(dosya.read_text(encoding="utf-8"))
                     for dosya in VERI.glob("*.json")}

    def yukle(self):
        # Bozuk veya farklı sıradaki örnekleri proje dosyalarına yazmadan yükle.
        def oku(yol, **kwargs):
            return json.dumps(self.veri[yol.stem])

        with patch("pathlib.Path.read_text", oku):
            return katalog_yukle(k.RENK, k.BANTLAR, k._CIZICILER)

    def test_ilk_151_kimlik(self):
        # Ad değişiklikleri kimliği etkilemez. İlk eşleştirmeleri ve renkleri sabitle.
        ilk = [(i, k.URUNLER[i]["model_id"], k.URUNLER[i]["renk"]) for i in range(151)]
        veri = json.dumps(ilk, ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(veri).hexdigest(),
                         "643fe128adb045f2460ed780a95efb2325e54fe68688b39808efdf7f392c17d9")

    def test_json_sirasi_kimligi_ve_rng_sirasini_degistirmez(self):
        self.veri["modeller"].reverse()
        self.veri["urunler"].reverse()
        modeller, urunler, aktif = self.yukle()
        self.assertEqual(modeller, k.MODELLER)
        self.assertEqual(urunler, k.URUNLER)
        self.assertEqual(aktif, k.KATALOG)

    def test_aralikli_kimlik_ve_pasif_urun(self):
        self.veri["urunler"][0]["id"] = 9007
        self.veri["urunler"][1]["aktif"] = False
        _, urunler, aktif = self.yukle()
        self.assertEqual(urunler[9007]["ad"], k.URUNLER[0]["ad"])
        self.assertNotIn(0, urunler)
        self.assertNotIn(urunler[1], aktif)
        self.assertEqual(aktif[-1]["id"], 9007)

    def test_dolap_kalici_kimlikle_hazir_parca_bulur(self):
        from app import app

        self.veri["urunler"][0]["id"] = 9007
        self.veri["urunler"][1]["aktif"] = False
        _, urunler, aktif = self.yukle()
        istemci = app.test_client()
        with istemci.session_transaction() as oturum:
            oturum["hazir_test"] = [[9007, 1, 9999]]
        with patch.multiple(k, URUNLER=urunler, KATALOG=aktif):
            yanit = istemci.post("/dolap-kombin", json={
                "kapsam": "test", "havuzlar": [[], ["123-1"], ["123-2"], ["123-3"]]})
        self.assertEqual(yanit.status_code, 200)
        self.assertEqual(yanit.get_json()["secim"], [9007, "123-1", "123-2", "123-3"])

    def test_hatali_baglantilar(self):
        for tablo, alan, deger in [
            ("urunler", "id", 1), ("urunler", "model_id", "yok"),
            ("urunler", "renk", "yok"), ("urunler", "malzeme", "yok"),
            ("modeller", "model_id", "M-0002"), ("modeller", "svg_yedek", "yok"),
            ("modeller", "hava", ["yok"]), ("modeller", "resmiyet", 6),
            ("modeller", "ozellikler", {"tek_parca": True}),
        ]:
            with self.subTest(tablo=tablo, alan=alan), patch.dict(self.veri[tablo][0], {alan: deger}):
                with self.assertRaises(ValueError):
                    self.yukle()

    def test_model_adi_kural_degildir(self):
        for m in self.veri["modeller"]:
            m["model"] = "Yeni ad " + m["model_id"]
        modeller, urunler, aktif = self.yukle()
        for i, p in k.URUNLER.items():
            yeni = urunler[i]
            self.assertEqual(k._model_sec(p, "kadin")["svg"], k._model_sec(yeni, "kadin")["svg"])
            for t in (-5, 18, 40):
                self.assertEqual(k._hava_degerlendir([p], t, 90), k._hava_degerlendir([yeni], t, 90))
        for t, amac, y in [(-5, "resmi", 80), (12, "gunluk", 90), (18, "date", 0), (36, "gunluk", 0)]:
            def sec():
                return k.kombin_sec(t, amac, "kadin", y, random.Random(123))

            once = sec()
            with patch.multiple(k, MODELLER=modeller, URUNLER=urunler, KATALOG=aktif):
                sonra = sec()
            self.assertEqual([p["id"] for p in once], [p["id"] for p in sonra])
            self.assertEqual(k.kombin_puanla(once, t, amac, y), k.kombin_puanla(sonra, t, amac, y))
