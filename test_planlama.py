import unittest
from unittest.mock import patch

import app
import planlama as p
from araclar.asama12 import ornek, ayar, SINYAL


def hesap(mod="hafta", **kw):
    return p.olustur(ornek(),ayar(mod)|kw,SINYAL)


class PlanTest(unittest.TestCase):
    def test_hafta(self):
        a = hesap()
        self.assertEqual(a,hesap())
        self.assertEqual(a["tam"],7)
        self.assertGreaterEqual(a["ana"],6)
        self.assertGreater(p.tekrar(58),p.tekrar(82))
        self.assertGreater(p.tekrar(82),p.tekrar(1025))

    def test_kilit(self):
        a = hesap()
        eski = {d["tarih"]:list(d["secim"]["ids"]) for d in a["gunler"]}
        kilit = dict(eski)
        tarih = a["gunler"][2]["tarih"]
        del kilit[tarih]
        b = hesap(seed=8,kilit=kilit,onceki=eski)
        for d in b["gunler"]:
            i = d["tarih"]
            if i==tarih:
                self.assertNotEqual(p.g.iskelet(eski[i]),p.g.iskelet(d["secim"]["ids"]))
            else:
                self.assertEqual(eski[i],list(d["secim"]["ids"]))

    def test_kapali(self):
        d = hesap()["gunler"][0]
        ids = list(d["secim"]["ids"])
        r = hesap(kilit={d["tarih"]:ids},kapali=ids)
        self.assertIn("uyari",r["gunler"][0])
        for x in r["gunler"]:
            if x.get("secim"):
                self.assertFalse(set(ids).intersection(x["secim"]["ids"]))

    def test_sadece(self):
        for mod in ("hafta","seyahat","etkinlik"):
            r = hesap(mod,tek=True)
            for x in r["gunler"]:
                for c in [x.get("secim"),x.get("alternatif"),*x.get("secenek",[])]:
                    if c:
                        self.assertLessEqual(set(c["ids"]),set(ayar()["ids"])-{31})
        self.assertEqual(hesap(ids=[],tek=True)["tam"],0)

    def test_eksik(self):
        r = hesap(tek=True)
        d = next(d for d in r["gunler"] if d.get("eksik"))
        h = d["hava"]
        o = d["eksik"]
        a = ayar()|dict(tek=True)
        x = p.adaylar(h,d["amac"],a,set(a["ids"]+[o["id"]])-{31},{31},SINYAL,p.Random(0))
        self.assertEqual(len({p.g.iskelet(c["ids"]) for c in x}),o["ana"])

    def test_etkinlik(self):
        sec = hesap("etkinlik")["gunler"][0]["secenek"]
        self.assertEqual(len({p.g.iskelet(x["ids"]) for x in sec}),3)
        self.assertLess(sec[1]["f"],sec[0]["f"])
        self.assertGreater(sec[2]["f"],sec[0]["f"])
        for c in hesap("etkinlik",etkin="Düğün")["gunler"][0]["secenek"]:
            self.assertGreaterEqual(c["f"],3.75)
            self.assertTrue(all("resmi" in p.U[i]["amac"] for i in c["ids"] if p.U[i]["kategori"]!="aksesuar"))

    def test_donus(self):
        v = ornek()
        self.assertEqual(p.hava(v,"2027-04-05",8,22)["t"],11)
        self.assertEqual(p.hava(v,"2027-04-05",8,14)["t"],14)
        self.assertIn("yağmur"," ".join(p.hava(v,"2027-04-08",8,22)["notlar"]))
        self.assertEqual(p.hava(v,"2027-04-05",20,2)["saat"][-1][0],2)
        del v["hourly"]
        self.assertFalse(p.hava(v,"2027-04-05",8,14)["saat"])
        self.assertIsNone(p.hava(v,"2028-04-05",8,14))

    def test_seyahat(self):
        r = hesap("seyahat")
        self.assertEqual(r["tam"],5)
        items = {x["id"] for x in r["bavul"]}
        self.assertEqual(items,{i for d in r["gunler"] for i in d["secim"]["ids"]})
        self.assertLessEqual(len(items)-len({p.U[i]["model_id"] for i in items}),2)
        self.assertEqual(sum(p.U[i]["tur"]=="sneaker" for i in items),1)
        x = r["bavul"][0]
        def say(ids):
            n = 0
            for d in r["gunler"]:
                rows = p.adaylar(d["hava"],d["amac"],ayar()|{"tek":True},ids,set(),{},p.Random(1))
                n += len({p.g.iskelet(row["ids"]) for row in rows})
            return n
        self.assertEqual(x["kayip"],say(items)-say(items-{x["id"]}))

    def test_guvenlik(self):
        for grup in ("notr","erkek","kadin"):
            for mod in ("hafta","etkinlik","seyahat"):
                r = hesap(mod,grup=grup)
                self.assertTrue(r["tam"])
                for d in r["gunler"]:
                    h = d["hava"]
                    for c in [d.get("secim"),d.get("alternatif"),*d.get("secenek",[])]:
                        if not c:
                            continue
                        parcalar = [p.U[i] for i in c["ids"]]
                        self.assertTrue(all(p.k.koleksiyona_uygun(x,grup) for x in parcalar))
                        self.assertFalse(any(p.k._hava_degerlendir(parcalar,h["t"],h["y"])[1:]))

    def test_oncelik(self):
        with app.app.test_request_context():
            self.assertFalse(app._sinyal(""))
        self.assertNotEqual(hesap(),p.olustur(ornek(),ayar(),{}))
        self.assertEqual(p.g.iskelet([58,92,1025]),p.g.iskelet([58,92,1632]))

    def test_uc_sicakliklar(self):
        for t in (-5,2,8,20,35):
            for y in (0,85):
                for a in p.g.AMACLAR:
                    for grup in ("kadin","erkek","notr"):
                        h = dict(t=t,ust=t,y=y,saat=[])
                        sec = p.adaylar(h,a,ayar()|dict(grup=grup),set(),set(),SINYAL,p.Random(12))
                        self.assertTrue(sec,(t,y,a,grup))
                        for c in sec[:3]:
                            parcalar = [p.U[i] for i in c["ids"]]
                            self.assertTrue(all(p.k.koleksiyona_uygun(x,grup) for x in parcalar))
                            self.assertFalse(any(p.k._hava_degerlendir(parcalar,t,y)[1:]))

    def test_http(self):
        c = app.app.test_client()
        self.assertEqual(c.post("/planla",json={}).status_code,400)
        with patch("app.api_getir",side_effect=[{"results":[dict(latitude=41,longitude=29)]},ornek()]):
            r = c.post("/planla",json=ayar())
            self.assertEqual(r.status_code,200)
            self.assertTrue(r.cache_control.no_store)
            self.assertEqual(r.json["tam"],7)
        with patch("app.api_getir",return_value=None):
            self.assertEqual(c.post("/planla",json=ayar()).status_code,422)
