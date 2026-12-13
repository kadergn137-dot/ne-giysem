"""Ne Giysem? - hazır kıyafet kataloğu (SVG ikonlar + otomatik kombin).
Önizleme için:  python katalog.py   ->  onizleme.html oluşur, tarayıcıda aç.
"""
import random


# ---------- küçük yardımcılar ----------
def koyu(h, f=0.72):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def svg(ic):
    return ('<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" '
            'aria-hidden="true">%s</svg>' % ic)


def p(d, dolgu, w=2):
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" '
            'stroke-linejoin="round"/>' % (d, dolgu, koyu(dolgu), w))


def cz(d, renk, w=2, ek=""):
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s" '
            'stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, renk, w, ek))


def e(tag, dolgu, w=2, **a):
    oz = " ".join('%s="%s"' % (k, v) for k, v in a.items())
    return '<%s %s fill="%s" stroke="%s" stroke-width="%s"/>' % (tag, oz, dolgu, koyu(dolgu), w)


def dugmeler(k, xs, ys, r=2.2):
    return "".join(e("circle", k, cx=x, cy=y, r=r) for x in xs for y in ys)


# ---------- üst giyim silüeti ----------
def govde(h, kol, w=30):
    r = 100 - w
    return ("M40 14 L%d 20 L%d %d L%d %d L%d 38 L%d %d L%d %d L%d 38 L%d %d L%d %d L%d 20 L60 14 Q50 22 40 14 Z"
            % (w, w - 20, kol, w - 8, kol + 4, w, w, h, r, h, r, r + 8, kol + 4, r + 20, kol, r))


def ust(renk, h=66, kol=62, w=30, ek=""):
    return svg(p(govde(h, kol, w), renk) + ek)


def kaban(r):
    k = koyu(r)
    return ust(r, 76, ek=cz("M50 24 L50 76", k) + p("M40 14 L50 42 L33 28 Z", k)
               + p("M60 14 L50 42 L67 28 Z", k) + dugmeler(k, (43, 57), (52, 64)))


def sisme(r, kalin):
    k, w, h = koyu(r, 0.8), (25 if kalin else 30), (72 if kalin else 66)
    ys = (32, 44, 56, 68) if kalin else (34, 48, 62)
    seg = "".join(cz("M%d %d L%d %d" % (w, y, 100 - w, y), k, 3 if kalin else 1.6) for y in ys)
    return ust(r, h, w=w, ek=seg + cz("M50 20 L50 %d" % h, k)
               + e("rect", k, x=39, y=9, width=22, height=10, rx=4))


def uzun(r, tren=False):
    k = koyu(r)
    ek = (cz("M50 24 L50 92", k) + p("M40 14 L50 44 L33 28 Z", k) + p("M60 14 L50 44 L67 28 Z", k)
          + e("rect", k, x=30, y=52, width=40, height=6, rx=2)
          + e("rect", "#d8c48a", x=47, y=51, width=6, height=8, rx=1.5))
    if tren:
        ek += dugmeler(k, (44, 56), (66, 78))
    return ust(r, 92, 66, ek=ek)


def deri(r):
    k = koyu(r)
    return ust(r, 62, ek=cz("M46 22 L58 62", "#d9d9d9", 2.5) + p("M40 14 L48 34 L34 26 Z", k)
               + p("M60 14 L52 30 L66 26 Z", k) + cz("M34 50 L43 50", "#d9d9d9") + cz("M57 50 L66 50", "#d9d9d9"))


def blazer(r):
    k = koyu(r)
    return ust(r, 68, ek=p("M40 14 L50 46 L32 30 Z", k) + p("M60 14 L50 46 L68 30 Z", k)
               + cz("M50 46 L50 68", k) + dugmeler(k, (50,), (56,), 2.4))


def hirka(r):
    k = koyu(r)
    return ust(r, 70, ek=cz("M42 14 L50 42 L58 14", k, 2.5) + cz("M50 42 L50 70", k)
               + dugmeler(k, (50,), (50, 58, 66), 2) + cz("M30 66 L70 66", k, 3))


def ruzgarlik(r):
    k = koyu(r)
    return ust(r, 68, ek=p("M37 17 Q50 -2 63 17 Q50 30 37 17 Z", k) + cz("M50 26 L50 68", "#eee", 2)
               + cz("M36 54 L44 54", k) + cz("M56 54 L64 54", k))


