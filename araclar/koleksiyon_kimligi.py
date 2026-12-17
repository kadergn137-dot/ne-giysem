"""Aynı koşullarda ilk sonuçları yerel HTML olarak kaydet."""
from html import escape
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import katalog as k
from app import PROFILLER, AMACLAR


def kart(grup, ad, stil, amac, t, yagis, seed):
    iz = {}
    kombin = k.gecmisle_sec(t, amac, grup, yagis, (), Random(seed), profil=stil, iz=iz)
    assert all(p["cinsiyet"] in ("hepsi", grup) for p in kombin)
    assert not any(k._hava_degerlendir(kombin, t, yagis)[1:])
    kod = iz["recete"] or "Filtreli seçim"
    if any(amac not in p["amac"] for p in kombin if p["kategori"] != "aksesuar"):
        kod += " · En yakın amaç"
    adet = sum(p["cinsiyet"] != "hepsi" for p in kombin if p["kategori"] != "aksesuar")
    kutular = []
    for p in kombin:
        url = "../public" + p["webp"].split("?")[0]
        assert (ROOT / "onizleme" / url).is_file()
        isim = escape(p["ad"])
        kutular.append(f'<a href="{url}" class="{p["kategori"]}" title="{isim}">'
                       f'<img loading="lazy" alt="{isim}" src="{url}"></a>')
    ana = sum(p["kategori"] != "aksesuar" for p in kombin)
    liste = "".join(f'<li>{escape(p["ad"])} · {p["model_id"]} / {p["id"]}</li>' for p in kombin)
    return (f'<article><h3>{ad}</h3><small>{kod}</small><br><small>{adet} özel · {ana-adet} ortak ana parça</small>'
            f'<div class="urunler">{"".join(kutular[:ana])}</div>'
            f'<div class="ek">{"".join(kutular[ana:])}</div>'
            f'<details><summary>{len(kombin)} parça</summary><ul>{liste}</ul></details></article>')


def uret():
    html = ["""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · Koleksiyon karşılaştırması</title>
<style>
body{margin:4vw auto;width:93%;max-width:1350px;font:16px/1.5 system-ui;color:#191919}
h1{font-size:clamp(28px,5vw,64px);letter-spacing:-.055em;margin-bottom:0}
nav{display:flex;flex-wrap:wrap;gap:6px}nav a{background:black;color:white;border-radius:24px;padding:10px 16px;text-decoration:none}
h2{border-top:1px solid #aaa;padding-top:22px;margin:48px 0 4px}
section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:18px}
article{border-radius:18px;background:#f4f4f4;padding:16px}h3{margin:0}
.urunler{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));margin:16px 0}
.urunler a:last-child:nth-child(3){grid-column:1/3;width:64%;margin:auto}
img{width:100%;display:block;height:100%;object-fit:contain}
.urunler img{height:clamp(130px,15vw,224px)}
.ek{display:flex;justify-content:center}.ek a{max-width:24%;height:76px}
summary{cursor:pointer;padding:10px 0}small,details{font-size:14px;color:#494949}
@media(max-width:760px){section{grid-template-columns:1fr}.urunler img{height:180px}}
</style><h1>Koleksiyon kimliği · 72 kombin</h1>
<p>Her satır aynı koşullar ve aynı tohumla alınan ilk sonuçları gösterir. Ürün görseline dokunarak büyütebilirsin.</p>"""]
    html.append("<nav>" + "".join(f'<a href="#{s}">{ad}</a>' for s, ad in PROFILLER.items()) + '<a href="#tasarim">Sınıflandırma</a></nav>')
    for j, (s, ad) in enumerate(PROFILLER.items()):
        html.append(f'<div id="{s}">')
        for i, (a, t, y) in enumerate([("gunluk", -6, 80), ("is", 14, 0),
                                        ("resmi", 21, 60), ("gunluk", 27, 0) if s == "streetwear" else ("date", 32, 0)]):
            seed = 90500 + 4*j + i
            html.append(f'<h2>{ad} · {dict(AMACLAR)[a]}</h2>Hissedilen {t} °C · Yağış %{y} · Tohum {seed}<section>')
            for g, etiket in [("kadin", "Kadın"), ("erkek", "Erkek"), ("notr", "Nötr")]:
                html.append(kart(g, etiket, s, a, t, y, seed))
            html.append("</section>")
        html.append("</div>")
    html.append('<h2 id="tasarim">Yeniden sınıflandırılan kalıplar</h2>'
                '<p>Solda önceki koleksiyon, sağda güncel koleksiyon yazıyor. Görseller değişmedi.</p><section>')
    etiketler = {"kadin": "Kadın", "erkek": "Erkek", "hepsi": "Unisex"}
    for no in (62, 88, 94, 82, 65, 105, 8, 18, 61):
        p = next(x for x in k.KATALOG if x["model_id"] == f"M-{no:04}")
        eski = "Unisex" if no == 62 else "Erkek"
        url = "../public" + p["webp"].split("?")[0]
        html.append(f'<article><small>{p["model_id"]} · {eski} → {etiketler[p["cinsiyet"]]}</small>'
                    f'<h3>{escape(p["parca"])}</h3><img style="height:240px" loading="lazy" '
                    f'src="{url}" alt="{escape(p["ad"])}"><p>{escape(p["kesim"])}</p></article>')
    html.append("</section></html>")
    (ROOT / "onizleme/koleksiyon-kimligi.html").write_text("\n".join(html), encoding="utf8")


if __name__ == "__main__":
    uret()
