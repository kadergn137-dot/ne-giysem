"""Dolap hesabı. Her reçete yuvasında yalnızca sahip olunanlar veya tek eksik."""
from collections import Counter, defaultdict
from itertools import product
from random import Random

import deneyim
import katalog as k
import moda

U = k.URUNLER
AMACLAR = ("gunluk", "is", "resmi", "date")
KATLAR = ("dis", "ust", "alt", "ayakkabi")


def planlar(t, y, grup, amac, stil, kapali):
    havuz = defaultdict(list)
    for p in k.KATALOG:
        if (not k.koleksiyona_uygun(p, grup)
                or k.hava_bandi(t) not in p["hava"] or not moda.uygun(p)):
            continue
        if p["kategori"] == "aksesuar":
            if p["id"] in kapali:
                continue
            rol = p.get("aksesuar_rolu")
            if rol == "yagis" or (rol in k.KIS_ROLLERI and p.get("yalitim", 4) >= 3):
                havuz[rol].append(p)
            continue
        if amac not in p["amac"] or (p.get("yagis_ayakkabisi") and y < 50):
            continue
        if y >= 50 and (p.get("yagmur_riski") or
                        (p["kategori"] == "dis" and p.get("su_dayanikliligi", 3) < 2)):
            continue
        if p["kategori"] == "ayakkabi" and t <= 2:
            if not p.get("soguk_ayakkabi") or (amac != "gunluk" and p["soguk_ayakkabi"] != "genel"):
                continue
        havuz[p["kategori"]].append(p)
    roller = sorted(k.KIS_ROLLERI) if t <= 2 else []
    # Üç eksik kış aksesuarının toplam kaybı 30 puanı aşıyorsa botsuz
    # veya korumasız seçimle eşiği düşürmek yerine bir koruyucu yuva aç.
    if 2 < t < 10 and (10-t)*4.5 > 30:
        havuz["koruma"] = [p for rol in sorted(k.KIS_ROLLERI) for p in havuz[rol]]
        roller.append("koruma")
    if y >= 50:
        roller.append("yagis")
    if any(not havuz[r] for r in roller):
        return
    tarifler = list(k.RECETELER.havuz(havuz, stil, amac, t, grup))
    # Dış katman cezası kalktığında aynı gerçek hava havuzunda katmansız
    # reçeteleri de dene. Puanlama daima gerçek sıcaklıkla yapılır.
    if 20 <= t < 24:
        anahtar = tuple(tuple(p["id"] for p in havuz[kat]) for kat in KATLAR)
        tarifler.extend(k.RECETELER._planlar(anahtar, stil or None, amac, True))
    for kod, katlar in tarifler:
        yield kod.rsplit("-", 1)[0], tuple(tuple(dict.fromkeys(p["id"] for p in kat if p["id"] not in kapali))
                                            for kat in katlar), [tuple(p["id"] for p in havuz[r]) for r in roller]


def benzer(i, aktif):
    p = U[i]
    return sum(U[j]["model_id"] == p["model_id"] or
               (U[j]["tur"] == p["tur"] and U[j]["renk"] == p["renk"]) for j in aktif)


def tara(aktif, plan, t, y, amac, eksik=True, cache=None):
    # Koruyucu parçalar da tam kullanım kimliğine dahildir.
    sonuc = defaultdict(dict)
    kontrol = set()
    for stil, katlar, roller in plan:
        yuvalar = list(katlar) + roller
        elde = [tuple(i for i in kat if i in aktif) for kat in yuvalar]
        bos = [j for j, kat in enumerate(elde) if not kat]
        if len(bos) > 1:
            continue
        for j in (bos if bos else [-1, *range(len(yuvalar))]):
            if j >= 0 and not eksik:
                continue
            sec = elde.copy()
            if j >= 0:
                sec[j] = tuple(i for i in yuvalar[j] if i not in aktif)
            for ids in product(*sec):
                yeni = ids[j] if j >= 0 else None
                ana = tuple(sorted(ids))
                key = (yeni, ana, stil)
                if key in kontrol:
                    continue
                kontrol.add(key)
                if len(kontrol) > 24000:
                    raise OverflowError
                puan_key = (ana, stil)
                if cache is not None and puan_key in cache:
                    puan, hava = cache[puan_key]
                else:
                    c = [U[i] for i in ids]
                    puan, _, hava, _, _ = k._aday_puanla(c, t, amac, y, stil)
                    if cache is not None:
                        cache[puan_key] = puan, hava
                if puan < 70 or hava < 70:
                    continue
                kayit = sonuc[yeni].setdefault(ana, [ids, set(), puan])
                kayit[1].add(stil)
                kayit[2] = max(puan, kayit[2])
    return sonuc