# ---------- üstler ----------
def kazak(r, bogaz=False):
    k = koyu(r)
    yaka = e("rect", k, x=39, y=7, width=22, height=12, rx=5) if bogaz else cz("M40 14 Q50 28 60 14", k, 2.5)
    pon = "".join(cz("M%d 36 L%d 56" % (x, x), k, 1.5) for x in (44, 50, 56))
    return ust(r, 68, ek=yaka + pon + cz("M30 64 L70 64", k, 3)
               + cz("M11 57 L23 61", k, 3) + cz("M89 57 L77 61", k, 3))


def hoodie(r):
    k = koyu(r)
    return ust(r, 70, ek=p("M37 17 Q50 -2 63 17 Q50 30 37 17 Z", k) + cz("M45 26 L44 40", "#eee", 1.8)
               + cz("M55 26 L56 40", "#eee", 1.8) + p("M36 54 L64 54 L67 66 L33 66 Z", r) + cz("M30 66 L70 66", k, 3))


def tisort(r):
    return ust(r, 66, 30, ek=cz("M40 14 Q50 26 60 14", koyu(r), 2.5))


def uzunkol(r):
    return ust(r, 68, 62, ek=cz("M40 14 Q50 26 60 14", koyu(r), 2.5))


def gomlek(r):
    k = koyu(r)
    return ust(r, 72, ek=p("M40 14 L50 28 L42 34 L34 20 Z", "#f4f4f4") + p("M60 14 L50 28 L58 34 L66 20 Z", "#f4f4f4")
               + cz("M50 28 L50 72", k, 1.5) + dugmeler(k, (50,), (40, 52, 64), 1.6))


def bluz(r):
    k = koyu(r)
    return ust(r, 62, 46, w=31, ek=p("M50 22 L38 15 L38 29 Z", k) + p("M50 22 L62 15 L62 29 Z", k)
               + e("circle", k, cx=50, cy=22, r=3))


def elbise(r):
    k = koyu(r)
    return svg(p("M40 10 L45 14 Q50 24 55 14 L60 10 L65 34 L80 92 L20 92 L35 34 Z", r) + cz("M35 44 L65 44", k, 3)
               + cz("M40 56 L36 90", k, 1.2) + cz("M50 56 L50 90", k, 1.2) + cz("M60 56 L64 90", k, 1.2))


# ---------- alt giyim ----------
def pantolon(r, stil="duz"):
    k = koyu(r, 0.8)
    ek = cz("M32 17 L68 17", k, 2.5)
    if stil == "kot":
        dikis = 'stroke-dasharray="3 2"'
        ek += cz("M34 18 Q38 32 46 28", "#e9d9a4", 1.4, dikis) + cz("M66 18 Q62 32 54 28", "#e9d9a4", 1.4, dikis)
    elif stil in ("kumas", "kalin"):
        ek += cz("M39 24 L36 88", k, 1.2) + cz("M61 24 L64 88", k, 1.2)
    if stil in ("jogger", "kalin"):
        ek += e("rect", k, x=26, y=84, width=20, height=7, rx=2) + e("rect", k, x=54, y=84, width=20, height=7, rx=2)
    return svg(p("M32 10 L68 10 L74 90 L54 90 L50 36 L46 90 L26 90 Z", r) + ek)


def sort(r):
    return svg(p("M32 14 L68 14 L76 58 L54 58 L50 38 L46 58 L24 58 Z", r) + cz("M32 21 L68 21", koyu(r), 2.5))


def etek(r):
    k = koyu(r)
    return svg(p("M36 14 L64 14 L84 76 L16 76 Z", r) + cz("M36 21 L64 21", k, 2.5)
               + "".join(cz("M%d 24 L%d 74" % (x, x + (x - 50) * 0.5), k, 1.2) for x in (40, 46, 54, 60)))


# ---------- ayakkabılar (yandan, sağa bakar) ----------
def spor(r):
    return svg(p("M12 68 L14 42 Q30 44 38 36 Q48 52 66 54 Q86 56 90 68 Z", r)
               + cz("M20 58 Q34 54 46 62", "#f4f4f4", 3) + cz("M42 44 L49 41", "#fff") + cz("M47 49 L54 46", "#fff")
               + cz("M53 53 L60 50", "#fff") + e("rect", "#f4f4f4", x=10, y=66, width=82, height=11, rx=5.5))


def klasik(r):
    k = koyu(r)
    return svg(p("M14 66 L16 38 L34 38 Q42 54 66 56 Q88 58 92 66 Z", r) + cz("M40 44 L47 46", k) + cz("M46 49 L53 51", k)
               + cz("M52 53 L59 54", k) + e("rect", "#2b2b2e", x=12, y=66, width=82, height=7, rx=3)
               + e("rect", "#2b2b2e", x=12, y=73, width=20, height=5, rx=2))


