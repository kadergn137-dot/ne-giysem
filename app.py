from flask import Flask, request, render_template_string, redirect, url_for
import requests

import katalog

app = Flask(__name__)


@app.after_request
def guvenlik_basliklari(yanit):
    yanit.headers["X-Content-Type-Options"] = "nosniff"
    yanit.headers["X-Frame-Options"] = "DENY"
    yanit.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    yanit.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    yanit.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none'"
    )
    return yanit


# ---------------------------------------------------------------------------
# Ortak CSS + hava efekti (her iki sayfada da kullanılıyor)
# ---------------------------------------------------------------------------
ORTAK_STIL = """
* { box-sizing: border-box; }
body { margin: 0; min-height: 100vh; font-family: "Segoe UI", Helvetica, Arial, sans-serif; color: white; }
body.gunes { background: linear-gradient(#2f7fc8, #8cc4ee) fixed; }
body.bulut { background: linear-gradient(#6f879b, #b4c2cf) fixed; }
body.yagmur { background: linear-gradient(#2c3945, #627384) fixed; }
body.kar { background: linear-gradient(#7389a0, #dde7f0) fixed; }
body.gece { background: linear-gradient(#050a1f, #1d2c5c) fixed; }
main { position: relative; z-index: 1; max-width: 440px; margin: 0 auto; padding: 28px 18px 60px; }
form { margin-bottom: 28px; }
.satir { display: flex; background: rgba(255,255,255,0.18); border-radius: 999px; padding: 4px 6px 4px 18px; }
.secimler { display: flex; gap: 8px; margin-top: 10px; }
select { flex: 1; background: rgba(255,255,255,0.18); color: white; border: none; border-radius: 999px; padding: 9px 14px; font-size: 15px; font-family: inherit; outline: none; }
select option { color: #1d1d1b; }
input { flex: 1; background: transparent; border: none; outline: none; color: white; font-size: 17px; font-family: inherit; }
input::placeholder { color: rgba(255,255,255,0.7); }
button, .dugme { background: rgba(255,255,255,0.25); border: none; color: white; border-radius: 999px; padding: 8px 18px; font-size: 15px; cursor: pointer; font-family: inherit; text-decoration: none; display: inline-block; }
.ust { text-align: center; margin-bottom: 24px; }
.sehir { font-size: 32px; margin: 0; font-weight: 400; }
.sicaklik { font-size: 104px; font-weight: 200; line-height: 1; margin: 0; }
.durum { font-size: 20px; margin: 4px 0; }
.aralik { font-size: 17px; margin: 0; }
.panel { background: rgba(255,255,255,0.16); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-radius: 20px; padding: 16px 18px; margin-bottom: 14px; }
.panel h2 { font-size: 12px; letter-spacing: 2px; text-transform: uppercase; margin: 0 0 10px 0; opacity: 0.75; font-weight: 600; }
ul { padding: 0; margin: 0; }
li { list-style: none; padding: 9px 0; border-top: 1px solid rgba(255,255,255,0.25); font-size: 19px; }
.saatlik { display: flex; justify-content: space-between; text-align: center; }
.saatlik div { display: flex; flex-direction: column; gap: 8px; font-size: 14px; }
.saatlik b { font-size: 18px; font-weight: 500; }
.bilgiler { display: flex; justify-content: space-between; font-size: 14px; }
.hata { text-align: center; font-size: 20px; }
#efekt { position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }
.gunes-hale { position: fixed; top: -280px; right: -280px; width: 700px; height: 700px; border-radius: 50%; pointer-events: none; z-index: 0; background: radial-gradient(circle, #fffbe0 0%, #ffe680 10%, rgba(255,214,90,0.45) 25%, rgba(255,214,90,0) 50%); animation: nefes 6s ease-in-out infinite; }
.gunes-isin { position: fixed; top: -280px; right: -280px; width: 700px; height: 700px; border-radius: 50%; pointer-events: none; z-index: 0; background: repeating-conic-gradient(rgba(255,244,180,0.30) 0deg 5deg, rgba(255,244,180,0) 5deg 16deg); -webkit-mask-image: radial-gradient(circle closest-side, black 12%, transparent 100%); mask-image: radial-gradient(circle closest-side, black 12%, transparent 100%); animation: don 70s linear infinite; }
@keyframes nefes { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
@keyframes don { to { transform: rotate(360deg); } }
.geri { display: inline-block; margin-bottom: 18px; opacity: 0.85; color: white; text-decoration: none; font-size: 15px; }
.kombin-dugme-satir { text-align: center; margin-top: 6px; }
.secim-paneli .secimler { margin-top: 0; }
.secim-paneli label { display: block; font-size: 12px; letter-spacing: 1px; text-transform: uppercase; opacity: 0.7; margin: 10px 0 4px; }
.dolap-ac { width: 100%; text-align: left; margin-top: 4px; background: rgba(255,255,255,0.12); }
.dolap-icerik { margin-top: 12px; display: none; }
.dolap-icerik.acik { display: block; }
.panel-ust { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }
.panel-ust h2 { margin: 0; }
.kucuk-dugme { padding: 6px 14px; font-size: 13px; white-space: nowrap; flex: none; }
.hazir-izgara { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.hazir-kutu { background: rgba(255,255,255,0.14); border-radius: 14px; padding: 10px 6px 8px; text-align: center; }
.hazir-kutu svg { width: 100%; height: auto; display: block; }
.hazir-kutu span { display: block; font-size: 12px; margin-top: 6px; line-height: 1.25; }
.hazir-bos { grid-column: 1 / -1; font-size: 14px; opacity: 0.8; text-align: center; padding: 10px 0; }
.mini-svg { width: 44px; height: 44px; flex: none; }
.mini-svg svg { width: 100%; height: 100%; display: block; }
.dolap-satir { display: flex; gap: 8px; margin-bottom: 8px; align-items: center; }
.dolap-satir select { min-width: 0; padding: 9px 10px; font-size: 14px; }
#dolap-ad { flex: 1; min-width: 0; background: rgba(255,255,255,0.18); border-radius: 999px; padding: 10px 14px; font-size: 16px; }
#ekle-dugme, #foto-dugme { flex: none; }
.dolap-not { font-size: 12px; opacity: 0.75; margin: 4px 0 0 0; min-height: 16px; }
.dolap-liste { margin-top: 12px; }
.dolap-liste li { display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 15px; padding: 8px 0; }
.dolap-liste li .sol { display: flex; align-items: center; gap: 10px; min-width: 0; }
.dolap-liste small { display: block; font-size: 12px; opacity: 0.75; }
.kucuk { width: 44px; height: 44px; border-radius: 10px; object-fit: cover; flex: none; background: rgba(255,255,255,0.2); }
.sil { padding: 4px 12px; font-size: 13px; flex: none; }
.kolaj { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 12px; }
.kutu { position: relative; aspect-ratio: 1 / 1; border-radius: 14px; overflow: hidden; background: rgba(255,255,255,0.16); display: flex; align-items: center; justify-content: center; text-align: center; padding: 8px 6px 22px 6px; font-size: 13px; }
.kutu img { position: absolute; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; }
.kutu .mini-svg { width: 60%; height: 60%; }
.kutu .etiket { position: absolute; left: 0; right: 0; bottom: 0; padding: 3px 7px; font-size: 11px; text-align: left; background: rgba(0,0,0,0.35); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kutu.hazir { opacity: 0.7; border: 1px dashed rgba(255,255,255,0.5); }
.dolap-bos { font-size: 14px; opacity: 0.8; }
.alt-baslik { margin-top: 18px !important; }
"""