def iskelet(ids):
    """Renk, sıra ve tamamlayıcı değişse de aynı fiziksel modeller tek görünüm."""
    return tuple(sorted((U[i]["kategori"], U[i]["model_id"]) for i in ids
                        if U[i]["kategori"] in ("ust", "alt", "dis")))


def ozellik(ids, aday=None):
    return {(p["kategori"], p["tur"] if p["kategori"] == "ayakkabi" else p["model_id"])
            for i in ids if i != aday and (p := U[i])["kategori"] != "aksesuar"}


def sirala(rows, sinyal, amaclar, limit=40):
    """Önce farklı gövdeler. Her turda az görülen katman ve tamamlayıcılara öncelik."""
    havuz = []
    for row in rows:
        ids, ss, puan = row
        nitelik = ozellik(ids) | {("stil", s) for s in ss}
        nitelik.update(("amac", a) for a in amaclar([row]))
        nitelik.update(("renk", U[i]["renk"]) for i in ids)
        q = puan * deneyim.carpan([U[i] for i in ids], sinyal, None)
        havuz.append((iskelet(ids), nitelik, q, row))
    gorulen, tur, sonuc = Counter(), set(), []
    while havuz and len(sonuc) < limit:
        if not any(a not in tur for a, *_ in havuz):
            tur.clear()
        def deger(kayit):
            a, oz, q, _ = kayit
            fark = sum((10 if kat in ("dis", "alt", "ust") else 4 if kat == "ayakkabi" else 2)
                       / (1 + gorulen[kat, v]) for kat, v in oz)
            return a not in tur, fark + q / 12
        sec = max(havuz, key=deger)
        havuz.remove(sec)
        a, oz, _, row = sec
        tur.add(a)
        gorulen.update(oz)
        sonuc.append(row)
    return sonuc


def kapsam(rows, i):
    turler = defaultdict(set)
    for ids, _, _ in rows:
        for j in ids:
            if j != i:
                p = U[j]
                turler[p["kategori"]].add(p["tur"] if p["kategori"] == "ayakkabi" else j)
    return {kat: len(turler[kat]) for kat in KATLAR}


def oncelik(oneriler):
    # Aynı modelin tek rengi. İlk beşte mümkünse kategori başına iki ürün.
    kalan = {}
    for o in sorted(oneriler, key=lambda x: (x["ana"] > 0, x["deger"]), reverse=True):
        kalan.setdefault(U[o["id"]]["model_id"], o)
    sec, say = [], Counter()
    while kalan and len(sec) < 8:
        def fayda(mid):
            o = kalan[mid]
            p = U[o["id"]]
            n = say[p["kategori"]]
            return (len(sec) >= 5 or n < 2, o["ana"] > 0,
                    o["deger"] / (1 + .42*n + .65*say[p["tur"], "tur"]))
        o = kalan.pop(max(kalan, key=fayda))
        sec.append(o)
        p = U[o["id"]]
        say[p["kategori"]] += 1
        say[p["tur"], "tur"] += 1
    return sec


