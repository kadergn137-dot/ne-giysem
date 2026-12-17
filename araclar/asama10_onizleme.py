"""Proje kökünde python -m araclar.asama10_onizleme ile üret."""
import random
from pathlib import Path
from html import escape

import app
import dna
import katalog as k


def resim(p):
    yol = 'public' + p['webp'].split('?')[0]
    assert Path(yol).is_file()
    return f'<img loading="lazy" src="../{yol}" alt="{escape(p["ad"])}">'


def pano(c, baslik, bilgi):
    renkler = dict.fromkeys(p["renk"] for p in c)
    palet = ''.join(f'<span><i style="background:{k.RENK[r]}"></i>{r}</span>' for r in renkler)
    return (f'<article><strong>{baslik}</strong><small>{bilgi}</small>'
            f'<div class="look">{"".join(map(resim, c))}</div>{palet}</article>')


def uret():
    sec = "01011001"
    profil = dna.profil(sec)
    sorular = ""
    for i, (soru, *ikili) in enumerate(dna.SORULAR):
        secenek = ""
        for j, (uid, *_) in enumerate(ikili):
            p = k.URUNLER[uid]
            secenek += f'<div class="opt{int(sec[i]) == j}">{resim(p)}{p["ad"]}</div>'
        sorular += f'<details {"open" if not i else ""}><summary>{i+1} / 8 · {soru}</summary><div class="look">{secenek}</div></details>'
    oran = "".join(f'<p>{app.PROFILLER[s]} · %{n}<progress max="45" value="{n}"></progress></p>'
                   for s,n in sorted(profil.items(), key=lambda x:-x[1]))
    kartlar = []
    for i, (t, y) in enumerate([(14, 15), (30, 5), (16, 85), (2, 10)]):
        for j, (g, etiket) in enumerate([("kadin", "Kadın"), ("erkek", "Erkek"), ("notr", "Nötr")]):
            iz = {}
            c = k.gecmisle_sec(t, "gunluk", g, y, (), random.Random(100+i*3+j),
                               sinyal={"dna": profil}, iz=iz)
            stil = iz["recete"].rsplit("-", 1)[0].replace("_", " ").title()
            kartlar.append(pano(c, etiket+" · "+stil, f"Günlük · {t} °C · Yağış %{y}"))
    html = """<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · Style DNA</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:4vw;max-width:1380px;font:16px/1.5 system-ui;background:#f3f4f6;color:#16171a}
h1{font-size:clamp(32px,5vw,64px);letter-spacing:-.06em;margin:0}h2{letter-spacing:-.04em}
article,section{padding:20px;border-radius:24px;background:white;break-inside:avoid;margin-bottom:18px}
.look,.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.look{margin:14px 0;text-align:center;font-size:14px;background:#f8f8fa;border-radius:18px;padding:10px}
.look div{padding:8px;border-radius:14px}.optTrue{outline:2px solid #171718}
img{display:block;width:100%;height:170px;object-fit:contain}
.look>img:last-child:nth-child(odd){grid-column:span 2;height:110px}
.grid{columns:3 300px;column-gap:18px}small,progress{display:block;width:100%;accent-color:black}
summary{padding:10px 0;cursor:pointer}span{display:inline-flex;align-items:center;gap:5px;margin-right:9px;font-size:13px}
i{border-radius:50%;width:17px;height:17px;border:1px solid #0002}
.phone{max-width:360px;border:7px solid;border-radius:34px;padding:10px}header{font-weight:bold}
@media(max-width:740px){.pair{grid-template-columns:1fr}img{height:140px}}
</style>
<header>ne giysem? · 10 / Kalite önizlemesi</header><h1>Style DNA</h1>
<p>Örnek seçimler çerçeveli. Diğer soruları başlıklarından açabilirsin.</p>"""
    html += f"""<div class="pair"><section>{sorular}</section><section><h2>Stil profilin</h2>
{oran}{dna.yorum(profil)}</section></div><h2>Keşfet · Sana göre</h2>
<p>Aynı profil, 12 gerçek motor çıktısı. Hava değerleri örnek senaryolardır.</p>
<div class="grid">{''.join(kartlar)}</div><div class="pair"><div><h2>Mobil yerleşim örneği</h2>
<div class="phone">{kartlar[0]}</div></div><section><h2>PWA</h2>
<img src="../static/icon-192.png" alt="Ne Giysem?">
<p>Manifest ve çevrimdışı sayfa hazır. Canlı hava için internet gerekir.</p>
<p>Bu yerel önizleme kurulum yapmaz. Kurulum ve çevrimdışı geçiş uygulamada HTTPS veya localhost üzerinden denenmelidir.</p>
</section></div></html>"""
    Path("onizleme/asama-10.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    uret()