EFEKT_SCRIPT = """
var tur = "{{ efekt }}";
var tuval = document.getElementById("efekt");
var cizim = tuval.getContext("2d");
var en = 0;
var boy = 0;
var parcalar = [];
var kayan = null;

function rast(a, b) {
  return a + Math.random() * (b - a);
}

function boyutla() {
  en = tuval.width = window.innerWidth;
  boy = tuval.height = window.innerHeight;
}

function olustur() {
  parcalar = [];
  var sayi = 0;
  if (tur == "yagmur") { sayi = 220; }
  if (tur == "kar") { sayi = 140; }
  if (tur == "yildiz") { sayi = 160; }
  for (var i = 0; i < sayi; i++) {
    parcalar.push({ x: rast(0, en), y: rast(0, boy), z: rast(0.3, 1), faz: rast(0, 6.28) });
  }
}

function dongu(zaman) {
  cizim.clearRect(0, 0, en, boy);

  for (var i = 0; i < parcalar.length; i++) {
    var p = parcalar[i];

    if (tur == "yagmur") {
      var uzun = 12 + 26 * p.z;
      var kayma = 2.5 * p.z;
      cizim.strokeStyle = "rgba(200, 220, 255, " + (0.2 + 0.5 * p.z) + ")";
      cizim.lineWidth = 0.6 + 1.1 * p.z;
      cizim.beginPath();
      cizim.moveTo(p.x, p.y);
      cizim.lineTo(p.x - kayma * 2, p.y - uzun);
      cizim.stroke();
      p.x += kayma;
      p.y += 14 + 16 * p.z;
      if (p.y > boy + 5) { p.y = -20; p.x = rast(-50, en); }
    }

    if (tur == "kar") {
      cizim.fillStyle = "rgba(255, 255, 255, " + (0.45 + 0.5 * p.z) + ")";
      cizim.shadowColor = "white";
      cizim.shadowBlur = 4;
      cizim.beginPath();
      cizim.arc(p.x, p.y, 1.5 + 3.5 * p.z, 0, 6.283);
      cizim.fill();
      p.y += 0.6 + 1.6 * p.z;
      p.x += Math.sin(zaman * 0.001 + p.faz) * 0.7;
      if (p.y > boy + 10) { p.y = -10; p.x = rast(0, en); }
    }

    if (tur == "yildiz") {
      var parilti = 0.4 + 0.6 * Math.abs(Math.sin(zaman * 0.001 * (0.5 + p.z) + p.faz));
      cizim.fillStyle = "rgba(255, 255, 255, " + parilti + ")";
      cizim.beginPath();
      cizim.arc(p.x, p.y, 0.4 + 1.3 * p.z, 0, 6.283);
      cizim.fill();
    }
  }

  if (tur == "yildiz") {
    if (!kayan && Math.random() < 0.003) {
      kayan = { x: rast(0, en * 0.6), y: rast(0, boy * 0.3), t: 0 };
    }
    if (kayan) {
      var iz = cizim.createLinearGradient(kayan.x, kayan.y, kayan.x - 90, kayan.y - 45);
      iz.addColorStop(0, "rgba(255, 255, 255, 0.9)");
      iz.addColorStop(1, "rgba(255, 255, 255, 0)");
      cizim.strokeStyle = iz;
      cizim.lineWidth = 2;
      cizim.beginPath();
      cizim.moveTo(kayan.x, kayan.y);
      cizim.lineTo(kayan.x - 90, kayan.y - 45);
      cizim.stroke();
      kayan.x += 14;
      kayan.y += 7;
      kayan.t += 1;
      if (kayan.t > 40) { kayan = null; }
    }
  }

  requestAnimationFrame(dongu);
}

boyutla();
olustur();
window.addEventListener("resize", function () { boyutla(); olustur(); });
if (parcalar.length > 0) {
  requestAnimationFrame(dongu);
}
"""

