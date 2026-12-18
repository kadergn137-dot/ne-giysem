import hmac
import os
import re
import secrets
from math import prod

from pathlib import Path

from flask import Flask, send_from_directory, abort, request, render_template, session
from flask.sessions import SecureCookieSessionInterface
import requests

import katalog
import deneyim
import dna
import gardrop
import planlama


class OturumArayuzu(SecureCookieSessionInterface):
    def get_cookie_secure(self, app):
        return request.is_secure or super().get_cookie_secure(app)


app = Flask(__name__)
anahtar = os.environ.get("SECRET_KEY")
sunucuda = (os.getenv("VERCEL") == "1" or os.getenv("VERCEL_ENV") in ("preview", "production")
            or bool(os.getenv("AWS_LAMBDA_FUNCTION_NAME")) or os.getenv("APP_ENV") == "production")
if (sunucuda or anahtar is not None) and len((anahtar or "").strip()) < 32:
    raise RuntimeError("SECRET_KEY en az 32 karakterli, rastgele üretilmiş bir değer olmalı.")
app.config.update(
    SECRET_KEY=anahtar or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=sunucuda or os.environ.get("SESSION_COOKIE_SECURE") == "1",
)
app.session_interface = OturumArayuzu()


def _gecmis_anahtari(t, amac, cinsiyet, yagmur, stil=""):
    # Ham filtreler çerezde tutulmaz. Değişen koşullar iki listeyi de sıfırlar.
    filtre = repr((t, amac, cinsiyet, yagmur)).encode()
    if stil:
        filtre += stil.encode()
    kapsam = hmac.digest(app.secret_key.encode(), filtre, "sha256").hex()[:32]
    for ad in list(session):
        if ad.startswith(("hazir_", "dolap_")) and ad not in ("hazir_" + kapsam, "dolap_" + kapsam):
            session.pop(ad)
    return kapsam


def _hatirla(ad, kimlik):
    onceki = [ids for ids in session.get(ad, []) if ids != list(kimlik)]
    session[ad] = onceki[-4:] + [list(kimlik)]


def _dolaptan_sec(havuzlar, gecmis):
    # En fazla beş geçmiş kaydı var. Altı farklı adaydan biri mutlaka yenidir.
    toplam = prod(map(len, havuzlar))
    denenmis = set()
    for _ in range(min(toplam, len(gecmis) + 1)):
        sira = secrets.randbelow(toplam - len(denenmis))
        for eski in sorted(denenmis):
            if eski <= sira:
                sira += 1
        denenmis.add(sira)
        secim = []
        for havuz in havuzlar:
            sira, i = divmod(sira, len(havuz))
            secim.append(havuz[i])
        if secim not in gecmis:
            return secim
    return next(ids for ids in gecmis if len(ids) == len(havuzlar)
                and all(i in h for i, h in zip(ids, havuzlar)))


@app.post("/dolap-kombin")
def dolap_kombin():
    request.max_content_length = 8192
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict) or set(veri) != {"kapsam", "havuzlar"}:
        abort(400)
    kapsam, havuzlar = veri["kapsam"], veri["havuzlar"]
    if not isinstance(kapsam, str) or "hazir_" + kapsam not in session:
        abort(409)
    kategoriler = ("dis", "ust", "alt", "ayakkabi")
    if not isinstance(havuzlar, list) or len(havuzlar) != len(kategoriler):
        abort(400)
    if not all(isinstance(h, list) for h in havuzlar):
        abort(400)
    ids = [i for h in havuzlar for i in h]
    if (len(ids) > 100 or any(not isinstance(i, str) or not re.fullmatch(r"[0-9]{1,16}-[0-9]{1,5}", i)
                              for i in ids) or len(set(ids)) != len(ids)):
        abort(400)

    # Eksik kategorilerde sayfadaki hazır parçalar kullanılıyor.
    hazir = {katalog.URUNLER[i]["kategori"]: i for i in session["hazir_" + kapsam][-1]
             if i in katalog.URUNLER and katalog.URUNLER[i]["aktif"]}
    havuz = [h or [hazir[kat]] for kat, h in zip(kategoriler, havuzlar) if h or kat in hazir]
    ad = "dolap_" + kapsam
    secim = _dolaptan_sec(havuz, session.get(ad, []))
    _hatirla(ad, secim)
    return {"secim": secim}


