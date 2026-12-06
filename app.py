from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

SABLON = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ne Giysem?</title>
<style>
body { font-family: Georgia, serif; background: {{ arka }}; color: #1d1d1b; margin: 0; padding: 32px 20px; }
main { max-width: 460px; margin: 0 auto; }
.baslik { font-size: 14px; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 24px; }
form { display: flex; border-bottom: 2px solid #1d1d1b; margin-bottom: 32px; }
input { flex: 1; font-family: inherit; font-size: 18px; border: none; background: transparent; padding: 8px 0; outline: none; }
button { font-family: inherit; font-size: 16px; border: none; background: transparent; cursor: pointer; text-decoration: underline; }
.sehir { font-size: 22px; margin: 0; }
.sicaklik { font-size: 96px; line-height: 1; margin: 4px 0; }
.alt { font-size: 15px; margin: 0 0 28px 0; }
h2 { font-size: 14px; letter-spacing: 3px; text-transform: uppercase; margin: 0 0 8px 0; }
ul { list-style: none; padding: 0; margin: 0 0 28px 0; }
li { font-size: 22px; padding: 10px 0; border-top: 1px solid #1d1d1b; }
.bilgiler { display: flex; gap: 24px; font-size: 14px; border-top: 2px solid #1d1d1b; padding-top: 12px; }
.hata { font-size: 20px; }
</style>
</head>
<body>
<main>
<div class="baslik">Ne Giysem?</div>
<form method="get">
<input name="sehir" placeholder="Sehir yaz..." value="{{ sehir }}">
<button type="submit">Ara</button>
</form>
{% if hata %}
<p class="hata">{{ hata }}</p>
{% else %}
<p class="sehir">{{ sehir }}</p>
<div class="sicaklik">{{ sicaklik }}&deg;</div>
<p class="alt">Hissedilen {{ hissedilen }}&deg; &middot; Bugun {{ en_dusuk }}&deg; / {{ en_yuksek }}&deg;</p>
<h2>Bugun giy</h2>
<ul>
{% for parca in parcalar %}
<li>{{ parca }}</li>
{% endfor %}
</ul>
<div class="bilgiler">
<span>Ruzgar {{ ruzgar }} km/s</span>
<span>Nem %{{ nem }}</span>
<span>Yagmur ihtimali %{{ yagmur }}</span>
</div>
{% endif %}
</main>
</body>
</html>
"""

def oneri_ver(his, yagmur, ruzgar):
    if his < 0:
        parcalar = ["Kalin mont", "Atki ve bere", "Eldiven", "Termal iclik"]
    elif his < 10:
        parcalar = ["Mont", "Atki", "Kalin pantolon"]
    elif his < 16:
        parcalar = ["Hirka veya ince mont", "Uzun kollu ust", "Kot pantolon"]
    elif his < 24:
        parcalar = ["Tisort ve ince ceket", "Rahat pantolon"]
    else:
        parcalar = ["Tisort", "Sort veya ince pantolon", "Gunes gozlugu"]

    if yagmur >= 50:
        parcalar.append("Semsiye")
    if ruzgar > 30:
        parcalar.append("Ruzgarlik")
    return parcalar

def arka_renk(his):
    if his < 10:
        return "#d5e0e8"
    elif his < 20:
        return "#ece5d3"
    else:
        return "#f5d9b5"

@app.route("/")
def anasayfa():
    sehir = request.args.get("sehir", "Istanbul")

    konum_cevap = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": sehir, "count": 1}
    )
    konum_veri = konum_cevap.json()
    if "results" not in konum_veri:
        mesaj = f"'{sehir}' adinda bir sehir bulunamadi."
        return render_template_string(SABLON, sehir=sehir, hata=mesaj, arka="#e9e4da")
    ilk_sonuc = konum_veri["results"][0]
    enlem = ilk_sonuc["latitude"]
    boylam = ilk_sonuc["longitude"]

    hava_cevap = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": enlem,
            "longitude": boylam,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto"
        }
    )
    veri = hava_cevap.json()
    simdi = veri["current"]
    gun = veri["daily"]

    hissedilen = round(simdi["apparent_temperature"])
    yagmur = gun["precipitation_probability_max"][0] or 0
    ruzgar = simdi["wind_speed_10m"]

    return render_template_string(
        SABLON,
        sehir=ilk_sonuc["name"],
        hata=None,
        arka=arka_renk(hissedilen),
        sicaklik=round(simdi["temperature_2m"]),
        hissedilen=hissedilen,
        en_dusuk=round(gun["temperature_2m_min"][0]),
        en_yuksek=round(gun["temperature_2m_max"][0]),
        nem=simdi["relative_humidity_2m"],
        ruzgar=ruzgar,
        yagmur=yagmur,
        parcalar=oneri_ver(hissedilen, yagmur, ruzgar)
    )

if __name__ == "__main__":
    app.run(debug=True)