def bot(r, kurk=False):
    k = koyu(r)
    ust_ = e("rect", "#f1ece2", x=17, y=8, width=32, height=13, rx=6) if kurk else cz("M20 24 L46 24", k)
    return svg(p("M20 14 L46 14 L48 46 Q74 48 92 64 L92 74 L18 74 Z", r) + ust_
               + e("rect", "#2b2b2e", x=16, y=72, width=78, height=9, rx=3))


def topuklu(r):
    return svg(p("M16 34 L28 34 Q36 54 58 60 Q84 64 90 72 Q88 78 80 76 L36 68 L30 92 L24 92 L22 66 Z", r))


def babet(r):
    k = koyu(r)
    return svg(p("M14 58 Q30 52 44 56 Q70 58 88 66 L88 74 L14 74 Z", r) + e("circle", k, cx=40, cy=58, r=4)
               + cz("M16 71 L86 71", k, 1.5))


def sandalet(r):
    return svg(p("M12 68 Q50 72 90 66 L90 74 Q50 80 12 76 Z", koyu(r)) + cz("M32 68 Q44 46 56 68", r, 6)
               + cz("M62 68 Q70 52 80 66", r, 6))


# ---------- aksesuarlar ----------
def atki(r):
    k = koyu(r)
    return svg(p("M22 28 Q50 50 78 28 L82 42 Q50 68 18 42 Z", r) + p("M54 52 L72 92 L56 92 L46 58 Z", r)
               + cz("M57 66 L66 62", k) + cz("M61 78 L69 74", k) + cz("M64 88 L70 85", k))


def bere(r):
    k = koyu(r, 0.85)
    return svg(p("M20 60 Q18 20 50 20 Q82 20 80 60 Z", r) + e("rect", k, x=16, y=56, width=68, height=16, rx=7)
               + "".join(cz("M%d 58 L%d 70" % (x, x), r, 1.4) for x in range(26, 78, 8)) + e("circle", "#f4f4f4", cx=50, cy=16, r=7))


def eldiven(r):
    return svg(e("ellipse", r, cx=26, cy=56, rx=8, ry=13, transform="rotate(-25 26 56)")
               + e("rect", r, x=30, y=30, width=36, height=52, rx=15) + e("rect", koyu(r), x=32, y=78, width=32, height=13, rx=3))


def semsiye(r):
    return svg(p("M8 52 Q50 -8 92 52 Q81 44 70 52 Q59 44 50 52 Q41 44 30 52 Q19 44 8 52 Z", r)
               + cz("M50 52 L50 82 Q50 92 41 90", "#444", 3))


def gozluk(r):
    return svg(e("rect", r, x=10, y=38, width=34, height=24, rx=10) + e("rect", r, x=56, y=38, width=34, height=24, rx=10)
               + cz("M44 46 Q50 41 56 46", "#333", 3) + cz("M10 44 L2 40", "#333", 3) + cz("M90 44 L98 40", "#333", 3)
               + cz("M17 46 L23 44", "#fff", 1.6) + cz("M63 46 L69 44", "#fff", 1.6))


def sapka(r):
    return svg(e("ellipse", r, cx=50, cy=64, rx=44, ry=11) + p("M28 62 Q28 28 50 28 Q72 28 72 62 Z", r)
               + e("rect", koyu(r, 0.6), x=29, y=50, width=42, height=8))


# ---------- katalog tablosu ----------
RENK = {"Siyah": "#2b2b2e", "Beyaz": "#f4f4f4", "Gri": "#8d949c", "Lacivert": "#233a66", "Mavi": "#3f7fd0",
        "Kırmızı": "#c8322f", "Bordo": "#7a1f33", "Pembe": "#e8a5b8", "Yeşil": "#3f7a52", "Haki": "#7b8456",
        "Hardal": "#d9a21c", "Kahverengi": "#7a4e2d", "Bej": "#d6c0a0", "Krem": "#efe4cf", "Camel": "#b98a52",
        "Turuncu": "#e2782b", "Sarı": "#f2c230", "Mor": "#7a56b3", "Turkuaz": "#2aa7a7"}

