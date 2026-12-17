"""Aynı koşullarda üç koleksiyonun ilk sonuçlarını karşılaştır."""
from html import escape
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import katalog
from recete import TARIFLER

TERCIHLER = {"kadin": "Kadın", "erkek": "Erkek", "notr": "Nötr"}
KOSULLAR = (15, 27)


def ornek(stil, derece, tercih, tohum=902):
    iz = {}
    parcalar = katalog.gecmisle_sec(derece, "gunluk", tercih, 0, (), Random(tohum),
                                      profil=stil, ruzgar=0, iz=iz)
    return parcalar, iz["recete"]


def kart(stil, derece, tercih):
    parcalar, kod = ornek(stil, derece, tercih)
    gorseller, satirlar = [], []
    for p in parcalar:
        yol = p["webp"].split("?")[0]
        assert (ROOT / "public" / yol.lstrip("/")).is_file()
        ad = escape(p["ad"])
        gorseller.append(f'<img class="{p["kategori"]}" src="../public{yol}" alt="{ad}" loading="lazy">')
        detay = " · ".join(filter(None, (p.get("kesim"), p.get("malzeme"))))
        satirlar.append(f'<li><i style="background:{katalog.RENK[p["renk"]]}"></i>'
                        f'<div>{ad}<small>{escape(detay)}</small></div></li>')
    katlar = {p["kategori"] for p in parcalar}
    sinif = ("katli " if "dis" in katlar else "") + ("tek" if "alt" not in katlar else "")
    ana = "".join(g for g in gorseller if 'class="aksesuar"' not in g)
    ek = "".join(g for g in gorseller if 'class="aksesuar"' in g)
    return (f'<article><header><b>{TERCIHLER[tercih]}</b><small>{kod or "Serbest seçim"}</small></header>'
            f'<div class="zemin"><div class="pano {sinif}">{ana}</div><div class="ek">{ek}</div></div>'
            f'<ul>{"".join(satirlar)}</ul></article>')


SAYFA = """<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ne Giysem? · Koleksiyon karşılaştırması</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1330px;padding:4vw;color:#17181b;background:white;font:16px/1.4 "Segoe UI",Arial,sans-serif}
h1,h2{letter-spacing:-.055em;line-height:1.1}h1{font-size:clamp(32px,5vw,64px);margin:16px 0}
p,small{color:#51545c}small{display:block;font-size:13px}nav,header,section>div:first-child{display:flex;align-items:center;justify-content:space-between;gap:12px}
nav{position:sticky;top:0;padding:12px 0;background:white;z-index:2;justify-content:start;flex-wrap:wrap}
select{background:#f1f2f4;border:1px solid #ddd;color:inherit;border-radius:24px;padding:10px;font:inherit;max-width:100%}
section{border-top:1px solid #ddd;margin:16px 0 44px}
.grup{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2vw}
article{min-width:0}header{margin:12px 0;flex-wrap:wrap}.zemin{background:#eff0f2;border-radius:21px;padding:7%}
.pano{display:grid;aspect-ratio:1;grid-template-columns:52% 44%;grid-template-rows:40% 22% 30%;gap:4%}
img{object-fit:contain;min-height:0;min-width:0;width:100%;height:100%;filter:drop-shadow(2px 4px 4px #0002)}
.dis,.ust{grid-area:1/1/3/2;transform:rotate(-5deg) scale(.94)}.katli .ust{grid-area:1/2/2/3;transform:rotate(5deg) scale(.95)}
.alt{grid-area:1/2/4/3;transform:rotate(3deg) scale(.95)}.katli .alt{grid-area:2/2/4/3}
.ayakkabi{grid-area:3/1/4/2;transform:rotate(-6deg) scale(.87)}
.tek.katli .ust{grid-area:1/2/4/3}.tek:not(.katli) .ust{grid-area:1/1/4/2}.tek:not(.katli) .ayakkabi{grid-area:2/2/4/3}
.ek{display:flex;justify-content:center;gap:6%}.ek img{width:20%;height:auto;aspect-ratio:1;margin-top:5%}
ul{list-style:none;padding:0}li{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #eee;font-size:14px;font-weight:600}li small{font-weight:400}
i{flex:none;margin-top:4px;width:14px;height:14px;border:1px solid #0003;border-radius:50%}
@media(max-width:720px){.grup{grid-template-columns:1fr}.zemin{max-width:390px;margin:auto}nav{gap:5px}select{font-size:14px}header b{font-size:20px}}
</style></head><body><small>NE GİYSEM? &nbsp; / &nbsp; 9.0.2</small>
<h1>Üç koleksiyon, aynı koşullar.</h1>
<p>Günlük · Hissedilen 15°C ve 27°C · Yağış %0 · Rüzgâr 0 km/sa · Her seçimde aynı tohum (902) ve boş geçmiş. Her grubun ilk üç sonucu gösterilir.</p>
<nav><select id="stil" aria-label="Stil"><option value="">Tüm stiller</option>"""
SON = """<script>
function goster(){
 const stil=document.querySelector('#stil').value, hava=document.querySelector('#hava').value;
 document.querySelectorAll('section').forEach(s=>s.hidden=!!((stil&&s.dataset.stil!==stil)||(hava&&s.dataset.hava!==hava)));
}
document.querySelectorAll('select').forEach(s=>s.onchange=goster);
</script></body></html>"""


def yaz():
    adlar = {s: s.replace("_", " ").title() for s in TARIFLER}
    sayfa = [SAYFA, *(f'<option value="{s}">{ad}</option>' for s, ad in adlar.items()),
             '</select><select id="hava" aria-label="Sıcaklık"><option value="">İki sıcaklık</option>',
             *(f'<option value="{t}">{t}°C</option>' for t in KOSULLAR), '</select></nav>']
    for s, ad in adlar.items():
        for t in KOSULLAR:
            sayfa.append(f'<section data-stil="{s}" data-hava="{t}"><div><h2>{ad}</h2><b>{t}°C</b></div><div class="grup">')
            sayfa.extend(kart(s, t, tercih) for tercih in TERCIHLER)
            sayfa.append('</div></section>')
    hedef = ROOT / "onizleme" / "koleksiyonlar.html"
    hedef.parent.mkdir(exist_ok=True)
    hedef.write_text("\n".join(sayfa + [SON]), encoding="utf8")


if __name__ == "__main__":
    yaz()