@app.after_request
def guvenlik_basliklari(yanit):
    if request.endpoint in ("kombin", "anasayfa", "dolap_kombin", "kayitlar", "kesfet", "stil_dna", "dolap_analiz", "planla"):
        yanit.cache_control.private = True
        yanit.cache_control.no_store = True
    yanit.headers["X-Content-Type-Options"] = "nosniff"
    yanit.headers["X-Frame-Options"] = "DENY"
    yanit.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    yanit.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    yanit.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; script-src-attr 'unsafe-hashes' 'sha256-F7zWSpWRpdO2lE6Tdt9YCJiVC0+fvReoza+v9Z3Gpmo='; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    )
    return yanit


CINSIYETLER = [("notr", "Belirtmek istemiyorum"), ("kadin", "Kadın"), ("erkek", "Erkek")]
AMACLAR = [("gunluk", "Günlük"), ("resmi", "Resmi"), ("is", "İş"), ("date", "Date")]


def durum_bul(kod):
    if kod == 0:
        return "Açık", "gunes"
    if kod in (1, 2):
        return "Parçalı bulutlu", "bulut"
    if kod in range(51, 68) or kod in range(80, 83):
        return "Yağmurlu", "yagmur"
    if kod in range(71, 78) or kod in (85, 86):
        return "Karlı", "kar"
    if kod >= 95:
        return "Gök gürültülü fırtına", "yagmur"
    return "Bulutlu", "bulut"


def api_getir(adres, parametreler):
    try:
        cevap = requests.get(adres, params=parametreler, timeout=10)
        cevap.raise_for_status()
        return cevap.json()
    except (requests.exceptions.RequestException, ValueError):
        return None


def hava_verisi_al(sehir):
    try:
        return _tahmin(sehir)
    except (KeyError, IndexError, TypeError, ValueError, OverflowError, AttributeError):
        return None, "Hava durumu verisi eksik. Lütfen tekrar dene."


def _tahmin(sehir):
    """Şehir adından konum + hava durumu verisi döner.
    Dönüş: (veri_sozlugu, hata_mesaji). Hata varsa veri_sozlugu None olur."""
    konum_veri = api_getir(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": sehir, "count": 1, "language": "tr"}
    )
    if konum_veri is None:
        return None, "Konum servisine ulaşılamadı. Lütfen biraz sonra tekrar dene."
    if not isinstance(konum_veri, dict) or not konum_veri.get("results"):
        return None, f"'{sehir}' adında bir şehir bulunamadı."
    ilk_sonuc = konum_veri["results"][0]

    veri = api_getir(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": ilk_sonuc["latitude"],
            "longitude": ilk_sonuc["longitude"],
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
            "hourly": "temperature_2m,apparent_temperature,precipitation_probability",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto"
        }
    )
    if veri is None:
        return None, "Hava durumu servisine ulaşılamadı. Lütfen biraz sonra tekrar dene."

    simdi = veri["current"]
    if not all(deneyim.sayi(simdi[k]) for k in ("temperature_2m", "apparent_temperature",
                                                "wind_speed_10m", "weather_code")):
        raise ValueError("anlık hava")
    gun = veri["daily"]
    durum, tema = durum_bul(simdi["weather_code"])
    if tema in ("yagmur", "kar"):
        efekt = tema
    elif simdi["is_day"] == 0:
        efekt = ""
    elif tema == "gunes":
        efekt = "gunes"
    else:
        efekt = ""
    if simdi["is_day"] == 0:
        tema = "gece"

    saatlik, gun_ici, uyarilar, yon = deneyim.saatleri_oku(veri.get("hourly"), simdi)
    yagmur = gun["precipitation_probability_max"][0]
    if not deneyim.sayi(yagmur) or not 0 <= yagmur <= 100:
        raise ValueError("yağış")

    return {
        "sehir": ilk_sonuc["name"],
        "tema": tema,
        "efekt": efekt,
        "durum": durum,
        "sicaklik": round(simdi["temperature_2m"]),
        "hissedilen": round(simdi["apparent_temperature"]),
        "en_dusuk": round(gun["temperature_2m_min"][0]),
        "en_yuksek": round(gun["temperature_2m_max"][0]),
        "nem": simdi["relative_humidity_2m"],
        "ruzgar": simdi["wind_speed_10m"],
        "yagmur": yagmur,
        "gun_ici": gun_ici,
        "uyarilar": uyarilar,
        "katman": yon,
        "saatlik": saatlik,
    }, None


