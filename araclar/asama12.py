"""Yerel, sabit tahminli karşılaştırma. python -m araclar.asama12"""
import json
from pathlib import Path
from datetime import date, timedelta
from time import perf_counter

import app
import dna
import deneyim
import planlama as p

DOLAP = [31,32,58,82,92,93,1025,1106,1168,1194,1589,1632,37,1613,
         1,40,46,78,110,111,131,137,142,148,1138,1620,1076,1602]
AMACLAR = ["İş","Günlük","Okul","İş","Akşam / Date","Hafta sonu","Günlük"]
SINYAL = deneyim.sinyaller([(1,[32,58,92,1025])],p.U)
SINYAL["dna"] = dna.profil("01011001")


def ayar(mod="hafta"):
    return dict(mod=mod,grup="notr",stil="",ids=DOLAP,kapali=[31],tek=False,
                seed=12,ilk="2027-04-05",son="2027-04-09",cikis=8,donus=22,
                etkin="Akşam yemeği",formal="",tur="Karışık",hafif=True,ic=False,
                amaclar=AMACLAR,kilit={},sehir="İstanbul")


def ornek():
    t = [(14,21,11,15),(16,22,16,10),(17,23,16,15),(12,18,11,85),
         (14,19,13,10),(17,22,16,15),(24,29,24,10)]
    d = dict(time=[],temperature_2m_min=[],temperature_2m_max=[],precipitation_probability_max=[])
    h = dict(time=[],apparent_temperature=[],precipitation_probability=[])
    for j,(a,b,c,y) in enumerate(t):
        gun = str(date(2027,4,5)+timedelta(days=j))
        d["time"].append(gun)
        d["temperature_2m_min"].append(min(a,c))
        d["temperature_2m_max"].append(b)
        d["precipitation_probability_max"].append(y)
        for i in range(24):
            h["time"].append(f"{gun}T{i:02}:00")
            h["apparent_temperature"].append(a if i<12 else b if i<18 else c)
            h["precipitation_probability"].append(y if i>=18 else 5)
    return dict(daily=d,hourly=h)


def goster():
    veri = ornek()
    demo = {}
    for mod in ["hafta","etkinlik","seyahat","dolap","eksik"]:
        d = ayar({"dolap":"hafta","eksik":"seyahat"}.get(mod,mod))
        d["tek"] = mod in ("dolap","eksik")
        start = perf_counter()
        r = p.olustur(veri,d,SINYAL)
        ms = (perf_counter()-start)*1000
        sec = [x["secim"] for x in r["gunler"] if x.get("secim")]
        items = {i for c in sec for i in c["ids"]}
        print(mod,round(ms,1),"ms",r["tam"],r["ana"],r["tekrar"],len({x["stil"] for x in sec}),
              len(items),round(sum(len(c["ids"]) for c in sec)/max(1,len(items)),2),
              "aynı model",len(items)-len({p.U[i]["model_id"] for i in items}),
              "eksik",[(x["gun"],x.get("eksik")) for x in r["gunler"] if not x.get("secim")])
        if mod=="etkinlik":
            print([(c["etiket"],c["f"]) for c in r["gunler"][0]["secenek"]])
        form = dict(d,cikis="08:00",donus="22:00",**{"a"+str(j):a for j,a in enumerate(AMACLAR)})
        demo[mod]=dict(data=r,form=form,seed=d["seed"],locks=[])
    demo["products"]={i:dict(ad=v["ad"],parca=v["parca"],kategori=v["kategori"],webp="../public/urunler/"+str(i)+".webp")
                      for i,v in p.U.items()}
    with app.app.test_request_context():
        form = app.render_template("plan.html",plan=p,amaclar=app.AMACLAR,
                                   cinsiyetler=app.CINSIYETLER,profiller=app.PROFILLER)
    html = """<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · Planım</title>
<link rel="stylesheet" href="../static/stil.css"><link rel="stylesheet" href="../static/plan.css">
<style>body.studio{padding:16px}main#qa{max-width:1220px;margin:auto}#qa.phone{max-width:375px}#qa.phone .p-days{grid-template-columns:1fr}</style>
<body class="studio"><main id="qa"><b>NE GİYSEM? / 12</b>
<p>Sabit örnek tahmin. Tarihler ve tercihler bu önizlemede sabit. Haftalık kilit ve yenileme, motorun önceden hesapladığı alternatifleri kullanır.</p>
<button class="primary" onclick="document.querySelector('#qa').classList.toggle('phone')">Mobil / geniş yerleşim</button>"""
    form = form.replace('id="haftam" hidden','id="haftam"').replace(
        '<form id="p-form">','<form id="p-form"><fieldset disabled style="border:0;padding:0;min-width:0">').replace(
        '<button class="primary" type="submit">Planı oluştur</button></div>', '</div></fieldset><button class="primary">Haftalık alternatifleri göster</button>').replace(
        '</div>\n<form', '<button data-mode12="dolap">Sadece dolabım</button><button data-mode12="eksik">Eksik bavul</button></div>\n<form')
    html += form+'</main><script>window.ornek12='+json.dumps(demo,ensure_ascii=False).replace("</","<\\/")+'</script><script src="../static/plan.js"></script></body></html>'
    Path('onizleme/asama-12.html').write_text(html,encoding='utf8')


if __name__=="__main__":
    goster()