EFEKT_HTML = """
{% if efekt == "gunes" %}
<div class="gunes-isin"></div>
<div class="gunes-hale"></div>
{% endif %}
<canvas id="efekt"></canvas>
"""

# ---------------------------------------------------------------------------
# Sayfa 1: sadece hava durumu
# ---------------------------------------------------------------------------
ANA_SABLON = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ne Giysem?</title>
<style>""" + ORTAK_STIL + """</style>
</head>
<body class="{{ tema }}">
""" + EFEKT_HTML + """
<main>
<form method="get">
<div class="satir">
<input name="sehir" placeholder="&#350;ehir ara..." value="{{ sehir }}">
<button type="submit">Ara</button>
</div>
</form>
{% if hata %}
<p class="hata">{{ hata }}</p>
{% else %}
<div class="ust">
<p class="sehir">{{ sehir }}</p>
<p class="sicaklik">{{ sicaklik }}&deg;</p>
<p class="durum">{{ durum }}</p>
<p class="aralik">En yüksek {{ en_yuksek }}&deg; &middot; En düşük {{ en_dusuk }}&deg;</p>
</div>
<div class="panel">
<h2>Saatlik</h2>
<div class="saatlik">
{% for s in saatlik %}
<div><span>{{ s.saat }}</span><b>{{ s.sicaklik }}&deg;</b></div>
{% endfor %}
</div>
</div>
<div class="panel">
<div class="bilgiler">
<span>Hissedilen {{ hissedilen }}&deg;</span>
<span>Rüzgar {{ ruzgar }} km/s</span>
<span>Nem %{{ nem }}</span>
<span>Yağmur %{{ yagmur }}</span>
</div>
</div>
<div class="kombin-dugme-satir">
<a class="dugme" href="{{ url_for('kombin', sehir=sehir) }}">Bugün ne giysem?</a>
</div>
{% endif %}
</main>
<script>""" + EFEKT_SCRIPT + """</script>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Sayfa 2: kombin önerisi (isteğe bağlı, kullanıcı butona basarsa açılır)
# ---------------------------------------------------------------------------
KOMBIN_SABLON = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ne Giysem? - Kombin</title>
<style>""" + ORTAK_STIL + """</style>
</head>
<body class="{{ tema }}">
""" + EFEKT_HTML + """
<main>
<a class="geri" href="{{ url_for('anasayfa', sehir=sehir) }}">&larr; Hava durumuna dön</a>
{% if hata %}
<p class="hata">{{ hata }}</p>
{% else %}
<div class="ust">
<p class="sehir">{{ sehir }}</p>
<p class="sicaklik">{{ sicaklik }}&deg;</p>
<p class="durum">Hissedilen {{ hissedilen }}&deg;</p>
</div>
<form method="get" class="panel secim-paneli">
<input type="hidden" name="sehir" value="{{ sehir }}">
<label for="cinsiyet">Kime göre</label>
<select name="cinsiyet" id="cinsiyet" onchange="this.form.submit()">
{% for deger, etiket in cinsiyetler %}
<option value="{{ deger }}" {% if deger == cinsiyet %}selected{% endif %}>{{ etiket|safe }}</option>
{% endfor %}
</select>
<label for="amac">Ne için</label>
<select name="amac" id="amac" onchange="this.form.submit()">
{% for deger, etiket in amaclar %}
<option value="{{ deger }}" {% if deger == amac %}selected{% endif %}>{{ etiket|safe }}</option>
{% endfor %}
</select>
</form>
<div class="panel">
<div class="panel-ust">
<h2>Bugün giy</h2>
<a class="dugme kucuk-dugme" href="{{ url_for('kombin', sehir=sehir, cinsiyet=cinsiyet, amac=amac) }}">Başka kombin öner</a>
</div>
<div class="hazir-izgara">
{% for parca in hazir_kombin %}
<div class="hazir-kutu">
{{ parca.svg|safe }}
<span>{{ parca.ad }}</span>
</div>
{% else %}
<p class="hazir-bos">Bu hava ve seçim için katalogda uygun parça bulunamadı.</p>
{% endfor %}
</div>
</div>

