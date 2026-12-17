"""Stil başına 30 reçete. Sayılar kalıcı M model kodlarıdır, ürün kimliği değildir.
Sütunlar dış, üst, alt ve ayakkabı. Virgül alternatifleri, tire boş katmanı gösterir.
İlk altı kış, sonraki on dört geçiş, 21–30 yaz için tasarlandı. Diğerleri farklı hava ve amaç koşullarını destekler.
Kesin sıcaklık aralığı her parçanın hava bantlarının kesişimidir.
"""
from functools import lru_cache

import moda
import koleksiyon


SATIRLAR = {
    "old_money": """1,65 11 20,103 40
65,1 50,87 18,103 40,39,113
1 87 103,18 27,39
1 50 103 39,40
65,67 124 - 113,114
66,65 10,86 103 39,40,113
47,69 50,90 55,99 39,63,31
49,5 51,86 55,97 63,46,113
5 11 56 40,45
73,69 83,91 55,110 42,31
8,47 51,15 55,97 63,42,44
74 15 20 45,115
69 59 - 42,31
47,69 52,95 61,55,110 42,31
80 57,16 108,101 118,30
65 86 103 39
5,69 60,95 61,110 42,63,31
49,8 87,90 55,103 39,40,113
7 51 56 45,63
69 121 - 42,31
- 52 61,55 42,119
- 60,95 112,105 119,42
- 51 55 63,42
- 83 58 31,42
- 60,91 61,110 119,42,31
- 15 20 26,45
- 59 - 31,42
- 52 105 119
- 91,95 110,112 42,31
- 15 22 42,119
1,65 11,87 18,103 27,40
65,66,67 10,50,87 20,56 39,40,114
5,47 15,51 55,56 39,40,42
7,74,80 11,15,16 20,56,101 26,45,118
- 52,60 22,61 26,45
- 60 61,110 31,63,119
- 51,52 55,61 44,63
- 16 20,24 30,31""",
    "streetwear": """2,66 10,87 18,103 41,28
66 50 18 41,27
68 88,10 18,103 41,27
78 87 103 41,27
2 87 18 27,41
66 10 103 41
48,64 84,81 54,98 43,116
72,70 85,84 54,99 117,43
62,77 53,95 102,98 116,44
71 12 104 116,25
75 85 102 41,117
77,64 84,90 98,99 43,117
64,71 53,13 54,99 116,43
70,48 13,92 98,102 41,44
48 12 102 41,116
72 53 104 117,116
76,68 85,84 54,98 25,116
62,71 14,81 54,19 43,44
3 84 102 41,116
71 81 111 43,117
- 53,95 106,105 116,117
- 53,95 105,106 43,120,116
- 14,81 106,23 25,117
- 94,14 23,105 117,120
- 89,81 106,105 116,43
- 53 23 25,120
- 81 105 25,117
- 95 107,106 43,116
- 53,95 110,106 44,117
- 14 105 116,25
2,66 10,50 18 27,28,41
68,78 10,88 18,103 27,41
48,72 13,84 19,98,102 41,43,116
62,77 12,85 19,54,104 25,44,117
- 53,94 105,106 25,117,120
- 14,81 23,105 32,119
- 53,81 22,110 25,120""",
    "smart_casual": """1 11 20 40
65,66 50,86 103 40,39,113
4 10 18 27,40
66,65 87,50 103,18 39,40,113
65 11 56 40
1 124 - 113
47,69 51,96 55,99 39,44,31
73,47 52,95 55,110 42,44,31
7,80 15,16 56,101 45,115,118
49,73 50,90 55,97 39,63,113
5,69 51,96 97,99 44,63,31
62,73 52,15 55,97 44,42
69 83 61 42
73 96 110 42,44
8,73 15,96 55,98 39,44,113
5 121 - 31,44
47 86 103 40,39
7 57 101 30,115
69,5 60,95 55,110 42,44
73 11 56 40,45
- 52,91 22,110 44,42,31
- 60,95 55,110 63,44,31
- 51,95 61,112 42,44
- 15 20 26,45
- 83,91 55,110 42,44,31
- 59 - 31,44
- 15 110 42,31
- 60 22 44,119
- 52,60 61,105 42,119
- 91 58 31,42
1,4,66 10,50,87 20,103 39,40
65,66 11,86 18,103 27,39,40
5,7,73 11,15,51 20,56 26,39,40,45
47,49 10,50,86 55,97,103 39,44,46
- 52,60 22,61,110 26,45
- 52,60 61,110 31,44,63
- 15,16 20,24 26,30,45
- 60,94 22,61 32,119""",
    "minimalist": """1 11 20 40
66,1 10,11 18,103 27,41,113
65,66 11,86 103 39,40,113
4 50 18 40
67 124 - 114
1 87 103 40
5,69 13,96 97,98 44,39,31
73,47 14,91 55,110 44,42
69 91 110 42,44
66,67 11,16 101,56 40,114
5 15 20 45,26
8,69 82,81 61,110 44,31
47,62 13,92 19,97 44,39
69 121 - 31,44
73,7 96,15 101,56 115,30
5,73 60,91 61,110 44,31
7 11 56 40
62,69 81,90 98,19 44,117
69 52 22 44,42
73 122 - 30,31
- 14,81 22,110,105 44,120
- 60 61 32,44
- 91 110 31,44
- 15 20 26,45
- 81 105 120,44
- 52,91 61,112 119,42
- 82,91 110,61 32,44
- 59 - 31,32
- 15 22 42,119
- 14 23 25,120
1,65,66 10,11 18,103 27,39,40
1,4 11,50 20,56 39,40
5,7 11,15 20,56 26,39,45
47,69 13,96 55,97 39,44
- 52,60 22,61 26,45
- 60,81 22,110 32,119
- 16 20,24 30,31""",
    "vintage": """1,66 87,10 103 27,40,113
65 11 20 40
66,68 88,87 18,103 41,27
78 10 103 27
4 87 18 41,27
65 124 - 113
49,64 88,90 100,99 46,39,113
6,70 13,92 100,97 43,46
47,49 51,86 103,99 63,39,113
71,64 14,95 99 43,117
72,71 84,90 19,99 43,117
64 94 100 43,63
80 57,16 108,101 118,30
64 90 58 31,42
70 81 99 43,117
79,70 88,92 97,100 46,41
49 86 103 39,63
47 52 19 43,42
5 121 - 31,63
62,64 92,90 100,99 46,43
- 94,95 105,106 43,119
- 52 58 31,42
- 95 106,112 117,43
- 14,81 106,105 43,117
- 94,95 61,110 119,32
- 83,52 55,105 63,43
- 59 - 31,119
- 94,95 112,105 119,42
- 60 105 119,117
- 81 107 43,117
1,65 10,11,87 18,103 27,40
4,66 50,87 20,103 39,40
6,49 10,88 19,100 39,43,46
47,71 51,94 55,99 42,43,63
- 52,94 22,61 32,119
- 94 105,110 43,117
- 60 61,110 26,45""",
    "elegant": """65,1,67 11,50 20,56 40,114
67 11 56 114
1,65 11,86 103 40,39,113
65 124 - 113,114
65 50 103 40
1 11 18 40
74,80 57,16 108,101 30,118
7,74,80 15,16 20,56 45,115,118
67 57 101 114
80 16 109 30,118
5 59 - 31,42
73,69 91,96 110,61 42,31
69,47 96,51 55,97 63,42,113
65 11 56 40
74,73 93,57 101,56 115,30
5,73 15,90 55,97 39,63,31
73 121 - 31,42
7 122 - 30,115
69,73 83,91 61,110 42,31
1,65 86,11 103 40,113
- 123 - 30
- 59 - 31,42
- 15 20 45,26
- 57 109 30,118
- 60,91 61,110 42,119,31
- 91,95 110,112 42,31
- 93 101 115,30
- 15,83 61,55 42,119,63
- 52,60,95 22,112,61 42,119,31
- 16 108 30,26
1,65 11,50 20,56 39,40
65,67 11,86 20,103 40,113,114
5,7,74 15,16 20,56 26,30,45,115
5,69,47 51,96,15 55,61,97 42,63,39,113
- 52,60 22,61,110 26,45
- 60 61,110 31,42,63
- 16,57 20,24 30,31
- 17 - 30,31""",
}

