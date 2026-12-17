"""python -m araclar.asama13_revizyon — tarayıcı kayıtlarından bağımsız sabit örnek."""
from pathlib import Path
import json
import subprocess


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
#preview.narrow{max-width:360px}#preview.narrow .saved13,#preview.narrow .boards13{grid-template-columns:repeat(2,minmax(0,1fr))} #preview.narrow .savedCard13 button{width:100%} #preview.narrow .layout13 img{height:80px}
body:has(.narrow) #a-dialog{max-width:360px}#preview h1{font-size:clamp(29px,5vw,54px);margin:18px 0}
#preview .intro13{padding:16px;background:var(--soft);border-radius:20px}</style>
<body class="studio"><main id="preview" class="a13">
<b>ne giysem? / 13</b><h1>Kaydedilenler</h1>
<details class="intro13"><summary>Demo araçları</summary>
<p>Örnek kayıtlar ve fiyatlar. Denemelerin gerçek dolabını etkilemez.</p>
<button onclick="document.documentElement.dataset.mode=document.documentElement.dataset.mode==='dark'?'light':'dark'">Açık / koyu</button>
<button onclick="document.querySelector('#preview').classList.toggle('narrow')">Mobil / geniş</button>
<button id="empty">Boş görünüm / örnek kayıtlar</button>
</details><div id="alan13" class="a13"></div>"""
    html+="</main><script>window.demo13="+json.dumps(demo,ensure_ascii=False).replace("</","<\\/")+";</script>"
    html+='''<script src="../static/alan13.js"></script><script src="../static/studio13.js"></script>
<script>
let snapshot;
document.querySelector('#empty').onclick=()=>{
 if(snapshot){demo13.data=snapshot;snapshot=null}
 else{snapshot=demo13.data;demo13.data={version:1,saved:[],boards:[],wear:[],price:{},signal:false}}
 studio13.home();document.dispatchEvent(new Event('dolap13'));
};
</script></body></html>'''
    Path("onizleme/asama-13-revizyon.html").write_text(html,encoding="utf8")


if __name__=="__main__":
    yaz()