@app.route("/")
def anasayfa():
    return kombin()


def tercihler():
    def sec(ad, liste, varsayilan):
        deger = request.args.get(ad, "")
        return deger if deger in liste else varsayilan
    return (sec("cinsiyet", dict(CINSIYETLER), "notr"),
            sec("amac", dict(AMACLAR), "gunluk"), sec("stil", PROFILLER, ""))


def sayfa(veri, hata, sehir, cinsiyet, amac, stil, kombin=None, kapsam=None, akis=()):
    panolar = {ad: [katalog.URUNLER[i] for i in ids] for ad, ids in STIL_PANOLARI.items()}
    hazir = {}
    for parca in kombin or ():
        hazir.setdefault(parca["kategori"], {"ad": parca["ad"], "id": parca["id"]})
    return render_template(
        "stil.html", **(veri or {"sehir": sehir}), hata=hata, cinsiyet=cinsiyet,
        amac=amac, stil=stil, profiller=PROFILLER, panolar=panolar, plan=planlama,
        sorular=[(s[0], [katalog.URUNLER[x[0]] for x in s[1:]]) for s in dna.SORULAR], akis=akis,
        kapsam=kapsam, hazir_kombin=kombin, hazir_kategori=hazir,
        cinsiyetler=CINSIYETLER, amaclar=AMACLAR, renkler=katalog.RENK,
    )


STIL_PANOLARI = {
    "Old Money": (1040, 1055, 1080, 1015),
    "Streetwear": (1045, 1070, 1075, 1010),
    "Smart Casual": (27, 1060, 1085, 1005),
    "Minimalist": (21, 58, 85, 1025),
    "Vintage": (1050, 42, 1075, 1020),
    "Elegant": (2, 1090, 1095, 123),
}
PROFILLER = {ad.lower().replace(" ", "_"): ad for ad in STIL_PANOLARI}


@app.get("/yedek/<int:uid>.svg")
def urun_yedegi(uid):
    urun = katalog.URUNLER.get(uid)
    if not urun or not urun["aktif"]:
        abort(404)
    kayit = katalog._model_sec(urun, request.args.get("kalip", "notr"))
    return app.response_class(kayit["svg"], mimetype="image/svg+xml")


@app.get("/urunler/<int:uid>.webp")
def urun_gorseli(uid):
    # Vercel public/ içeriğini sunar. Yerel Flask aynı URL'yi kullanır.
    if not katalog.URUNLER.get(uid, {}).get("webp"):
        abort(404)
    return send_from_directory(Path(app.root_path) / "public" / "urunler",
                               f"{uid}.webp", mimetype="image/webp", max_age=86400)


app.jinja_env.globals["neden"] = deneyim.aciklama


def _oy_kayitlari():
    # Tarayıcı verisine güvenme. Yalnızca geçerli katalog kimliklerini işle.
    oylar = {}
    for satir in request.cookies.get("ng_oy", "")[:1600].split(".")[:24]:
        if not re.fullmatch(r"[pn][0-9]{1,5}(?:-[0-9]{1,5}){0,11}", satir):
            continue
        ids = tuple(sorted(set(map(int, satir[1:].split("-")))))
        if all(i in katalog.URUNLER for i in ids):
            oylar[ids] = 1 if satir[0] == "p" else -1
    return oylar


