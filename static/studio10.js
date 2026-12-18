(() => {
  const $ = s => document.querySelector(s);
  if ('serviceWorker' in navigator && window.isSecureContext) {
    navigator.serviceWorker.register('/sw.js',{updateViaCache:'none'}).catch(() => {
      document.documentElement.dataset.offline='unavailable';
    });
  }
  if (!$('#akis')) return;
  const dialog = $('#dna'), steps = [...dialog.querySelectorAll('.dna-step')];
  const home = $('#dna-home'), status = $('#dna-status'), form = $('#kesfiltre');
  const cookie = key => document.cookie.split('; ').find(s => s.startsWith(key+'='))?.slice(key.length+1);
  function set(key,value) {
    document.cookie = key+'='+value+'; Path=/; SameSite=Lax; Max-Age='+(value ? 31536000 : 0)
      +(location.protocol==='https:' ? '; Secure' : '');
    if ((cookie(key)||'')!==value) status.textContent='Tercih kaydedilemedi. Çerez ayarlarını kontrol et.';
  }
  let answers='', generation=0;
  function show(step) {
    home.hidden = step >= 0;
    steps.forEach((s,i) => s.hidden = step !== i);
    if (step >= 0) steps[step].querySelector('h3').focus();
  }
  async function profile() {
    const version=++generation;
    show(-1);
    const result=$('#dna-result');
    result.replaceChildren();
    $('#dna-on').checked=cookie('ng_kisisel')!=='0';
    $('#dna-reset').hidden=!cookie('ng_dna');
    $('#dna-start').textContent=cookie('ng_dna')?'Testi tekrarla':'Testi başlat';
    if (!cookie('ng_dna')) return;
    try {
      const r=await fetch('/stil-dna');
      if (!r.ok) throw Error();
      const {oran,yorum}=await r.json();
      if (version!==generation) return;
      for (const [key,pct] of Object.entries(oran).sort((a,b)=>b[1]-a[1])) {
        const label=document.createElement('label'), bar=document.createElement('progress');
        label.textContent=form.elements.stil.querySelector('option[value="'+key+'"]').textContent+' %'+pct;
        bar.max=100;bar.value=pct;
        label.append(bar);result.append(label);
      }
      const p=document.createElement('p');
      p.textContent=yorum;result.append(p);
    } catch {status.textContent='Profil açılamadı. Bağlantıyı kontrol et.';}
  }
  document.querySelectorAll('[data-dna]').forEach(b => b.onclick=()=>{
    status.textContent='';dialog.showModal();profile();
  });
  $('#dna-start').onclick=()=>{answers='';status.textContent='';show(0)};
  dialog.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if (!b) return;
    if (b.hasAttribute('data-back')) {
      if (!answers) return profile();
      answers=answers.slice(0,-1);show(answers.length);
    }
    if (b.hasAttribute('data-choice')) {
      answers+=b.dataset.choice;
      if (answers.length<steps.length) return show(answers.length);
      set('ng_dna',answers);
      profile();refresh();
    }
  });
  $('#dna-reset').onclick=()=>{set('ng_dna','');profile();refresh()};
  $('#dna-on').onchange=e=>{set('ng_kisisel',e.target.checked?'':'0');profile();refresh()};
  const grid=$('#ilham'), more=$('#kesdevam'), info=$('#kesdurum');
  let history=[], token=0;
  async function load(clear=false) {
    const turn=++token;
    if(clear){history=[];grid.replaceChildren()}
    more.hidden=true;info.textContent='Kombinler hazırlanıyor…';
    const query=new URLSearchParams(new FormData(form)), body={gecmis:history};
    if(query.get('kaynak')){
      const detail={};
      document.dispatchEvent(new CustomEvent('kesfet-list',{detail}));
      body.liste=detail[query.get('kaynak')];
    }
    try {
      const r=await fetch('/kesfet?'+query,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      if(!r.ok) throw Error();
      const html=await r.text();
      if(turn!==token)return;
      const frag=document.createElement('template');
      frag.innerHTML=html;
      const cards=frag.content.querySelectorAll('figure');
      for(const card of cards) history.push([...card.querySelectorAll('.flat [data-uid]')].map(x=>Number(x.dataset.uid)));
      grid.append(frag.content);
      document.dispatchEvent(new Event('kesfet-render'));
      info.textContent=cards.length?'':history.length?'Başka uygun kombin bulunamadı.':'Bu filtrelerle eşleşme yok.';
      more.hidden=cards.length<8||history.length>=(body.liste ? 100 : 96);
    } catch {
      if(turn===token){info.textContent='Kombinler yüklenemedi. Tekrar dene.';more.hidden=false}
    }
  }
  function refresh(){if(location.hash==='#kesfet')load(true)}
  form.onchange=e=>{
    if(e.target.name==='kaynak'){
      const personal=!!e.target.value;
      for(const name of ['amac','hava']){
        const select=form.elements[name];
        if(personal&&!select.querySelector('[value=""]'))select.prepend(new Option(name==='amac'?'Tüm amaçlar':'Tüm havalar',''));
        if(personal)select.value='';
        else select.querySelector('[value=""]')?.remove();
      }
    }
    refresh();
  };
  more.onclick=()=>load();
  window.addEventListener('hashchange',refresh);
  document.addEventListener('tercih-degisti',()=>{
    if(form.elements.kaynak.value)refresh();
  });
  window.addEventListener('DOMContentLoaded',refresh);
})();