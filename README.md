**# Ne Giysem? 🌤️**



**Aradığın şehrin hava durumuna göre ne giyeceğini öneren küçük bir web uygulaması.**



**🔗 Canlı link: https://ne-giysem-theta.vercel.app**



**## Ne yapıyor?**



**- Şehir arıyorsun, güncel ve hissedilen sıcaklığı gösteriyor**

**- Günün en yüksek ve en düşük sıcaklığını gösteriyor**

**- Saatlik hava tahmini veriyor**

**- Yağmur, rüzgar ve nem oranını gösteriyor**

**- Cinsiyet ve gideceğin yere göre (günlük, resmi, iş, date) kombin öneriyor**

**- Hava durumuna göre arka plan ve animasyon değişiyor**



**## Kullanılan teknolojiler**



**- Python ve Flask**

**- Open-Meteo API (şehir arama ve hava durumu, anahtar gerektirmiyor)**

**- GitHub ve Vercel (yayın)**



**## Hata yönetimi**



**API 10 saniye içinde cevap vermezse ya da bağlantı koparsa, try/except hatayı yakalar ve kullanıcıya anlaşılır bir Türkçe mesaj gösterir. Şehir boş bırakılırsa varsayılan olarak İstanbul açılır.**



**## Nasıl çalıştırılır? (Windows)**



**1. Projeyi indir ve klasörüne gir**

**2. Sanal ortam oluştur:**



&#x20;   **python -m venv venv**



**3. Sanal ortamı aç:**



&#x20;   **venv\\Scripts\\activate**



**4. Gerekli paketleri kur:**



&#x20;   **pip install -r requirements.txt**



**5. Uygulamayı başlat:**



&#x20;   **python app.py**



**6. Terminalde yazan adresi tarayıcıda aç**



**## Planlanan**



**- Kullanıcının kendi dolabını eklemesi, böylece kombin önerilerinin kişiselleşmesi**

**- Telefonda uygulama gibi açılma (PWA)**



**## Geliştirme süreci**



**Bu projeyi öğrenirken yapay zeka desteğiyle geliştirdim. Kodu satır satır anlayarak ilerledim, hataları kendim test edip düzelttim.**

