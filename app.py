from flask import Flask, request
import requests

app = Flask(__name__)

@app.route("/")
def anasayfa():
    sehir = request.args.get("sehir", "Istanbul")

    konum_cevap = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": sehir, "count": 1}
    )
    konum_veri = konum_cevap.json()
    if "results" not in konum_veri:
        return f"'{sehir}' adinda bir sehir bulunamadi. Lutfen tekrar dene."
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

    return f"{sehir}: {hava['temperature_2m']} derece, ruzgar {hava['wind_speed_10m']} km/s"

if __name__ == "__main__":
    app.run(debug=True)