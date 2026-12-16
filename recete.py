"""Stil başına 30 reçete. Sayılar kalıcı M model kodlarıdır, ürün kimliği değildir.
Sütunlar dış, üst, alt ve ayakkabı. Virgül alternatifleri, tire boş katmanı gösterir.
İlk altı kış, sonraki on dört geçiş, 21–30 yaz için tasarlandı. Diğerleri farklı hava ve amaç koşullarını destekler.
Kesin sıcaklık aralığı her parçanın hava bantlarının kesişimidir.
"""
from functools import lru_cache

import moda


SATIRLAR = {
    "old_money": """1,65 11 20,103 40
65 50 18,103 40,39
1 87 103,18 27,39
1 50 103 39,40
65,67 124 - 113,114
66 10,86 103 39,40
47 50 55 39,63
49 51 55 63,46
5 11 56 40,45
73 83 55 42
8 51 55 63,42
74 15 20 45,115
69 59 - 42,31
47 52 61,55 42
80 57 108 118,30
65 86 103 39
5 60 61 42,63
49 87 55 39,40
7 51 56 45,63
69 121 - 42,31
- 52 61,55 42,119
- 60 112 119,42
- 51 55 63,42
- 83 58 31,42
- 60 61 119,42
- 15 20 26,45
- 59 - 31,42
- 52 105 119
- 91 110 42,31
- 15 22 42,119
1,65 11,87 18,103 27,40
65,66 10,50 20,56 39,40
5,47 15,51 55,56 39,40,42
7,74 11,15 20,56 26,45
- 52,60 22,61 26,45
- 60 61,110 31,63,119
- 51,52 55,61 44,63
- 16 20,24 30,31""",
    "streetwear": """2 10 18 41,28
66 50 18 41,27
68 88 18 41
78 87 103 41,27
2 87 18 27,41
66 10 103 41
48 84 54 43,116
72 85 54 117,43
62 53 102 116,44
71 12 104 116,25
75 85 102 41,117
77 84 98 43,117
64 53 54 116,43
70 13 98 41,44
48 12 102 41,116
72 53 104 117,116
76 85 54 25,116
62 14 54 43,44
3 84 102 41,116
71 81 111 43,117
- 53 106 116,117
- 53 105 43,120
- 14 106 25,117
- 94 23 117,120
- 89 106 116,43
- 53 23 25,120
- 81 105 25,117
- 95 107 43,116
- 53 110 44,117
- 14 105 116,25
2,66 10,50 18 27,28,41
68,78 10,88 18,103 27,41
48,72 13,84 19,98,102 41,43,116
62,77 12,85 19,54,104 25,44,117
- 53,94 105,106 25,117,120
- 14,81 23,105 32,119
- 53,81 22,110 25,120""",
    "smart_casual": """1 11 20 40
65 50 103 40,39
4 10 18 27,40
66 87 103 39,40
65 11 56 40
1 124 - 113
47 51 55 39,44
73 52 55 42,44
7 15 56 45,115
49 50 55 39,63
5 51 97 44,63
62 52 55 44,42
69 83 61 42
73 96 110 42,44
8 15 55 39,44
5 121 - 31,44
47 86 103 40,39
7 57 101 30,115
69 60 55 42
73 11 56 40,45
- 52 22 44,42
- 60 55 63,44
- 51 61 42,44
- 15 20 26,45
- 83 55 42,44
- 59 - 31,44
- 15 110 42,31
- 60 22 44,119
- 52 61 42,119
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
66 10 18 27,41
65 11 103 39,40
4 50 18 40
67 124 - 114
1 87 103 40
5 13 97 44,39
73 14 55 44
69 91 110 42,44
66 11 101 40
5 15 20 45,26
8 82 61 44
47 13 19 44
69 121 - 31,44
73 96 101 115,30
5 60 61 44
7 11 56 40
62 81 98 44,117
69 52 22 44,42
73 122 - 30,31
- 14 22 44,120
- 60 61 32,44
- 91 110 31,44
- 15 20 26,45
- 81 105 120,44
- 52 61 119,42
- 82 110 32,44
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
    "vintage": """1 87 103 27,40
65 11 20 40
66 88 18 41,27
78 10 103 27
4 87 18 41,27
65 124 - 113
49 88 100 46,39
6 13 100 43,46
47 51 103 63,39
71 14 99 43,117
72 84 19 43,117
64 94 100 43,63
80 57 108 118
64 90 58 31,42
70 81 99 43,117
79 88 97 46,41
49 86 103 39,63
47 52 19 43,42
5 121 - 31,63
62 92 100 46,43
- 94 105 43,119
- 52 58 31,42
- 95 106 117,43
- 14 106 43,117
- 94 61 119,32
- 83 55 63,43
- 59 - 31,119
- 94 112 119,42
- 60 105 119,117
- 81 107 43,117
1,65 10,11,87 18,103 27,40
4,66 50,87 20,103 39,40
6,49 10,88 19,100 39,43,46
47,71 51,94 55,99 42,43,63
- 52,94 22,61 32,119
- 94 105,110 43,117
- 60 61,110 26,45""",
    "elegant": """65 11 20 40
67 11 56 114
1 11 103 40,39
65 124 - 113,114
65 50 103 40
1 11 18 40
74 57 108 30
7 15 20 45,115
67 57 101 114
80 16 109 30,118
5 59 - 31,42
73 91 110 42,31
69 96 55 63,42
65 11 56 40
74 93 101 115,30
5 15 55 39,63
73 121 - 31,42
7 122 - 30,115
69 83 61 42
1 86 103 40
- 123 - 30
- 59 - 31,42
- 15 20 45,26
- 57 109 30,118
- 60 61 42,119
- 91 110 42,31
- 93 101 115,30
- 15 61 42,119
- 52 22 42,119
- 16 108 30,26
1,65 11,50 20,56 39,40
65,67 11,86 20,103 40,113,114
5,7,74 15,16 20,56 26,30,45,115
5,69 51,96 55,61 42,63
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

    def havuz(self, parcalar, profil, amac, t):
        # Önbellek yalnızca katalog filtrelerini tutar, geçmiş ve RNG içermez.
        anahtar = tuple(tuple(p["id"] for p in parcalar[kat]) for kat in KATLAR)
        return self._sicaklik(anahtar, profil or None, amac, t)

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
                if amac in p["amac"]:
                    gruplar.setdefault((kat, moda.model(p)), []).append(p)
        # Yağmur botu zorunluysa kıyafetin geri kalanını reçeteden seç.
        yagis = gruplar.get(("ayakkabi", 29))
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