<button type="button" class="dugme dolap-ac" id="dolap-ac-dugme">Dolabım var, onu da kullanmak istiyorum &darr;</button>
<div class="panel dolap-icerik" id="dolap-panel">
<h2>Dolabımdan kombin</h2>
<div id="dolap-kombin" class="kolaj"></div>
<button type="button" id="yenile-dugme">Başka kombin öner</button>
<h2 class="alt-baslik">Kıyafet ekle</h2>
<div class="dolap-satir">
<button type="button" id="foto-dugme">Fotoğraf</button>
<img id="foto-onizleme" class="kucuk" alt="Seçilen fotoğraf" style="display: none;">
<input id="dolap-ad" maxlength="40" placeholder="İsim (isteğe bağlı)">
<button type="button" id="ekle-dugme">Ekle</button>
</div>
<input type="file" id="dolap-foto" accept="image/*" style="display: none;">
<div class="dolap-satir">
<select id="dolap-kategori">
<option value="dis">Dış giyim</option>
<option value="ust">Üst</option>
<option value="alt">Alt</option>
<option value="ayakkabi">Ayakkabı</option>
<option value="aksesuar">Aksesuar</option>
</select>
<select id="dolap-hava">
<option value="soguk">Soğuk</option>
<option value="serin">Serin</option>
<option value="ilik">Ilık</option>
<option value="sicak">Sıcak</option>
</select>
<select id="dolap-amac">
<option value="hepsi">Her amaç</option>
<option value="gunluk">Günlük</option>
<option value="resmi">Resmi</option>
<option value="is">İş</option>
<option value="date">Date</option>
</select>
</div>
<p class="dolap-not">Soğuk: 10° altı, Serin: 10-16°, Ilık: 16-24°, Sıcak: 24° üstü (hissedilen sıcaklık). Fotoğraflar sadece bu tarayıcıda saklanır, hiçbir yere yüklenmez.</p>
<p id="dolap-mesaj" class="dolap-not"></p>
<ul id="dolap-liste" class="dolap-liste"></ul>
</div>
{% endif %}
</main>
<script>""" + EFEKT_SCRIPT + """