def _oylar():
    return _sinyal("")


def _sinyal(stil):
    if request.cookies.get("ng_kisisel") == "0":
        return {}
    oylar = _oy_kayitlari()
    sinyal = deneyim.sinyaller(((oy, ids) for ids, oy in oylar.items()), katalog.URUNLER)
    if not stil:
        oran = _dna(request.cookies.get("ng_dna", ""), oylar)
        if oran:
            sinyal["dna"] = oran
    return sinyal


def _dna(cevap, oylar):
    oran = dna.profil(cevap, ((oy, [katalog.URUNLER[i] for i in ids])
                             for ids, oy in oylar.items()))
    stil = request.cookies.get("ng_ilham")
    if oran and stil in oran and request.cookies.get("ng_kisisel") != "0":
        kaynak = max(oran, key=oran.get)
        if oran[kaynak] > oran[stil]+2:
            oran[kaynak] -= 1
            oran[stil] += 1
    return oran


@app.get("/stil-dna")
def stil_dna():
    oylar = {} if request.cookies.get("ng_kisisel") == "0" else _oy_kayitlari()
    oran = _dna(request.cookies.get("ng_dna", ""), oylar)
    return {"oran": oran, "yorum": dna.yorum(oran) if oran else ""}


HAVALAR = {"soguk": (2, 10), "serin": (14, 15), "ilik": (20, 15),
           "sicak": (30, 5), "yagmur": (16, 85)}


@app.post("/kesfet")
def kesfet():
    """İlham senaryoları. Günün hava tahmini ve oturum geçmişi değişmez."""
    request.max_content_length = 32768
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        abort(400)
    grup, amac, stil = tercihler()
    hava = request.args.get("hava", "")
    if hava and hava not in HAVALAR:
        abort(400)
    t, y = HAVALAR[hava or "ilik"]
    gecmis = veri.get("gecmis", [])
    liste = veri.get("liste")
    def dogru(ids):
        return (isinstance(ids, list) and 1 <= len(ids) <= 12
                and all(type(i) is int and i in katalog.URUNLER for i in ids))
    if not isinstance(gecmis, list) or len(gecmis) > 100 or not all(map(dogru, gecmis)):
        abort(400)
    gorulen = {tuple(sorted(ids)) for ids in gecmis}
    kartlar = []
    if liste is not None:
        if not isinstance(liste, list) or len(liste) > 100:
            abort(400)
        for kayit in liste:
            if not isinstance(kayit, dict) or not dogru(kayit.get("ids")):
                continue
            c = [katalog.URUNLER[i] for i in kayit["ids"]]
            # Oy kayıtları kimlik sırasındadır. Panoda katman sırasını geri kur.
            sira = {"dis": 0, "ust": 1, "alt": 2, "ayakkabi": 3, "aksesuar": 4}
            c.sort(key=lambda p: sira.get(p["kategori"], 1))
            ana = [p for p in c if p["kategori"] != "aksesuar"]
            if not ana or tuple(sorted(katalog.ana_kimlik(c))) in gorulen:
                continue
            if not all(katalog.koleksiyona_uygun(p, grup) for p in c):
                continue
            if request.args.get("amac") and not all(amac in p["amac"] for p in ana):
                continue
            if hava and (not all(katalog.hava_bandi(t) in p["hava"] for p in c)
                         or any(katalog._hava_degerlendir(c, t, y)[1:])):
                continue
            ad = kayit.get("ad")
            if stil and ad != PROFILLER[stil] and not any(stil in p["stiller"] for p in ana):
                continue
            kartlar.append((ad if ad in PROFILLER.values() else "Kombin", c))
            gorulen.add(tuple(sorted(katalog.ana_kimlik(c))))
    else:
        sinyal = _sinyal(stil)
        stiller = [stil] if stil else list(PROFILLER)
        for i in range(24):
            s = stiller[(len(gecmis) + i) % len(stiller)]
            c = katalog.gecmisle_sec(t, amac, grup, y, (), profil=s, sinyal=sinyal)
            key = tuple(sorted(katalog.ana_kimlik(c)))
            if key in gorulen:
                continue
            gorulen.add(key)
            kartlar.append((PROFILLER[s], c))
            if len(kartlar) == 8:
                break
    return render_template("kartlar.html", kartlar=kartlar[:8], kayit=True, cinsiyet=grup, amac=amac if liste is None else "",
                           renkler=katalog.RENK, hissedilen=t if liste is None else None,
                           yagmur=y if liste is None else 0,
                           senaryo=f"{t} °C · {dict(AMACLAR)[amac]}" if liste is None else "")


