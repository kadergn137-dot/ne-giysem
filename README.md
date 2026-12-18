# Ne Giysem? · v1.0.0

Hava tahmini, giyim tercihi ve dolabındaki parçalarla günlük görünüm öneren Türkçe Flask uygulaması. Kurallı motor 221 model, 1.056 ürün ve 225 reçete kullanır. Öneriler için harici yapay zekâ gerekmez.

[Gerçek uygulama ekranlarını incele](onizleme/v1-release-candidate.html) · [Görsel kaynakları ve kullanım koşulları](KAYNAKLAR.md) · [Değişiklikler](CHANGELOG.md)

## Neler yapabilirsin?

- **Akış ve Keşfet** ile altı stilde kombin bul, seçimin nedenini ve gün içi katman önerilerini incele.
- **Dolabım** ile aktif ürünlerini seç, eksik parçaların açacağı ana görünümleri ve kullanım varyasyonlarını karşılaştır. Kapsül oluştur, gerçek giyim kayıtlarından kullanım maliyetini hesapla.
- **Planla** ile haftanı, özel gününü ve seyahat bavulunu düzenle. Tahmin bulunmayan tarihlerde hava verisi gösterilmez.
- **Kaydedilenler** ile ilham panoları hazırla, görünümünü PNG olarak indir. Style DNA ve geri bildirim kişiselleştirmesi isteğe bağlıdır.

## Yerel kurulum

Python 3.14 kullanın. Mevcut bir sanal ortam varsa ilk adımı atlayın.

```sh
python -m venv venv
```

PowerShell'de `.\venv\Scripts\Activate.ps1`, Linux ve macOS'ta `source venv/bin/activate` ile ortamı etkinleştirin.

```sh
python -m pip install -r requirements.txt
python app.py
```

[Yerel uygulamayı açın](http://127.0.0.1:5000/). Canlı tahmin internet gerektirir. İlk başarılı ziyaretten sonra desteklenen tarayıcılarda PWA kabuğu ve çevrimdışı bilgi ekranı kullanılabilir.

## Doğrulama

```sh
python -B -m unittest discover
node araclar/oy_kontrol.js
node araclar/dolap11_kontrol.js
node araclar/plan12_kontrol.js
node araclar/alan13_kontrol.js
node araclar/yerel_kontrol.js
```

JavaScript kontrolleri için Node.js 22 yeterlidir. Yerel test paketi 135 Python testi ve beş JavaScript kontrolü içerir. Ayrı senaryo ölçümleri `pilot_kontrol.py` içindedir.

## Mimari ve veri sınırları

- `app.py` Flask giriş noktasıdır. `katalog.py`, `recete.py`, `moda.py` ve `veri/` kuralları ve ürünleri taşır. `gardrop.py` dolap analizini, `planlama.py` planları, `dna.py` ve `deneyim.py` tercihleri ve açıklamaları yönetir.
- `templates/` ve `static/` tarayıcı arayüzünü, `public/urunler/` WebP görsellerini içerir. SVG yedekleri Flask üzerinden sunulur.
- Fotoğraflar, fiyatlar, giyim günlüğü, kayıtlar ve panolar tarayıcıda saklanır. Silinen tarayıcı verileri sunucudan kurtarılamaz. Analiz ve planlama için gereken ürün kimlikleri, konum olarak şehir ve tercihler sunucuya gönderilir. Şehir araması ve koordinatlar Open-Meteo'ya iletilir. İmzalı oturum çerezi yakın kombin geçmişini tutar. Oylar ve stil tercihleri çerezlerle de taşınır.
- Paylaşım kartında ürünler, stil, renkler ve seçime göre amaç yer alır. Şehir, fiyat ve giyim geçmişi paylaşılmaz.

## Yayın ayarları

v1.0.0 ücretsiz, reklamsız ve gelir getirmeyen bir portföy projesidir. [Open-Meteo kullanım koşulları](https://open-meteo.com/en/terms) bu ticari olmayan kullanım için değerlendirildi. Reklam, abonelik, ücretli özellik veya başka bir gelir modeli eklenmeden önce koşullar yeniden değerlendirilmelidir.

Vercel giriş noktası `app.py` içindeki `app` nesnesidir. Ortam ayarlarında en az 32 karakterlik güçlü, rastgele, kalıcı bir `SECRET_KEY` tanımlayın. Vercel Production ve Preview ortamlarında anahtar zorunludur ve oturum çerezi yalnız HTTPS üzerinden iletilir. Diğer sunucularda APP_ENV=production kullanın. Yerel rastgele anahtar yeniden başlatmada değişir. `main` için otomatik dağıtım kapalıdır. HTTPS, canlı hava ve kurulum kontrolleri yayın onayından sonra yapılmalıdır. Önizleme ve test araçları dağıtım dışında tutulur.

## Kalıcı proje ilkeleri

1. Ücretli API veya zorunlu abonelik kullanılmayacak.
2. Ücretsiz, açık kaynaklı ve kullanım hakları doğrulanmış teknolojilere, veri setlerine, fotoğraflara ve 3B modellere açığız.
3. Gerçekçi görsel kalite projenin temel önceliklerinden biridir.
4. Katalog çeşitliliği renklerin yanı sıra model, kesim, malzeme ve tasarım farklılıklarını da yansıtmalıdır.
5. Nihai görsel hedef Pinterest tarzı, bütünleşik ve gerçekçi kombin sunumudur.
6. Uygulama çalışırken harici bir yapay zekâ servisine ihtiyaç duyulmamalıdır.
7. Kullanım hakkı doğrulanmamış görseller yayınlanmamalıdır.

## Lisans ve yayın

Proje için henüz bir yazılım lisansı seçilmedi. Bağımlılıkların ve görsel kaynaklarının kendi kullanım koşulları geçerlidir. [Çalışma kuralları](AGENTS.md) yayın öncesi kontrolleri açıklar. Otomatik Vercel dağıtımı `main` için kapalıdır. Canlı yayın ayrı onay gerektirir.