# (parça, kategori, hava bantları, amaçlar, cinsiyet, çizici, renkler)
T = [
    ("kaban", "dis", "soguk serin", "gunluk is resmi date", "hepsi", kaban, "Kırmızı Lacivert Camel Yeşil Bordo Pembe"),
    ("kalın şişme mont", "dis", "soguk", "gunluk", "hepsi", lambda r: sisme(r, True), "Siyah Bordo Haki Mavi Hardal"),
    ("ince şişme mont", "dis", "serin ilik", "gunluk", "hepsi", lambda r: sisme(r, False), "Siyah Gri Pembe Mavi Lacivert"),
    ("uzun mont", "dis", "soguk serin", "gunluk is resmi date", "hepsi", uzun, "Siyah Gri Lacivert Camel Bordo"),
    ("trençkot", "dis", "serin ilik", "gunluk is resmi date", "hepsi", lambda r: uzun(r, True), "Bej Haki Siyah"),
    ("deri ceket", "dis", "serin ilik", "gunluk date", "hepsi", deri, "Siyah Kahverengi Bordo"),
    ("blazer ceket", "dis", "serin ilik", "is resmi date", "hepsi", blazer, "Lacivert Siyah Gri Bej"),
    ("hırka", "dis", "serin ilik", "gunluk is", "hepsi", hirka, "Krem Gri Bordo Yeşil Pembe"),
    ("rüzgarlık", "dis", "serin ilik", "gunluk", "hepsi", ruzgarlik, "Turkuaz Mavi Turuncu Siyah"),
    ("kazak", "ust", "soguk serin", "gunluk is date", "hepsi", kazak, "Krem Bordo Lacivert Hardal Gri Yeşil"),
    ("balıkçı yaka kazak", "ust", "soguk serin", "gunluk is resmi date", "hepsi", lambda r: kazak(r, True), "Siyah Krem Bordo Camel"),
    ("kapüşonlu sweatshirt", "ust", "serin ilik", "gunluk", "hepsi", hoodie, "Gri Siyah Mor Mavi"),
    ("uzun kollu tişört", "ust", "serin ilik", "gunluk", "hepsi", uzunkol, "Beyaz Mavi Siyah Kırmızı"),
    ("tişört", "ust", "ilik sicak", "gunluk", "hepsi", tisort, "Beyaz Siyah Kırmızı Mavi Sarı Pembe Turuncu"),
    ("gömlek", "ust", "serin ilik sicak", "gunluk is resmi date", "hepsi", gomlek, "Beyaz Mavi Siyah Pembe"),
    ("bluz", "ust", "serin ilik sicak", "is resmi date", "kadin", bluz, "Krem Pembe Bordo Lacivert"),
    ("elbise", "ust", "serin ilik sicak", "gunluk resmi date", "kadin", elbise, "Siyah Kırmızı Lacivert Yeşil Mor"),
    ("kalın pantolon", "alt", "soguk serin", "gunluk", "hepsi", lambda r: pantolon(r, "kalin"), "Haki Gri Siyah Lacivert"),
    ("kot pantolon", "alt", "serin ilik", "gunluk date", "hepsi", lambda r: pantolon(r, "kot"), "Mavi Lacivert Siyah"),
    ("kumaş pantolon", "alt", "soguk serin ilik sicak", "is resmi date", "hepsi", lambda r: pantolon(r, "kumas"), "Siyah Lacivert Gri Bej"),
    ("rahat pantolon", "alt", "serin ilik", "gunluk", "hepsi", lambda r: pantolon(r, "jogger"), "Gri Siyah Haki"),
    ("ince pantolon", "alt", "ilik sicak", "gunluk is date", "hepsi", pantolon, "Bej Krem Beyaz"),
    ("şort", "alt", "sicak", "gunluk", "hepsi", sort, "Bej Mavi Haki Siyah"),
    ("etek", "alt", "serin ilik sicak", "gunluk is resmi date", "kadin", etek, "Siyah Lacivert Kırmızı Pembe"),
    ("spor ayakkabı", "ayakkabi", "serin ilik sicak", "gunluk", "hepsi", spor, "Beyaz Siyah Kırmızı Mavi Pembe"),
    ("klasik ayakkabı", "ayakkabi", "soguk serin ilik sicak", "is resmi date", "hepsi", klasik, "Siyah Kahverengi"),
    ("bot", "ayakkabi", "soguk serin", "gunluk date", "hepsi", bot, "Siyah Kahverengi Camel"),
    ("kürklü kar botu", "ayakkabi", "soguk", "gunluk", "hepsi", lambda r: bot(r, True), "Gri Kahverengi Siyah"),
    ("yağmur botu", "ayakkabi", "serin ilik", "gunluk", "hepsi", bot, "Sarı Kırmızı Mavi"),
    ("topuklu ayakkabı", "ayakkabi", "serin ilik sicak", "is resmi date", "kadin", topuklu, "Siyah Kırmızı Bej Lacivert"),
    ("babet", "ayakkabi", "serin ilik sicak", "gunluk is resmi date", "kadin", babet, "Siyah Pembe Bej Kırmızı"),
    ("sandalet", "ayakkabi", "sicak", "gunluk date", "hepsi", sandalet, "Kahverengi Beyaz Bej"),
    ("atkı", "aksesuar", "soguk serin", "gunluk is date", "hepsi", atki, "Kırmızı Gri Lacivert Bordo Hardal"),
    ("bere", "aksesuar", "soguk", "gunluk", "hepsi", bere, "Siyah Bordo Mavi Gri Pembe"),
    ("eldiven", "aksesuar", "soguk", "gunluk is", "hepsi", eldiven, "Siyah Gri Kırmızı"),
    ("güneş gözlüğü", "aksesuar", "ilik sicak", "gunluk date", "hepsi", gozluk, "Siyah Kahverengi"),
    ("hasır şapka", "aksesuar", "sicak", "gunluk", "hepsi", sapka, "Bej Krem"),
    ("şemsiye", "aksesuar", "soguk serin ilik sicak", "gunluk is resmi date", "hepsi", semsiye, "Siyah Kırmızı Mavi Lacivert"),
]