@app.post("/planla")
def planla():
    request.max_content_length = 32768
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        abort(400)
    def ids(x):
        return isinstance(x,list) and len(x)<=len(katalog.KATALOG) and all(
            type(i) is int and i in katalog.URUNLER for i in x)
    if (d.get("mod") not in ("hafta","etkinlik","seyahat")
            or d.get("grup") not in ("kadin","erkek","notr")
            or d.get("stil") not in ("", *PROFILLER)
            or not ids(d.get("ids")) or not ids(d.get("kapali"))
            or type(d.get("tek")) is not bool
            or not isinstance(d.get("ekle",{}),dict) or len(d.get("ekle",{}))>1
            or not all(x and ids(x) and len(x)<=12 for x in d.get("ekle",{}).values())
            or not isinstance(d.get("onceki",{}),dict) or len(d.get("onceki",{}))>7
            or not all(ids(x) and len(x)<=12 for x in d.get("onceki",{}).values())
            or not isinstance(d.get("kilit"),dict) or len(d["kilit"])>7
            or not all(ids(x) and len(x)<=12 for x in d["kilit"].values())
            or not isinstance(d.get("sehir"),str) or not 1<=len(d["sehir"].strip())<=80
            or not all(type(d.get(k)) is int and 0<=d[k]<24 for k in ("cikis","donus"))
            or type(d.get("seed")) is not int or not 0<=d["seed"]<1000000000
            or not isinstance(d.get("amaclar"),list) or len(d["amaclar"])!=7
            or not all(a in tuple(planlama.AMAC) for a in d["amaclar"])
            or d.get("etkin") not in tuple(planlama.ETKINLIK)
            or d.get("formal") not in ("",*gardrop.AMACLAR)
            or d.get("tur") not in ("İş","Günlük","Karışık")):
        abort(400)
    try:
        for key in ("ilk","son"):
            if d.get(key):
                planlama.date.fromisoformat(d[key])
        veri = planlama.tahmin(api_getir,d["sehir"])
        try:
            r = planlama.olustur(veri,d,_sinyal(d["stil"]))
            if d.get("ekle") and not set(d["ekle"]).issubset(x["tarih"] for x in r["gunler"]):
                return {"hata":"Hedef tarih plan dışında. Planı güncelle."},422
            return r
        except ValueError as exc:
            return {"hata":str(exc)},422
    except OverflowError:
        return {"hata":"Plan sınırı aşıldı. Daha kısa bir aralık seç."},422
    except (IndexError, ValueError, TypeError, KeyError, AttributeError):
        return {"hata":"Şehir, tarih veya hava verisi doğrulanamadı. Tekrar dene."},422


@app.get("/dolap-urunler")
def dolap_urunler():
    alanlar = "id model_id ad kategori parca renk stiller cinsiyet malzeme hava webp".split()
    return [dict({a: p.get(a) for a in alanlar}, hex=katalog.RENK[p["renk"]]) for p in katalog.KATALOG]


