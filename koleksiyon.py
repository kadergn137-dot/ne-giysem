"""Koleksiyon tercihleri. Kodlar M model numaralarıdır.

Bir model birçok koleksiyonda kullanılabilir. Bunlar katalog erişimini
sınırlamayan, belirli kesim ve katmanları öne çıkaran editoryal tercihler.
"""
from moda import model

# Stil başına kadın, erkek ve nötr koleksiyonlarının odak parçaları.
# Kısa katman + yüksek bel, yapılandırılmış omuz + düz paça ve
# rahat katman + sade taban gibi farklı siluetler aynı havuzu paylaşır.
ODAK = {
    "old_money": {
        "kadin": {69, 80, 90, 91, 95, 58, 99, 110, 112, 31, 113, 118},
        "erkek": {65, 47, 49, 50, 51, 52, 55, 56, 105, 40, 63, 115},
        "notr": {1, 5, 8, 10, 60, 86, 87, 61, 103, 42, 44, 46},
    },
    "streetwear": {
        "kadin": {68, 64, 70, 81, 89, 95, 98, 99, 106, 111, 116},
        "erkek": {2, 48, 72, 77, 12, 84, 102, 54, 105, 41, 43},
        "notr": {66, 62, 71, 76, 14, 53, 85, 19, 104, 23, 44, 117},
    },
    "smart_casual": {
        "kadin": {67, 69, 73, 57, 90, 96, 99, 101, 110, 121, 31, 114},
        "erkek": {65, 7, 47, 49, 50, 51, 52, 55, 56, 39, 45, 63},
        "notr": {66, 5, 8, 62, 15, 60, 83, 22, 61, 97, 44},
    },
    "minimalist": {
        "kadin": {67, 69, 73, 81, 90, 91, 96, 98, 101, 110, 122, 31},
        "erkek": {1, 7, 47, 11, 15, 52, 55, 97, 105, 39, 40, 45},
        "notr": {66, 5, 62, 13, 14, 60, 82, 19, 22, 61, 44, 117},
    },
    "vintage": {
        "kadin": {64, 70, 80, 90, 95, 99, 100, 107, 111, 118, 113},
        "erkek": {6, 47, 49, 79, 51, 88, 92, 103, 105, 39, 46},
        "notr": {66, 71, 72, 62, 14, 84, 94, 19, 61, 43, 117},
    },
    "elegant": {
        "kadin": {67, 69, 80, 16, 57, 90, 96, 95, 101, 110, 112, 114, 118, 30, 31},
        "erkek": {65, 7, 74, 47, 15, 51, 52, 83, 93, 55, 56, 40, 45, 63, 115},
        "notr": {1, 5, 73, 11, 60, 86, 91, 22, 61, 103, 39, 42},
    },
}

ORTAK = {
    "kadin": {67, 68, 69, 80, 90, 95, 98, 99, 101, 110, 113, 114, 124},
    "erkek": {4, 47, 48, 50, 51, 65, 74, 77, 55, 56, 102, 105, 40, 45},
    "notr": {5, 8, 14, 19, 60, 61, 62, 66, 71, 87, 44, 117},
}


def odak(profil, cinsiyet):
    return ODAK.get(profil, ORTAK).get(cinsiyet, frozenset())


def varyant(katlar, tercih):
    """Yalnızca mevcut filtreleri geçen parçalar içinde kesim tercihi uygula."""
    sonuc = []
    for kat in katlar:
        secilen = tuple(p for p in kat if model(p) in tercih)
        sonuc.append(secilen or kat)
    return tuple(sonuc)


def agirlik(ana, tercih):
    # Üst ve altın birlikte kurduğu silueti öne çıkar. Tek parçalar iki
    # katmanı da karşılar. Ayakkabı tek başına belirleyici olmasın.
    puan = 0
    for p in ana:
        if model(p) in tercih:
            if p.get("tek_parca"):
                puan += 4
            elif p["kategori"] == "ayakkabi":
                puan += 1
            else:
                puan += 2
    return (1, 1.25, 2, 3, 6, 8, 12, 14)[min(puan, 7)]
