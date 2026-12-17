# Ne Giysem?

**Hava durumuna göre kişisel kombin öneren, Python ve Flask tabanlı bir stil asistanı.**

Şehrini, kullanım amacını ve tarzını seç. Ne Giysem? hissedilen sıcaklığı, yağış olasılığını ve rüzgârı dikkate alarak günlük bir kombin panosu hazırlar. Parçaları inceleyebilir, kombini kaydedebilir veya kendi dolabından bir öneri oluşturabilirsin.

**1.044 ürün · 215 model · 225 kombin reçetesi · 6 stil · 77 test**

[Kurulum](#kurulum) · [Moda kuralları](MODA.md) · [Değişiklikler](CHANGELOG.md) · [Yol haritası](ROADMAP.md)

## Koleksiyonlar

Kadın koleksiyonunda 84 model ve 420 ürün, erkek koleksiyonunda 84 model ve 408 ürün, ortak koleksiyonda 47 model ve 216 ürün var. Hazır önerilerde kadın ve erkek seçenekleri kendi koleksiyonlarına ek olarak ortak parçaları kullanabilir. Nötr öneriler yalnızca ortak parçalardan oluşur. Kullanıcının kendi dolabına bu filtre uygulanmaz.

Katalogdaki 13 eski ayakkabı rengi, görsel gerçekçilik kuralıyla hazır önerilerin dışında tutulur. Eski kayıtlar için kimlikleri korunur. Bir kategoride amaca tam uyan ürün yoksa motor koleksiyon ve hava sınırlarını koruyarak mevcut seçeneklere başvurur. Bu durum özellikle nötr resmî giyimde görülür.

[72 gerçek motor çıktısını karşılaştır](onizleme/entegrasyon-905.html). Sayfayı yerelde yeniden üretmek için `python araclar/entegrasyon_onizleme.py` çalıştırın.

## Katalogdan bir örnek

| Dış giyim | Üst | Alt | Ayakkabı |
| :---: | :---: | :---: | :---: |
| <img src="public/urunler/1040.webp" width="135" alt="Lacivert Harrington ceket"> | <img src="public/urunler/1055.webp" width="135" alt="Krem quarter-zip triko"> | <img src="public/urunler/1080.webp" width="100" alt="Bej chino pantolon"> | <img src="public/urunler/1015.webp" width="135" alt="Kahverengi penny loafer"> |
| Harrington ceket | Quarter-zip triko | Chino pantolon | Penny loafer |

Tablo, uygulamada kullanılan temsili WebP ürün görsellerini gösterir. Bu sürüm için doğrulanmış tarayıcı ekran görüntüsü bulunmuyor.

## Kullanıcı deneyimi

- **Günün panosu** şehir araması, altı saatlik tahmin, günlük yağış olasılığı, hissedilen sıcaklık ve rüzgâr bilgisiyle çalışır.
- **Stil seçimi** Old Money, Streetwear, Smart Casual, Minimalist, Vintage ve Elegant seçeneklerini içerir. Günlük, iş, resmi veya date amaçlarından birini seçebilirsin.
- **Pinterest Studio** akış, keşif, kaydedilenler ve dolap görünümlerini bir araya getirir. Açık, koyu ve sistem teması desteklenir.
- **Dijital dolap** fotoğraflı veya isimle kayıtlı parçaları kategori, renk ve stile göre süzer. Eksik kategorileri katalogdan tamamlar.

## Teknik mimari

| Katman | Sorumluluk |
| --- | --- |
| [app.py](app.py) | Flask rotaları, Open-Meteo istekleri, oturum geçmişi ve akış üretimi |
| [katalog_verisi.py](katalog_verisi.py) ve [veri/](veri/) | Kalıcı ürün kimlikleri, model ve malzeme bağlantıları, görsel kayıtları ve yükleme kontrolleri |
| [recete.py](recete.py) ve [moda.py](moda.py) | Model dizilimleri, kesim, kumaş, renk paleti ve resmiyet filtreleri |
| [katalog.py](katalog.py) | Yedi sıcaklık bandı, puanlama, ağırlıklı seçim ve SVG yedekleri |
| [templates/](templates/) ve [static/](static/) | Jinja, HTML, CSS ve bağımlılıksız tarayıcı JavaScript'i |
| [public/urunler/](public/urunler/) | 1.044 yerel WebP dosyası, toplam yaklaşık 211,7 MB |

Öneri motoru önce hava, amaç ve koleksiyon filtrelerini uygular. Uygun reçetelerden aday üretir. Reçete bulunamazsa filtrelenmiş havuzdan seçim yapar. Renk %30, stil %25, resmiyet %20 ve hava %25 ağırlık taşır. Ciddi uyumsuzluklara ek cezalar uygulanır. Benzer puanlı adaylarda çeşitlilik ve son beş ana kombin dikkate alınır.

Hava verisi [Open-Meteo](https://open-meteo.com/) üzerinden alınır. Şehir araması ve tahmin için internet gerekir. Kombin üretimi yereldir ve çalışma zamanında harici yapay zekâ çağrısı yapılmaz.

## Kurulum

Yerel doğrulama Python 3.14.10 ile yapıldı. Depoyu klonladıktan sonra proje kökünde aşağıdaki komutları çalıştır. Mevcut bir sanal ortam varsa oluşturma adımını atla.

### Windows PowerShell

```powershell
py -3.14 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

### macOS ve Linux

```sh
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python app.py
```

Tarayıcıda [yerel uygulamayı aç](http://127.0.0.1:5000/).

### Oturum ve veri saklama

Yerel geliştirmede `SECRET_KEY` tanımlanmazsa uygulama rastgele bir anahtar üretir. Süreç yeniden başladığında önceki oturum geçersiz olabilir. Kalıcı ortamlarda en az 32 karakterlik güçlü, rastgele bir anahtarı ortam değişkeni olarak sağla. Anahtarı kaynak dosyalarına yazma.

Dolap fotoğrafları, kaydedilen kombinler ve tema tercihi tarayıcıda saklanır. Dolap seçiminde sunucuya parça kimlikleri ve filtre kapsamı gönderilir. Flask oturum çerezi imzalıdır. Tarayıcı verilerini silmek yerel kayıtları kaldırabilir.

## Testler

Katalog entegrasyonunda mevcut sanal ortamda **77 test geçti**. Testler katalog bütünlüğünü, hava ve renk kurallarını, reçeteleri, oturum izolasyonunu, dolabı, WebP dosyalarını, Flask sayfalarını ve tema kontrastını kapsar. Bazı testlerde hava verisi sabitlenir. Gerçek tarayıcıda uçtan uca doğrulama bekliyor.

```sh
python -m unittest discover
```

Komutu etkin sanal ortamda çalıştır. [GitHub Actions](.github/workflows/testler.yml) aynı testi push ve pull request olaylarında çalıştırır. Buradaki sonuç yerel ölçümdür. Motor değişikliklerinde `python pilot_kontrol.py` ile 2.880 ve 12.000 senaryolu ölçümler ayrıca alınabilir.

## Katalog ve görsel kaynakları

Ürün ve model kimlikleri kalıcıdır. İlk 151 kayıt dahil mevcut kimlikleri yeniden kullanma. Bilinmeyen malzeme `null` olarak saklanır. Yalıtım ve su dayanımı değerleri tasarım tahminleridir.

Ürün görselleri OpenAI görsel üretim aracıyla hazırlanan sekiz tablodan türetildi. Yerel işleme sırasında ürünler ayrıldı, tonlandı ve WebP biçimine dönüştürüldü. [Görsel kayıtları](veri/gorseller.json) kaynak kimliklerini, kullanım koşulu bağlantılarını, ölçüleri ve dosya özetlerini içerir. [Atlas kayıtları](araclar/atlaslar/kaynak.json) son altı tablonun model eşleştirmelerini tutar. Kullanım için [OpenAI koşullarını](https://openai.com/policies/terms-of-use/) incele.

Görsel üretimini tekrar çalıştırmak normal kurulumun parçası değildir. Çevrimdışı bakımda Node.js ile `node araclar/gorsel_uret.js venv/Scripts/python.exe` kullanılabilir. İlk 32 WebP ve altı PNG atlası kaynak olarak korunur. Kesintiden sonra aynı komut kayıtlı özetlerden devam eder.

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