KATLAR = ("dis", "ust", "alt", "ayakkabi")
PALET = {
    "old_money": moda.SADE | {"Mavi", "Haki"},
    "streetwear": moda.PALETLER["streetwear"],
    "smart_casual": moda.PALETLER["smart_casual"],
    "minimalist": moda.PALETLER["minimalist"],
    "vintage": moda.PALETLER["vintage"],
    "elegant": moda.SADE | {"Pembe", "Yeşil"},
}
DERECE = {"old_money": (2, 5), "streetwear": (1, 3), "smart_casual": (2, 5),
          "minimalist": (1, 5), "vintage": (1, 5), "elegant": (2, 5)}
DISLANAN = {
    "old_money": {"file", "polar", "naylon", "teknik"},
    "streetwear": {"saten", "tüvit"},
    "smart_casual": {"polar", "file"},
    "minimalist": {"tüvit", "flanel"},
    "vintage": {"teknik", "naylon"},
    "elegant": {"file", "polar", "naylon", "teknik", "sentetik"},
}


def oku(satir):
    return tuple(tuple(map(int, hucre.split(","))) if hucre != "-" else ()
                 for hucre in satir.split())


TARIFLER = {stil: tuple(oku(s) for s in metin.splitlines()) for stil, metin in SATIRLAR.items()}


