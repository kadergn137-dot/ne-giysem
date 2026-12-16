const names=['Old Money','Streetwear','Smart Casual','Minimalist','Vintage','Elegant'];
const styleNames=['Zamansız çizgiler','Sokağın ritmi','Yeni klasikler','Yalın formlar','Şehirde retro','Zarif dokular'];
const paths={
sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0',
moon:'M20.8 14A9 9 0 0 1 10 3a9.1 9.1 0 1 0 10.8 11Z',
screen:'M3 4h18v13H3zM12 17v4m-4 0h8',
grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
compass:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M16 8l-2 6-6 2 2-6z',
save:'M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1Z',
right:'M4 12h16m-6-6 6 6-6 6',left:'M20 12H4m6-6-6 6 6 6',
close:'M5 5l14 14M5 19 19 5',expand:'M14 4h6v6M20 4l-7 7m-3 9H4v-6m0 6 7-7',
shuffle:'M3 6h3c5 0 7 12 12 12h3m-3-3 3 3-3 3M3 18h3q2 0 4-3m4-6q2-3 4-3h3m-3-3 3 3-3 3',
cloud:'M6 19a4 4 0 0 1 0-8 6 6 0 0 1 11.6 1A3.5 3.5 0 1 1 18 19Z',
stack:'M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5',
pin:'M20 10q0 5-8 12-8-7-8-12a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0'
};
const icon=n=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[n]+'"/></svg>';
function themes(){return '<div class="themes" role="group" aria-label="Tema">'+['light','dark','system'].map((v,i)=>{
 const label=['Açık tema','Koyu tema','Sistem teması'][i];
 return '<button title="'+label+'" aria-label="'+label+'" data-theme="'+v+'">'+icon(['sun','moon','screen'][i])+'</button>'
}).join('')+'</div>'}
if(window!==parent)document.addEventListener('click',e=>{if(e.target.closest('.wordmark,footer a')){e.preventDefault();window.open('index.html','_blank','noopener')}});
const $=s=>document.querySelector(s),root=$('#app'),modal=$('dialog'),type=document.body.className;
const num=n=>String(n).padStart(2,'0');
const order=[41,49,21,51,16,31,22,12,50,2,35,42,23,52,11,1,30,46,10,59,26,5,19,39];
const deck=[...order,...looks.map(l=>l.id).filter(id=>!order.includes(id))].map(id=>looks[id]);
let current=41,style=-1,temp=0,view='today',limit=16,notice;
const saved=new Set(read('ng-prototip-favoriler','').split(',').filter(Boolean).map(Number));
function button(action,label,ic,text='',cls=''){
 return `<button data-action="${action}" class="${cls}" title="${label}" aria-label="${label}">${icon(ic)}${text}</button>`
}
function save(id){
 const on=saved.has(id);
 return button('save:'+id,on?'Kaydedilenlerden çıkar':'Kaydet','save','','bookmark'+(on?' marked':''))
}
function photo(id,lazy=true){return `<img ${lazy?'loading="lazy"':''} src="../../public/urunler/${id}.webp" alt="${items[id][0]}">`}
function board(l,live=false){
 const acc=l.ids.filter(i=>items[i][1]==='aksesuar'),main=l.ids.filter(i=>!acc.includes(i));
 const cats=main.map(i=>items[i][1]);
 function piece(id){
 const tag=live?'button':'span';
 return `<${tag} class="item ${items[id][1]}" ${live?'data-action="product:'+id+'"':''}>${photo(id,!live)}${live&&type==='editorial'?'<b>'+num(l.ids.indexOf(id)+1)+'</b>':''}</${tag}>`
 }
 return `<div class="flat ${cats.includes('dis')?'layers':''} ${cats.includes('alt')?'':'dress'}">${main.map(piece).join('')}${acc.length?'<div class="extras">'+acc.map(piece).join('')+'</div>':''}</div>`
}
function dots(l){return '<div class="dots">'+[...new Set(l.ids.map(i=>items[i][2]))].map(c=>'<i style="background:'+c+'"></i>').join('')+'</div>'}
function pool(){return deck.filter(l=>(style<0||l.style===style)&&(!temp||temp===l.temp)&&(view!=='saved'||saved.has(l.id)))}
function filters(){
 const chips=type==='studio';
 const opts=(list,val)=>list.map(([v,name])=>`<option value="${v}" ${v===val?'selected':''}>${name}</option>`).join('');
 const styles=[[-1,'Tüm stiller'],...names.map((n,i)=>[i,n])];
 return `<div class="filters">${chips?'<div class="chips">'+styles.map(([i,n])=>`<button data-action="filter:${i}" aria-pressed="${i===style}">${n}</button>`).join('')+'</div>':'<select aria-label="Stil" id="style">'+opts(styles,style)+'</select>'}
 <select aria-label="Örnek sıcaklık" id="temp">${opts([[0,'Tüm sıcaklıklar'],[8,'8°C · Soğuk'],[15,'15°C · Serin'],[21,'21°C · Ilık'],[27,'27°C · Sıcak']],temp)}</select></div>`
}
function nav(){
 const links=[['today',type==='studio'?'Akış':'Bugün','grid'],['explore','Keşfet','compass'],['saved','Kaydedilenler','save']];
 return `<header><a href="index.html" class="wordmark" aria-label="Tasarım karşılaştırmasına dön">${type==='dashboard'?'<strong>ng<span>.</span></strong>':'ne giysem<span>?</span>'}</a>
 <nav>${links.map(([a,t,i])=>button(a,t,i,'<span>'+t+'</span>',view===a?'active':'')).join('')}</nav>${themes()}</header>`
}
function card(l,i){
 return `<article class="pin shape${i%4}">
 <button class="cover" data-action="look:${l.id}" aria-label="${names[l.style]} kombinini aç">${board(l)}</button>
 ${save(l.id)}<div class="caption"><strong>${names[l.style]}</strong><span>${l.temp}°C</span></div></article>`
}
function list(l){
 return `<div class="parts">${l.ids.map((id,i)=>`<button data-action="product:${id}"><span>${photo(id,false)}</span><div><small>${num(i+1)} / ${({dis:'Dış giyim',ust:'Üst',alt:'Alt',ayakkabi:'Ayakkabı',aksesuar:'Aksesuar'})[items[id][1]]}</small>${items[id][0]}</div>${icon('expand')}</button>`).join('')}</div>`
}
function controls(l){return `<div class="controls">${button('prev','Önceki kombin','left')}${button('next','Başka kombin','right','Başka kombin','primary')}${save(l.id)}</div>`}
function dashboard(l,others){
 return `<div class="bar"><div><small>Ne Giysem? &nbsp; / &nbsp; Stil asistanı</small><h1>Günün kombini</h1></div>${filters()}</div>
 <div class="dashgrid"><div class="panel"><div class="bar"><strong>${names[l.style]}</strong><span class="badge">${icon('cloud')} ${l.temp}°C · Örnek</span></div>${board(l,true)}
 <div class="bar">${dots(l)}${button('zoom:'+l.id,'Panoyu büyüt','expand')}</div></div>
 <aside><div class="bar"><h2>Parçalar</h2><span class="badge">${l.ids.length}</span></div>${list(l)}${controls(l)}</aside></div>
 <div class="bar more"><h2>Diğer kombinler</h2>${button('explore','Tümünü gör','right','Tümünü gör')}</div><div class="grid">${others.slice(0,4).map(card).join('')}</div>`
}
function editorial(l,others){
 return `<div class="bar intro"><small>Günlük seçki &nbsp; / &nbsp; ${num(l.id+1)}</small>${filters()}</div>
 <div class="spread"><section><small>${names[l.style]} &nbsp; — &nbsp; ${l.temp}°C</small><h1>${styleNames[l.style].split(' ').join(' <br>')}<span>.</span></h1>
 ${dots(l)}<p>${l.ids.map(i=>items[i][0]).join(' · ')}</p>${controls(l)}</section>
 <div class="plate">${board(l,true)}</div>
 <div class="strip">${others.slice(0,4).map(o=>`<button data-action="look:${o.id}" aria-label="${names[o.style]}">${photo(o.ids[0])}</button>`).join('')}</div></div>
 <div class="bar more"><h2>Parça dizini</h2><small>${num(l.ids.length)} parça</small></div>${list(l)}`
}
function studio(l,others){
 return `<div class="bar intro"><h1>Günün panosu</h1>${button('next','Akışı değiştir','shuffle','Karıştır','primary')}</div>${filters()}
 <div class="masonry"><section class="feature"><div class="bar"><strong>${names[l.style]}</strong>${save(l.id)}</div>${board(l,true)}<div class="bar">${dots(l)}${button('zoom:'+l.id,'Ayrıntılar','expand','Ayrıntılar')}</div></section>
 ${others.slice(0,limit).map(card).join('')}</div>${more(others)}`
}
function more(a){return a.length>limit?button('load','Daha fazla göster','stack','Daha fazla göster','load'):''}
function render(){
 const a=pool();
 if(!a.some(l=>l.id===current)&&a.length)current=a[0].id;
 const l=looks[current],others=a.filter(o=>o.id!==current);
 const title=view==='saved'?'Kaydedilenler':'Keşfet';
 const empty='<section class="empty"><h2>Burada henüz kombin yok.</h2><p>Farklı filtreler dene veya bir kombin kaydet.</p>'+button('reset','Tüm kombinlere dön','grid','Tüm kombinlere dön','primary')+'</section>';
 const content=view==='today'&&a.length?({dashboard,editorial,studio})[type](l,others):
 `<div class="bar intro"><h1>${title}</h1>${filters()}</div>${a.length?'<div class="grid">'+a.slice(0,limit).map(card).join('')+'</div>'+more(a):empty}`;
 root.innerHTML=nav()+'<main id="icerik" tabindex="-1">'+content+'<footer>Ne Giysem? &nbsp; / &nbsp; Prototip · 60 örnek kombin · Sıcaklıklar temsilidir. <a href="index.html">Tasarımları karşılaştır ↗</a></footer></main>';
 paint(theme)
}
function popup(kind,id){
 const close=button('close','Kapat','close','','close');
 if(kind==='product'){
  const [name,,,cut,fabric]=items[id];
  modal.innerHTML=close+'<div class="large">'+photo(id,false)+'</div><h2>'+name+'</h2><p>'+[cut,fabric].filter(Boolean).join(' · ')+'</p>'
 }else{
  const l=looks[id];
  modal.innerHTML=close+'<h2>'+names[l.style]+'</h2>'+board(l,true)+list(l)+button('look:'+id,'Ana panoda göster','right','Ana panoda göster','primary')
 }
 if(!modal.open)modal.showModal();
 modal.scrollTop=0;modal.querySelector('.close').focus()
}
function notify(msg){const toast=$('.toast');toast.textContent=msg;clearTimeout(notice);notice=setTimeout(()=>toast.textContent='',1800)}
document.addEventListener('change',e=>{
 if(e.target.id==='style')style=+e.target.value;
 else if(e.target.id==='temp')temp=+e.target.value;
 else return;
 limit=16;render();$('#'+e.target.id)?.focus()
});
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-action]');if(!b)return;
 const [act,raw]=b.dataset.action.split(':'),id=Number(raw);
 if(act==='close'){modal.close();return}
 if(act==='product'||act==='zoom'){popup(act,id);return}
 if(act==='save'){
  saved.has(id)?saved.delete(id):saved.add(id);write('ng-prototip-favoriler',[...saved].join(','));
  notify(saved.has(id)?'Kombin kaydedildi':'Kayıt kaldırıldı');
  if(view!=='saved'){b.outerHTML=save(id);document.querySelector('[data-action="save:'+id+'"]')?.focus({preventScroll:true});return}
 }else if(act==='load'){limit+=12}
 else if(act==='look'){current=id;view='today';modal.close();window.scrollTo(0,0)}
 else if(act==='filter'){style=id;limit=16}
 else if(act==='next'||act==='prev'){
  const a=pool(),i=a.findIndex(l=>l.id===current);
  if(a.length<2)return notify('Bu filtrede tek kombin var.');
  const step=type==='studio'?1+Math.floor(Math.random()*(a.length-1)):act==='prev'?-1:1;
  current=a[(i+step+a.length)%a.length].id;
  if(type==='studio')deck.push(...deck.splice(0,deck.findIndex(l=>l.id===current)));
 }else{view=act==='reset'?'today':act;style=-1;temp=0;limit=16;window.scrollTo(0,0)}
 render();
 const focus=document.querySelector('[data-action="'+b.dataset.action+'"]')||$('#icerik');
 focus.focus({preventScroll:true});
 if(act==='filter')focus.scrollIntoView({block:'nearest',inline:'nearest'});
});
render();