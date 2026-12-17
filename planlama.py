"""Hafta, etkinlik ve yolculuk için ortak, istek kapsamlı planlama."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from random import Random
from statistics import mean

import deneyim
import gardrop as g
import katalog as k

U = g.U
# Amaç ailesi, iç mekân varsayımı, hareketlilik, başlangıç ve dönüş.
SENARYO = {}
for adlar, aile, ic, hareket, saat, donus in (
    ("İş toplantısı|Sunum|Ofis|İş görüşmesi", "is", True, False, 9, 18),
    ("Akşam yemeği|Date|Aile yemeği|Doğum günü", "date", True, False, 18, 22),
    ("Düğün|Nişan|Davet", "resmi", True, False, 18, 23),
    ("Mezuniyet", "resmi", False, True, 14, 21),
    ("Bayram|Bayram ziyareti", "is", True, True, 11, 19),
    ("Okul|Üniversite|Okul etkinliği", "gunluk", True, True, 8, 17),
    ("Konser", "gunluk", False, True, 18, 23),
    ("Kahve", "gunluk", True, False, 14, 17),
    ("Hafta sonu|Şehir gezisi", "gunluk", False, True, 10, 19),
):
    for ad in adlar.split("|"):
        SENARYO[ad] = dict(amac=aile, ic=ic, hareket=hareket, cikis=saat, donus=donus)
ETKINLIK = {ad: s["amac"] for ad, s in SENARYO.items()}
AMAC = {"Günlük":"gunluk","İş":"is","Okul":"gunluk","Resmî":"resmi",
        "Akşam / Date":"date","Hafta sonu":"gunluk"}
GUNLER = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()


def tahmin(getir, sehir):
    konum = getir("https://geocoding-api.open-meteo.com/v1/search",
                  {"name":sehir, "count":1, "language":"tr"})
    if not konum or not konum.get("results"):
        raise ValueError("Şehir bulunamadı veya bağlantı kurulamadı.")
    yer = konum["results"][0]
    veri = getir("https://api.open-meteo.com/v1/forecast", {
        "latitude":yer["latitude"], "longitude":yer["longitude"], "timezone":"auto",
        "forecast_days": 14, "hourly":"apparent_temperature,precipitation_probability",
        "daily":"temperature_2m_min,temperature_2m_max,precipitation_probability_max"})
    if not veri or not veri.get("daily"):
        raise ValueError("Tahmine ulaşılamadı. Daha sonra tekrar dene.")
    return veri


def hava(veri, gun, bas, son):
    d = veri["daily"]
    if gun not in d["time"]:
        return None
    i = d["time"].index(gun)
    def oku(kaynak, alan, j):
        a = kaynak.get(alan) or []
        return a[j] if j < len(a) and deneyim.sayi(a[j]) else None
    lo, hi, rain = [oku(d, key, i) for key in
                    ("temperature_2m_min","temperature_2m_max","precipitation_probability_max")]
    h = veri.get("hourly") or {}
    zaman = {v:j for j,v in enumerate(h.get("time") or [])}
    ilk = datetime.fromisoformat(gun)+timedelta(hours=bas)
    saat = []
    for n in range((son-bas)%24+1):
        s = ilk + timedelta(hours=n)
        j = zaman.get(s.isoformat(timespec="minutes"))
        if j is None:
            break
        t = oku(h,"apparent_temperature",j)
        y = oku(h,"precipitation_probability",j)
        if t is None or y is None:
            break
        saat.append((s.hour,t,y))
    bilgi = []
    if len(saat) == (son-bas)%24+1:
        t = min(x[1] for x in saat)
        ust = max(x[1] for x in saat)
        y = max(x[2] for x in saat)
        if saat[-1][1] <= saat[0][1]-4:
            bilgi.append(f"Dönüşte {son:02}:00’de {saat[-1][1]:g} °C bekleniyor.")
        if ust-t >= 6:
            bilgi.append("Gün içinde sıcaklık en az 6 °C değişiyor.")
        if saat[-1][2] >= max(40, saat[0][2]+20):
            bilgi.append("Dönüşte yağmur ihtimali artıyor.")
        elif y >= max(40,saat[0][2]+20):
            bilgi.append("Gün içinde yağış ihtimali yükseliyor.")
    else:
        if None in (lo,hi,rain) or son < bas:
            return None
        t,ust,y = lo,hi,rain
        saat = []
        bilgi.append("Saatlik veri eksik. Günlük tahmin kullanıldı.")
    return dict(t=t,ust=ust,y=y,lo=lo,hi=hi,notlar=bilgi,
                saat=[x for x in saat if x[0] in {bas,13,18,son}])


def tekrar(i):
    p = U[i]
    return {"ust":10, "alt":3 if "kot" in p["parca"].lower() else 5,
            "dis":1.5, "ayakkabi":1.2, "aksesuar":.4}[p["kategori"]]


def uygun(ids, h, amac, stil):
    c = [U[i] for i in ids]
    puan, _, hava_p, _, _ = k._aday_puanla(c,h["t"],amac,h["y"],stil)
    ana = [p for p in c if p["kategori"]!="aksesuar"]
    f = mean(p["resmiyet"] for p in ana)
    if puan < 70 or hava_p < 70 or f < {"is":3,"resmi":3.75,"date":2.5}.get(amac,0):
        return None
    # Isınırken çıkarılabilen dış ve kış katmanları olmadan da denetle.
    for t in {s[1] for s in h["saat"]} | {h["ust"]}:
        hafif = [p for p in c if p["kategori"]!="dis" and p.get("aksesuar_rolu") not in k.KIS_ROLLERI]
        if all(any(k._hava_degerlendir(x,t,h["y"])[1:]) for x in (c,hafif)):
            return None
    return puan, f


def adaylar(h, amac, ayar, aktif, kapali, sinyal, rng, sabit=()):
    t,y = h["t"],h["y"]
    plan = list(g.planlar(t,y,ayar["grup"],amac,ayar["stil"],kapali))
    tek = ayar["tek"]
    havuz = {}
    def ekle(ids,s):
        if ids in havuz:
            return
        sonuc = uygun(ids,h,amac,s)
        if not sonuc:
            return
        puan,f = sonuc
        yakin = deneyim.carpan([U[i] for i in ids],sinyal,None)
        q = puan + 24*(yakin-1) + 2*sum(i in aktif for i in ids)
        if ayar.get("mod")=="etkinlik" and SENARYO[ayar["etkin"]]["hareket"]:
            q += 2*any(U[i]["kategori"]=="ayakkabi" and U[i]["tur"] in ("sneaker","bot") for i in ids)
        if ayar.get("ic"):
            q += sum(1 for p in (U[i] for i in ids) if p["kategori"]=="ust" and p.get("yalitim",3)<=2)
        if ayar.get("ic") and h["ust"]-t >= 5:
            q += 2*any(U[i]["kategori"]=="dis" for i in ids)
        havuz[ids] = dict(ids=ids,stil=s,f=round(f,2),q=round(q,3))
    uygun_plan = []
    for s,katlar,roller in plan:
        yuva = [tuple(i for i in kat if not tek or i in aktif) for kat in (*katlar,*roller)]
        if not all(yuva):
            continue
        uygun_plan.append((s,yuva))
        if len(sabit)==len(yuva) and len(set(sabit))==len(sabit) and all(set(sabit).intersection(kat) for kat in yuva):
            ekle(tuple(sabit),s)
    if tek:
        try:
            for ids,ss,_ in g.tara(aktif,plan,t,y,amac,False).get(None,{}).values():
                for s in sorted(ss):
                    ekle(ids,s)
        except OverflowError:
            pass
    rng.shuffle(uygun_plan)
    if not tek or not havuz:
        for n in range(3):
            for s,yuvalar in uygun_plan:
                ids = tuple(rng.choice([i for i in kat if i in aktif] or kat)
                            if n==0 else rng.choice(kat) for kat in yuvalar)
                ekle(ids,s)
    return sorted(havuz.values(),key=lambda x:-x["q"])


def secenekler(liste):
    if not liste:
        return []
    # Yakın puanlı seçenek varsa iki yönde de gerçek alternatif bırak.
    alt = min(x["f"] for x in liste)
    ust = max(x["f"] for x in liste)
    ilk = next((x for x in liste if alt < x["f"] < ust and x["q"] >= liste[0]["q"]-2),liste[0])
    sonuc = [dict(ilk,etiket="En iyi seçim")]
    for yon,ad in [(-1,"Daha rahat"),(1,"Daha şık")]:
        diger = [c for c in liste if g.iskelet(c["ids"]) not in
                 {g.iskelet(r["ids"]) for r in sonuc}]
        if not diger:
            break
        farkli = [c for c in diger if (c["f"]-ilk["f"])*yon > 0]
        sonuc.append(dict((farkli or diger)[0],etiket=ad if farkli else "Alternatif"))
    return sonuc


def maliyet(c, once, bavul, hafif):
    ids = set(c["ids"])
    var = {i for x in once for i in x["ids"]}
    tekrarlar = sum(tekrar(i)*(.5 if bavul else 1) for i in ids & var)
    if once:
        tekrarlar += sum(tekrar(i) for i in ids.intersection(once[-1]["ids"]))
    ayni = sum(g.iskelet(c["ids"])==g.iskelet(x["ids"]) for x in once)
    fark = ids-var
    yuk = 0
    if bavul:
        yuk = sum((5 if U[i]["kategori"]=="ust" else 11) + 4*g.benzer(i,var) for i in fark)
        yuk *= 1.6 if hafif else 1
    return 55*ayni + tekrarlar + yuk + 2*sum(x["stil"]==c["stil"] for x in once) - c["q"]


def optimize(gunler, havuzlar, kilit, bavul, hafif):
    # Gelecekteki kilitler dahil, en iyi altı kısmi planı taşı.
    yollar = [(0,dict(kilit))]
    for n, aday in enumerate(havuzlar):
        if not aday or n in kilit:
            continue
        yeni = []
        for bedel,yol in yollar:
            once = [yol[j] for j in sorted(yol, key=lambda i:-abs(n-i))]
            for c in aday[:48]:
                yeni.append((bedel+maliyet(c,once,bavul,hafif),{**yol,n:c}))
        yollar = sorted(yeni,key=lambda x:x[0])[:6]
    kazanan = yollar[0][1]
    for n,c in kazanan.items():
        gunler[n]["secim"] = c
        h = gunler[n]["hava"]
        if h["saat"] and h["ust"]-h["t"]>=6:
            dis = next((U[i] for i in c["ids"] if U[i]["kategori"]=="dis"), None)
            if dis:
                h["notlar"].append(f'{dis["ad"]} serin saatler için yanında olsun. Isınınca çıkarabilirsin.')
        gunler[n]["alternatif"] = next((a for a in havuzlar[n]
            if g.iskelet(a["ids"])!=g.iskelet(c["ids"])),None)
    return kazanan

def sadelestir(gunler, sec, ayar, sinyal):
    """Seçilen gövdeleri bozmadan mevcut bavuldan ortak tamamlayıcı bul."""
    canta = {i for c in sec.values() for i in c["ids"]}
    alternatif = {}
    for n, c in sec.items():
        d = gunler[n]
        h = d["hava"]
        a = d["amac"]
        alternatif[n] = [c]
        # Yalnızca tamamlayıcı yuvalarında değişim yap. Her yedeği yeniden doğrula.
        plan = g.planlar(h["t"],h["y"],ayar["grup"],a,ayar["stil"],())
        sabit = {i for i in c["ids"] if U[i]["kategori"] in ("dis","ust","alt")}
        havuz = sabit | {i for i in canta if U[i]["kategori"] in ("ayakkabi","aksesuar")}
        for ids, ss, _ in g.tara(havuz,plan,h["t"],h["y"],a,False).get(None,{}).values():
            if c["stil"] not in ss or set(ids)==set(c["ids"]) or not sabit.issubset(ids):
                continue
            sonuc = uygun(ids,h,a,c["stil"])
            if sonuc:
                q,f = sonuc
                q += 24*(deneyim.carpan([U[i] for i in ids], sinyal, None)-1)
                alternatif[n].append(dict(ids=ids,stil=c["stil"],f=f,q=q))
    say = Counter(i for c in sec.values() for i in c["ids"])
    for i in sorted(canta,key=lambda i:(say[i],i)):
        if U[i]["kategori"] not in ("ayakkabi","aksesuar"):
            continue
        kalan = canta-{i}
        yeni = {}
        for n,c in sec.items():
            if i not in c["ids"]:
                continue
            aday = [x for x in alternatif[n] if kalan.issuperset(x["ids"])]
            if not aday:
                break
            yeni[n] = max(aday,key=lambda x:x["q"])
        else:
            for n,c in yeni.items():
                gunler[n]["secim"] = sec[n] = c
            canta = {j for c in sec.values() for j in c["ids"]}


def paket(gunler,ayar):
    kullanim = defaultdict(list)
    yapilar = defaultdict(set)
    for n,d in enumerate(gunler,1):
        c = d.get("secim")
        if not c:
            continue
        for i in c["ids"]:
            kullanim[i].append(n)
            yapilar[i].add(g.iskelet(c["ids"]))
    cantada = set(kullanim)
    etki = defaultdict(set)
    isler = defaultdict(set)
    for n,d in enumerate(gunler,1):
        if not d.get("secim"):
            continue
        h,a = d["hava"],d["amac"]
        plan = g.planlar(h["t"],h["y"],ayar["grup"],a,ayar["stil"],())
        gruplar = defaultdict(list)
        for ids,ss,_ in g.tara(cantada,plan,h["t"],h["y"],a,False).get(None,{}).values():
            if any(uygun(ids,h,a,s) for s in sorted(ss)):
                gruplar[g.iskelet(ids)].append(set(ids))
        for key,v in gruplar.items():
            for i in set.intersection(*v):
                etki[i].add((n,key))
                if a=="is":
                    isler[i].add((n,key))
    return [dict(id=i,gun=kullanim[i],ana=len(yapilar[i]),kayip=len(etki[i]),is_kayip=len(isler[i]))
            for i in sorted(cantada)]


def kayit_dogrula(ids, h, a, ayar, aktif, kapali):
    """Kayıtlı ürünler olduğu gibi kalır. Eksik veya yanlış parça tamamlanmaz."""
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Kayıt eksik veya tekrarlı.")
    if kapali.intersection(ids):
        raise ValueError("Bu görünümde bugün kullanamadığın bir parça var.")
    if ayar["tek"] and not aktif.issuperset(ids):
        raise ValueError("Görünümün tamamı aktif dolabında yok.")
    c = [U[i] for i in ids]
    if not all(k.koleksiyona_uygun(p,ayar["grup"]) for p in c):
        raise ValueError("Bu görünüm seçilen koleksiyona uygun değil.")
    if any(not g.moda.uygun(p) for p in c):
        raise ValueError("Kayıtta artık önerilmeyen bir parça var.")
    if h["y"] >= 50 and any(p.get("yagmur_riski") for p in c):
        raise ValueError("Ayakkabı beklenen yağışa uygun değil.")
    if h["y"] >= 50 and not any(p.get("aksesuar_rolu")=="yagis" for p in c):
        raise ValueError("Yağış tahmini için bu kayıtta şemsiye eksik.")
    if any(k.hava_bandi(h["t"]) not in p["hava"] for p in c):
        raise ValueError("Parçalardan biri bu sıcaklık aralığına uygun değil.")
    if any(a not in p["amac"] for p in c if p.get("aksesuar_rolu") not in k.KIS_ROLLERI):
        raise ValueError("Kayıt bu günün amacına uygun değil.")
    ana = {i for i in ids if U[i]["kategori"]!="aksesuar"}
    for s, katlar, roller in g.planlar(h["t"],h["y"],ayar["grup"],a,ayar["stil"],kapali):
        if len(ana)!=len(katlar) or not all(ana.intersection(kat) for kat in katlar):
            continue
        if not all(set(ids).intersection(r) for r in roller):
            continue
        sonuc = uygun(ids,h,a,s)
        if sonuc:
            return dict(ids=tuple(ids),stil=s,f=sonuc[1],q=sonuc[0])
    raise ValueError("Kayıt stil, resmiyet veya hava kurallarını karşılamıyor.")


def olustur(veri, ayar, sinyal):
    mod = ayar["mod"]
    etkin = mod=="etkinlik"
    bavul = mod=="seyahat"
    bas = date.fromisoformat(ayar.get("ilk") or veri["daily"]["time"][0])
    bit = date.fromisoformat(ayar["son"]) if bavul and ayar.get("son") else bas
    adet = (bit-bas).days+1 if bavul else 1 if etkin else 7
    if not 1 <= adet <= 14:
        raise ValueError("Seyahat için 1–14 günlük bir aralık seç.")
    kapali = set(ayar["kapali"])
    aktif = set(ayar["ids"])-kapali
    gunler, havuzlar, kilit, cache = [], [], {}, {}
    for n in range(adet):
        tarih = bas+timedelta(days=n)
        gun = tarih.isoformat()
        h = hava(veri,gun,ayar["cikis"],ayar["donus"])
        if etkin:
            ad = ayar["etkin"]
            a = ayar.get("formal") or ETKINLIK[ad]
        elif bavul:
            ad = ayar["tur"]
            if ad=="Karışık":
                ad = "İş" if n%2==0 else "Günlük"
            a = AMAC[ad]
        else:
            ad = ayar["amaclar"][n]
            a = AMAC[ad]
        d = dict(tarih=gun,gun=GUNLER[tarih.weekday()],hava=h,ad=ad,amac=a)
        gunler.append(d)
        hedef = ayar.get("ekle",{}).get(gun)
        if not h and hedef:
            raise ValueError("Bu tarih için hava doğrulanamadı.")
        if not h:
            d["not"]="Bu tarih veya dönüş saati için güvenilir tahmin yok."
            havuzlar.append([])
            continue
        sabit = ayar.get("kilit",{}).get(gun,[])
        seed = ayar["seed"]
        liste = adaylar(h,a,ayar,aktif,kapali,sinyal,Random(seed*31+n),sabit)
        if hedef:
            kilit[n] = kayit_dogrula(hedef,h,a,ayar,aktif,kapali)
            liste = [kilit[n]] + [c for c in liste if g.iskelet(c["ids"])!=g.iskelet(hedef)]
        elif sabit:
            eski = next((c for c in liste if list(c["ids"])==sabit),None)
            if eski:
                kilit[n] = eski
            else:
                d["uyari"]="Önceki seçim güncel koşullara uymuyor. Kilit kaldırıldı."
        if mod=="hafta" and n not in kilit:
            onceki = ayar.get("onceki",{}).get(gun)
            if onceki:
                diger = [c for c in liste if g.iskelet(c["ids"])!=g.iskelet(onceki)]
                liste = diger or liste
        if not liste:
            d["not"]="Uygun tam kombin bulunamadı."
            if ayar["tek"]:
                key = (h["t"],h["ust"],h["y"],a,tuple(sorted({s[1] for s in h["saat"]})))
                if key not in cache:
                    try:
                        r = g.analiz(aktif,kapali,h["t"],h["y"],ayar["grup"],a,ayar["stil"],sinyal)
                        cache[key] = None
                        for o in r["oneriler"]:
                            fark = adaylar(h,a,ayar,aktif|{o["id"]},kapali,sinyal,Random(0))
                            ana = {g.iskelet(c["ids"]) for c in fark if o["id"] in c["ids"]}
                            if ana:
                                cache[key]=dict(id=o["id"],ana=len(ana))
                                break
                    except OverflowError:
                        d["uyari"]="Eksik parça analizi sınırına ulaşıldı."
                d["eksik"]=cache[key]
        havuzlar.append(liste)
    if etkin:
        gunler[0]["secenek"] = ([kilit[0]] if 0 in kilit else secenekler(havuzlar[0]))
        if 0 in kilit:
            kilit[0]["etiket"]="Kaydedilen seçim"
        for c in gunler[0]["secenek"]:
            c["neden"] = deneyim.aciklama([U[i] for i in c["ids"]],h["t"],h["y"])
        if gunler[0]["secenek"]:
            kilit[0] = gunler[0]["secenek"][0]
    sec = optimize(gunler,havuzlar,kilit,bavul,ayar.get("hafif"))
    if bavul:
        sadelestir(gunler,sec,ayar,sinyal)
        for d in gunler:
            d.pop("alternatif",None)
    tum = Counter(i for c in sec.values() for i in c["ids"])
    stil = Counter(c["stil"] for c in sec.values())
    return dict(gunler=gunler, bavul=paket(gunler,ayar) if bavul else [],
                ana=len({g.iskelet(c["ids"]) for c in sec.values()}),tam=len(sec),
                tekrar=sum(n>1 for n in tum.values()),en=tum.most_common(1),
                stil=stil.most_common(1), sehir=ayar["sehir"])
