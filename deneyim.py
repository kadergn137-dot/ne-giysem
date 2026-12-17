"""İstek bazlı saatlik tahmin, açıklama ve tercih sinyalleri."""
from collections import Counter
from datetime import datetime
from math import isfinite


def sayi(x):
    return type(x) in (int, float) and isfinite(x)


def saatleri_oku(hourly, simdi):
    """Open-Meteo'nun şehir yerel saatlerini kullan. Eksik sütunlar bağımsızdır."""
    if not isinstance(hourly, dict) or not isinstance(hourly.get("time"), list):
        return [], [], [], None

    def deger(ad, i):
        dizi = hourly.get(ad)
        if isinstance(dizi, list) and i < len(dizi) and sayi(dizi[i]):
            return round(dizi[i])

    try:
        an = datetime.fromisoformat(simdi["time"]).replace(minute=0, second=0, microsecond=0)
    except (KeyError, TypeError, ValueError):
        return [], [], [], None
    saatlik, gun, uyari = [], [], []
    onceki = None
    tepe = round(simdi["apparent_temperature"])
    yon = None
    for i, ham in enumerate(hourly["time"]):
        try:
            saat = datetime.fromisoformat(ham)
        except (ValueError, TypeError):
            continue
        if saat.tzinfo != an.tzinfo:
            continue
        etiket = saat.strftime("%H:%M")
        sicaklik = deger("temperature_2m", i)
        if saat >= an and sicaklik is not None and len(saatlik) < 6:
            saatlik.append(dict(saat=etiket, sicaklik=sicaklik))
        if saat.date() != an.date():
            continue
        t = deger("apparent_temperature", i)
        yagis = deger("precipitation_probability", i)
        if saat.hour in (8, 14, 19) and t is not None:
            gun.append(dict(saat=etiket, hissedilen=t))
        if saat < an:
            continue
        if yagis is not None and 0 <= yagis <= 100:
            if onceki is not None and (onceki >= 50) != (yagis >= 50):
                fiil = "artıyor" if yagis >= 50 else "azalıyor"
                uyari.append(f"{etiket} civarında yağış ihtimali {fiil} (%{yagis}).")
            onceki = yagis
        if t is None or saat == an or saat.hour > 21:
            continue
        if t - tepe >= 6 and not yon:
            yon = "isinma"
        tepe = max(tepe, t)
        if tepe - t >= 6 and t < 20 and saat.hour >= 16 and yon != "soguma":
            yon = "soguma"
            uyari.insert(0, f"Akşam hissedilen sıcaklık {t} °C’ye düşüyor. Yanına bir dış katman al.")
    if yon == "isinma":
        uyari.insert(0, f"Gün içinde {tepe} °C hissedilecek. Kolayca çıkarabileceğin bir katman seç.")
    return saatlik, gun, uyari[:3], yon


def aciklama(parcalar, t=None, yagis=0, yon=None):
    ana = {p["kategori"]: p for p in parcalar if p["kategori"] != "aksesuar"}
    dis = ana.get("dis")
    ust = ana.get("ust")
    ayak = ana.get("ayakkabi")
    def ad(p):
        return p["ad"].replace("İ", "i").replace("I", "ı").lower()

    cumleler = []
    if t is not None and dis and ust:
        cumleler.append(f"{t} °C için iki kat seçtik. İçte {ad(ust)}, dışta {ad(dis)}.")
        if yon == "isinma":
            cumleler.append("Isındığında dış katmanı çıkarabilirsin.")
    elif t is not None and ust:
        cumleler.append(f"Hava {t} °C hissedildiği için üstte yalnızca {ad(ust)} seçtik.")
        if yon == "soguma":
            cumleler.append("Akşam için yanına bir ceket al.")
    if yagis >= 50 and any(p.get("aksesuar_rolu") == "yagis" for p in parcalar):
        if ayak and not ayak.get("yagmur_riski"):
            cumleler.append(f"Yağış ihtimali %{yagis} olduğu için {ad(ayak)} ve şemsiye ekledik.")
        else:
            cumleler.append(f"%{yagis} yağış ihtimaline karşı şemsiyeni unutma.")
    elif len(cumleler) < 2:
        renkler = Counter(p["renk"] for p in ana.values())
        if renkler:
            renk, adet = renkler.most_common(1)[0]
            if adet > 1:
                cumleler.append(f"{renk} tonunun tekrarı parçaları birbirine bağlıyor.")
            elif len(renkler) > 1:
                sade = {"Siyah", "Beyaz", "Gri", "Krem", "Bej"}
                temel = next((r for r in renkler if r in sade), None)
                vurgu = next((r for r in renkler if r not in sade), None)
                if temel and vurgu:
                    cumleler.append(f"{temel} ve {vurgu.lower()} bir araya gelince {vurgu.lower()} daha belirgin görünüyor.")
                elif ayak:
                    cumleler.append(f"Görünümü {ad(ayak)} ile tamamladık.")
                else:
                    cumleler.append(f"{renk} ve {list(renkler)[1].lower()} tonlarını eşleştirdik.")
            elif not cumleler:
                cumleler.append(f"{renk} tonu bu panonun ana rengi.")
    return " ".join(cumleler) or "Bu panoda yalnızca aksesuar var."


def sinyaller(kayitlar, urunler):
    puan = Counter()
    for oy, ids in kayitlar:
        ana = [urunler[i] for i in ids if i in urunler and urunler[i]["kategori"] != "aksesuar"]
        for alan in ("design_family", "renk", "tur"):
            for deger in {p[alan] for p in ana}:
                puan[alan, deger] += oy
    return puan


def carpan(ana, puan, yon):
    sonuc = 1
    if puan:
        for p in ana:
            for alan, pay in (("design_family", .08), ("renk", .04), ("tur", .03)):
                sonuc += pay * max(-3, min(3, puan.get((alan, p[alan]), 0))) / (3 * len(ana))
        dna = puan.get("dna")
        if dna:
            # En yüksek stil yakınlığı dahi ağırlığı en fazla %10 değiştirir.
            yakinlik = sum(max((dna.get(s, 0) for s in p["stiller"]), default=0)
                           for p in ana) / len(ana)
            sonuc += max(-.10, min(.10, (yakinlik - 100 / 6) / 200))
    if yon:
        for p in ana:
            if yon == "isinma" and p["kategori"] == "ust" and p.get("yalitim", 3) <= 2:
                sonuc *= 1.2
            if yon == "soguma" and p["kategori"] == "dis" and p.get("yalitim", 2) >= 3:
                sonuc *= 1.2
    return sonuc
