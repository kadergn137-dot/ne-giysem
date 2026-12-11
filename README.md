# Ne Giysem?

Şehir adını yaz, güncel hava durumuna göre ne giyeceğini öğren.

**Canlı demo:** https://ne-giysem-theta.vercel.app

## Özellikler

- Şehir arama ve güncel sıcaklık, hissedilen sıcaklık, rüzgâr, nem
- Saatlik tahmin ve günün en yüksek/en düşük sıcaklığı
- Hava durumuna göre değişen gökyüzü (güneş, bulut, yağmur, kar, gece)
- Cinsiyet ve amaca (günlük, resmi, iş, date) göre kombin önerisi
- İnternet ya da servis hatasında çökmeyen hata yönetimi

## Nasıl çalışıyor?

1. Kullanıcının yazdığı şehir adı Open-Meteo Geocoding API ile enlem ve boylama çevrilir.
2. Bu koordinatlarla Open-Meteo Forecast API'den hava durumu alınır.
3. Sıcaklık, yağmur ihtimali ve rüzgâra göre kurallara dayalı bir kombin oluşturulur.

API anahtarı gerekmez.

## Kullanılan teknolojiler

Python, Flask, requests, HTML/CSS, JavaScript (canvas animasyonları), Open-Meteo API, Git/GitHub, Vercel

## Kendi bilgisayarında çalıştırmak için

    py -V:3.14 -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python app.py

Sonra tarayıcıda http://127.0.0.1:5000 adresini aç.

## Planlar

- Kullanıcının kendi dolabını ekleyebilmesi
- Daha gelişmiş animasyonlar
- Daha fazla kombin çeşidi
