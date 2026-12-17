import unittest
from unittest.mock import patch

import app
import planlama as p
from araclar.asama12 import SINYAL, ayar, ornek


class Alan13(unittest.TestCase):
    def test_senaryo(self):
        self.assertGreaterEqual(len(p.SENARYO),17)
        self.assertTrue(p.SENARYO["Ofis"]["ic"])
        self.assertFalse(p.SENARYO["Şehir gezisi"]["ic"])
        self.assertTrue(p.SENARYO["Konser"]["hareket"])
        self.assertLess(p.SENARYO["Okul"]["cikis"],p.SENARYO["Düğün"]["cikis"])
        self.assertEqual(p.ETKINLIK["İş görüşmesi"],"is")
        for ad in p.SENARYO:
            d = ayar("etkinlik") | p.SENARYO[ad] | {"etkin":ad}
            r = p.olustur(ornek(),d,SINYAL)["gunler"][0]
            self.assertEqual(r["amac"],p.ETKINLIK[ad])
            self.assertTrue(r["secenek"],ad)

    def test_baglam(self):
        for ad in ["Düğün","Bayram ziyareti","Aile yemeği"]:
            for a in ["gunluk","resmi"]:
                d = ayar("etkinlik") | dict(etkin=ad,formal=a)
                r = p.olustur(ornek(),d,{})["gunler"][0]
                self.assertEqual(r["amac"],a)
                if a=="resmi":
                    self.assertGreaterEqual(r["secim"]["f"],3.75)

    def test_iklim(self):
        for sehir,t,y in [("İstanbul",13,90),("Ankara",3,0),("İzmir",24,5),
                          ("Antalya",34,0),("Erzurum",-10,10)]:
            for grup in ("notr","kadin","erkek"):
                d = ayar("etkinlik") | dict(grup=grup,sehir=sehir)
                v = ornek()
                v["hourly"]["apparent_temperature"] = [t]*168
                v["hourly"]["precipitation_probability"] = [y]*168
                sec = p.olustur(v,d,SINYAL)["gunler"][0]["secenek"]
                self.assertTrue(sec,(grup,sehir))
                for c in sec:
                    parca = [p.U[i] for i in c["ids"]]
                    self.assertTrue(all(p.k.koleksiyona_uygun(x,grup) for x in parca))
                    self.assertFalse(any(p.k._hava_degerlendir(parca,t,y)[1:]))

    def test_hafta_etkinlik(self):
        for mod in ("hafta","etkinlik"):
            d = ayar(mod)
            gun = p.olustur(ornek(),d,SINYAL)["gunler"][0]
            ids = list(gun["secim"]["ids"])
            d["ekle"]={gun["tarih"]:ids}
            d["seed"]+=1
            r = p.olustur(ornek(),d,SINYAL)["gunler"][0]
            self.assertEqual(list(r["secim"]["ids"]),ids)
            with self.assertRaisesRegex(ValueError,"bugün"):
                p.olustur(ornek(),d|dict(kapali=ids),{})
            with self.assertRaisesRegex(ValueError,"dolabında"):
                p.olustur(ornek(),d|dict(tek=True,ids=[]),{})
            v=ornek()
            v["hourly"]["precipitation_probability"]=[95]*168
            with self.assertRaisesRegex(ValueError,"yağış|Yağış"):
                p.olustur(v,d,{})

    def test_api(self):
        c=app.app.test_client()
        d=ayar()|{"ekle":{"2027-04-05":[58,82,1025]},"kapali":[58]}
        with patch("app.planlama.tahmin",return_value=ornek()):
            r=c.post("/planla",json=d)
            self.assertEqual(r.status_code,422)
            self.assertIn("bugün",r.json["hata"])
            self.assertEqual(c.post("/planla",json=d|{"ekle":{"a":[-1]}}).status_code,400)

    def test_dna(self):
        c=app.app.test_client()
        c.set_cookie("ng_dna","00000000")
        def oran():
            return c.get("/stil-dna").json["oran"]
        a=oran()
        c.set_cookie("ng_ilham",min(a,key=a.get))
        b=oran()
        self.assertEqual(sum(b.values()),100)
        self.assertEqual(max(abs(a[k]-b[k]) for k in a),1)
        self.assertEqual(max(a,key=a.get),max(b,key=b.get))
        c.set_cookie("ng_kisisel","0")
        self.assertEqual(oran(),a)