{% if not hata %}
var HAZIR = {{ hazir_kategori|tojson }};
var HISSEDILEN = {{ hissedilen|tojson }};
var AMAC = {{ amac|tojson }};
{% endif %}

var DOLAP_ANAHTAR = "ne-giysem-dolap";
var KATEGORILER = { dis: "Dış giyim", ust: "Üst", alt: "Alt", ayakkabi: "Ayakkabı", aksesuar: "Aksesuar" };
var HAVALAR = { soguk: "Soğuk", serin: "Serin", ilik: "Ilık", sicak: "Sıcak" };
var AMAC_ADLARI = { hepsi: "Her amaç", gunluk: "Günlük", resmi: "Resmi", is: "İş", date: "Date" };
var secilenFoto = "";

function dolabiOku() {
  try {
    var ham = localStorage.getItem(DOLAP_ANAHTAR);
    if (ham) {
      return JSON.parse(ham);
    }
  } catch (hata) {
  }
  return [];
}

function dolabiKaydet(liste) {
  try {
    localStorage.setItem(DOLAP_ANAHTAR, JSON.stringify(liste));
    return true;
  } catch (hata) {
    return false;
  }
}

function mesajVer(yazi) {
  document.getElementById("dolap-mesaj").textContent = yazi;
}

function fotoGecerliMi(foto) {
  return typeof foto == "string" && foto.indexOf("data:image/") == 0;
}

function havaBandi(derece) {
  if (derece < 10) { return "soguk"; }
  if (derece < 16) { return "serin"; }
  if (derece < 24) { return "ilik"; }
  return "sicak";
}

function fotoKucult(dosya, bitince) {
  var okuyucu = new FileReader();
  okuyucu.onload = function () {
    var resim = new Image();
    resim.onload = function () {
      var oran = Math.min(1, 240 / Math.max(resim.width, resim.height));
      var genislik = Math.round(resim.width * oran);
      var yukseklik = Math.round(resim.height * oran);
      var kucukTuval = document.createElement("canvas");
      kucukTuval.width = genislik;
      kucukTuval.height = yukseklik;
      var kalem = kucukTuval.getContext("2d");
      kalem.fillStyle = "white";
      kalem.fillRect(0, 0, genislik, yukseklik);
      kalem.drawImage(resim, 0, 0, genislik, yukseklik);
      bitince(kucukTuval.toDataURL("image/jpeg", 0.8));
    };
    resim.onerror = function () { bitince(""); };
    resim.src = okuyucu.result;
  };
  okuyucu.onerror = function () { bitince(""); };
  okuyucu.readAsDataURL(dosya);
}