# Aynı işlevi gören alternatifler. Orijinal sıralar ve reçete kodları sabittir.
ESDEGER = {
    26: (151, 224), 11: (229,), 51: (138, 60, 229),
    94: (95, 60), 71: (79,), 9: (216,), 75: (135,), 104: (21,),
    1: (65, 130), 65: (1, 130), 67: (1,), 5: (163, 75), 69: (163, 75),
    47: (131, 62, 8), 49: (133,), 48: (129, 72), 6: (70, 167),
    7: (164, 73), 73: (7, 134), 74: (164, 134), 80: (74,),
    15: (138, 60), 52: (142, 178), 83: (142, 178),
    50: (139, 10), 86: (10,), 87: (10,), 57: (138,), 84: (213,),
    20: (101, 145, 187, 22), 18: (217, 145), 103: (217, 145),
    55: (147, 22), 56: (145, 187), 61: (22,), 110: (22,),
    97: (19, 183), 99: (19,), 98: (54,), 102: (146, 217),
    23: (106, 112), 105: (112,), 112: (105,), 42: (150, 221),
    45: (151,), 39: (148, 27), 40: (113, 27),
    113: (40, 27), 114: (39,), 63: (150, 221), 119: (221,),
    25: (211, 220), 43: (219,), 44: (221,), 116: (220,),
}


def katalogla_bagla(modeller):
    aile = {}
    for mid, m in modeller.items():
        if "recete_temeli" in m:
            aile.setdefault(m["recete_temeli"], []).append(moda.no(mid))
    for stil, metin in SATIRLAR.items():
        planlar = []
        for satir in metin.splitlines():
            katlar = []
            for asillar in oku(satir):
                secenek = list(asillar)
                for n in asillar:
                    secenek.extend(ESDEGER.get(n, ()))
                    # Resmî ortak kalıplar sadece amaç ve hava havuzundan gelir.
                    if stil in ("smart_casual", "minimalist", "elegant", "old_money"):
                        if n in (56, 103, 18, 61, 101):
                            secenek.extend((226, 227))
                        if n in (73, 74, 5):
                            secenek.append(228)
                        if n in (39, 42, 63):
                            secenek.extend((224, 225))
                    secenek.extend(x for x in aile.get(n, ())
                                   if stil in modeller[f"M-{x:04}"]["stiller"])
                if stil == "streetwear":
                    # Aynı katmanda kısa kadın üstleri, erkek ağır jarse ve nötr kutu kesimler.
                    for temel, ek in ((53, (95, 141, 175, 214)), (14, (141, 175, 214)),
                                      (105, (23, 188, 112)), (10, (139, 181)),
                                      (18, (190, 186)), (41, (149, 191)),
                                      (116, (152, 153, 192)), (117, (152, 192, 223)),
                                      (66, (4, 68, 166, 167))):
                        if temel in asillar:
                            secenek.extend(ek)
                if stil == "streetwear" and 71 in asillar:
                    secenek.extend((9, 216))
                if stil == "minimalist" and 69 in asillar:
                    secenek.append(135)
                katlar.append(tuple(dict.fromkeys(secenek)))
            planlar.append(tuple(katlar))
        TARIFLER[stil] = tuple(planlar)


