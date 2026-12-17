"""python -m araclar.asama11_revizyon"""
from pathlib import Path
from araclar.asama11_onizleme import ayar, ids, olc, raf, u
from app import AMACLAR, PROFILLER
import gardrop as g


def adlar(o):
    return ' · '.join(PROFILLER[s] for s in o['stiller'])+' / '+' · '.join(dict(AMACLAR)[a] for a in o['amaclar'])


def metin(o):
    return f'+{o["ana"]} yeni ana görünüm · {o["sayi"]} kullanım varyasyonu'


def kart(o, acik=False):
    i = o["id"]
    h = f"""<article class="idea11 {'hero11' if acik else ''}">
    <img src="../public/urunler/{i}.webp" alt="">
    <div><h4>{u[i]['ad']}</h4><strong>{metin(o)}</strong>
    <p>{len(o['stiller'])} stil · {len(o['amaclar'])} amaç</p>
    <p>{adlar(o)}</p></div>
    <details {'open' if acik else ''}><summary>Bu parçayla neler giyebilirim?</summary>"""
    for n, x in enumerate(o["gruplar"],1):
        h += f'<section class="look11"><b>Görünüm {n} · {"Yeni" if x["yeni"] else "Alternatif"}</b><p>{adlar(x)}</p>'
        h += raf(x["ids"][0])
        if x["adet"]>1:
            h += '<details><summary>Diğer kullanım seçenekleri</summary>'
            h += ''.join(raf(c) for c in x["ids"][1:])+'</details>'
        h += '</section>'
    return h+'</details></article>'


def yaz():
    a = olc(lambda:g.analiz(ids,[],*ayar))
    cap = olc(lambda:g.kapsul(set(ids),set(),*ayar,"",{},12))
    o = next(z for z in a["oneriler"] if z["id"]==1106)
    assert o == a["oneriler"][0]
    yeni = g.analiz(ids+[1106],[],*ayar,sadece=True)
    assert yeni["ana"]-a["ana"]==o["ana"]
    assert yeni["sayi"]-a["sayi"]==o["sayi"]
    print(a["ana"],a["sayi"],metin(o),o["cesit"],adlar(o))
    print(cap["ana"],cap["sayi"],cap["ids"],adlar(cap))
    html = """<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dolap Zekâsı · Görünümler</title>
<link rel="stylesheet" href="../static/dolap11.css"><style>
body{background:#f3f4f6;margin:4vw;color:#18191d;font:16px/1.5 system-ui;--panel:white;--soft:#edeff3;--stage:#f7f8fa;--line:#ddd;--muted:#ddd}
main>section{background:white;border-radius:22px;padding:clamp(12px,3vw,32px);margin:20px auto}
h1{font-size:clamp(32px,6vw,62px);letter-spacing:-.06em;margin:0}h2{letter-spacing:-.04em}
.mobile{max-width:360px;border:6px solid;border-radius:32px;padding:12px;margin:auto}
summary{cursor:pointer}.raf{padding-top:12px}
</style><main id="zeki"><b>ne giysem? / 11</b><h1>Dolabını Tamamla</h1>
<p>Nötr · Günlük · 16 °C · Yağış %10</p>
<section><h2>Başlangıç dolabı · 6 parça</h2>"""+raf(ids)+"""</section>
<section><h2>Dolabındaki en değerli eksik</h2>
<p>Keten gömleği kot ve ince pantolonla kullanabilirsin. İki sneaker, aynı görünümün farklı kullanım seçenekleri.</p>"""
    html += kart(o,True)+'<h2>Diğer öneriler</h2>'+''.join(kart(x) for x in a["oneriler"][1:5])+'</section>'
    html += '<section><h2>Sadece dolabımdan</h2>'+raf(a["kombinler"][0])
    html += f'<h2>Dolap sağlığı</h2>{a["aktif"]} aktif · {a["ana"]} ana görünüm · {a["sayi"]} varyasyon<p>{adlar(a)}</p>'
    html += 'Eksik · '+', '.join(a["eksik"])+'<p>'+ ' / '.join(f'{u[i]["ad"]} × {n}' for i,n in a["kullanim"].items())+'</p></section>'
    html += f'<section><h2>Kapsül · 12 parça</h2>{cap["ana"]} ana görünüm · {cap["sayi"]} varyasyon<p>{adlar(cap)}</p>'+raf(cap["ids"])+'</section>'
    extra = [1168,37,1613]
    b = g.analiz(ids+extra,[],*ayar)
    html += '<section><h2>Karşılaştırma · Daha fazla dış katman</h2>Bu ayrı senaryoda dolapta şu üç parça daha var.'+raf(extra)
    html += kart(next(x for x in b["oneriler"] if x["id"]==1106),True)+'</section>'
    c = g.analiz(ids, [58],*ayar)
    d = g.analiz(ids+[1106], [58],*ayar)
    html += f'<section><h2>Bugün beyaz tişörtü giyemiyorum</h2>Başlangıç dolabında {c["ana"]} görünüm kaldı. Keten gömlek zaten dolaptaysa {d["ana"]} alternatif var.'+raf(d["kombinler"][0])+'</section>'
    html += '<section><h2>Mobil yerleşim örneği</h2><div class="mobile">'+kart(o,True)+'</div></section></main></html>'
    Path('onizleme/asama-11-revizyon.html').write_text(html,encoding='utf8')


if __name__ == "__main__":
    yaz()