@app.post("/dolap-analiz")
def dolap_analiz():
    request.max_content_length = 16384
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        abort(400)
    for key in ("ids", "kapali"):
        ids = d.get(key)
        if not isinstance(ids, list) or len(ids) > len(katalog.KATALOG) or not all(
                type(i) is int and i in katalog.URUNLER for i in ids):
            abort(400)
    t, y, hedef = d.get("t"), d.get("y"), d.get("hedef", 12)
    if (type(t) not in (float, int) or not -90 <= t <= 65 or
            type(y) not in (int, float) or not 0 <= y <= 100 or
            type(hedef) is not int or not 10 <= hedef <= 15):
        abort(400)
    grup, amac, stil = tercihler()
    kapali = set(d["kapali"])
    args = (set(d["ids"]) - kapali, kapali, t, y, grup, amac, stil, _sinyal(stil))
    try:
        if d.get("kapsul"):
            return gardrop.kapsul(*args, hedef) or {"hata": "Bu koşullarda yeterli kapsül yok."}
        return gardrop.analiz(*args)
    except OverflowError:
        return {"hata": "Çok fazla eşleşme var. Akış’tan tek stil seçerek tekrar dene."}


@app.get("/sw.js")
def worker():
    return send_from_directory(app.static_folder, "sw.js", mimetype="text/javascript", max_age=0)


def akis_uret(veri, amac, cinsiyet, stil, gecmis):
    """İkincil panoları aynı koşullarda üret. Oturum geçmişini değiştirme."""
    gorulen = dict.fromkeys(tuple(ids) for ids in gecmis)
    profiller = [stil] if stil else list(PROFILLER)
    kartlar = []
    for i in range(24):
        profil = profiller[i % len(profiller)]
        parcalar = katalog.gecmisle_sec(
            veri["hissedilen"], amac, cinsiyet, veri["yagmur"], list(gorulen),
            profil=profil, ruzgar=veri.get("ruzgar") or 0,
            sinyal=veri.get("sinyal"), katman=veri.get("katman")
        )
        kimlik = katalog.ana_kimlik(parcalar)
        if kimlik not in gorulen:
            gorulen[kimlik] = None
            kartlar.append((PROFILLER[profil], parcalar))
        if len(kartlar) == 16:
            break
    return kartlar


@app.post("/kayitlar")
def kayitlar():
    """Tarayıcıdaki favorileri güncel katalog bilgileriyle göster."""
    request.max_content_length = 16384
    liste = request.get_json(silent=True)
    if not isinstance(liste, list) or len(liste) > 100:
        abort(400)
    kartlar = []
    for kayit in liste:
        if not isinstance(kayit, dict):
            abort(400)
        ids = kayit.get("ids")
        if not isinstance(ids, list) or not 1 <= len(ids) <= 12 or not all(type(i) is int for i in ids):
            abort(400)
        if not all(i in katalog.URUNLER for i in ids):
            continue
        ad = kayit.get("ad")
        if ad not in PROFILLER.values() and ad not in dict(AMACLAR).values():
            ad = "Kombin"
        kartlar.append((ad, [katalog.URUNLER[i] for i in ids]))
    return render_template("kartlar.html", kartlar=kartlar, cinsiyet=tercihler()[0],
                           renkler=katalog.RENK, kayit=True)


@app.route("/kombin")
def kombin():
    sehir = request.args.get("sehir", "Istanbul").strip() or "Istanbul"
    cinsiyet, amac, stil = tercihler()
    veri, hata = hava_verisi_al(sehir)
    if hata:
        return sayfa(veri, hata, sehir, cinsiyet, amac, stil)

    veri = dict(veri, sinyal=_sinyal(stil))
    kapsam = _gecmis_anahtari(veri["hissedilen"], amac, cinsiyet, veri["yagmur"], stil)
    ad = "hazir_" + kapsam
    hazir_kombin = katalog.gecmisle_sec(
        veri["hissedilen"], amac, cinsiyet, veri["yagmur"], session.get(ad, []), profil=stil,
        ruzgar=veri.get("ruzgar") or 0, sinyal=veri["sinyal"], katman=veri.get("katman")
    )
    _hatirla(ad, katalog.ana_kimlik(hazir_kombin))

    akis = akis_uret(veri, amac, cinsiyet, stil, session[ad])
    return sayfa(veri, None, sehir, cinsiyet, amac, stil, hazir_kombin, kapsam, akis)


if __name__ == "__main__":
    app.run(debug=False)