function kombinOlustur() {
  var dolap = dolabiOku();
  var bant = havaBandi(HISSEDILEN);
  var kategoriler = ["dis", "ust", "alt", "ayakkabi", "aksesuar"];
  var sonuc = [];
  for (var k = 0; k < kategoriler.length; k++) {
    var kat = kategoriler[k];
    var adaylar = dolap.filter(function (parca) {
      return parca.kategori == kat && parca.hava == bant && (parca.amac == "hepsi" || parca.amac == AMAC);
    });
    if (adaylar.length > 0) {
      var secilen = adaylar[Math.floor(Math.random() * adaylar.length)];
      sonuc.push({ etiket: KATEGORILER[kat], metin: secilen.ad, foto: secilen.foto, svg: "", dolaptan: true });
    } else if (HAZIR[kat]) {
      sonuc.push({ etiket: KATEGORILER[kat], metin: HAZIR[kat].ad, foto: "", svg: HAZIR[kat].svg, dolaptan: false });
    }
  }
  return sonuc;
}

function kutuYap(oge) {
  var kutu = document.createElement("div");
  kutu.className = oge.dolaptan ? "kutu" : "kutu hazir";
  var etiket = document.createElement("div");
  etiket.className = "etiket";
  if (fotoGecerliMi(oge.foto)) {
    var resim = document.createElement("img");
    resim.src = oge.foto;
    resim.alt = oge.metin || oge.etiket;
    kutu.appendChild(resim);
    etiket.textContent = oge.metin ? oge.etiket + ": " + oge.metin : oge.etiket;
  } else if (oge.svg) {
    var sarmal = document.createElement("div");
    sarmal.className = "mini-svg";
    sarmal.innerHTML = oge.svg;
    kutu.appendChild(sarmal);
    etiket.textContent = oge.metin ? oge.etiket + ": " + oge.metin : oge.etiket;
  } else {
    var yazi = document.createElement("span");
    yazi.textContent = oge.metin;
    kutu.appendChild(yazi);
    etiket.textContent = oge.etiket;
  }
  kutu.appendChild(etiket);
  return kutu;
}

function kombinuGoster() {
  var kutu = document.getElementById("dolap-kombin");
  kutu.innerHTML = "";
  var sonuc = kombinOlustur();
  for (var s = 0; s < sonuc.length; s++) {
    kutu.appendChild(kutuYap(sonuc[s]));
  }
}

function listeyiGoster() {
  var kutu = document.getElementById("dolap-liste");
  kutu.innerHTML = "";
  var dolap = dolabiOku();
  if (dolap.length == 0) {
    var bos = document.createElement("li");
    bos.className = "dolap-bos";
    bos.textContent = "Dolabın şimdilik boş. Yukarıdan kıyafet ekleyebilirsin.";
    kutu.appendChild(bos);
    return;
  }
  dolap.forEach(function (parca) {
    var satir = document.createElement("li");
    var sol = document.createElement("div");
    sol.className = "sol";
    if (fotoGecerliMi(parca.foto)) {
      var kucuk = document.createElement("img");
      kucuk.className = "kucuk";
      kucuk.src = parca.foto;
      kucuk.alt = parca.ad || KATEGORILER[parca.kategori];
      sol.appendChild(kucuk);
    }
    var yazi = document.createElement("span");
    yazi.textContent = parca.ad || KATEGORILER[parca.kategori];
    var alt = document.createElement("small");
    alt.textContent = KATEGORILER[parca.kategori] + " · " + HAVALAR[parca.hava] + " · " + AMAC_ADLARI[parca.amac];
    yazi.appendChild(alt);
    sol.appendChild(yazi);
    var sil = document.createElement("button");
    sil.type = "button";
    sil.className = "sil";
    sil.textContent = "Sil";
    sil.addEventListener("click", function () {
      var kalan = dolabiOku().filter(function (p) { return p.id != parca.id; });
      dolabiKaydet(kalan);
      listeyiGoster();
      kombinuGoster();
    });
    satir.appendChild(sol);
    satir.appendChild(sil);
    kutu.appendChild(satir);
  });
}

