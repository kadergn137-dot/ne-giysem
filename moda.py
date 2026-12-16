"""Editoryal tercihler. Numaralar kalıcı model kimliklerinin sayısal kısmı."""
from functools import lru_cache

KLASIK = {26, 39, 40, 42, 45, 63, 113, 115}
DERI = {"Siyah", "Kahverengi", "Bordo", "Lacivert", "Camel", "Gri"}
SADE = DERI | {"Beyaz", "Bej", "Krem"}
CANLI = {"Sarı", "Turuncu", "Kırmızı", "Turkuaz", "Mor", "Hardal"}
PALETLER = {
    "old_money": SADE | {"Haki", "Mavi", "Yeşil"},
    "streetwear": SADE | CANLI | {"Mavi", "Haki", "Pembe"},
    "smart_casual": SADE | {"Mavi", "Haki", "Yeşil"},
    "minimalist": SADE - {"Bordo"} | {"Haki"},
    "vintage": SADE | {"Mavi", "Hardal", "Yeşil", "Haki", "Kırmızı"},
    "elegant": SADE | {"Pembe", "Yeşil", "Kırmızı"},
}
# Profili taşıyabilen ana modeller. Diğer parçalar destekleyici olabilir.
IMZA = {
    "old_money": {1, 5, 7, 11, 42, 47, 49, 50, 51, 52, 55, 56, 58, 60, 61, 63, 65, 74, 80, 83, 87, 113},
    "streetwear": {2, 12, 25, 41, 43, 48, 53, 54, 64, 68, 70, 72, 84, 85, 98, 102, 104, 116, 117},
    "smart_casual": {5, 7, 39, 42, 44, 47, 50, 51, 52, 55, 56, 60, 62, 73, 83, 101, 110, 121},
    "minimalist": {1, 5, 11, 13, 14, 20, 39, 44, 60, 61, 66, 81, 82, 91, 96, 101, 110, 122},
    "vintage": {6, 41, 43, 47, 49, 58, 64, 70, 71, 72, 80, 87, 88, 94, 99, 100, 103, 118},
    "elegant": {7, 17, 20, 30, 40, 45, 56, 57, 58, 59, 65, 67, 74, 80, 93, 108, 109, 114, 115, 122, 123},
}


@lru_cache(None)
def no(mid):
    return int(mid[2:]) if mid and mid.startswith("M-") and mid[2:].isdigit() else 0


def model(p):
    return no(p.get("model_id"))


# Tek ton boyamada taban ve bağcık ayrımı zayıflayan parlak renkleri
# öneri dışına al. Kauçuk yağmur botunda canlı renk doğal bir seçenektir.
SPOR = {"Beyaz", "Siyah", "Gri", "Haki", "Krem", "Bej", "Lacivert"}
AYAKKABI = {
    **{n: DERI for n in KLASIK},
    25: SPOR, 27: DERI, 28: DERI, 29: {"Sarı", "Kırmızı", "Mavi"},
    30: {"Siyah", "Bej", "Lacivert"}, 31: {"Siyah", "Bej", "Pembe"},
    32: {"Kahverengi", "Beyaz", "Bej"}, 41: DERI, 43: SPOR | {"Bordo"},
    44: SPOR, 46: {"Camel", "Bej", "Kahverengi", "Haki", "Gri"},
    114: DERI, 116: SPOR, 117: SPOR, 118: DERI, 119: SPOR | {"Camel"}, 120: SPOR,
}


@lru_cache(None)
def palet(mid):
    n = no(mid)
    if n in AYAKKABI:
        return AYAKKABI[n]
    if n in {19, 54, 64, 71, 97, 98, 99, 100, 106, 111}:
        return {"Mavi", "Lacivert", "Siyah", "Gri", "Beyaz", "Krem"}
    if n in {46, 49, 62, 77, 79, 102, 103, 119}:
        return SADE | {"Haki", "Yeşil", "Hardal"}
    if n in {1, 5, 7, 18, 20, 55, 56, 65, 67, 73, 74, 93, 108, 122}:
        return SADE | {"Mavi", "Haki"}
    if n in {15, 16, 17, 24, 30, 31, 51, 57, 59, 60, 61, 80, 109, 123}:
        return PALETLER["elegant"] | {"Mavi", "Mor"}
    if n in {2, 3, 4, 6, 8, 10, 11, 21, 27, 28, 33, 34, 35, 41, 47, 50, 65, 66, 76, 78, 83, 86, 87, 90, 91, 114, 124, 127, 128}:
        return SADE | {"Yeşil", "Haki", "Mavi", "Hardal"}
    if n in {32, 36, 37, 52, 58, 89, 94, 95, 96, 105, 110, 112, 121}:
        return SADE | {"Yeşil", "Haki", "Mavi", "Pembe", "Kırmızı"}
    return PALETLER["streetwear"] | {"Yeşil"}


