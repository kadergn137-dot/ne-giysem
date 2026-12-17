"""Katalog verisini doğrula ve motorun beklediği ürün görünümünü oluştur."""
import json
from pathlib import Path


VERI = Path(__file__).resolve().parent / "veri"
KIS_ROLLERI = {"boyun", "bas", "el"}
GUNES_ROLLERI = {"gunes_goz", "gunes_bas"}
AKSESUAR_ROLLERI = KIS_ROLLERI | GUNES_ROLLERI | {"yagis", "canta"}
KATEGORILER = {"dis", "ust", "alt", "ayakkabi", "aksesuar"}
STILLER = {"klasik", "elegant", "minimalist", "smart_casual", "modern_casual", "spor",
           "old_money", "streetwear", "vintage", "preppy", "workwear", "athleisure"}


def _dogrula(kosul, kimlik, alan):
    if not kosul:
        raise ValueError(f"Katalog {kimlik!r} için geçersiz veya yinelenen {alan}")


def _model_dogrula(m, bantlar, ciziciler):
    mid = m["model_id"]
    kat = m["kategori"]
    _dogrula(kat in KATEGORILER, mid, "kategori")
    _dogrula(m["cinsiyet"] in {"kadin", "erkek", "hepsi", "notr"}, mid, "cinsiyet")
    _dogrula(m["svg_yedek"] in ciziciler, mid, "svg_yedek")
    _dogrula(type(m["resmiyet"]) is int and 1 <= m["resmiyet"] <= 5, mid, "resmiyet")
    for alan, izinli in (("hava", bantlar), ("amac", {"gunluk", "is", "resmi", "date"}),
                         ("stiller", STILLER)):
        degerler = m[alan]
        _dogrula(isinstance(degerler, list) and degerler and set(degerler).issubset(izinli), mid, alan)
    for alan in ("yalitim", "nefes_alabilirlik", "su_dayanikliligi"):
        if alan in m:
            _dogrula(type(m[alan]) is int and 1 <= m[alan] <= 5, mid, alan)
    oz = m["ozellikler"]
    _dogrula(oz.keys() <= {"tek_parca", "aksesuar_rolu", "soguk_ayakkabi", "yagis_ayakkabisi",
                           "yagmur_riski", "sicaklik_cezasi"}, mid, "özellik")
    if kat == "aksesuar":
        _dogrula(oz.get("aksesuar_rolu") in AKSESUAR_ROLLERI, mid, "aksesuar_rolu")
    else:
        _dogrula("aksesuar_rolu" not in oz, mid, "aksesuar_rolu")
    for alan, kategori in (("tek_parca", "ust"), ("yagis_ayakkabisi", "ayakkabi")):
        if alan in oz:
            _dogrula(kat == kategori and type(oz[alan]) is bool, mid, alan)
    if "soguk_ayakkabi" in oz:
        _dogrula(kat == "ayakkabi" and oz["soguk_ayakkabi"] in ("genel", "gunluk"), mid, "soguk_ayakkabi")
    if "yagmur_riski" in oz:
        _dogrula(kat == "ayakkabi" and 0 < oz["yagmur_riski"] <= 100, mid, "yagmur_riski")
    if "sicaklik_cezasi" in oz:
        kural = oz["sicaklik_cezasi"]
        _dogrula(kural.keys() == {"esik", "derece_basina", "tavan"}
                 and all(type(x) in (int, float) for x in kural.values())
                 and kural["derece_basina"] > 0 and kural["tavan"] > 0, mid, "sicaklik_cezasi")


def katalog_yukle(renkler, bantlar, ciziciler, dizin=VERI):
    def oku(ad):
        return json.loads((dizin / f"{ad}.json").read_text(encoding="utf-8"))

    malzemeler = oku("malzemeler")
    modeller = {}
    for model in oku("modeller"):
        mid = model["model_id"]
        _dogrula(isinstance(mid, str) and mid and mid not in modeller, mid, "model_id")
        _model_dogrula(model, bantlar, ciziciler)
        modeller[mid] = model

    urunler = {}
    for urun in oku("urunler"):
        uid = urun["id"]
        _dogrula(type(uid) is int and uid >= 0 and uid not in urunler, uid, "id")
        _dogrula(urun["model_id"] in modeller, uid, "model_id")
        _dogrula(type(urun["aktif"]) is bool, uid, "aktif")
        _dogrula(urun.get("malzeme") is None or urun["malzeme"] in malzemeler, uid, "malzeme")
        renk = urun["renk"]
        _dogrula(renk in renkler, uid, "renk")
        m = modeller[urun["model_id"]]
        urunler[uid] = {
            **urun, "parca": m["model"], "tur": m["tur"], "kategori": m["kategori"],
            "ad": urun.get("ad", renk + " " + m["model"]), "cinsiyet": m["cinsiyet"],
            "hava": m["hava"].copy(), "amac": m["amac"].copy(),
            "stiller": tuple(m["stiller"]), "resmiyet": m["resmiyet"],
            "svg": ciziciler[m["svg_yedek"]](renkler[renk]),
            **{alan: m[alan] for alan in ("kesim", "yalitim", "nefes_alabilirlik", "su_dayanikliligi", "amac_zorunlu")
               if alan in m},
            "webp": None, **m["ozellikler"],
        }

    # Sadece kaynağı kayıtlı, onaylı yerel ürün görsellerini yayınla.
    manifest = oku("gorseller")
    # Bir atlasın her hücresi ayrı tasarımdır. Sonradan çekilen renkler
    # tekil çekim kimliğini değil modelin ortak kök görselini devralır.
    aileler = {}
    sahipler = {}
    for g in manifest["gorseller"]:
        if g["durum"] != "onayli":
            continue
        uid = g["id"]
        kaynak = manifest["kaynaklar"].get(g["kaynak"])
        _dogrula(kaynak and kaynak.get("lisans") and kaynak.get("kosullar"), uid, "lisans")
        _dogrula(g["dosya"] == f"/urunler/{uid}.webp", uid, "dosya")
        if uid in urunler:
            mid = urunler[uid]["model_id"]
            aile = (kaynak["kaynak_kimligi"], g["cell"])
            _dogrula(aileler.setdefault(mid, aile) == aile, mid, "tasarım ailesi")
            for kimlik in (aile, g["sha256"], (g.get("kaynak_kimligi", aile[0]), g["cell"])):
                _dogrula(sahipler.setdefault(kimlik, mid) == mid, mid, "ortak görsel")
            urunler[uid]["webp"] = g["dosya"] + "?v=" + g["sha256"][:10]

    for u in urunler.values():
        u["design_family"] = aileler.get(u["model_id"], (u["model_id"], None))

    # JSON satır sırası seçimleri değiştirmesin. Pasif kimlikler eski oturumlar için saklanır.
    aktif = [urunler[i] for i in sorted(urunler) if urunler[i]["aktif"]]
    return modeller, urunler, aktif
