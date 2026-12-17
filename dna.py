"""Görsel tercih testi ve sınırlandırılmış tarayıcı profili."""
from collections import Counter

STILLER = ("old_money", "streetwear", "smart_casual", "minimalist", "vintage", "elegant")
# Her yanıtta birincil eğilim üç, ikincil eğilim bir puan alır.
SORULAR = (
    ("Hangi ayakkabıyı daha sık giyerdin?", (1015, 0, 5), (1025, 3, 2)),
    ("Dış katmanın nasıl olsun?", (1941, 2, 5), (1622, 1, 3)),
    ("Hangi kesimi tercih edersin?", (1075, 1, 4), (1085, 5, 0)),
    ("Bir hafta sonu için hangisi?", (1270, 4, 1), (1055, 0, 2)),
    ("Yakada hangi çizgi?", (46, 3, 5), (1060, 2, 0)),
    ("Serin bir akşamda hangisi?", (1045, 4, 1), (1132, 5, 0)),
    ("Günlük stilinin temeli?", (1240, 0, 2), (1070, 1, 3)),
    ("Son dokunuşun hangisi?", (1445, 4, 2), (1030, 5, 3)),
)
DIL = ("zamansız klasikler", "rahat sokak siluetleri", "gündelik şıklık",
       "sade çizgiler", "retro detaylar", "zarif kesimler")


def profil(cevap, oylar=()):
    if not isinstance(cevap, str) or len(cevap) != len(SORULAR) or set(cevap) - set("01"):
        return {}
    puan = dict.fromkeys(STILLER, 2)
    for sec, soru in zip(cevap, SORULAR):
        _, a, b = soru[1 + int(sec)]
        puan[STILLER[a]] += 3
        puan[STILLER[b]] += 1
    # Bir pano aynı stile en fazla bir oy verir. Etki en çok iki ham puan.
    etki = Counter()
    for oy, parcalar in oylar:
        for s in {s for p in parcalar if p["kategori"] != "aksesuar" for s in p["stiller"]}:
            etki[s] += oy
    for s in puan:
        puan[s] += max(-8, min(8, etki[s])) / 4
    toplam = sum(puan.values())
    oran = {s: 100 * n / toplam for s, n in puan.items()}
    sonuc = {s: int(n) for s, n in oran.items()}
    kalan = 100 - sum(sonuc.values())
    for s in sorted(oran, key=lambda x: oran[x] - sonuc[x], reverse=True)[:kalan]:
        sonuc[s] += 1
    return sonuc


def yorum(yuzde):
    a, b = sorted(yuzde, key=yuzde.get, reverse=True)[:2]
    return (f"Seçimlerinde {DIL[STILLER.index(a)]} öne çıkıyor. "
            f"Bu tarza {DIL[STILLER.index(b)]} da eşlik ediyor.")