def analiz(aktif, kapali, t, y, grup, amac, stil="", sinyal=None, sadece=False):
    aktif = set(aktif) - set(kapali)
    plan = list(planlar(t, y, grup, amac, stil, kapali))
    veri = tara(aktif, plan, t, y, amac, not sadece)
    # İsteğe bağlı aksesuar bir gövdeyi geçerli hale getiremez.
    # Zorunlu korumaların üzerine tek bir uygun dolap aksesuarı denenir.
    roller = {"canta"}
    if 2 < t < 10:
        roller.update(k.KIS_ROLLERI)
    if t >= 20 and y < 50:
        roller.add("gunes_goz")
    if t >= 24 and y < 50:
        roller.add("gunes_bas")
    ekler = [U[i] for i in sorted(aktif) if U[i].get("aksesuar_rolu") in roller
             and k.koleksiyona_uygun(U[i], grup) and amac in U[i]["amac"]
             and k.hava_bandi(t) in U[i]["hava"] and moda.uygun(U[i])]
    if ekler:
        if sum(map(len, veri.values())) * (1+len(ekler)) > 24000:
            raise OverflowError
        for rows in veri.values():
            for ids, ss, _ in list(rows.values()):
                for p in ekler:
                    if any(U[i].get("aksesuar_rolu")==p["aksesuar_rolu"] for i in ids):
                        continue
                    v = (*ids, p["id"])
                    c = [U[i] for i in v]
                    for s in sorted(ss):
                        puan, _, hava, _, _ = k._aday_puanla(c, t, amac, y, s)
                        if puan >= 70 and hava >= 70:
                            row = rows.setdefault(tuple(sorted(v)), [v, set(), puan])
                            row[1].add(s)
                            row[2] = max(row[2], puan)
    mevcut = veri.pop(None, {})
    sirali = list(mevcut.values())
    stil_gruplari = defaultdict(set)
    for ids, ss, _ in sirali:
        stil_gruplari[iskelet(ids)].update(ss)
    stiller = Counter(s for ss in stil_gruplari.values() for s in sorted(ss))
    # İkinci amaç etiketi de aynı parçalarla geçerli bir reçete gerektirir.
    dizin = {}
    for a in AMACLAR:
        if a == amac:
            continue
        index = defaultdict(set)
        for n, (s, katlar, _) in enumerate(planlar(t, y, grup, a, stil, kapali)):
            for kat in katlar:
                for i in kat:
                    index[i].add((n, s, len(katlar)))
        dizin[a] = index

    def amaclar(kayitlar):
        bulundu = {amac} if kayitlar else set()
        for ids, _, _ in kayitlar:
            ana = [i for i in ids if U[i]["kategori"] != "aksesuar"]
            for a, index in dizin.items():
                if a in bulundu or any(a not in U[i]["amac"] for i in ids if U[i].get("aksesuar_rolu") in roller):
                    continue
                eslesen = set.intersection(*(index[i] for i in ana))
                if any(n == len(ana) and k._aday_puanla([U[i] for i in ids], t, a, y, s)[0] >= 70
                       for _, s, n in eslesen):
                    bulundu.add(a)
        return sorted(bulundu)
    taban = {iskelet(row[0]) for row in sirali}
    mevcut_amac = amaclar(sirali)
    oneriler = []
    for i, yeni in veri.items():
        rows = list(yeni.values())
        ana = {iskelet(row[0]) for row in rows} - taban
        ss = Counter(s for _, styles, _ in rows for s in sorted(styles))
        aa = amaclar(rows)
        n = benzer(i, aktif)
        cesit = kapsam(rows, i)
        renk = sum(k.renk_dengesi([U[j] for j in row[0]])[0] for row in rows)/len(rows)
        deger = (4*len(ana) + .12*min(len(rows), 12) + .35*sum(cesit.values())
                 + .4*len(ss) + .4*len(aa) + .7*len(set(ss)-set(stiller))
                 + .7*len(set(aa)-set(mevcut_amac)) + .15*len(U[i]["hava"]) + renk/100)
        deger *= deneyim.carpan([U[i]], sinyal, None) / (1 + 1.5*n)
        oneriler.append(dict(id=i, sayi=len(rows), ana=len(ana), cesit=cesit,
                             stiller=ss, amaclar=aa, benzer=n, deger=deger))
    sec = oncelik(oneriler)
    for o in sec:
        rows = list(veri[o["id"]].values())
        gruplar = defaultdict(list)
        for row in rows:
            gruplar[iskelet(row[0])].append(row)
        yeni = [r for r in rows if iskelet(r[0]) not in taban]
        eski = [r for r in rows if iskelet(r[0]) in taban]
        sira = sirala(yeni, sinyal, amaclar, min(12, o["ana"]))
        sira += sirala(eski, sinyal, amaclar, min(12-len(sira), len(gruplar)-o["ana"]))
        o["ornek"] = [r[0] for r in sira]
        o["gruplar"] = []
        for row in sira:
            a = iskelet(row[0])
            grup_rows = gruplar[a]
            varyasyon = [row[0]] + [r[0] for r in grup_rows if r != row]
            o["gruplar"].append(dict(yeni=a not in taban, adet=len(varyasyon),
                                     ids=varyasyon[:12], amaclar=amaclar(grup_rows),
                                     stiller=sorted(set().union(*(r[1] for r in grup_rows)))))
    kullanim = Counter()
    kilit = Counter()
    tasarim = defaultdict(list)
    for ids, _, _ in sirali:
        tasarim[iskelet(ids)].append(set(ids))
    for gr in tasarim.values():
        kullanim.update(set.union(*gr))
        kilit.update(set.intersection(*gr))
    tur = Counter(U[i]["tur"] for i in aktif)
    eksik = [kat for kat in KATLAR if (kat != "dis" or t < 24)
             and not any(U[i]["kategori"] == kat or (kat == "alt" and U[i].get("tek_parca")) for i in aktif)]
    if not any(U[i]["kategori"] == "ayakkabi" and "resmi" in U[i]["amac"] for i in aktif):
        eksik.append("resmî ayakkabı")
    return dict(sayi=len(mevcut), ana=len(taban), aktif=len(aktif),
                kombinler=[r[0] for r in sirala(sirali, sinyal, amaclar)],
                amaclar=mevcut_amac, stiller=stiller, kilit=kilit, eksik=eksik,
                yogun={s:n for s,n in tur.items() if n >= 3},
                kullanim={i:kullanim[i] for i in sorted(aktif)}, oneriler=sec)


