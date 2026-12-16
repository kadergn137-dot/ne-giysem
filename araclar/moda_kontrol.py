"""Yerel stil örnekleri ve puandan bağımsız ölçümler. Proje kökünden çalıştırın."""
from collections import Counter
from html import escape
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import katalog as k

STILLER = ("old_money", "streetwear", "smart_casual", "minimalist", "vintage", "elegant")


def ornek(motor, stil, i, iz=None):
    t = (8, 15, 21, 27)[i % 4]
    cins = ("erkek", "kadin", "notr")[i % 3]
    return t, cins, motor.gecmisle_sec(t, "gunluk", cins, 0, [], Random(i), profil=stil, **({"iz": iz} if iz is not None else {}))


def olc(motor):
    say = Counter()
    for stil in STILLER:
        for i in range(100):
            t, _, c = ornek(motor, stil, i)
            ana = [p for p in c if p["kategori"] != "aksesuar"]
            say[stil] += sum(stil in p["stiller"] for p in ana) >= 2
            say["atki_15_ustu"] += t >= 15 and any(p.get("aksesuar_rolu") == "boyun" for p in c)
            say["aksesuarsiz"] += len(c) == len(ana)
            derece = [p["resmiyet"] for p in ana]
            say["fark_3"] += max(derece) - min(derece) >= 3
    return dict(say)


def yaz():
    html = ["""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · 60 stil örneği</title>
<style>
body{background:#edece6;color:#20372e;margin:4vw auto;max-width:1450px;padding:0 3vw;font:15px system-ui}
h1,h2{font:normal clamp(32px,4vw,58px) Georgia;margin:1em 0 .35em}
nav{display:flex;gap:1em;flex-wrap:wrap}a{color:inherit}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:14px}
article{background:#fffcf7;padding:16px;border-radius:12px}
div{display:grid;grid-template-columns:1fr 1fr;align-items:center;margin:12px 0;gap:4px}
img{width:100%;height:158px;object-fit:contain}img:last-child{height:104px}
aside img{height:60px;width:30%}small{letter-spacing:.07em}p{line-height:1.55}
</style><h1>Ne Giysem? · Reçeteler 8.6</h1>
<p>Günlük · Yağış %0 · Rüzgâr 0 km/sa · Her profil için ilk 10 tohum (0–9). Görseller temsili.</p><nav>"""]
    adlar = {s: s.replace("_", " ").title() for s in STILLER}
    html.extend(f'<a href="#{s}">{ad}</a>' for s, ad in adlar.items())
    html.append("</nav>")
    for s, ad in adlar.items():
        html.append(f'<h2 id="{s}">{ad}</h2><section>')
        for i in range(10):
            iz = {}
            t, cins, c = ornek(k, s, i, iz)
            tarif = iz["recete"] or "Serbest seçim"
            ad = {"kadin":"Kadın", "erkek":"Erkek", "notr":"Nötr"}[cins]
            html.append(f'<article><small>{i+1:02} / {t}°C · {ad} · {tarif}</small>')
            for aksesuar, etiket in ((False, "div"), (True, "aside")):
                html.append(f"<{etiket}>")
                for p in c:
                    if (p["kategori"] == "aksesuar") == aksesuar:
                        yol = "../public" + p["webp"]
                        assert (ROOT / "public" / p["webp"].split("?")[0].lstrip("/")).is_file()
                        html.append(f'<img loading="lazy" src="{yol}" alt="{escape(p["ad"])}">')
                html.append(f"</{etiket}>")
            html.append("<p>" + " · ".join(escape(p["ad"]) for p in c) + "</p></article>")
        html.append("</section>")
    hedef = ROOT / "onizleme" / "moda.html"
    hedef.parent.mkdir(exist_ok=True)
    hedef.write_text("".join(html) + "</html>", encoding="utf8")


if __name__ == "__main__":
    yaz()
    print(olc(k))
