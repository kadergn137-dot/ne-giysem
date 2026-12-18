const oku12=typeof module==='undefined'?globalThis.yerelOku:require('./yerel.js');
const Plan12={
  key:'ng-plan-v1',
  read(){return oku12(localStorage,this.key,{},v=>v&&typeof v==='object'&&!Array.isArray(v))},
  save(mode,data){localStorage.setItem(this.key,JSON.stringify({...this.read(),[mode]:data}))},
  fixed(days,locks,day){
    return Object.fromEntries(days.filter(d=>d.secim&&(locks.includes(d.tarih)||(day&&day!==d.tarih))).map(d=>[d.tarih,d.secim.ids]))
  }
};
if(typeof module!=='undefined')module.exports=Plan12;
else (()=>{
  const $=s=>document.querySelector(s), root=$('#haftam');
  if(!root)return;
  const f=$('#p-form'), el=f.elements, out=$('#p-result'), status=$('#p-status');
  const demo=window.ornek12, db=Plan12;
  let mode='hafta', state, products, token=0;
  const node=(tag,text='',cls='')=>{const n=document.createElement(tag);n.className=cls;n.textContent=text;return n};
  const btn=(title,fn)=>{const b=node('button',title);b.type='button';b.onclick=fn;return b};
  const fold=title=>{const d=node('details');d.append(node('summary',title));return d};
  const name=s=>s.replaceAll('_',' ').replace(/(^| )\w/g,c=>c.toUpperCase());
  const areas={ust:'Üstler',alt:'Altlar',dis:'Katmanlar',ayakkabi:'Ayakkabılar',aksesuar:'Aksesuarlar'};
  const goals={is:'İş',gunluk:'Günlük',date:'Akşam / Date',resmi:'Resmî'};
  const fmt=day=>new Date(day+'T12:00').toLocaleDateString('tr-TR',{day:'numeric',month:'short'});
  const img=i=>{const p=products[i],v=node('img');v.alt=p.ad;v.title=p.ad;v.src=p.webp;v.loading='lazy';return v};
  function look(c){
    const grid=node('div','','p-look');
    for(const i of c.ids)grid.append(img(i));
    return grid;
  }
  function values(){
    const v=Object.fromEntries(new FormData(f));
    for(const k of ['tek','hafif','ic'])v[k]=el[k].checked;
    return v;
  }
  function dates(){
    const base=el.ilk.value?new Date(el.ilk.value+'T12:00'):new Date();
    root.querySelectorAll('.p-day').forEach((n,i)=>{
      const d=new Date(base);d.setDate(d.getDate()+i);
      n.textContent=d.toLocaleDateString('tr-TR',{weekday:'short',day:'numeric',month:'short'});
    });
  }
  function persist(){
    if(demo)return;
    try{db.save(mode,state)}catch{status.textContent='Plan tarayıcıya kaydedilemedi.'}
  }
  async function tab(key){
    mode=key;token++;
    f.reset();f.querySelector('.primary').hidden=!!demo&&mode!=='hafta';out.replaceChildren();status.textContent='';
    root.querySelectorAll('[data-mode12]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode12===mode));
    root.querySelectorAll('[data-for12]').forEach(b=>b.hidden=b.dataset.for12!==({eksik:'seyahat',dolap:'hafta'}[mode]||mode));
    try{
      state=demo?structuredClone(demo[mode]):db.read()[mode]||{seed:0,locks:[],form:{tek:!!Dolap11.oku().tek}};
      for(const [k,v] of Object.entries(state.form))if(el[k])el[k][el[k].type==='checkbox'?'checked':'value']=v;
      if(mode==='etkinlik'&&state.form.ic===undefined){
        const v=el.etkin.selectedOptions[0].dataset;
        el.ic.checked=v.ic==='1';el.cikis.value=v.start.padStart(2,'0')+':00';el.donus.value=v.end.padStart(2,'0')+':00';
      }
      dates();
      if(state.data){
        if(!demo&&state.signature!==signature()){status.textContent='Dolap veya tercihler değişti. Planı yenile.';return}
        await catalog();
        if(mode===key)draw();
      }
    }catch{status.textContent='Kayıtlı plan açılamadı. Yeniden oluşturabilirsin.'}
  }
  function signature(){
    const d=Dolap11.oku();return JSON.stringify([d.ids,d.kapali,d.gun]);
  }
  async function catalog(){
    if(products)return;
    products=demo?demo.products:Object.fromEntries((await (await fetch('/dolap-urunler')).json()).map(p=>[p.id,p]));
  }
  async function run(day){
    const v=values(), n=++token;
    if(demo){
      if(mode!=='hafta'){status.textContent='Örnek tarih ve tahmin sabit. Canlı plan için uygulamayı aç.';return}
      for(const d of state.data.gunler)if((!day||d.tarih===day)&&!state.locks.includes(d.tarih)&&d.alternatif)
        [d.secim,d.alternatif]=[d.alternatif,d.secim];
      state.demoChanged=true;draw();return;
    }
    status.textContent='Hava durumuna uygun görünümler seçiliyor…';
    try{
      const d=Dolap11.oku(), sig=signature();
      const seed=state.seed+1;
      const body={...v,mod:mode,ic:mode==='etkinlik'&&v.ic,seed,ids:d.ids,kapali:d.kapali,
        cikis:Number(v.cikis.slice(0,2)),donus:Number(v.donus.slice(0,2)),
        amaclar:Array.from({length:7},(_,i)=>v['a'+i]),
        onceki:mode==='hafta'?db.fixed(state.data?.gunler||[],(state.data?.gunler||[]).map(d=>d.tarih)): {},
        kilit:mode==='hafta'?db.fixed(state.data?.gunler||[],state.locks,day):{}};
      const r=await fetch('/planla',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      const data=await r.json();await catalog();
      if(n!==token)return;
      if(!r.ok)throw Error(data.hata||'Plan oluşturulamadı.');
      if(signature()!==sig)throw Error('Dolabın değişti. Tekrar dene.');
      const locks=state.locks.filter(t=>data.gunler.some(g=>g.tarih===t&&g.secim&&!g.uyari));
      state={form:v,data,locks,seed,signature:sig,time:new Date().toLocaleString('tr-TR')};
      draw();persist();
    }catch(e){if(n===token)status.textContent=e.message||'Bağlantıyı kontrol et.'}
  }
  function pack(r){
    const box=fold('Bavul listesi · '+r.bavul.length+' parça');
    box.open=true;
    for(const [k,label] of Object.entries(areas)){
      const a=r.bavul.filter(p=>products[p.id].kategori===k);
      if(!a.length)continue;
      const group=fold(label+' · '+a.length);
      group.open=!!demo;
      for(const p of a){
        const row=node('div','','p-pack'), desc=node('div');
        desc.append(node('strong',products[p.id].ad),node('p',p.ana+' görünüm · Gün '+p.gun.join(', ')));
        const loss=fold('Çıkarırsam?');
        loss.append(node('p','Günlere göre '+p.kayip+' görünüm seçeneği kaybolur. İş için '+p.is_kayip+'.'));
        desc.append(loss);row.append(img(p.id),desc);group.append(row);
      }
      box.append(group);
    }
    out.append(box);
  }
  function draw(){
    const r=state.data, event=mode==='etkinlik', travel=mode==='seyahat'||mode==='eksik';
    out.replaceChildren();
    status.textContent=demo?'Örnek tahmin · Gerçek motor çıktıları':r.sehir+' · Kayıtlı tahmin '+state.time;
    out.append(node('h2',event?r.gunler[0].ad:travel?r.bavul.length+' parça · '+r.tam+'/'+r.gunler.length+' gün':
      state.demoChanged?'Güncellenen hafta':r.ana+' farklı görünüm · '+r.tam+'/7 gün'));
    if(!event&&!state.demoChanged&&r.en.length)out.append(node('p',r.tekrar+' parça tekrar kullanılıyor. En sık '+products[r.en[0][0]].ad+' ('+r.en[0][1]+' gün) · '+name(r.stil[0][0])));
    if(travel&&r.bavul.length)pack(r);
    if(!event){
      const gaps=r.gunler.filter(d=>!d.secim);
      if(gaps.length)out.append(node('p','Eksik günler · '+gaps.map(d=>fmt(d.tarih)).join(', ')));
    }
    const grid=node('div','','p-days');
    for(const d of r.gunler){
      const h=d.hava;
      for(const c of event&&d.secenek.length?d.secenek:[d.secim]){
        const card=node('article','','p-card');
        card.append(node('small',fmt(d.tarih)+' · '+d.gun+' · '+goals[d.amac]),
          node('h3',event?(c?.etiket||d.ad):d.ad));
        if(h){
          card.append(node('p',(h.lo??'—')+'° / '+(h.hi??'—')+'° · Yağış %'+h.y));
          if(h.saat.length)card.append(node('small',h.saat.map(([s,t])=>s+':00 '+t+'°').join(' · ')));
        }
        if(d.uyari)card.append(node('p',d.uyari));
        if(c){
          if(h.y>=50&&c.ids.some(i=>products[i].parca.toLocaleLowerCase('tr').includes('şemsiye')))
            card.append(node('small','Yağış için şemsiye eklendi.'));
          card.append(look(c),node('strong',name(c.stil)));
          if(window.studio13)card.append(btn('Kaydet · Giydim · Paylaş',()=>studio13.actions({ids:c.ids,ad:name(c.stil),amac:d.amac})));
          if(c.neden)card.append(node('p',c.neden));
          const details=fold('Parçalar');
          details.append(node('p',c.ids.map(i=>products[i].ad).join(' · ')));card.append(details);
          if(d.alternatif&&!event){
            const alt=fold('Alternatif');alt.append(look(d.alternatif));card.append(alt);
          }
          if(mode==='hafta'){
            const locked=state.locks.includes(d.tarih);
            const lock=btn(locked?'Kilidi aç':'Kilitle',()=>{
              state.locks=locked?state.locks.filter(x=>x!==d.tarih):state.locks.concat(d.tarih);draw();persist();
            });
            card.append(lock);if(!locked)card.append(btn('Günü yenile',()=>run(d.tarih)));
          }
        }else{
          card.append(node('p',d.not+(state.form.tek&&h?' Aktif dolap parçalarıyla tamamlanamadı.':'')));
          if(d.eksik)card.append(node('strong',products[d.eksik.id].ad+' eklersen +'+d.eksik.ana+' ana görünüm.'));
        }
        for(const msg of h?.notlar||[])card.append(node('p',msg));
        grid.append(card);
      }
    }
    out.append(grid);
  }
  f.onsubmit=e=>{e.preventDefault();run()};
  f.onchange=e=>{
    if(e.target===el.etkin){
      const v=el.etkin.selectedOptions[0].dataset;
      el.ic.checked=v.ic==='1';
      el.cikis.value=v.start.padStart(2,'0')+':00';
      el.donus.value=v.end.padStart(2,'0')+':00';
    }
    dates();token++;if(!demo){state.form=values();state.signature=null;persist();out.replaceChildren();status.textContent='Yeni tercihlerle plan oluştur.'}};
  root.querySelectorAll('[data-mode12]').forEach(b=>b.onclick=()=>tab(b.dataset.mode12));
  if(!demo)window.savedPlan13=async(key,tarih,ids)=>{
    const old=db.read()[key];
    if(!old?.data||!old.signature)throw Error('Önce bir plan oluştur.');
    const v=old.form,d=Dolap11.oku(),sig=signature();
    const body={...v,mod:key,seed:old.seed,ids:d.ids,kapali:d.kapali,
      ic:key==='etkinlik'&&v.ic,cikis:+v.cikis.slice(0,2),donus:+v.donus.slice(0,2),
      amaclar:Array.from({length:7},(_,i)=>v['a'+i]),ekle:{[tarih]:ids},
      kilit:key==='hafta'?db.fixed(old.data.gunler,[],tarih):{}};
    const response=await fetch('/planla',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const data=await response.json();
    if(!response.ok)throw Error(data.hata||'Plan doğrulanamadı.');
    if(sig!==signature())throw Error('Dolap değişti. Yeniden dene.');
    db.save(key,{...old,data,signature:sig,time:new Date().toLocaleString('tr-TR'),
      locks:key==='hafta'?[...new Set([...old.locks,tarih])]:[]});
    mode=key;location.hash='#haftam';
  };
  const enter=()=>{if(location.hash==='#haftam'||demo)tab(mode);else token++};
  window.addEventListener('hashchange',enter);
  window.addEventListener('storage',e=>{if(e.key==='ng-dolap11')enter()});
  enter();
})();
