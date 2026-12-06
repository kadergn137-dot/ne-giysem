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
body { font-family: Arial, sans-serif; background: #e8f1fb; display: flex; justify-content: center; padding: 40px 16px; margin: 0; }
.kart { background: white; border-radius: 16px; padding: 28px; width: 100%; max-width: 380px; box-shadow: 0 4px 16px rgba(0,0,0,0.1); text-align: center; }
h1 { margin-top: 0; }
input { padding: 10px; width: 60%; border: 1px solid #ccc; border-radius: 8px; }
button { padding: 10px 16px; border: none; border-radius: 8px; background: #2563eb; color: white; cursor: pointer; }
.sicaklik { font-size: 48px; margin: 16px 0 4px; }
.hata { color: #b91c1c; }
</style>
</head>
<body>
<div class="kart">
<h1>Ne Giysem?</h1>
<form method="get">
<input name="sehir" placeholder="Sehir yaz" value="{{ sehir }}">
<button type="submit">Ara</button>
</form>
{% if hata %}
<p class="hata">{{ hata }}</p>
{% else %}
<div class="sicaklik">{{ sicaklik }}&deg;C</div>
<p>{{ sehir }} - Ruzgar {{ ruzgar }} km/s</p>
{% endif %}
</div>
</body>
</html>
"""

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
        return render_template_string(SABLON, sehir=sehir, hata=mesaj)
    ilk_sonuc = konum_veri["results"][0]
    enlem = ilk_sonuc["latitude"]
    boylam = ilk_sonuc["longitude"]

    hava_cevap = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": enlem,
            "longitude": boylam,
            "current": "temperature_2m,wind_speed_10m",
            "timezone": "auto"
        }
    )
    hava = hava_cevap.json()["current"]

    return render_template_string(
        SABLON,
        sehir=sehir,
        hata=None,
        sicaklik=hava["temperature_2m"],
        ruzgar=hava["wind_speed_10m"]
    )

if __name__ == "__main__":
    app.run(debug=True)