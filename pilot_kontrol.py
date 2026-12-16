"""Ağ kullanmadan standart ve genişletilmiş senaryoları ölç."""
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter_ns

import katalog as k


def olc(genis=False):
    sicaklik = (-10, 0, 9, 10, 15, 16, 23, 24, 32, 40)
    yagis = (0, 49, 50, 100)
    if genis:
        sicaklik = (-18, -10, -1, 0, 2, 5, 9, 10, 12, 15, 16, 19, 23, 24, 27, 29, 30, 34, 35, 40)
        yagis = (0, 25, 49, 50, 100)
    senaryolar = product(("kadin", "erkek", "notr"), sicaklik, k.HEDEF, yagis, range(10 if genis else 6))
    sonuclar = []
    for i, (cins, t, amac, yagmur, _) in enumerate(senaryolar):
        rng = Random((20000 if genis else 10000) + i)
        iz = {}
        baslangic = perf_counter_ns()
        c = k.gecmisle_sec(t, amac, cins, yagmur, (), rng, iz=iz)
        sure = (perf_counter_ns() - baslangic) / 1e6
        ana = [p for p in c if p["kategori"] != "aksesuar"]
        assert all(k.hava_bandi(t) in p["hava"] and p["cinsiyet"] in ("hepsi", cins) for p in c)
        assert any(p.get("aksesuar_rolu") == "yagis" for p in c) == (yagmur >= 50)
        assert yagmur < 50 or not any(p.get("yagmur_riski") for p in c)
        kat = [p["kategori"] for p in ana]
        assert kat.count("ust") == kat.count("ayakkabi") == 1
        assert kat.count("alt") == int(not any(p.get("tek_parca") for p in ana))
        assert kat.count("dis") == int(t < 24)
        if t < 0:
            assert k.KIS_ROLLERI <= {p.get("aksesuar_rolu") for p in c}
            assert any(p.get("soguk_ayakkabi") for p in ana)
        sonuclar.append(dict(cins=cins, recete=iz["recete"], eksik=sum(not p["webp"] for p in c),
            tam=tuple(sorted(p["id"] for p in c)), ana=k.ana_kimlik(c),
            model=tuple(p["model_id"] for p in ana), renk=tuple(p["renk"] for p in ana),
            webp=sum(bool(p["webp"]) for p in ana), sure=sure,
            puan=k.kombin_puanla(c, t, amac, yagmur), renk_puani=k.renk_dengesi(c)[0],
            hava=k._hava_degerlendir(c, t, yagmur)[0]))
    return sonuclar


def rapor(seri):
    print("Tüm parçalar WebP", sum(x["eksik"] == 0 for x in seri))
    for grup in ("kadin", "erkek", "notr"):
        print(grup, len({s["tam"] for s in seri if s["cins"] == grup}))
    print("Senaryo", len(seri))
    print("Reçeteli", sum(bool(s["recete"]) for s in seri))
    print("Kullanılan reçete", len({s["recete"] for s in seri if s["recete"]}))
    for ad in ("tam", "ana", "model", "renk"):
        print("Benzersiz", ad, len({x[ad] for x in seri}))
    for ad in ("puan", "renk_puani", "hava", "sure"):
        print("Ortalama", ad, round(mean(x[ad] for x in seri), 3))
    print("P95 ms", sorted(x["sure"] for x in seri)[int(len(seri) * .95) - 1])
    print("50 puan altı", sum(x["puan"] < 50 for x in seri))
    print("WebP en az bir", sum(x["webp"] > 0 for x in seri))
    print("WebP tüm ana parçalar", sum(x["webp"] == len(x["ana"]) for x in seri))


if __name__ == "__main__":
    rapor(olc())
    rapor(olc(genis=True))
