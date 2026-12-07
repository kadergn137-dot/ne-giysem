import requests

adres = "https://geocoding-api.open-meteo.com/v1/search"
ayarlar = {"name": "Istanbul", "count": 1}

cevap = requests.get(adres, params=ayarlar, timeout=10)
veri = cevap.json()

ilk_sonuc = veri["results"][0]

enlem = ilk_sonuc["latitude"]
boylam = ilk_sonuc["longitude"]

print("Enlem:", enlem)
print("Boylam:", boylam)

hava_adres = "https://api.open-meteo.com/v1/forecast"
hava_ayarlar = {
    "latitude": enlem,
    "longitude": boylam,
    "current": "temperature_2m,wind_speed_10m",
    "timezone": "auto"
}

hava_cevap = requests.get(hava_adres, params=hava_ayarlar, timeout=10)
hava_veri = hava_cevap.json()

sicaklik = hava_veri["current"]["temperature_2m"]
ruzgar = hava_veri["current"]["wind_speed_10m"]

print("Sicaklik:", sicaklik, "derece")
print("Ruzgar:", ruzgar, "km/s")
