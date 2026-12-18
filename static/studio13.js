(()=>{
  const $=s=>document.querySelector(s), host=$('#alan13');
  if(!host)return;
  const demo=window.demo13, money=new Intl.NumberFormat('tr-TR',{style:'currency',currency:'TRY'});
  const date=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
  const today=()=>date(new Date());
  const node=(t,v='',cls='')=>{const e=document.createElement(t);e.className=cls;e.textContent=v;return e};
  const dialog=node('dialog','','a13'), msg=node('p'), toast=node('p','','toast13');
  dialog.id='a-dialog';dialog.setAttribute('aria-label','Kombin işlemleri');
  for(const e of [msg,toast])e.setAttribute('role','status');
  document.body.append(dialog,toast);
  let timer,products,db,page='all',loading,profile={};
  const notice=s=>{
    if(dialog.open){msg.textContent=s;return}
    toast.textContent=s;clearTimeout(timer);timer=setTimeout(()=>toast.textContent='',3000);
  };
  const button=(label,fn)=>{
    const b=node('button',label);b.type='button';
    b.onclick=async()=>{try{await fn()}catch(e){notice(e.message)}};
    return b;
  };
  function modal(title){
    msg.textContent='';
    dialog.replaceChildren(button('Kapat',()=>dialog.close()),node('h2',title),msg);
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;dialog.querySelector('button').focus();
  }
  const goal={is:'İş',gunluk:'Günlük',resmi:'Resmî',date:'Date'};
  const styles=['Old Money','Smart Casual','Streetwear','Vintage','Elegant','Minimalist'];
  const code=s=>s.toLowerCase().replaceAll(' ','_');
  const closet=()=>demo?demo.ids:Dolap11.oku().ids;
  const plans=()=>demo?demo.plans:Plan12.read();
  const ids=f=>[...f.querySelectorAll('[data-uid]')].map(x=>+x.dataset.uid);
  function outfit(f){
    const label=f.querySelector('strong').textContent;
    const amac=f.closest('#ilham')?$('#kesfiltre').elements.amac.value:f.querySelector('.more13')?.dataset.purpose;
    return {ids:ids(f),ad:label,amac:goal[amac]||''};
  }
  function img(i){
    const e=node('img');e.loading='lazy';e.src=products[i].webp;e.alt=products[i].ad;return e;
  }
  function look(o){
    const e=node('div','','layout13');
    o.ids.forEach(i=>e.append(img(i)));return e;
  }
  function palette(items){
    const e=node('div','','palette13'),seen=new Set();
    for(const {ids} of items)for(const i of ids){
      const p=products[i];if(seen.has(p.renk)||seen.size>=7)continue;
      seen.add(p.renk);const dot=node('span');dot.style.background=p.hex;dot.title=p.renk;e.append(dot);
    }
    e.setAttribute('aria-label',[...seen].join(', '));e.setAttribute('role','img');return e;
  }
  function style(o){
    if(styles.includes(o.ad))return o.ad;
    const matches=styles.map(s=>[s,o.ids.filter(i=>products[i].stiller?.includes(code(s))).length]).sort((a,b)=>b[1]-a[1]);
    return matches[0][1]?matches[0][0]:'Kombin';
  }
  function frequent(a){
    const freq=new Map();for(const v of a)freq.set(v,(freq.get(v)||0)+1);
    return [...freq].sort((a,b)=>b[1]-a[1]);
  }
  function signal(x){
    if(demo)return;
    const list=x.saved.filter(o=>x.boards.some(b=>b.keys.includes(o.key)));
    const top=frequent(list.map(style))[0];
    const v=x.signal&&top?.[1]>=3?code(top[0]):'';
    document.cookie='ng_ilham='+v+'; Path=/; SameSite=Strict; Max-Age='+(v?2592000:0)+(location.protocol==='https:'?'; Secure':'');
    $('#neden13').textContent='Koleksiyon, hava, stil ve amaç filtrelerin önce gelir. '+(v?'Kişiselleştirme açıkken panolarındaki '+top[0]+' kayıtları profilini en fazla bir puan etkileyebilir.':'Kişiselleştirme açıksa Style DNA ve son oyların uygun seçenekleri sıralamaya yardım eder.');
  }
  function styleCard(x){
    const box=node('section','','panel13'),a=x.saved;
    box.append(node('h3','Benim Tarzım'));
    const hasDNA=Object.keys(profile).length>0;
    const counts=frequent(a.map(style));
    const ranking=hasDNA?styles.map(s=>[s,profile[code(s)]]).sort((a,b)=>b[1]-a[1]):counts;
    if(hasDNA||a.length>=3){
      box.append(node('small',hasDNA?'Style DNA':'Kaydedilen görünümler'));
      for(const [s,n] of ranking.slice(0,3)){
        const row=node('label',s,'bar13'),bar=node('progress');
        bar.max=hasDNA?100:a.length;bar.value=n;
        row.append(bar,node('span',hasDNA?'%'+n:n));box.append(row);
      }
    }
    if(a.length>=3){
      const colors=frequent(a.flatMap(o=>o.ids.map(i=>products[i].renk))).slice(0,5);
      const byColor=new Map(a.flatMap(o=>o.ids).map(i=>[products[i].renk,i]));
      box.append(node('h4','En sık kaydettiğin renkler'),palette([{ids:colors.map(([c])=>byColor.get(c))}]),node('small',colors.map(([c])=>c).join(' · ')));
      const layers=a.filter(o=>o.ids.some(i=>products[i].kategori==='dis')).length;
      box.append(node('p',a.length+' görünümün '+layers+' tanesinde dış katman var.'));
      const recent=demo?demo.votes:yerelOku(localStorage,'ne-giysem-oylar',[],Array.isArray);
      const likes=recent.filter(s=>typeof s==='string'&&s.startsWith('p')).map(s=>s.slice(1).split('-').map(Number)).filter(ids=>ids.every(i=>products[i]));
      if(likes.length>=3)box.append(node('p','Son beğenilerinde '+frequent(likes.map(ids=>style({ids})))[0][0]+' öne çıkıyor.'));
    }else box.append(node('p','Tarzını tanımak için birkaç görünüm daha kaydet.'));
    const prefs=node('details');
    prefs.append(node('summary','Stil tercihleri'),node('p','Aynı stilde üç pano kaydı, Style DNA dağılımını en fazla 1 puan etkileyebilir.'),
      button(x.signal?'Pano etkisini sıfırla ve kapat':'Pano etkisini aç',()=>{db.change(s=>s.signal=!s.signal);signal(db.read());home()}));
    box.append(prefs);return box;
  }
  function covers(x,limit){
    const grid=node('div','','boards13');
    if(!x.boards.length){
      const empty=node('div','','panel13');
      empty.append(node('p','Sevdiğin görünümler için ilk panonu oluştur.'),button('İlk panonu oluştur',newBoard));
      grid.append(empty);
    }
    for(const b of x.boards.slice(0,limit)){
      const arr=x.saved.filter(o=>b.keys.includes(o.key));
      const cover=button('',()=>{page=b.id;render();host.scrollIntoView({block:'start'})});
      cover.className='board13';
      const mosaic=node('div','','mosaic13');
      const items=[...new Set(arr.flatMap(o=>o.ids))];
      if(items.length){
        const layers=items.filter(i=>['dis','ust'].includes(products[i].kategori));
        for(const i of [...new Set([...layers.slice(0,1),...items.filter(i=>!layers.includes(i)),...layers])].slice(0,3))mosaic.append(img(i));
      }else mosaic.append(node('span','Görünüm ekle'));
      cover.append(mosaic,node('strong',b.title),node('small',arr.length+' görünüm'+(arr.length?' · '+frequent(arr.map(style))[0][0]:'')),palette(arr));
      grid.append(cover);
    }
    return grid;
  }
  async function init(){
    if(db)return;
    if(!loading)loading=(async()=>{
      products=demo?demo.products:Object.fromEntries((await (await fetch('/dolap-urunler')).json()).map(p=>[p.id,p]));
      const storage=demo?{getItem:()=>JSON.stringify(demo.data),setItem:(_,s)=>demo.data=JSON.parse(s)}:localStorage;
      db=alan13(storage,products);db.read();studio13.store=db;
      signal(db.read());mark();
    })().catch(e=>{loading=null;db=null;throw e});
    return loading;
  }
  function mark(){
    if(!db)return;
    const keys=new Set(db.read().saved.map(o=>o.key));
    document.querySelectorAll('figure .bookmark').forEach(b=>{
      const on=keys.has(db.main(ids(b.closest('figure'))));
      b.classList.toggle('marked',on);b.setAttribute('aria-pressed',on);
      b.title=on?'Kaydı yönet':'Kaydet';b.setAttribute('aria-label',b.title);
    });
  }
  function refresh(){
    mark();signal(db.read());
    if(demo||location.hash==='#kayitlar')render();
    if(demo||location.hash==='#dolap-panel')cost();
  }
  async function bookmark(b){
    try{
      await init();
      const o=outfit(b.closest('figure'));
      if(db.read().saved.some(s=>s.key===db.main(o.ids)))return actions(o);
      db.save(o);refresh();notice('Görünüm kaydedildi.');
    }catch{notice('Kayıt yapılamadı. Tarayıcı depolamasını kontrol et.')}
  }
  function newBoard(){
    const title=prompt('Pano adı');
    if(!title)return;
    db.board(Date.now().toString(),title);refresh();
  }
  function render(){
    const x=db.read(),board=x.boards.find(b=>b.id===page),list=board?x.saved.filter(o=>board.keys.includes(o.key)):x.saved;
    const nav=node('div','','nav13');
    for(const [key,label] of [['all','Kombinler'],['boards','Panolar']]){
      const b=button(label,()=>{page=key;render()});
      b.setAttribute('aria-pressed',page===key||(key==='boards'&&!!board));nav.append(b);
    }
    nav.append(button('Pano oluştur',()=>{page='boards';newBoard()}));
    host.replaceChildren(nav);
    const grid=node('div','','saved13');
    if(page==='boards'){host.append(covers(x));return}
    if(board)host.append(node('h3',board.title),button('Adını değiştir',()=>{
      const v=prompt('Pano adı',board.title);if(v){db.board(page,v);render()}
    }),button('Panoyu sil',()=>{if(confirm('Pano silinsin mi? Kombinlerin korunur.')){db.board(page,null);page='boards';refresh()}}));
    if(!list.length)host.append(node('p',board?'Kayıtlı bir görünümü açıp bu panoyu seç.':'Henüz kombin kaydetmedin. Keşfet’te beğendiğin görünümleri burada biriktirebilirsin.'));
    host.append(grid);
    let offset=0;
    const more=button('Tümünü gör',()=>batch(list.length));host.append(more);
    function batch(n){
      for(const o of list.slice(offset,n)){
        const card=node('article','','savedCard13'),tile=button('',()=>actions(o));
        tile.className='cover13';
        tile.append(look(o),node('strong',style(o)),palette([o]));
        const wear=button('',()=>{
          const day=today(),undo=wear.dataset.day===day;
          db.wear(o.ids,day,undo);
          update();cost();notice(undo?'Kullanım kaydı geri alındı.':'Bugünkü kullanım kaydedildi.');
        });
        function update(){
          const day=today(),worn=db.read().wear.some(w=>w.date===day&&w.key===o.key);
          wear.dataset.day=worn?day:'';
          wear.textContent=worn?'Giydim · Geri al':'Bugün giydim';
          wear.setAttribute('aria-pressed',worn);
        }
        update();wear.className='wear13';
        card.append(tile,wear,button('Plana ekle',()=>toPlan(o)));grid.append(card);
      }
      offset=n;more.hidden=offset>=list.length;
    }
    batch(board?8:4);
    if(!board){
      host.append(node('h3','İlham panoları'),covers(x,3));
      const panels=node('div','','panels13'),usage=node('div');usage.id='use13';
      panels.append(styleCard(x),usage);host.append(panels);cost();
    }
  }
  async function home(){
    try{
      await init();
      profile=demo?demo.profile:(await (await fetch('/stil-dna')).json()).oran;
      render();
    }catch{host.textContent='Kayıtlar şu an açılamıyor.'}
  }
  async function actions(o){
    await init();
    const k=db.main(o.ids),x=db.read(),saved=x.saved.find(s=>s.key===k),day=today();
    const worn=x.wear.some(w=>w.date===day&&w.key===k);
    modal(style(o));
    dialog.append(look(o),node('p',o.ids.map(i=>products[i].ad).join(' · ')),palette([o]));
    if(saved)dialog.append(button('Kaydı sil',()=>{
      if(confirm('Ana görünüm kayıtlardan ve panolardan çıkarılsın mı?')){db.remove(k);refresh();dialog.close()}
    }));
    else dialog.append(button('Kaydet',()=>{db.save(o);refresh();actions(o)}));
    dialog.append(button(worn?'Bugünkü kaydı geri al':'Bugün giydim',()=>{
      db.wear(o.ids,day,worn);refresh();actions(o).then(()=>notice(worn?'Kayıt geri alındı.':'Bugünkü kullanım kaydedildi.'));
    }),button('Paylaş · PNG',()=>share(o)));
    if(!saved)return;
    dialog.append(node('h3','İlham panoları'),button('Yeni pano',()=>{newBoard();actions(o)}));
    for(const b of x.boards){
      const on=b.keys.includes(k),btn=button((on?'✓ ':'+ ')+b.title,()=>{
        db.member(b.id,k,!on);btn.textContent=(!on?'✓ ':'+ ')+b.title;refresh();actions(o);
      });btn.setAttribute('aria-pressed',on);dialog.append(btn);
    }
    dialog.append(button('Plana ekle',()=>toPlan(o)));
  }
  function toPlan(o){
    modal('Plana ekle');
    const select=node('select');select.setAttribute('aria-label','Hedef gün');
    for(const key of ['hafta','etkinlik']){
      for(const d of plans()[key]?.data?.gunler||[])select.add(new Option((key==='hafta'?'Hafta':'Etkinlik')+' · '+d.tarih+' · '+d.ad,key+'|'+d.tarih));
    }
    if(!select.length)dialog.append(node('p','Önce Planla bölümünde bir hafta veya etkinlik oluştur.'),button('Planla’ya git',()=>{dialog.close();location.hash='#haftam'}));
    else dialog.append(select,button('Uygunluğu kontrol et ve ekle',async()=>{
      const [key,day]=select.value.split('|');
      if(demo){notice(demo.validation[o.key]?.[key+'|'+day]||'Bu örnek için doğrulama bulunmuyor.');return}
      msg.textContent='Hava ve parçalar kontrol ediliyor…';
      await savedPlan13(key,day,o.ids);dialog.close();
    }));
  }
  async function share(o){
    modal('Paylaşım kartı');
    const card=db.share(o),canvas=node('canvas');
    canvas.width=1080;canvas.height=1920;canvas.setAttribute('aria-label',card.items.map(p=>p.ad).join(', '));
    const c=canvas.getContext('2d'),label=(v,x,y,size)=>{
      c.fillStyle='#19191b';c.font='600 '+size+'px Arial';c.fillText(v,x,y,930);
    };
    dialog.append(node('p','Yalnızca ürünler, stil ve renkler paylaşılır.'),
      button(db.read().showPurpose?'Amacı gizle':'Amacı göster',()=>{db.change(s=>s.showPurpose=!s.showPurpose);share(o)}));
    try{
      c.fillStyle='#f6f6f7';c.fillRect(0,0,1080,1920);
      label(card.title,68,108,48);label(style(o),68,225,80);
      if(card.goal)label(card.goal,70,295,38);
      const rows=Math.ceil(card.items.length/2),h=1160/rows;
      const images=await Promise.all(o.ids.map(async i=>{
        const v=img(i);v.loading='eager';await v.decode();return v;
      }));
      images.forEach((im,j)=>{
        const scale=Math.min(430/im.naturalWidth,(h-20)/im.naturalHeight);
        const w=im.naturalWidth*scale,v=im.naturalHeight*scale;
        const x=(j===images.length-1&&j%2===0)?540:290+500*(j%2);
        c.drawImage(im,x-w/2,320+Math.floor(j/2)*h+(h-v)/2,w,v);
      });
      [...new Set(card.items.map(i=>i.hex))].forEach((hex,j)=>{
        c.beginPath();c.fillStyle=hex;c.arc(100+j*74,1550,28,0,Math.PI*2);c.fill();c.stroke();
      });
      for(let i=0;i<card.items.length;i+=2)label(card.items.slice(i,i+2).map(p=>p.ad).join('  ·  '),68,1640+i*22,32);
      const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
      if(!blob)throw Error();
      const link=node('a','PNG indir');link.download='ne-giysem.png';link.href=URL.createObjectURL(blob);
      if(!dialog.open||dialog.querySelector('h2').textContent!=='Paylaşım kartı'){URL.revokeObjectURL(link.href);return}
      dialog.addEventListener('close',()=>URL.revokeObjectURL(link.href),{once:true});
      dialog.append(canvas,link);
      if(typeof File==='function'){
        const file=new File([blob],link.download,{type:'image/png'});
        if(fileShare13(navigator,file))dialog.append(button('Cihazda paylaş',async()=>{
          try{await navigator.share({files:[file]})}catch(e){if(e.name!=='AbortError')notice('PNG indir seçeneğini kullanabilirsin.')}
        }));
      }
    }catch{
      dialog.append(look(o),node('p','PNG oluşturulamadı. Ürün listesini kopyalayabilirsin.'),node('p',card.items.map(i=>i.ad).join(' · ')));
    }
  }
  function report(){
    const x=db.read(),owned=closet().filter(i=>products[i]),stats=db.stats(owned).sort((a,b)=>b.count-a.count);
    const priced=stats.filter(p=>p.cpw!==null).sort((a,b)=>a.cpw-b.cpw);
    const used=stats.filter(p=>p.count);
    const month=new Set(x.wear.filter(w=>w.date.slice(0,7)===today().slice(0,7)).flatMap(w=>w.ids));
    return {x,owned,stats,priced,used,month:owned.filter(i=>month.has(i)).length};
  }
  function cost(){
    const boxes=[...document.querySelectorAll('#cost13,#use13')];
    if(!db||!boxes.length)return;
    const {owned,stats,used,priced,month}=report();
    for(const box of boxes){
      const panel=node('section','','panel13');
      panel.append(node('h3','Gardırop Kullanımın'));
      if(!used.length)panel.append(node('p','İlk kullanımını kaydetmek için bir görünümde “Bugün giydim”i seç.'));
      const metrics=node('dl','','metrics13');
      function metric(k,v){metrics.append(node('dt',k),node('dd',v))}
      metric('Bu ay giyilen',month+' parça');
      if(used.length)metric('En çok giyilen',products[used[0].i].ad+' · '+used[0].count+' gün');
      metric('Henüz kullanılmayan',stats.length-used.length+' parça');
      if(priced.length)metric('En iyi kullanım maliyeti',products[priced[0].i].ad+' · '+money.format(priced[0].cpw));
      panel.append(metrics);
      const days=plans().hafta?.data?.gunler?.filter(d=>d.secim)||[];
      if(days.length){
        const own=days.filter(d=>d.secim.ids.every(i=>owned.includes(i)));
        const keys=new Set(own.map(d=>db.main(d.secim.ids)));
        const week=node('div','','week13');
        week.append(node('strong','Kayıtlı haftan'),node('p',own.length+'/'+days.length+' gün tamamen dolabından. Yeni parça gerektirmeyen '+keys.size+' farklı ana görünüm.'));
        panel.append(week);
      }
      panel.append(button('Detayları Gör',()=>usageList()));
      box.replaceChildren(panel);
    }
  }
  function usageList(filter='most',expanded=false){
    modal('Gardırop Kullanımın');
    const {stats,used,x,priced}=report();
    const choices=[['most','En çok giyilen',stats],['low','Az kullanılan',[...used].reverse()],
      ['never','Henüz kullanılmayan',stats.filter(p=>!p.count)],['price','Kullanım maliyeti',priced]];
    const select=node('select');select.setAttribute('aria-label','Kullanım filtresi');select.id='filter13';
    for(const [id,label] of choices)select.add(new Option(label,id));
    select.value=filter;select.onchange=()=>{usageList(select.value);$('#filter13').focus()};
    const list=choices.find(c=>c[0]===filter)[2], grid=node('div','','usage13');
    dialog.append(select,grid);
    if(filter==='low')dialog.append(node('small','Kullanım kaydı olanlar, en az giyilenden başlayarak.'));
    if(!list.length)grid.append(node('p',filter==='price'?'Hesaplamak için fiyat ve kullanım kaydı gerekli.':'Bu filtrede parça yok.'));
    for(const p of list.slice(0,expanded?list.length:6)){
      const b=button('',()=>product(p.i,filter,expanded));
      const text=node('span');
      text.append(node('strong',products[p.i].ad),node('small',(p.count?p.count+' kez giyildi':'Henüz kullanılmadı')+(p.cpw!==null?' · '+money.format(p.cpw)+'/kullanım':'')));
      if(!x.price[p.i])text.append(node('small','Fiyat ekle'));
      if(p.last&&new Date(today())-new Date(p.last)>=30*86400000)text.append(node('small','Son kayıt · '+p.last));
      b.append(img(p.i),text);grid.append(b);
    }
    if(!expanded&&list.length>6)dialog.append(button('Tümünü gör',()=>usageList(filter,true)));
    if(x.wear.length){
      const records=node('details');
      records.append(node('summary','Kullanım geçmişi · '+x.wear.length));
      records.ontoggle=()=>{
        if(!records.open||records.childElementCount>1)return;
        for(const w of x.wear.slice().reverse()){
          records.append(node('p',w.date+' · '+w.ids.map(i=>products[i]?.ad).join(', ')),button('Kaydı geri al',()=>{
            db.wear(w.ids,w.date,true);refresh();usageList(filter,expanded);
          }));
        }
        records.append(button('Kullanım geçmişini temizle',()=>{
          if(confirm('Yalnızca kullanım geçmişi silinsin mi?')){db.change(v=>v.wear=[]);refresh();usageList()}
        }));
      };
      dialog.append(records);
    }
  }
  function product(i,filter,expanded){
    const x=db.read(),p=db.stats([i])[0];
    modal(products[i].ad);
    const photo=img(i);photo.className='product13';
    const price=node('input'),label=node('label','Satın alma fiyatı (TL)');
    price.type='number';price.min='0';price.step='0.01';price.placeholder='İsteğe bağlı';
    price.value=x.price[i]?x.price[i].amount/100:'';
    label.append(price);
    dialog.append(button('← Kullanım detayları',()=>usageList(filter,expanded)),photo,
      node('p',p.count?p.count+' kez giyildi':'Henüz kullanılmadı'),
      node('strong',p.cpw===null?'Kullanım maliyeti için fiyat ve kullanım gerekli.':money.format(p.cpw)+' / kullanım'),
      label,button('Fiyatı kaydet',()=>{
        if(!price.reportValidity())return;
        db.price(i,price.value);cost();product(i,filter,expanded);notice(price.value?'Fiyat kaydedildi.':'Fiyat kaldırıldı.');
      }),node('h3','Kullanım geçmişi'));
    const dates=[...new Set(x.wear.filter(w=>w.ids.includes(i)).map(w=>w.date))].sort().reverse();
    dialog.append(node('p',dates.join(' · ')||'Henüz kayıt yok.'));
  }
  window.studio13={home,actions,bookmark,mark};
  document.addEventListener('tercih-degisti',()=>{if(location.hash==='#kayitlar')home()});
  document.addEventListener('click',e=>{
    const b=e.target.closest('.more13');if(b)actions(outfit(b.closest('figure'))).catch(()=>notice('Ürünler yüklenemedi.'));
  });
  $('#cost13')?.parentElement.addEventListener('toggle',async e=>{
    if(!e.target.open)return;
    try{await init();cost()}catch{$('#cost13').textContent='Kullanım kayıtları açılamadı. Tarayıcı depolamasını kontrol et.'}
  });
  document.addEventListener('dolap13',()=>{if(db)cost()});
  window.addEventListener('storage',e=>{if(e.key==='ng-alan-v1'&&db)refresh()});
  if(demo)home().then(cost);
  else try{
    if(localStorage.getItem('ng-alan-v1')||localStorage.getItem('ne-giysem-panolar'))init().catch(()=>notice('Kayıtlar açılamadı.'));
  }catch{notice('Yerel depolama kapalı.')}
})();
