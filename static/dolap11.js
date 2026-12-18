const oku11=typeof module==='undefined'?globalThis.yerelOku:require('./yerel.js');
const Dolap11 = {
  gun(d=new Date()){return [d.getFullYear(),d.getMonth()+1,d.getDate()].join('-')},
  oku(){
    const x=oku11(localStorage,'ng-dolap11',{},v=>Array.isArray(v?.ids)&&v.ids.every(Number.isInteger));
    if(!Array.isArray(x.ids))x.ids=[];
    if(x.gun!==this.gun()||!Array.isArray(x.kapali))x.kapali=[];
    x.gun=this.gun();
    return x;
  },
  degistir(key,id){
    const x=this.oku(), s=new Set(x[key]);
    if(s.has(id))s.delete(id);else s.add(id);
    x[key]=[...s];
    if(key==='ids')x.kapali=x.kapali.filter(i=>i!==id);
    this.yaz(x);
  },
  yaz(x){localStorage.setItem('ng-dolap11',JSON.stringify(x))}
};
if(typeof module!=='undefined')module.exports=Dolap11;
else (()=>{
  const $=id=>document.getElementById(id), root=$('zeki');
  if(!root)return;
  const {grup,stil,amac,t,y}=root.dataset;
  const db=Dolap11, log=$('durum11'), output=$('rapor11');
  const labels={kadin:'Kadın',erkek:'Erkek',hepsi:'Unisex',gunluk:'Günlük',is:'İş',resmi:'Resmî',date:'Date'};
  const text=s=>labels[s]||s.replaceAll('_',' ');
  const names=a=>a.map(text).join(' · ')||'—';
  const item=(tag,title='',cls='')=>{
    const e=document.createElement(tag);e.className=cls;e.textContent=title;return e;
  };
  function button(title,fn){
    const b=item('button',title);
    b.onclick=()=>{try{fn()}catch{log.textContent='Tercih kaydedilemedi. Tarayıcı depolamasını kontrol et.'}};
    return b;
  }
  let map,loading,limit=12,version=0,last='',cursor=0;
  async function init(){
    if(location.hash!=='#dolap-panel')return;
    $('eski11').hidden=true;
    try{
      loading??=fetch('/dolap-urunler').then(r=>r.json());
      map=new Map((await loading).map(p=>[p.id,p]));
      render();
    }catch{loading=null;log.textContent='Katalog açılamadı. Bağlantıyı ve tarayıcı depolamasını kontrol et.'}
  }
  function tile(id,mode=''){
    const p=map.get(id), box=item('div','','tile11'), img=item('img');
    img.src=p.webp;img.alt=p.ad;img.loading='lazy';
    box.append(img,item('strong',p.ad));
    if(!mode)return box;
    const x=db.oku(), own=x.ids.includes(id), off=x.kapali.includes(id);
    if(mode==='list'){
      box.append(item('small',[KATEGORILER[p.kategori],text(p.cinsiyet),p.malzeme,names(p.stiller),names(p.hava)].filter(Boolean).join(' · ')));
    }
    if(mode==='list'||mode==='add'){
      box.append(button(own?'Dolabımdan çıkar':'Dolabımda var',()=>{db.degistir('ids',id);render()}));
    }
    if(own && (mode==='list'||mode==='wear')){
      box.append(button(off?'Tekrar kullan':'Bugün kullanamıyorum',()=>{
        db.degistir('kapali',id);render();if(mode==='wear')run(false);
      }));
      if(off)box.append(item('small','Bugün kapalı'));
    }
    return box;
  }
  function row(ids,mode){
    const r=item('div','','raf');
    ids.forEach(i=>r.append(tile(i,mode)));return r;
  }
  function browse(){
    const q=$('ara11').value.toLocaleLowerCase('tr').trim().split(/\s+/);
    const a=[...map.values()].filter(p=>{
      const val=[p.ad,p.malzeme,text(p.cinsiyet),names(p.stiller),KATEGORILER[p.kategori]].join(' ').toLocaleLowerCase('tr');
      return q.every(w=>val.includes(w));
    });
    $('urun11').replaceChildren(...a.slice(0,limit).map(p=>tile(p.id,'list')));
    $('devam11').hidden=a.length<=limit;
  }
  function render(){
    version++;output.replaceChildren();log.textContent='';
    const x=db.oku();
    $('tek11').checked=!!x.tek;
    $('eski11').hidden=!!x.tek;
    $('dolap-kombin').replaceChildren();
    $('boy11').value=x.hedef||12;
    $('ozet11').textContent=x.ids.length+' parça · '+(x.ids.length-x.kapali.length)+' aktif · '+x.kapali.length+' bugün kapalı';
    $('elde11').replaceChildren(...x.ids.filter(i=>map.has(i)).map(i=>tile(i,'list')));
    browse();
    document.dispatchEvent(new Event("dolap13"));
  }
  function result(r,x){
    if(r.hata){log.textContent=r.hata;return}
    const keys=Object.keys(r.stiller).sort((a,b)=>r.stiller[b]-r.stiller[a]);
    if(r.ids){
      output.append(item('h3','Kapsül · '+r.ids.length+' parça'),row(r.ids,'add'));
    }else if(r.sayi){
      const key=JSON.stringify(r.kombinler);
      cursor=last===key?(cursor+1)%r.kombinler.length:0;last=key;
      output.append(item('h3','Sadece dolabından'),row(r.kombinler[cursor],'wear'));
    }else{
      output.append(item('p','Bu koşullarda dolabından tam kombin oluşturamıyorum.'));
      if(r.oneriler.length){
        const o=r.oneriler[0];
        output.append(item('strong',map.get(o.id).ad+' eklersen kombin tamamlanabilir.'));
        if(!x.tek)output.append(item('p','Katalogdan tamamlanan örnek'),row(o.ornek[0],'wear'));
      }
    }
    const health=item('details');
    health.append(item('summary','Dolap sağlığı · '+r.aktif+' aktif parça · '+r.ana+' ana görünüm · '+r.sayi+' varyasyon'),
      item('p','Stiller · '+names(keys)),item('p','Amaçlar · '+names(r.amaclar)));
    const counts=Object.entries(r.kullanim).sort((a,b)=>a[1]-b[1]);
    const best=Object.entries(r.kilit).sort((a,b)=>b[1]-a[1])[0];
    if(best)health.append(item('p',map.get(+best[0]).ad+' olmadan '+best[1]+' ana görünüm eksilir.'));
    if(counts.length)health.append(item('p','En az eşleşen · '+map.get(+counts[0][0]).ad+' ('+counts[0][1]+')'));
    if(r.eksik.length)health.append(item('p','Eksik · '+r.eksik.map(s=>KATEGORILER[s]||s).join(' · ')));
    for(const [key,n] of Object.entries(r.yogun))health.append(item('p',text(key)+' yoğunluğu yüksek · '+n+' parça'));
    if(!r.ids){
      output.append(item('h3','Dolabını Tamamla'));
      if(!r.oneriler.length)output.append(item('p','Tek parçayla açılan yeni kombin yok.'));
      r.oneriler.forEach((o,index)=>{
        const card=item('article','',index?'idea11':'idea11 hero11');
        const p=map.get(o.id), img=item('img');
        img.src=p.webp;img.alt=p.ad;img.loading='lazy';
        const box=item('div');
        if(!index)box.append(item('small','Dolabındaki en değerli eksik'));
        box.append(item('h4',p.ad),item('strong',o.ana?'+'+o.ana+' yeni ana görünüm':'Mevcut görünümlere alternatif'),
          item('p',o.sayi+' kullanım varyasyonu · '+Object.keys(o.stiller).length+' stil · '+o.amaclar.length+' amaç'));
        const parts=[...new Set(o.ornek.flat().filter(i=>i!==o.id).map(i=>map.get(i).parca))];
        box.append(item('p','Dolabındaki şu parçalarla eşleşiyor · '+parts.slice(0,5).join(', ')));
        if(o.benzer)box.append(item('small','Dolabında benzeri var · '+o.benzer));
        const details=item('details');
        details.append(item('summary','Bu parçayla neler giyebilirim?'));
        details.ontoggle=()=>{
          if(!details.open||details.childElementCount>1)return;
          o.gruplar.forEach((g,n)=>{
            const look=item('section','','look11');
            look.append(item('strong','Görünüm '+(n+1)+(g.yeni?' · Yeni':' · Alternatif')),
              item('p',names(g.stiller)+' / '+names(g.amaclar)));
            const board=row(g.ids[0]);look.append(board);
            if(g.adet>1){
              const opts=item('select');opts.setAttribute('aria-label','Görünüm '+(n+1)+' varyasyonu');
              g.ids.forEach((ids,j)=>{
                const diff=ids.filter(i=>!g.ids.every(a=>a.includes(i)));
                opts.add(new Option((j+1)+' · '+diff.map(i=>map.get(i).ad).join(' + '),j));
              });
              opts.onchange=()=>board.replaceChildren(...g.ids[+opts.value].map(i=>tile(i)));
              look.append(opts,item('small',g.ids.length+' / '+g.adet+' varyasyon'));
            }
            details.append(look);
          });
          if(o.ana>o.gruplar.length)details.append(item('small','İlk '+o.gruplar.length+' görünüm gösteriliyor.'));
        };
        card.append(img,box,details);output.append(card);
      });
    }
    output.append(health);
  }
  async function run(kapsul){
    if(!map)return;
    const current=++version;
    output.replaceChildren();log.textContent='Dolabındaki parçalar eşleştiriliyor…';
    try{
      const x=db.oku();
      const r=await fetch('/dolap-analiz?'+new URLSearchParams({cinsiyet:grup,stil,amac}),{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({ids:x.ids,kapali:x.kapali,t:+t,y:+y,kapsul,hedef:x.hedef||12})});
      if(!r.ok)throw Error();
      const data=await r.json();
      if(current!==version)return;
      log.textContent='';result(data,x);
    }catch{if(current===version)log.textContent='Analiz tamamlanamadı. Bağlantını kontrol et.'}
  }
  $('ara11').oninput=()=>{limit=12;if(map)browse()};
  $('devam11').onclick=()=>{limit+=12;if(map)browse()};
  $('hesap11').onclick=()=>run(false);
  $('kapsul11').onclick=()=>run(true);
  $('boy11').onchange=$('tek11').onchange=()=>{
    try{db.yaz({...db.oku(),tek:$('tek11').checked,hedef:+$('boy11').value});render()}
    catch{log.textContent='Ayarlar kaydedilemedi.'}
  };
  $('detay').addEventListener('dolap-urun',e=>{
    const id=e.detail;
    $('modal11')?.remove();
    const b=button('',()=>{
      db.degistir('ids',id);label();
      if(map)render();
    });
    b.id='modal11';b.className='primary';
    function label(){b.textContent=db.oku().ids.includes(id)?'Dolabımdan çıkar':'Dolabımda var'}
    try{label();$('detay').append(b)}catch{b.remove()}
  });
  window.addEventListener('hashchange',init);
  window.addEventListener('storage',e=>{if(e.key==='ng-dolap11')init()});
  init();
})();
