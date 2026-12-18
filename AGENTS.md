# Ne Giysem? çalışma kuralları

## Kapsam ve verimlilik

- Türkçe, kısa ve ölçülebilir sonuçlarla raporla. Küçük görevlerde yalnızca ilgili dosyaları incele.
- Önce Git durumunu kontrol et. Kullanıcının mevcut değişikliklerini koru. Kapsam dışı düzenleme yapma.
- Mevcut sanal ortamı kullan. Gereksiz bağımlılık, tekrarlı analiz ve aynı testin gereksiz tekrarından kaçın.
- İlgili testleri çalıştır. Tam regresyon için etkin ortamda `python -m unittest discover` kullan. Aynı kapsamda başarılı testi yalnızca anlamlı değişiklik veya doğrulama ihtiyacı varsa tekrarla.
- `pilot_kontrol.py` içindeki 2.880 ve 12.000 senaryolu büyük ölçümleri motor değişikliklerine sakla. Karşılaştırmalarda aynı parametreleri ve rastgelelik tohumlarını kullan.
- Gerçek tarayıcı kontrolü yapılamadıysa açıkça belirt. Temsili taslakları ekran görüntüsü olarak sunma.

## Korunacak davranışlar

- Onaylı temel sürüm 1.056 ürün, 221 model, 225 reçete ve Pinterest Studio arayüzünden oluşur. Kapsam açıkça gerektirmiyorsa bunları değiştirme.
- Kalıcı ürün kimliklerini koru. `kombin_sec()` imzasını ve RNG desteğini bozma. Hava uygunluğu, renk, stil ve resmiyet davranışlarını testlerle koru.
- Oturum geçmişini kullanıcılar arasında paylaşma. Hazır kombin ve dolap geçmişlerini ayrı tut. Eski dolap kayıtlarının okunabildiğini doğrula.
- Bilinmeyen ürün bilgisini uydurma. WebP kaynak kayıtlarını ve SVG yedeklerini koru.

## Maliyet, haklar ve gizlilik

- Ücretsiz, yasal ve kullanım hakları doğrulanmış kaynaklar kullan. Ücretli API, zorunlu abonelik veya çalışma zamanında harici yapay zekâ bağımlılığı ekleme.
- Görsellerin kaynağını ve kullanım koşullarını kaydet. Kullanıcı onayı olmadan yeni proje lisansı seçme.
- Anahtar, token, ortam dosyası, kişisel fotoğraf, kullanıcı kaydı, tarayıcı profili ve sanal ortamı Git’e ekleme. Gizli değerleri çıktılarda gösterme.

## Onay ve GitHub

- Her onaylanan aşamanın sonunda README, değişiklik günlüğü ve gerekiyorsa yol haritasını güncelle. Sonraki aşamaya onaysız geçme.
- Kullanıcının güncel talimatları kapsamında onaylı aşamayı GitHub’a aktar. Açık bir commit veya push yasağı varsa işlemi yapma.
- Önce branch, uzak adres, uzak dal ve yetkilendirmeyi doğrula. Yalnızca aşamaya ait dosyaları hazırla. Hazırlanan farkı, hassas veri riskini ve ilgili testleri kontrol et.
- Kontroller geçince açıklayıcı bir commit oluştur ve doğru dala normal push yap. Uzak depo veya yetkilendirme sorunu varsa dur ve bildir. Force push, geçmişi yeniden yazma ve yapay commit oluşturma.
- GitHub’a aktarım ve canlı dağıtım ayrı işlemlerdir. Yayın onayı olmadan Vercel otomatik dağıtımını etkinleştirme veya canlı dağıtım yapma.