function formuTemizle() {
  document.getElementById("dolap-ad").value = "";
  document.getElementById("dolap-foto").value = "";
  document.getElementById("foto-onizleme").style.display = "none";
  secilenFoto = "";
}

function parcaEkle() {
  var alan = document.getElementById("dolap-ad");
  var ad = alan.value.trim();
  if (ad == "" && secilenFoto == "") {
    alan.placeholder = "Fotoğraf seç ya da isim yaz";
    alan.focus();
    return;
  }
  var dolap = dolabiOku();
  if (dolap.length >= 100) {
    mesajVer("Dolap dolu (en fazla 100 parça).");
    return;
  }
  dolap.push({
    id: Date.now() + "-" + Math.floor(Math.random() * 100000),
    ad: ad,
    foto: secilenFoto,
    kategori: document.getElementById("dolap-kategori").value,
    hava: document.getElementById("dolap-hava").value,
    amac: document.getElementById("dolap-amac").value
  });
  if (!dolabiKaydet(dolap)) {
    mesajVer("Kaydedilemedi: tarayıcı hafızası dolu ya da kapalı.");
    return;
  }
  mesajVer("");
  formuTemizle();
  listeyiGoster();
  kombinuGoster();
}

function fotoSecildi(olay) {
  var dosya = olay.target.files[0];
  if (!dosya) {
    return;
  }
  if (dosya.type.indexOf("image/") != 0) {
    mesajVer("Lütfen bir fotoğraf dosyası seç.");
    return;
  }
  fotoKucult(dosya, function (sonuc) {
    if (sonuc == "") {
      mesajVer("Fotoğraf okunamadı, başka bir tane dene.");
      return;
    }
    secilenFoto = sonuc;
    var onizleme = document.getElementById("foto-onizleme");
    onizleme.src = sonuc;
    onizleme.style.display = "block";
    mesajVer("");
  });
}

