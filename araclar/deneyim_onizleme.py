"""Yerel senaryoları çalışan motorla yeniden üret."""
import sys
from html import escape
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import deneyim
import katalog as k
from app import AMACLAR, PROFILLER


def uret():
    html = ["""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · Gün içinde</title><style>
body{font:16px/1.5 system-ui;max-width:1320px;width:94%;margin:4vw auto;color:#181818}
h1{font-size:clamp(32px,5vw,68px);letter-spacing:-.06em;margin:0}h2{margin:3rem 0 0;border-top:1px solid #aaa;padding-top:1rem}
h3,p{margin:6px 0}section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:18px}
article{background:#f4f4f5;border-radius:20px;padding:16px}div{display:grid;grid-template-columns:1fr 1fr}
img{width:100%;height:180px;object-fit:contain}aside{display:flex}aside img{height:74px}
small{color:#555}article p{font-size:15px}a{color:inherit}summary{cursor:pointer}
@media(max-width:760px){section{grid-template-columns:1fr}}
@media(prefers-color-scheme:dark){body{background:#151515;color:white}article{background:#272727}small{color:#ddd}div,aside{background:#ddd}}
</style><h1>Gün içinde ne giysem?</h1>
<p>Örnek hava tahminleriyle 18 gerçek motor çıktısı. Her satırda üç koleksiyon için aynı tohum kullanıldı.</p>"""]
    senaryolar = [
        ("Normal hava", "gunluk", "smart_casual", (17, 20, 16), (5, 10, 5)),
        ("Serin sabah", "gunluk", "streetwear", (8, 16, 11), (0, 5, 0)),
        ("Akşam serinliği", "date", "vintage", (26, 29, 13), (0, 0, 5)),
        ("Öğleden sonra yağış", "is", "minimalist", (14, 17, 13), (10, 80, 20)),
        ("Soğukta resmî giyim", "resmi", "old_money", (-4, 1, -3), (70, 50, 30)),
        ("Ilık havada resmî giyim", "resmi", "elegant", (18, 21, 17), (5, 5, 0))]
    for i, (ad, amac, stil, ts, ys) in enumerate(senaryolar):
        saat = ["08:00", "14:00", "19:00"]
        veri = dict(time=["2026-12-17T"+s for s in saat],
                    apparent_temperature=list(ts), precipitation_probability=list(ys))
        _, _, notlar, yon = deneyim.saatleri_oku(veri, dict(time=veri["time"][0], apparent_temperature=ts[0]))
        html.append(f'<h2>{ad} · {PROFILLER[stil]} · {dict(AMACLAR)[amac]}</h2>')
        html.append(" &nbsp; / &nbsp; ".join(f"{s} · {t} °C · %{y}" for s,t,y in zip(saat,ts,ys)))
        html.append('<p>'+' '.join(notlar)+'</p><section>')
        for grup, isim in [('kadin','Kadın'),('erkek','Erkek'),('notr','Nötr')]:
            c = k.gecmisle_sec(ts[0], amac, grup, max(ys), (), Random(9100+i), profil=stil, katman=yon)
            assert all(k.koleksiyona_uygun(p, grup) for p in c)
            assert not any(k._hava_degerlendir(c, ts[0], max(ys))[1:])
            html.append(f'<article><h3>{isim}</h3>')
            for tag, aks in [('div',False),('aside',True)]:
                html.append(f'<{tag}>')
                for p in c:
                    if (p["kategori"] == "aksesuar") != aks:
                        continue
                    url = "../public" + p["webp"].split("?")[0]
                    assert (ROOT / "onizleme" / url).is_file()
                    html.append(f'<a href="{url}"><img loading="lazy" src="{url}" alt="{escape(p["ad"])}"></a>')
                html.append(f'</{tag}>')
            html.append('<h3>Neden bu kombin?</h3><p>'+escape(deneyim.aciklama(c,ts[0],max(ys),yon))+'</p>')
            html.append('<details><summary>Ürünler</summary>'+ '<br>'.join(
                escape(p["ad"])+' · '+str(p["id"]) for p in c)+'</details></article>')
        html.append('</section>')
    (ROOT/"onizleme/deneyim-91.html").write_text("\n".join(html)+"</html>", encoding="utf8")


if __name__ == "__main__":
    uret()
