from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

@app.after_request
def guvenlik_basliklari(yanit):
    yanit.headers["X-Content-Type-Options"] = "nosniff"
    yanit.headers["X-Frame-Options"] = "DENY"
    yanit.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    yanit.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    yanit.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none'"
    )
    return yanit

SABLON = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ne Giysem?</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; min-height: 100vh; font-family: "Segoe UI", Helvetica, Arial, sans-serif; color: white; }
body.gunes { background: linear-gradient(#2f7fc8, #8cc4ee) fixed; }
body.bulut { background: linear-gradient(#6f879b, #b4c2cf) fixed; }
body.yagmur { background: linear-gradient(#2c3945, #627384) fixed; }
body.kar { background: linear-gradient(#7389a0, #dde7f0) fixed; }
body.gece { background: linear-gradient(#050a1f, #1d2c5c) fixed; }
main { position: relative; z-index: 1; max-width: 440px; margin: 0 auto; padding: 28px 18px 60px; }
form { margin-bottom: 28px; }
.satir { display: flex; background: rgba(255,255,255,0.18); border-radius: 999px; padding: 4px 6px 4px 18px; }
.secimler { display: flex; gap: 8px; margin-top: 10px; }
select { flex: 1; background: rgba(255,255,255,0.18); color: white; border: none; border-radius: 999px; padding: 9px 14px; font-size: 15px; font-family: inherit; outline: none; }
select option { color: #1d1d1b; }
input { flex: 1; background: transparent; border: none; outline: none; color: white; font-size: 17px; font-family: inherit; }
input::placeholder { color: rgba(255,255,255,0.7); }
button { background: rgba(255,255,255,0.25); border: none; color: white; border-radius: 999px; padding: 8px 18px; font-size: 15px; cursor: pointer; font-family: inherit; }
.ust { text-align: center; margin-bottom: 24px; }
.sehir { font-size: 32px; margin: 0; font-weight: 400; }
.sicaklik { font-size: 104px; font-weight: 200; line-height: 1; margin: 0; }
.durum { font-size: 20px; margin: 4px 0; }
.aralik { font-size: 17px; margin: 0; }
.panel { background: rgba(255,255,255,0.16); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-radius: 20px; padding: 16px 18px; margin-bottom: 14px; }
.panel h2 { font-size: 12px; letter-spacing: 2px; text-transform: uppercase; margin: 0 0 10px 0; opacity: 0.75; font-weight: 600; }
ul { padding: 0; margin: 0; }
li { list-style: none; padding: 9px 0; border-top: 1px solid rgba(255,255,255,0.25); font-size: 19px; }
.saatlik { display: flex; justify-content: space-between; text-align: center; }
.saatlik div { display: flex; flex-direction: column; gap: 8px; font-size: 14px; }
.saatlik b { font-size: 18px; font-weight: 500; }
.bilgiler { display: flex; justify-content: space-between; font-size: 14px; }
.hata { text-align: center; font-size: 20px; }
#efekt { position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }
.gunes-hale { position: fixed; top: -280px; right: -280px; width: 700px; height: 700px; border-radius: 50%; pointer-events: none; z-index: 0; background: radial-gradient(circle, #fffbe0 0%, #ffe680 10%, rgba(255,214,90,0.45) 25%, rgba(255,214,90,0) 50%); animation: nefes 6s ease-in-out infinite; }
.gunes-isin { position: fixed; top: -280px; right: -280px; width: 700px; height: 700px; border-radius: 50%; pointer-events: none; z-index: 0; background: repeating-conic-gradient(rgba(255,244,180,0.30) 0deg 5deg, rgba(255,244,180,0) 5deg 16deg); -webkit-mask-image: radial-gradient(circle closest-side, black 12%, transparent 100%); mask-image: radial-gradient(circle closest-side, black 12%, transparent 100%); animation: don 70s linear infinite; }
@keyframes nefes { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
@keyframes don { to { transform: rotate(360deg); } }
</style>
</head>
<body class="{{ tema }}">
{% if efekt == "gunes" %}
<div class="gunes-isin"></div>
<div class="gunes-hale"></div>
{% endif %}
<canvas id="efekt"></canvas>
<main>
<form method="get">
<div class="satir">
<input name="sehir" placeholder="&#350;ehir ara..." value="{{ sehir }}">
<button type="submit">Ara</button>
</div>
<div class="secimler">
<select name="cinsiyet" onchange="this.form.submit()">
{% for deger, etiket in cinsiyetler %}
<option value="{{ deger }}" {% if deger == cinsiyet %}selected{% endif %}>{{ etiket|safe }}</option>
{% endfor %}
</select>
<select name="amac" onchange="this.form.submit()">
{% for deger, etiket in amaclar %}
<option value="{{ deger }}" {% if deger == amac %}selected{% endif %}>{{ etiket|safe }}</option>
{% endfor %}
</select>
</div>
</form>
{% if hata %}
<p class="hata">{{ hata }}</p>
{% else %}
<div class="ust">
<p class="sehir">{{ sehir }}</p>
<p class="sicaklik">{{ sicaklik }}&deg;</p>
<p class="durum">{{ durum }}</p>
<p class="aralik">En yüksek {{ en_yuksek }}&deg; &middot; En düşük {{ en_dusuk }}&deg;</p>
</div>
<div class="panel">
<h2>Bugün giy (hissedilen {{ hissedilen }}&deg;)</h2>
<ul>
{% for parca in parcalar %}
<li>{{ parca }}</li>
{% endfor %}
</ul>
</div>
<div class="panel">
<h2>Saatlik</h2>
<div class="saatlik">
{% for s in saatlik %}
<div><span>{{ s.saat }}</span><b>{{ s.sicaklik }}&deg;</b></div>
{% endfor %}
</div>
</div>
<div class="panel">
<div class="bilgiler">
<span>Rüzgar {{ ruzgar }} km/s</span>
<span>Nem %{{ nem }}</span>
<span>Yağmur %{{ yagmur }}</span>
</div>
</div>
{% endif %}
</main>
<script>
var tur = "{{ efekt }}";
var tuval = document.getElementById("efekt");
var cizim = tuval.getContext("2d");
var en = 0;
var boy = 0;
var parcalar = [];
var kayan = null;

function rast(a, b) {
  return a + Math.random() * (b - a);
}

function boyutla() {
  en = tuval.width = window.innerWidth;
  boy = tuval.height = window.innerHeight;
}

function olustur() {
  parcalar = [];
  var sayi = 0;
  if (tur == "yagmur") { sayi = 220; }
  if (tur == "kar") { sayi = 140; }
  if (tur == "yildiz") { sayi = 160; }
  for (var i = 0; i < sayi; i++) {
    parcalar.push({ x: rast(0, en), y: rast(0, boy), z: rast(0.3, 1), faz: rast(0, 6.28) });
  }
}

function dongu(zaman) {
  cizim.clearRect(0, 0, en, boy);

  for (var i = 0; i < parcalar.length; i++) {
    var p = parcalar[i];

    if (tur == "yagmur") {
      var uzun = 12 + 26 * p.z;
      var kayma = 2.5 * p.z;
      cizim.strokeStyle = "rgba(200, 220, 255, " + (0.2 + 0.5 * p.z) + ")";
      cizim.lineWidth = 0.6 + 1.1 * p.z;
      cizim.beginPath();
      cizim.moveTo(p.x, p.y);
      cizim.lineTo(p.x - kayma * 2, p.y - uzun);
      cizim.stroke();
      p.x += kayma;
      p.y += 14 + 16 * p.z;
      if (p.y > boy + 5) { p.y = -20; p.x = rast(-50, en); }
    }

    if (tur == "kar") {
      cizim.fillStyle = "rgba(255, 255, 255, " + (0.45 + 0.5 * p.z) + ")";
      cizim.shadowColor = "white";
      cizim.shadowBlur = 4;
      cizim.beginPath();
      cizim.arc(p.x, p.y, 1.5 + 3.5 * p.z, 0, 6.283);
      cizim.fill();
      p.y += 0.6 + 1.6 * p.z;
      p.x += Math.sin(zaman * 0.001 + p.faz) * 0.7;
      if (p.y > boy + 10) { p.y = -10; p.x = rast(0, en); }
    }

    if (tur == "yildiz") {
      var parilti = 0.4 + 0.6 * Math.abs(Math.sin(zaman * 0.001 * (0.5 + p.z) + p.faz));
      cizim.fillStyle = "rgba(255, 255, 255, " + parilti + ")";
      cizim.beginPath();
      cizim.arc(p.x, p.y, 0.4 + 1.3 * p.z, 0, 6.283);
      cizim.fill();
    }
  }

  if (tur == "yildiz") {
    if (!kayan && Math.random() < 0.003) {
      kayan = { x: rast(0, en * 0.6), y: rast(0, boy * 0.3), t: 0 };
    }
    if (kayan) {
      var iz = cizim.createLinearGradient(kayan.x, kayan.y, kayan.x - 90, kayan.y - 45);
      iz.addColorStop(0, "rgba(255, 255, 255, 0.9)");
      iz.addColorStop(1, "rgba(255, 255, 255, 0)");
      cizim.strokeStyle = iz;
      cizim.lineWidth = 2;
      cizim.beginPath();
      cizim.moveTo(kayan.x, kayan.y);
      cizim.lineTo(kayan.x - 90, kayan.y - 45);
      cizim.stroke();
      kayan.x += 14;
      kayan.y += 7;
      kayan.t += 1;
      if (kayan.t > 40) { kayan = null; }
    }
  }

  requestAnimationFrame(dongu);
}

boyutla();
olustur();
window.addEventListener("resize", function () { boyutla(); olustur(); });
if (parcalar.length > 0) {
  requestAnimationFrame(dongu);
}
</script>
</body>
</html>
"""

CINSIYETLER = [("notr", "Belirtmek istemiyorum"), ("kadin", "Kadın"), ("erkek", "Erkek")]
AMACLAR = [("gunluk", "Günlük"), ("resmi", "Resmi"), ("is", "İş"), ("date", "Date")]

BANT = [
    {"dis": "Kalın mont", "ust": "Kazak ve termal iç giyim", "alt": "Kalın pantolon", "ayakkabi": "Bot", "aksesuar": ["Atkı", "Bere", "Eldiven"]},
    {"dis": "Mont", "ust": "Kazak", "alt": "Kalın pantolon", "ayakkabi": "Bot veya spor ayakkabı", "aksesuar": ["Atkı"]},
    {"dis": "İnce mont veya hırka", "ust": "Uzun kollu üst", "alt": "Kot pantolon", "ayakkabi": "Spor ayakkabı", "aksesuar": []},
    {"dis": "İnce ceket", "ust": "Tişört", "alt": "Rahat pantolon", "ayakkabi": "Spor ayakkabı", "aksesuar": []},
    {"dis": "", "ust": "Tişört", "alt": "Şort veya ince pantolon", "ayakkabi": "Sandalet veya hafif ayakkabı", "aksesuar": ["Güneş gözlüğü", "Şapka"]},
]

RESMI = {
    "resmi": {
        "kadin": {"ust": "Bluz veya resmi gömlek", "alt": "Kumaş pantolon veya elbise", "ayakkabi": "Babet veya topuklu"},
        "erkek": {"ust": "Gömlek", "alt": "Kumaş pantolon", "ayakkabi": "Klasik ayakkabı"},
        "notr": {"ust": "Gömlek", "alt": "Kumaş pantolon", "ayakkabi": "Ayakkabı"},
    },
    "is": {
        "kadin": {"ust": "Gömlek veya bluz", "alt": "Kumaş pantolon veya etek", "ayakkabi": "Kapalı babet"},
        "erkek": {"ust": "Gömlek", "alt": "Kumaş pantolon", "ayakkabi": "Klasik ayakkabı"},
        "notr": {"ust": "Gömlek", "alt": "Kumaş pantolon", "ayakkabi": "Ayakkabı"},
    },
    "date": {
        "kadin": {"ust": "Zarif bluz veya elbise", "alt": "Pantolon veya etek", "ayakkabi": "Topuklu veya zarif bot"},
        "erkek": {"ust": "Gömlek", "alt": "Koyu pantolon", "ayakkabi": "Temiz deri ayakkabı"},
        "notr": {"ust": "Gömlek", "alt": "Koyu pantolon", "ayakkabi": "Temiz ayakkabı"},
    },
}

def oneri_ver(his, yagmur, ruzgar, cinsiyet, amac):
    if his < 0:
        b = BANT[0]
    elif his < 10:
        b = BANT[1]
    elif his < 16:
        b = BANT[2]
    elif his < 24:
        b = BANT[3]
    else:
        b = BANT[4]

    dis = b["dis"]
    ust = b["ust"]
    alt = b["alt"]
    ayakkabi = b["ayakkabi"]
    aksesuar = list(b["aksesuar"])

    if amac in RESMI:
        secim = RESMI[amac].get(cinsiyet, RESMI[amac]["notr"])
        ust = secim["ust"]
        alt = secim["alt"]
        ayakkabi = secim["ayakkabi"]

    if yagmur >= 50:
        ayakkabi = "Su geçirmez ayakkabı"
        aksesuar.append("Şemsiye")
    if ruzgar > 30:
        aksesuar.append("Rüzgarlık")

    kombin = []
    if dis != "":
        kombin.append("Dış giyim: " + dis)
    kombin.append("Üst: " + ust)
    kombin.append("Alt: " + alt)
    kombin.append("Ayakkabı: " + ayakkabi)
    if len(aksesuar) > 0:
        kombin.append("Aksesuar: " + ", ".join(aksesuar))
    return kombin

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
    except requests.exceptions.RequestException:
        return None

def hata_sayfasi(sehir, mesaj):
    return render_template_string(
        SABLON,
        sehir=sehir,
        hata=mesaj,
        tema="bulut",
        efekt="",
        cinsiyet=request.args.get("cinsiyet", "notr"),
        amac=request.args.get("amac", "gunluk"),
        cinsiyetler=CINSIYETLER,
        amaclar=AMACLAR
    )

@app.route("/")
def anasayfa():
    sehir = request.args.get("sehir", "Istanbul").strip()
    if sehir == "":
        sehir = "Istanbul"

    konum_veri = api_getir(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": sehir, "count": 1, "language": "tr"}
    )
    if konum_veri is None:
        return hata_sayfasi(sehir, "Konum servisine ulaşılamadı. Lütfen biraz sonra tekrar dene.")
    if "results" not in konum_veri:
        return hata_sayfasi(sehir, f"'{sehir}' adında bir şehir bulunamadı.")
    ilk_sonuc = konum_veri["results"][0]
    enlem = ilk_sonuc["latitude"]
    boylam = ilk_sonuc["longitude"]

    veri = api_getir(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": enlem,
            "longitude": boylam,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
            "hourly": "temperature_2m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto"
        }
    )
    if veri is None:
        return hata_sayfasi(sehir, "Hava durumu servisine ulaşılamadı. Lütfen biraz sonra tekrar dene.")
    simdi = veri["current"]
    gun = veri["daily"]

    hissedilen = round(simdi["apparent_temperature"])
    yagmur = gun["precipitation_probability_max"][0] or 0
    ruzgar = simdi["wind_speed_10m"]
    cinsiyet = request.args.get("cinsiyet", "notr")
    amac = request.args.get("amac", "gunluk")

    durum, tema = durum_bul(simdi["weather_code"])
    if tema in ("yagmur", "kar"):
        efekt = tema
    elif simdi["is_day"] == 0:
        efekt = "yildiz"
    elif tema == "gunes":
        efekt = "gunes"
    else:
        efekt = ""
    if simdi["is_day"] == 0:
        tema = "gece"

    saatler = veri["hourly"]["time"]
    sicakliklar = veri["hourly"]["temperature_2m"]
    su_an = simdi["time"][:13]
    baslangic = 0
    for i, t in enumerate(saatler):
        if t[:13] >= su_an:
            baslangic = i
            break
    saatlik = []
    for i in range(baslangic, baslangic + 6):
        saatlik.append({"saat": saatler[i][11:16], "sicaklik": round(sicakliklar[i])})

    return render_template_string(
        SABLON,
        sehir=ilk_sonuc["name"],
        hata=None,
        tema=tema,
        efekt=efekt,
        durum=durum,
        sicaklik=round(simdi["temperature_2m"]),
        hissedilen=hissedilen,
        en_dusuk=round(gun["temperature_2m_min"][0]),
        en_yuksek=round(gun["temperature_2m_max"][0]),
        nem=simdi["relative_humidity_2m"],
        ruzgar=ruzgar,
        yagmur=yagmur,
        parcalar=oneri_ver(hissedilen, yagmur, ruzgar, cinsiyet, amac),
        saatlik=saatlik,
        cinsiyet=cinsiyet,
        amac=amac,
        cinsiyetler=CINSIYETLER,
        amaclar=AMACLAR
    )

if __name__ == "__main__":
    app.run(debug=False)