KATALOG = []
for parca, kat, hava, amac, cins, cizici, renkler in T:
    for renk in renkler.split():
        KATALOG.append({"id": len(KATALOG), "ad": renk + " " + parca, "parca": parca, "renk": renk,
                        "kategori": kat, "hava": hava.split(), "amac": amac.split(),
                        "cinsiyet": cins, "svg": cizici(RENK[renk])})


# ---------- otomatik kombin ----------
def hava_bandi(hissedilen):
    if hissedilen < 10:
        return "soguk"
    if hissedilen < 16:
        return "serin"
    if hissedilen < 24:
        return "ilik"
    return "sicak"


def kombin_sec(hissedilen, amac="gunluk", cinsiyet="notr", yagmur=0, rng=random):
    """Katalogdan rastgele bir kombin kurar; parça sözlüklerinin listesini döndürür."""
    bant = hava_bandi(hissedilen)

    def adaylar(kat, amac_sart=True):
        return [k for k in KATALOG if k["kategori"] == kat and bant in k["hava"]
                and (k["cinsiyet"] in ("hepsi", cinsiyet)) and (not amac_sart or amac in k["amac"])
                and k["parca"] != "şemsiye" and (k["parca"] != "yağmur botu" or yagmur >= 50)]

    secim = []
    for kat in ("dis", "ust", "alt", "ayakkabi"):
        if kat == "alt" and secim and any(k["parca"] == "elbise" for k in secim):
            continue
        liste = adaylar(kat) or adaylar(kat, False)
        if kat == "ayakkabi" and yagmur >= 50:
            yagmurlu = [k for k in liste if k["parca"] == "yağmur botu"]
            liste = yagmurlu or liste
        if liste:
            secim.append(rng.choice(liste))
    if yagmur >= 50:
        secim.append(rng.choice([k for k in KATALOG if k["parca"] == "şemsiye"]))
    aks = adaylar("aksesuar")
    turler = sorted({k["parca"] for k in aks})
    for tur in rng.sample(turler, min(3 if bant == "soguk" else 2, len(turler))):
        secim.append(rng.choice([k for k in aks if k["parca"] == tur]))
    return secim


# ---------- önizleme sayfası ----------
if __name__ == "__main__":
    adlar = {"dis": "Dış giyim", "ust": "Üst", "alt": "Alt", "ayakkabi": "Ayakkabı", "aksesuar": "Aksesuar"}
    html = ['<!doctype html><html lang="tr"><meta charset="utf-8"><title>Katalog önizleme</title>'
            '<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#eef2f6;color:#223}'
            'h2{margin:28px 0 10px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:10px}'
            'figure{margin:0;background:#fff;border-radius:12px;padding:10px;text-align:center}'
            'svg{width:84px;height:84px}figcaption{font-size:12px;margin-top:4px}</style>'
            '<h1>Ne Giysem? - %d parça</h1>' % len(KATALOG)]
    for kat, baslik in adlar.items():
        html.append("<h2>%s</h2><div class='g'>" % baslik)
        html += ["<figure>%s<figcaption>%s</figcaption></figure>" % (k["svg"], k["ad"])
                 for k in KATALOG if k["kategori"] == kat]
        html.append("</div>")
    with open("onizleme.html", "w", encoding="utf-8") as f:
        f.write("".join(html))
    ornek = kombin_sec(8, "gunluk", "kadin", yagmur=60)
    print(len(KATALOG), "parça. Örnek kombin (8°, günlük, yağmurlu):", ", ".join(k["ad"] for k in ornek))