def uygun(p, stil):
    alt, ust = DERECE[stil]
    kesim = p.get("kesim", "")
    if stil in ("old_money", "elegant") and any(k in kesim for k in ("kapüşon", "körüklü", "baggy")):
        return False
    if stil == "minimalist" and "kareli" in kesim:
        return False
    if stil == "streetwear" and "ütü çizgili" in kesim:
        return False
    return (alt <= p["resmiyet"] <= ust and p.get("malzeme") not in DISLANAN[stil]
            and p["renk"] in PALET[stil])


class Motor:
    def __init__(self, urunler):
        self.urunler = urunler
        self.stiller = {uid: {s for s in TARIFLER if uygun(p, s)}
                        for uid, p in urunler.items()}

    def havuz(self, parcalar, profil, amac, t, cinsiyet=None):
        # Önbellek yalnızca katalog filtrelerini tutar, geçmiş ve RNG içermez.
        anahtar = tuple(tuple(p["id"] for p in parcalar[kat]) for kat in KATLAR)
        return self._koleksiyon(anahtar, profil or None, amac, t, cinsiyet)

    @lru_cache(maxsize=512)
    def _koleksiyon(self, anahtar, profil, amac, t, cinsiyet):
        planlar = self._sicaklik(anahtar, profil, amac, t)
        if not cinsiyet:
            return planlar
        # Temel reçeteyi de koru. Ek varyant aynı sıcaklık filtresinden gelir.
        ek = []
        for kod, katlar in planlar:
            tercih = koleksiyon.odak(kod.rsplit("-", 1)[0], cinsiyet)
            # Önce aynı reçete ve sıcaklık içinde koleksiyona özgü kesimleri dene.
            ozel = tuple(tuple(p for p in kat if p["cinsiyet"] == cinsiyet) or kat
                         for kat in katlar)
            yeni = koleksiyon.varyant(ozel, tercih)
            if any(len(a) != len(b) for a, b in zip(katlar, yeni)):
                ek.append((kod, yeni))
        return planlar + tuple(ek)

    @lru_cache(maxsize=512)
    def _sicaklik(self, anahtar, profil, amac, t):
        # Aynı bantta serin ve sıcak uçlar farklı katmanlar gerektirebilir.
        planlar = self._planlar(anahtar, profil or None, amac, t >= 24)
        if not planlar or t <= 10:
            return planlar
        def kayip(p):
            k = p.get("sicaklik_cezasi")
            return min(k["tavan"], max(0, t-k["esik"]) * k["derece_basina"]) if k else 0

        def en_serin(aday):
            alt = min(map(kayip, aday))
            return alt, tuple(p for p in aday if kayip(p) == alt)

        # Yalnızca sıcaklık cezası olan yuvaları daralt.
        if not any(kayip(self.urunler[uid]) for kat in anahtar for uid in kat):
            return planlar
        puanli = []
        for ad, katlar in planlar:
            sonuc = [en_serin(kat) for kat in katlar]
            puanli.append((sum(x for x, _ in sonuc), ad, tuple(y for _, y in sonuc)))
        en_az = min(x for x, _, _ in puanli)
        return tuple((ad, kat) for x, ad, kat in puanli if x == en_az)

    @lru_cache(maxsize=512)
    def _planlar(self, anahtar, profil, amac, yaz):
        gruplar = {}
        for kat, ids in zip(KATLAR, anahtar):
            for uid in ids:
                p = self.urunler[uid]
                if amac in p["amac"] and moda.uygun(p):
                    gruplar.setdefault((kat, moda.model(p)), []).append(p)
        # Yağmur botu zorunluysa kıyafetin geri kalanını reçeteden seç.
        yagis = [p for uid in anahtar[-1] if (p := self.urunler[uid]).get("yagis_ayakkabisi") and amac in p["amac"]]
        planlar = []
        for stil in ([profil] if profil in TARIFLER else TARIFLER):
            for i, satir in enumerate(TARIFLER[stil], 1):
                if bool(satir[0]) == yaz:
                    continue
                katlar = []
                for kat, modeller in zip(KATLAR, satir):
                    if not modeller:
                        continue
                    if kat == "ayakkabi" and yagis:
                        aday = tuple(yagis)
                    else:
                        aday = tuple(p for n in modeller for p in gruplar.get((kat, n), ())
                                     if stil in self.stiller[p["id"]])
                    if not aday:
                        break
                    katlar.append(aday)
                else:
                    planlar.append((f"{stil}-{i:02}", tuple(katlar)))
        return tuple(planlar)
