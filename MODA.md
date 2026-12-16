# Moda 2.0 — editoryal dayanaklar

14 Aralık 2026. Kaynaklar yalnızca okuma ve bağlantı verme amacıyla kullanıldı. Yazı, fotoğraf veya ürün verisi kopyalanmadı. Öneriler projenin yorumu. Marka, fiyat ve sosyal sınıf puanlanmaz. Sayısal eşikler deneysel tercihlerdir.

| Profil | Kaynak ve uygulama | Başarılı örnek | Bu profil için zayıf örnek |
|---|---|---|---|
| Old Money | [Vogue, loafer stilleri](https://www.vogue.com/article/how-to-style-loafers) ve [GQ, preppy eşleştirme](https://www.gq.com/story/best-crewneck-sweatshirts-for-men). Sakin tonlar, yakalı üst ve klasik ayakkabı. | Harrington, polo, chino, loafer | Kolej ceketi, hoodie, eşofman, chunky sneaker |
| Streetwear | [GQ, sweatshirt](https://www.gq.com/story/best-crewneck-sweatshirts-for-men) ve [GQ, kesim dengesi](https://www.gq.com/story/the-style-trends-that-will-define-2026-according-to-experts). Rahat siluet, kontrollü hacim. | Bomber, sweatshirt, baggy jean, retro sneaker | Aynı kombinle resmi Oxford |
| Smart Casual | [British GQ, Smart Casual](https://www.gq-magazine.co.uk/article/how-to-dress-smart-casual). Gündelik ve terzi işi parçalar arasında orta resmiyet. | Blazer, Oxford gömlek, chino, Chelsea | Blazer, hoodie, eşofman, Chelsea |
| Minimalist | [Vogue, Minimalist Edit](https://www.vogue.com/the-minimalist-edit). Az renk, yalın çizgi ve sınırlı desen. | Trençkot, tişört, düz pantolon, sade sneaker | Kolej ceketiyle kareli flanel |
| Vintage | [Vogue, editörlerin vintage kombinleri](https://www.vogue.com/article/vogue-editor-vintage-shopping). Dönem çağrıştıran doku veya parça ile güncel temel parçaları birleştir. | Süet ceket, tişört, bootcut jean, sade sneaker | Rüzgârlık, tişört, eşofman, slip-on |
| Elegant | [Vogue, etek ve triko](https://www.vogue.com/article/skirt-outfits). Akıcı kumaş, yapılandırılmış kesim ve rafine ayakkabı. | Kuşaklı palto, saten bluz, kalem etek, topuklu | Saha ceketi, saten bluz, eşofman, chunky sneaker |

## Uygulama ve doğrulama

- Model numaraları katalogdaki kalıcı M kimlikleridir. `katalog.MODEL_PALETLERI` ortak malzeme ve kullanım ailelerinden türetilen öneri renklerini verir. Klasik ayakkabı paleti zorunludur. Diğerlerinde palet dışı seçim küçük bir kesinti alır. Bilinmeyen malzemeler için kumaş tahmini yapılmaz. Desen bilgisi yalnızca mevcut kesim tanımlarından ve bilinen modellerden çıkarılır.
- Hava ve kullanım filtresinden sonra profil havuzu ağırlıklandırılır. Ana puan ağırlıkları korunur. Profil cezası seçim sırasında uygulanır. Genel kombin puanı profil tercihini içermez. Hissedilen sıcaklık zaten rüzgâr etkisini içerebildiği için rüzgâr yalnızca boyun koruması olasılığını sınırlı artırır.
- `python araclar/moda_kontrol.py` altı stil için 0–99 tohumlarıyla 600 günlük kombin üretir. 8, 15, 21 ve 27 °C dönüşümlü kullanılır. Yağış ve rüzgâr sıfırdır. İlk on örnek filtrelenmeden HTML dosyasına yazılır. İki profil etiketi, resmiyet açıklığı ve atkı sıklığı seçim puanından bağımsız göstergelerdir. Etiketler motorla paylaşıldığından kör stil değerlendirmesi yerine geçmez.
- `python pilot_kontrol.py` profil belirtilmeden iki standart seriyi çalıştırır. `python -m unittest discover` altı karşı örnek dahil regresyonları çalıştırır.
- Ayakkabı karşılaştırmasında [ilk tablo](onizleme/ayakkabi-once.jpg) ilk 120 ürünü, [son tablo](onizleme/ayakkabi.jpg) 121 ürünü içerir. Son haki slip-on ayrıca incelendi ve değiştirilmedi. Düzeltmeler önceki ImageGen kaynaklarından yerel olarak yapılır. `node araclar/gorsel_uret.js venv/Scripts/python.exe` tamamlanmış dosyaları özetleriyle kontrol eder ve kesinti sonrasında devam eder.


## Aşama 8.6 — Reçeteler

`recete.py` içinde 225 model dizilimi bulunur. Old Money, Smart Casual ve Elegant için 38'er, Streetwear, Minimalist ve Vintage için 37'şer reçete vardır. Her stilin ilk 6 satırı kış, 7–20 arası geçiş, 21–30 arası yaz ağırlıklıdır. Diğer satırlar dar havuzları genişletir. Kesin mevsim uygunluğunu her ürünün sıcaklık bantları belirler.

Örneğin Streetwear 07 reçetesi bomber ceket, bisiklet yaka sweatshirt, baggy jean ve retro veya chunky sneaker kullanır. Numara model kodudur. Satır sırasını değiştirmek önizlemedeki reçete numarasını değiştirir. Model seçimi kesimi tanımlar. Stil bazında ek kesim, malzeme, palet ve resmiyet filtreleri uygulanır. Bilinmeyen malzeme tek başına eleme nedeni değildir.

Hava, amaç ve cinsiyet filtresinin ardından motor uygun reçeteleri bulur. Her turda reçeteleri karıştırır ve her birinden bir ana kombin örnekler. Aynı ana kombin ikinci bir seçim hakkı kazanmaz. Sıcaklık cezası en düşük planlar kullanılır. Zorunlu yağmur botu reçetenin ayakkabı yuvasını değiştirir. Stil için uygun reçete kalmadığında önceki aday motoru devreye girer. `gecmisle_sec` çağrısına boş bir `iz` sözlüğü verirseniz seçilen reçeteyi ve seçenek sayısını gözlemleyebilirsiniz. Önbellek kişisel geçmiş saklamaz.

Ayakkabı seçenekleri `moda.AYAKKABI` içinde model bazında sınırlandırılır. Tek renk boyama nedeniyle doğal görünmeyen 13 seçenek hazır önerilerde elenir. Ürünler ve WebP dosyaları saklanır. Parlak mavi spor modelleri devre dışıdır. Kauçuk yağmur botunda mavi geçerlidir.

- `python -m unittest discover` mevcut testlerle birlikte reçete, kalıp, palet, hava ve geçmiş denetimlerini çalıştırır.
- `python pilot_kontrol.py` belirli bir stil dayatmadan standart ve genişletilmiş senaryoları ölçer.
- `python araclar/moda_kontrol.py` altı stilin ilk 10 sonucunu reçete numaralarıyla [önizlemeye](onizleme/moda.html) yazar.
