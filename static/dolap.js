const KAPSAM=document.currentScript.dataset.kapsam, HAZIR=JSON.parse(document.currentScript.dataset.hazir);
const HISSEDILEN=Number(document.getElementById('zeki').dataset.t), AMAC=document.getElementById('zeki').dataset.amac;
var DOLAP_ANAHTAR = "ne-giysem-dolap";
var KATEGORILER = { dis: "Dış giyim", ust: "Üst", alt: "Alt", ayakkabi: "Ayakkabı", aksesuar: "Aksesuar" };
var HAVALAR = { soguk: "Soğuk", serin: "Serin", ilik: "Ilık", sicak: "Sıcak" };
var AMAC_ADLARI = { hepsi: "Her amaç", gunluk: "Günlük", resmi: "Resmi", is: "İş", date: "Date" };
var secilenFoto = "";

function dolabiOku() {
  try {
    return yerelOku(localStorage,DOLAP_ANAHTAR,[],Array.isArray);
  } catch (hata) {
  }
  return [];
}

function dolabiKaydet(liste) {
  try {
    yerelOku(localStorage,DOLAP_ANAHTAR,[],Array.isArray);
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

async function kombinOlustur() {
  var dolap = dolabiOku();
  var bant = havaBandi(HISSEDILEN);
  var kategoriler = ["dis", "ust", "alt", "ayakkabi", "aksesuar"];
  var havuzlar = kategoriler.map(function (kat) {
    return dolap.filter(function (parca) {
      return parca.kategori == kat && parca.hava == bant && (parca.amac == "hepsi" || parca.amac == AMAC);
    });
  });
  var kimlikler = havuzlar.slice(0, 4).map(function (havuz) {
    return havuz.map(function (parca) { return parca.id; }).filter(function (id) {
      return typeof id === "string" && /^[0-9]{1,16}-[0-9]{1,5}$/.test(id);
    });
  });
  var secim = [];
  try {
    var yanit = await fetch("/dolap-kombin", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({kapsam: KAPSAM, havuzlar: kimlikler})
    });
    if (yanit.ok) secim = (await yanit.json()).secim;
  } catch (hata) {
    // Çevrimdışıyken mevcut dolap yerel seçimle kullanılmaya devam eder.
  }
  var sonuc = [];
  for (var k = 0; k < kategoriler.length; k++) {
    var kat = kategoriler[k];
    var adaylar = havuzlar[k];
    if (adaylar.length > 0) {
      var secilen = adaylar.find(function (parca) { return secim.includes(parca.id); })
        || adaylar[Math.floor(Math.random() * adaylar.length)];
      sonuc.push({ etiket: KATEGORILER[kat], metin: secilen.ad, foto: secilen.foto, svg: "", dolaptan: true });
    } else if (HAZIR[kat] && !Dolap11.oku().kapali.includes(HAZIR[kat].id)) {
      sonuc.push({ etiket: KATEGORILER[kat], metin: HAZIR[kat].ad, foto: "", uid: HAZIR[kat].id, webp: HAZIR[kat].webp, dolaptan: false });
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
  } else if (oge.uid != null) {
    var detay = document.querySelector("#sonuc [data-uid='" + oge.uid + "']");
    if (detay) kutu.appendChild(detay.cloneNode(true));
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

// Peş peşe tıklamalarda oturum çerezinin güncellenmesini bekle.
var dolapSirasi = Promise.resolve();
function kombinuGoster() {
  if (Dolap11.oku().tek) return;
  dolapSirasi = dolapSirasi.then(async function () {
    var sonuc = await kombinOlustur();
    var kutu = document.getElementById("dolap-kombin");
    kutu.innerHTML = "";
    for (var s = 0; s < sonuc.length; s++) {
      kutu.appendChild(kutuYap(sonuc[s]));
    }
  });
}

function listeyiGoster() {
  var kutu = document.getElementById("dolap-liste");
  kutu.innerHTML = "";
  var dolap = dolabiOku();
  var filtre = ["kategori", "renk", "stil"];
  dolap = dolap.filter(function (p) {
    return filtre.every(function (ad) {
      var deger = document.getElementById("filtre-" + ad).value;
      return !deger || (p[ad] || "yok") === deger;
    });
  });
  if (dolap.length == 0) {
    var bos = document.createElement("li");
    bos.className = "dolap-bos";
    bos.textContent = "Gösterilecek parça yok. Kıyafet ekleyebilir veya filtreleri değiştirebilirsin.";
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
    yazi.textContent = parca.ad || KATEGORILER[parca.kategori] || "Parça";
    var alt = document.createElement("small");
    alt.textContent = KATEGORILER[parca.kategori] + " · " + HAVALAR[parca.hava] + " · " + AMAC_ADLARI[parca.amac];
    if (parca.renk) alt.textContent += " · " + parca.renk;
    if (parca.stil) alt.textContent += " · " + parca.stil;
    if (!fotoGecerliMi(parca.foto)) {
      var simge = document.createElement("img");
      simge.className = "kucuk temsili";
      simge.alt = "Kategori simgesi";
      simge.src = "/yedek/" + ({dis:0,ust:42,alt:85,ayakkabi:103,aksesuar:130}[parca.kategori] || 42) + ".svg";
      sol.appendChild(simge);
    }
    yazi.appendChild(alt);
    sol.appendChild(yazi);
    var sil = document.createElement("button");
    sil.type = "button";
    sil.className = "sil";
    sil.textContent = "Çıkar";
    sil.setAttribute("aria-label", yazi.firstChild.textContent + " parçasını çıkar");
    sil.addEventListener("click", function () {
      var kalan = dolabiOku().filter(function (p) { return p.id != parca.id; });
      if (!dolabiKaydet(kalan)) return mesajVer("Değişiklik kaydedilemedi.");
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
    renk: document.getElementById("dolap-renk").value,
    stil: document.getElementById("dolap-stil").value,
    hava: document.getElementById("dolap-hava").value,
    amac: document.getElementById("dolap-amac").value
  });
  if (!dolabiKaydet(dolap)) {
    mesajVer("Kaydedilemedi: tarayıcı hafızası dolu ya da kapalı.");
    return;
  }
  mesajVer("");
  formuTemizle();
  document.querySelectorAll(".filtre select").forEach(el => el.value = "");
  document.getElementById("ekleme").open = false;
  mesajVer("Parça dolabına eklendi.");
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
document.querySelectorAll(".filtre select").forEach(el=>el.addEventListener("change",listeyiGoster));
document.getElementById("dolap-hava").value=havaBandi(HISSEDILEN);
listeyiGoster();
