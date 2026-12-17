"""python -m araclar.asama13 — tarayıcı kayıtlarından bağımsız sabit örnek."""
from pathlib import Path
import json
import subprocess
from html import escape

from araclar.asama12 import app, ayar, ornek, SINYAL, DOLAP
import planlama as p


def yaz():
    plans = {k:{"data":p.olustur(ornek(),ayar(k),SINYAL)} for k in ("hafta","etkinlik")}
    outfits = []
    for d in plans["hafta"]["data"]["gunler"]:
        c=d["secim"]
        outfits.append(dict(ids=c["ids"],ad=app.PROFILLER[c["stil"]],amac=dict(app.AMACLAR)[d["amac"]]))
    demo = dict(plans=plans,outfits=outfits,profile=SINYAL["dna"],votes=[
        "p"+"-".join(map(str,o["ids"])) for o in outfits[:4]])
    demo["ids"]=sorted(set(DOLAP)|{i for o in outfits[:4] for i in o["ids"]})
    gerekli = set(demo["ids"])|{i for o in outfits for i in o["ids"]}
    demo["products"]={i:dict(ad=x["ad"],model_id=x["model_id"],kategori=x["kategori"],
                        renk=x["renk"],hex=p.k.RENK[x["renk"]],stiller=x["stiller"],
                        webp=f"../public/urunler/{i}.webp") for i,x in p.U.items() if i in gerekli}
    proc=subprocess.run(["node","araclar/alan13_kontrol.js","--ornek"],input=json.dumps(demo),
                        stdout=subprocess.PIPE,encoding="utf8",check=True)
    demo["data"]=json.loads(proc.stdout)
    demo["validation"]={}
    for o in demo["data"]["saved"]:
        sonuclar=demo["validation"][o["key"]]={}
        for key,plan in plans.items():
            d=ayar(key)
            for gun in plan["data"]["gunler"]:
                try:
                    p.kayit_dogrula(o["ids"],gun["hava"],gun["amac"],d,set(demo["ids"]),set(d["kapali"]))
                    sonuc="Bu planla uyumlu. Örnek plana eklenebilir."
                except ValueError as exc:
                    sonuc=str(exc)
                sonuclar[key+"|"+gun["tarih"]]=sonuc
    html="""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ne Giysem? · Kişisel alan</title>
<link rel="stylesheet" href="../static/stil.css">
<link rel="stylesheet" href="../static/studio13.css">
<style>body.studio{padding:16px}main#preview{max-width:1080px;margin:auto}
#preview.narrow{max-width:360px}#preview.narrow .grid13{columns:1}
body:has(.narrow) #a-dialog{max-width:360px}#preview h1{font-size:clamp(29px,5vw,54px);margin:18px 0}
#preview .intro13{padding:16px;background:var(--soft);border-radius:20px}</style>
<body class="studio"><main id="preview" class="a13">
<b>ne giysem? / 13</b><h1>Kaydedilenler</h1>
<p class="intro13">Örnek dolap, fiyatlar, giyim kayıtları ve hava koşulları. Denemeler yalnızca bu sayfada kalır.
Kartı açarak kullanımını kaydet, panoya ekle, planı kontrol et veya PNG oluştur.</p>
<button onclick="document.documentElement.dataset.mode=document.documentElement.dataset.mode==='dark'?'light':'dark'">Açık / koyu</button>
<button onclick="document.querySelector('#preview').classList.toggle('narrow')">Mobil / geniş</button>
<button id="empty">Boş görünüm / örnek kayıtlar</button>
<div id="alan13" class="a13"></div>
<details open><summary>Giydiklerim ve kullanım maliyeti</summary><div id="cost13"></div></details>
<h2>Etkinlik seçimi</h2><select aria-label="Senaryo" id="scenario">"""
    html+=''.join(f'<option>{escape(ad)}</option>' for ad in p.SENARYO)
    html+='''</select><p id="info"></p><h2>Örnek hafta</h2>'''
    for gun in plans["hafta"]["data"]["gunler"]:
        html+=f'<p>{gun["gun"]} · {gun["ad"]} · '+', '.join(p.U[i]["ad"] for i in gun["secim"]["ids"])+'</p>'
    html+="</main><script>window.demo13="+json.dumps(demo|dict(events=p.SENARYO),ensure_ascii=False).replace("</","<\\/")+";</script>"
    html+='''<script src="../static/alan13.js"></script><script src="../static/studio13.js"></script>
<script>
const select=document.querySelector('#scenario');
select.onchange=()=>{
 const v=demo13.events[select.value];
 document.querySelector('#info').textContent=[{gunluk:'Günlük',is:'İş',resmi:'Resmî',date:'Akşam'}[v.amac],
 v.ic?'İç mekân':'Dış mekân',v.hareket?'Hareketli':'Düşük hareket',v.cikis+':00 – '+v.donus+':00'].join(' · ');
};
select.onchange();
let snapshot;
document.querySelector('#empty').onclick=()=>{
 if(snapshot){demo13.data=snapshot;snapshot=null}
 else{snapshot=demo13.data;demo13.data={version:1,saved:[],boards:[],wear:[],price:{},signal:false}}
 studio13.home();document.dispatchEvent(new Event('dolap13'));
};
</script></body></html>'''
    Path("onizleme/asama-13.html").write_text(html,encoding="utf8")


if __name__=="__main__":
    yaz()
