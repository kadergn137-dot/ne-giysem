"""python -m araclar.asama11_onizleme"""
from html import escape
from pathlib import Path
from statistics import median
from time import perf_counter

from app import PROFILLER, AMACLAR
import gardrop as g

ids = [32, 58, 82, 92, 1025, 1632]
ayar = (16, 10, "notr", "gunluk")
u = g.U


def raf(items):
    out = ""
    for i in items:
        p = u[i]
        path = "public" + p["webp"].split("?")[0]
        assert Path(path).is_file()
        ad = escape(p["ad"])
        out += f'<div class="tile11"><img loading="lazy" src="../{path}" alt="{ad}">{ad}</div>'
    return '<div class="raf">' + out + '</div>'


def ozet(r):
    stil = " · ".join(f"{PROFILLER[s]} ({n})" for s,n in r["stiller"].items())
    amac = " · ".join(dict(AMACLAR)[a] for a in r["amaclar"])
    return f'<p><b>{r["sayi"]} kombin</b> / {stil} / {amac}</p>'


def olc(fn):
    sureler = []
    for _ in range(5):
        start = perf_counter()
        r = fn()
        sureler.append((perf_counter()-start)*1000)
    print("ms median/max", round(median(sureler),2), round(max(sureler),2))
    return r


def yaz():
    a = olc(lambda: g.analiz(ids, [], *ayar))
    cap = olc(lambda: g.kapsul(set(ids), set(), *ayar, "", {}, 12))
    b = g.analiz(ids, [58], *ayar)
    gomlek = next(o for o in a["oneriler"] if o["id"] == 1106)
    yeni = g.analiz(ids+[1106], [], *ayar, sadece=True)
    assert yeni["sayi"] - a["sayi"] == gomlek["sayi"]
    print("dolap, gömlek, kapsül", a["sayi"], gomlek["sayi"], len(cap["ids"]), cap["sayi"])
    html = """<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aşama 11 — Dolap Zekâsı</title>
<link rel="stylesheet" href="../static/dolap11.css">
<style>
body{font:16px/1.5 system-ui;background:#f2f3f6;color:#18191b;--soft:#eee;--stage:#f6f7f8;--muted:#ddd;margin:4vw}
section{background:white;border-radius:22px;padding:clamp(12px,3vw,30px);margin:18px auto}
h1{font-size:clamp(32px,6vw,62px);letter-spacing:-.055em;margin:0}h2{letter-spacing:-.04em}
#zeki .raf{border-top:1px solid #eee;padding-top:15px}
.mobile{max-width:350px;border:7px solid #18191b;border-radius:32px;padding:12px;margin:auto}
</style><main id="zeki"><b>ne giysem? / Aşama 11</b><h1>Dolap Zekâsı</h1>
<p>Nötr · Günlük · 16 °C · Yağış %10 · Örnek hava ve gerçek motor çıktıları</p>"""
    html += f'<section><h2>Başlangıç dolabı · 6 aktif parça</h2>{raf(ids)}<h2>Sadece dolabımdan</h2>'
    html += ''.join(raf(c) for c in a["kombinler"])
    html += '<h2>Dolap sağlığı</h2>'+ozet(a)
    html += 'Eşleşmeler · '+ ' / '.join(f'{u[i]["ad"]} × {n}' for i,n in a["kullanim"].items())+'</section>'
    html += '<section><h2>Dolabını Tamamla · İlk 5</h2>'
    for o in a["oneriler"][:5]:
        i = o["id"]
        html += f'<details class="gain11" {"open" if i==1106 else ""}><summary><img alt="" src="../public/urunler/{i}.webp">{u[i]["ad"]} · +{o["sayi"]} kombin</summary>'
        html += ozet(o)+''.join(raf(c) for c in o["ornek"])+'</details>'
    html += '</section><section><h2>Kapsül · 12 parça</h2>'+ozet(cap)+raf(cap["ids"])+'</section>'
    assert not b["sayi"]
    x = b["oneriler"][0]
    html += f'<section><h2>Bugün kullanamıyorum · {u[58]["ad"]}</h2>5 aktif parça · Tam kombin yok. {u[x["id"]]["ad"]} ile açılabilecek örnek{raf(x["ornek"][0])}</section>'
    html += '<section><h2>Mobil yerleşim örneği</h2><div class="mobile"><strong>Sadece dolabımdan</strong>'+raf(a["kombinler"][0])+'</div></section></main></html>'
    Path("onizleme/asama-11.html").write_text(html,encoding="utf8")


if __name__ == "__main__":
    yaz()