def kapsul(aktif, kapali, t, y, grup, amac, stil, sinyal, hedef):
    """Önce tam reçete, sonra marjinal kazanç. Kapsam yalnızca seçilen koşullar."""
    plan = list(planlar(t, y, grup, amac, stil, kapali))
    rng = Random(11)
    def tercih(i):
        return (i in aktif, deneyim.carpan([U[i]], sinyal, None))
    aday = set()
    for s, katlar, roller in plan:
        if not all(katlar):
            continue
        for _ in range(3):
            ids = tuple(max(rng.sample(kat, min(5,len(kat))), key=tercih) for kat in (*katlar,*roller))
            puan, _, hava, _, _ = k._aday_puanla([U[i] for i in ids], t, amac, y, s)
            if puan >= 70 and hava >= 70:
                aday.add(ids)
    cache = {}  # Yalnızca bu kapsülün sabit hava ve amaç koşullarında geçerli.
    sec = set()
    while len(sec) < hedef:
        yeni = tara(sec, plan, t, y, amac, cache=cache) if sec else {}
        elde = list(yeni.pop(None, {}).values())
        ana = {iskelet(r[0]) for r in elde}
        stiller = set().union(*(r[1] for r in elde))
        tur = Counter(U[j]["tur"] for j in sec)
        kat = Counter(U[j]["kategori"] for j in sec)
        if yeni:
            def deger(i):
                var, carpan = tercih(i)
                rows = list(yeni[i].values())
                fark = {iskelet(r[0]) for r in rows} - ana
                ss = set().union(*(r[1] for r in rows)) - stiller
                p = U[i]
                ceza = 1 + 2*benzer(i, sec) + .4*kat[p["kategori"]]
                if p["kategori"] == "ayakkabi":
                    ceza += 3*tur[p["tur"]]
                amaclar = set().union(*(set.intersection(*(set(U[j]["amac"]) for j in ids
                                      if U[j]["kategori"] != "aksesuar")) for ids, _, _ in rows))
                q = sum(r[2] for r in rows)/len(rows)
                return (4*len(fark)+len(ss)+.5*len(amaclar)+.3*len(p["hava"])+q/100
                        +2*var+.08*min(10,len(rows)))*carpan/ceza
            sec.add(max(yeni, key=deger))
        else:
            uygun = [ids for ids in sorted(aday) if 0 < len(set(ids)-sec) <= hedef-len(sec)]
            if not uygun:
                break
            def fayda(ids):
                return sum(2*(i in aktif)+tercih(i)[1] for i in ids)/len(set(ids)-sec)
            sec.update(max(uygun, key=fayda))
    if len(sec) < 10:
        return None
    return dict(ids=sorted(sec), **analiz(sec, kapali, t, y, grup, amac, stil, sinyal, True))