if (document.getElementById("dolap-panel")) {
  document.getElementById("dolap-ac-dugme").addEventListener("click", function () {
    var panel = document.getElementById("dolap-panel");
    var acildi = panel.classList.toggle("acik");
    this.textContent = acildi
      ? "Dolabımı gizle \\u2191"
      : "Dolabım var, onu da kullanmak istiyorum \\u2193";
    if (acildi) {
      listeyiGoster();
      kombinuGoster();
    }
  });
  document.getElementById("foto-dugme").addEventListener("click", function () {
    document.getElementById("dolap-foto").click();
  });
  document.getElementById("dolap-foto").addEventListener("change", fotoSecildi);
  document.getElementById("ekle-dugme").addEventListener("click", parcaEkle);
  document.getElementById("yenile-dugme").addEventListener("click", kombinuGoster);
  document.getElementById("dolap-ad").addEventListener("keydown", function (olay) {
    if (olay.key == "Enter") {
      parcaEkle();
    }
  });
}
</script>
</body>
</html>
"""

CINSIYETLER = [("notr", "Belirtmek istemiyorum"), ("kadin", "Kadın"), ("erkek", "Erkek")]
AMACLAR = [("gunluk", "Günlük"), ("resmi", "Resmi"), ("is", "İş"), ("date", "Date")]


def durum_bul(kod):
    if kod == 0:
        return "Açık", "gunes"
    if kod in (1, 2):
        return "Parçalı bulutlu", "bulut"
    if kod in range(51, 68) or kod in range(80, 83):
        return "Yağmurlu", "yagmur"
    if kod in range(71, 78) or kod in (85, 86):
        return "Karlı", "kar"
    if kod >= 95:
        return "Gök gürültülü fırtına", "yagmur"
    return "Bulutlu", "bulut"


def api_getir(adres, parametreler):
    try:
        cevap = requests.get(adres, params=parametreler, timeout=10)
        cevap.raise_for_status()
        return cevap.json()
    except requests.exceptions.RequestException:
        return None


def hava_verisi_al(sehir):
    """Şehir adından konum + hava durumu verisi döner.
    Dönüş: (veri_sozlugu, hata_mesaji). Hata varsa veri_sozlugu None olur."""
    konum_veri = api_getir(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": sehir, "count": 1, "language": "tr"}
    )
    if konum_veri is None:
        return None, "Konum servisine ulaşılamadı. Lütfen biraz sonra tekrar dene."
    if "results" not in konum_veri:
        return None, f"'{sehir}' adında bir şehir bulunamadı."
    ilk_sonuc = konum_veri["results"][0]

    veri = api_getir(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": ilk_sonuc["latitude"],
            "longitude": ilk_sonuc["longitude"],
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
            "hourly": "temperature_2m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto"
        }
    )
    if veri is None:
        return None, "Hava durumu servisine ulaşılamadı. Lütfen biraz sonra tekrar dene."

    simdi = veri["current"]
    gun = veri["daily"]
    durum, tema = durum_bul(simdi["weather_code"])
    if tema in ("yagmur", "kar"):
        efekt = tema
    elif simdi["is_day"] == 0:
        efekt = "yildiz"
    elif tema == "gunes":
        efekt = "gunes"
    else:
        efekt = ""
    if simdi["is_day"] == 0:
        tema = "gece"

    saatler = veri["hourly"]["time"]
    sicakliklar = veri["hourly"]["temperature_2m"]
    su_an = simdi["time"][:13]
    baslangic = 0
    for i, t in enumerate(saatler):
        if t[:13] >= su_an:
            baslangic = i
            break
    saatlik = []
    for i in range(baslangic, baslangic + 6):
        saatlik.append({"saat": saatler[i][11:16], "sicaklik": round(sicakliklar[i])})

    return {
        "sehir": ilk_sonuc["name"],
        "tema": tema,
        "efekt": efekt,
        "durum": durum,
        "sicaklik": round(simdi["temperature_2m"]),
        "hissedilen": round(simdi["apparent_temperature"]),
        "en_dusuk": round(gun["temperature_2m_min"][0]),
        "en_yuksek": round(gun["temperature_2m_max"][0]),
        "nem": simdi["relative_humidity_2m"],
        "ruzgar": simdi["wind_speed_10m"],
        "yagmur": gun["precipitation_probability_max"][0] or 0,
        "saatlik": saatlik,
    }, None


@app.route("/")
def anasayfa():
    sehir = request.args.get("sehir", "Istanbul").strip() or "Istanbul"
    veri, hata = hava_verisi_al(sehir)
    if hata:
        return render_template_string(ANA_SABLON, sehir=sehir, hata=hata, tema="bulut", efekt="")
    return render_template_string(ANA_SABLON, hata=None, **veri)


@app.route("/kombin")
def kombin():
    sehir = request.args.get("sehir", "Istanbul").strip() or "Istanbul"
    cinsiyet = request.args.get("cinsiyet", "notr")
    amac = request.args.get("amac", "gunluk")

    veri, hata = hava_verisi_al(sehir)
    if hata:
        return render_template_string(
            KOMBIN_SABLON, sehir=sehir, hata=hata, tema="bulut", efekt="",
            cinsiyet=cinsiyet, amac=amac, cinsiyetler=CINSIYETLER, amaclar=AMACLAR
        )

    hazir_kombin = katalog.kombin_sec(veri["hissedilen"], amac, cinsiyet, veri["yagmur"])

    hazir_kategori = {}
    for parca in hazir_kombin:
        hazir_kategori.setdefault(parca["kategori"], {"ad": parca["ad"], "svg": parca["svg"]})
    for kat in ("dis", "ust", "alt", "ayakkabi", "aksesuar"):
        hazir_kategori.setdefault(kat, None)

    return render_template_string(
        KOMBIN_SABLON, hata=None, **veri,
        cinsiyet=cinsiyet, amac=amac,
        hazir_kombin=hazir_kombin, hazir_kategori=hazir_kategori,
        cinsiyetler=CINSIYETLER, amaclar=AMACLAR
    )


if __name__ == "__main__":
    app.run(debug=False)