def uygun(p):
    return model(p) not in AYAKKABI or p["renk"] in AYAKKABI[model(p)]


# Günlük havuzda takım parçaları bulunmadığında daha hafif alternatifler.
ZARIF_DESTEK = {5, 15, 22, 31, 42, 51, 55, 60, 61, 63, 69, 73, 83, 91, 96, 110, 112}


def tercih(p, profil):
    return (profil in p["stiller"] or model(p) in IMZA[profil]) and p["renk"] in PALETLER[profil]


def ceza(ana, t, profil=None):
    if not ana:
        return 0
    modeller = {model(p) for p in ana}
    renkler = {p["renk"] for p in ana}
    kumas = {p.get("malzeme") for p in ana}
    fark = max(p["resmiyet"] for p in ana) - min(p["resmiyet"] for p in ana)
    kayip = 6 * max(0, fark - 2) + 5 * max(0, len(renkler & CANLI) - 1)
    kayip += sum(2 for p in ana if model(p) and p["renk"] not in palet(p["model_id"]))
    if modeller & {12, 54, 85, 102, 104} and modeller & {26, 45, 74, 115}:
        kayip += 22
    if modeller & {57, 59, 108, 109, 123} and modeller & {75, 85, 104, 116, 120}:
        kayip += 18
    if modeller & {12, 85, 104} and modeller & {42, 63, 93, 108}:
        kayip += 14
    if {72, 88} <= modeller or {8, 90} <= modeller:
        kayip += 8
    if t >= 24 and kumas & {"polar", "kaşe", "kadife", "yün"}:
        kayip += 7
    if t < 10 and "keten" in kumas:
        kayip += 6
    if "saten" in kumas and kumas & {"polar", "file"}:
        kayip += 9
    if not profil or profil not in IMZA:
        return kayip
    kayip += 4 * len(renkler - PALETLER[profil])
    kayip += 7 * max(0, min(2, len(ana)) - sum(tercih(p, profil) for p in ana))
    if not modeller & IMZA[profil]:
        kayip += 5
    if profil == "old_money":
        kayip += 9 * bool(modeller & {12, 53, 54, 85, 102, 104, 116})
        kayip += 3 * bool(kumas & {"file", "naylon", "polar"})
    elif profil == "streetwear":
        bol = sum(any(s in p.get("kesim", "") for s in ("bol", "geniş", "oversize")) for p in ana)
        kayip += 4 * (bol > 2) + 6 * bool(modeller & {26, 45, 115})
    elif profil == "smart_casual":
        kayip += 5 * (not any(p["resmiyet"] in (3, 4) for p in ana))
        kayip += 7 * bool(modeller & {85, 104, 116})
    elif profil == "minimalist":
        kayip += 4 * max(0, len(renkler) - 2)
        kayip += 7 * any("kareli" in p.get("kesim", "") or model(p) == 72 for p in ana)
    elif profil == "vintage":
        kayip += 4 * (len(modeller & IMZA[profil]) > 2)
        kayip += 4 * (not kumas & {"denim", "süet", "flanel", "tüvit", "kadife"} and not modeller & {43, 47, 94, 118})
    elif profil == "elegant":
        kayip += 8 * bool(modeller & {9, 12, 53, 54, 72, 77, 78, 79, 85, 102, 104, 116})
        kayip += 6 * len(modeller & {3, 23, 25, 43, 64, 71, 106, 117, 120})
        kayip += 3 * sum(model(p) not in ZARIF_DESTEK and not tercih(p, profil) for p in ana)
        kayip += 4 * (not any(p["resmiyet"] >= 4 or p.get("malzeme") == "saten" for p in ana))
    return kayip


def atki(t, ruzgar, ana, profil):
    if t <= 2:
        return 1
    kapali = any(model(p) in {11, 50, 85, 91} or "dik yaka" in p.get("kesim", "") for p in ana)
    soguma = min(4, max(0, ruzgar - 10) / 6)
    return max(0, min(1, (13 - t + soguma - 4 * kapali - (profil == "minimalist")) / 10))
