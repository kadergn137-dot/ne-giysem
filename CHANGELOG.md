# Değişiklik günlüğü

Bu günlük tamamlanmış geliştirme aşamalarını özetler. Aşama numaraları Git etiketlerini veya ayrı yayınları ifade etmez.

## v1.0.0

Hava durumuna ve Style DNA profiline göre kombin önerileri, Keşfet ve Dolap Zekâsı aynı uygulamada buluşuyor. Haftanı, etkinliklerini ve seyahat bavulunu planlayabilir, kombinlerini kaydedip ilham panolarında düzenleyebilir, giyme sıklığını ve kullanım başına maliyeti takip edebilir, paylaşım kartları oluşturabilirsin. Mobil ve masaüstünde açık ve koyu tema, PWA kurulumu ve çevrimdışı bilgi ekranı desteklenir.

### Geliştirme aşamaları

- **9** · Pinterest Studio, ayrı koleksiyonlar, kombin açıklamaları, saatlik tahmin, katman önerileri ve geri bildirim.
- **10** · Style DNA, filtrelenebilir Keşfet, gerçek renk paletleri, PWA ve çevrimdışı bilgi ekranı.
- **11** · Dolap Zekâsı, eksik parçaların gerçek katkısı, kapsül, geçici kullanım dışı bırakma ve ana görünüm ayrımı.
- **12** · Kilitlenebilir hafta, etkinlik önerileri, dönüş havası ve seyahat bavulu.
- **13** · İlham panoları, PNG paylaşımı, kullanım günlüğü, kullanım başına maliyet ve Türkiye senaryoları.
- **14** · Eski üretim kopyaları ve önizlemeler temizlendi. Pano oluşturma, depolama kurtarma, önbellek güncellemeleri ve arayüz erişilebilirliği iyileştirildi.

## 9.0.5 · Koleksiyon entegrasyonu

- Onaylanan on partiden 87 model ve 377 ürün eklendi. Önceki 667 ürün kimliği korundu.
- 225 reçeteye koleksiyon ve kalıp alternatifleri bağlandı. Nötr hazır öneriler ortak koleksiyonla sınırlandı.
- Kaydedilenler, dolap, görsel bütünlük, koleksiyon sınırları ve reçete kapsamı için kontroller eklendi.

## 9.G · GitHub ve portföy hazırlığı

- Kurulum, mimari, çalışma kuralları ve yol haritası belgelendi.
- GitHub Actions regresyon iş akışı ve yerel dosya korumaları eklendi.
- Yerel kontrol 67 başarılı testle tamamlandı. Canlı dağıtım kapsam dışında tutuldu.

## 9.0.1 · Pinterest Studio

- Modern Dashboard, Editorial Minimal ve Pinterest Studio prototipleri karşılaştırıldı. Seçilen Studio tasarımı Flask uygulamasına aktarıldı.
- Gerçek hava verisiyle üretilen akış, stil keşfi, yerel favoriler ve üç tema seçeneği eklendi.
- Ek akış kartlarının ana kombin geçmişini değiştirmemesi sağlandı. Test sayısı 67’ye çıktı.

## 9 · Arayüz ve dijital dolap

- Yıldızlı arka plan kaldırıldı. Ürün detay pencereleri, dinamik panolar, görselli stil seçimi ve dolap filtreleri eklendi.
- Tarayıcıdaki eski dolap kayıtları korundu. Test sayısı 63’e çıktı.

## 8.6 · Kombin reçeteleri

- Altı stil için 225 reçete eklendi. Mevsim ve kullanım amacına göre aday seçimi geliştirildi.
- 13 ayakkabı varyasyonu katalog korunarak önerilerden çıkarıldı. Gereksiz aksesuar kullanımı azaltıldı.

## 8.5 · Moda kuralları

- Kesim, renk, kumaş ve resmiyet ilişkileri altı ayrı profil için değerlendirildi.
- 30 ayakkabı varyasyonunun tonları düzeltildi. Rüzgâr ve yaka tipi atkı seçimine dahil edildi.

## 7–8 · Katalog ve görsel kapsamı

- Katalog 128 model ve 667 ürüne genişletildi. Bütün ürünlere WebP sağlandı.
- Yerel renk dönüşümü, dosya doğrulama ve kesintiden devam desteği eklendi.

## 5–6 · Görsel pilot ve kombin panosu

- 62 model ve 271 ürüne ulaşıldı. İlk 32 gerçekçi WebP ile ürün panosu geliştirildi.
- SVG çizimleri teknik yedek olarak korundu.

## 4 · Veri mimarisi

- İlk 151 ürünün kimlikleri korunarak model ve ürün verileri JSON dosyalarına ayrıldı.
- İsimlere bağlı seçim kuralları ürün özelliklerine taşındı.

## 1–3 · Kombin motoru

- Hissedilen sıcaklık, yağmur, kış aksesuarları ve eksik kombin cezaları geliştirildi.
- Ağırlıklı aday seçimi ve kullanıcıya özel son beş kombin geçmişi eklendi.
- Renk ilişkileri, doğal tonlar, baskın renk ve vurgu dengesi geliştirildi.

## İlk sürümler

- Şehir arama ve Open-Meteo tahminleri Flask ile sunuldu.
- Fotoğraflı kişisel dolap, 38 kıyafet türü ve SVG tabanlı hazır katalog eklendi.
