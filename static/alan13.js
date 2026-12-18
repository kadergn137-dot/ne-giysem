const oku13=typeof module==='undefined'?globalThis.yerelOku:require('./yerel.js');
// Sadece kimlikler ve kullanıcı tarafından girilen değerler kalıcıdır.
function alan13(storage, products){
  const key='ng-alan-v1', legacy='ne-giysem-panolar';
  const main=ids=>{
    const body=ids.map(i=>products[i]).filter(p=>p&&['ust','alt','dis'].includes(p.kategori));
    return body.length?body.map(p=>p.kategori+':'+p.model_id).sort().join('|'):'ids:'+ids.slice().sort().join('-');
  };
  function read(){
    const raw=storage.getItem(key);
    if(raw){
      const x=oku13(storage,key,null,v=>v&&typeof v==='object'&&
        (v.version!==1||[v.saved,v.boards,v.wear].every(Array.isArray)&&v.price&&typeof v.price==='object'));
      if(!x)return read();
      if(x.version!==1)throw Error('Bilinmeyen kayıt sürümü');
      return x;
    }
    const saved=[], seen=new Set();
    for(const o of oku13(storage,legacy,[],Array.isArray)){
      if(!Array.isArray(o?.ids)||!o.ids.length||!o.ids.every(i=>products[i]))continue;
      const id=main(o.ids);
      if(!seen.has(id))saved.push({...o,key:id});
      seen.add(id);
    }
    return {version:1,saved,boards:[],wear:[],price:{},signal:true,showPurpose:true};
  }
  function change(fn){
    const x=read();fn(x);storage.setItem(key,JSON.stringify(x));return x;
  }
  function save(o){
    return change(x=>{
      if(!o.ids.length||!o.ids.every(i=>products[i]))throw Error('Ürün bulunamadı');
      const id=main(o.ids);
      if(x.saved.some(s=>s.key===id))return;
      if(x.saved.length>=100)throw Error('En fazla 100 görünüm kaydedebilirsin.');
      x.saved.unshift({key:id,ids:o.ids,ad:o.ad,amac:o.amac});
    });
  }
  function remove(id){
    return change(x=>{
      x.saved=x.saved.filter(s=>s.key!==id);
      for(const b of x.boards)b.keys=b.keys.filter(k=>k!==id);
    });
  }
  function board(id,title){
    return change(x=>{
      if(title===null){x.boards=x.boards.filter(b=>b.id!==id);return}
      title=title.trim().slice(0,48);
      if(!title)throw Error('Pano adı gerekli.');
      const b=x.boards.find(b=>b.id===id);
      if(b)b.title=title;else x.boards.unshift({id,title,keys:[]});
    });
  }
  function member(id,k,on){
    return change(x=>{
      const b=x.boards.find(b=>b.id===id);
      b.keys=b.keys.filter(v=>v!==k);
      if(on&&x.saved.some(o=>o.key===k))b.keys.unshift(k);
    });
  }
  function wear(ids,date,undo=false){
    return change(x=>{
      const k=main(ids);
      if(undo)x.wear=x.wear.filter(w=>w.key!==k||w.date!==date);
      else if(!x.wear.some(w=>w.key===k&&w.date===date))x.wear.push({key:k,ids,date});
    });
  }
  function price(i,value){
    return change(x=>{
      if(value===''){delete x.price[i];return}
      const n=Number(value);
      if(!Number.isFinite(n)||n<0||n>1e9)throw Error('Geçerli bir fiyat gir.');
      x.price[i]={amount:Math.round(n*100),currency:'TRY'};
    });
  }
  function stats(ids){
    const x=read(), dates=new Map();
    for(const w of x.wear)for(const i of w.ids){
      if(!dates.has(i))dates.set(i,new Set());
      dates.get(i).add(w.date);
    }
    return ids.map(i=>{
      const days=[...(dates.get(i)||[])].sort(), count=days.length, cost=x.price[i];
      return {i,count,last:days.at(-1),cpw:count&&cost?cost.amount/100/count:null};
    });
  }
  function share(o){
    const x=read();
    return {title:'Ne Giysem?',style:o.ad,goal:x.showPurpose?o.amac:'',
      items:o.ids.map(i=>{const p=products[i];return {ad:p.ad,src:p.webp,hex:p.hex}})};
  }
  return {read,change,main,save,remove,board,member,wear,price,stats,share};
}
function fileShare13(nav,file){
  return typeof nav.share==='function'&&typeof nav.canShare==='function'&&nav.canShare({files:[file]});
}
if(typeof module!=='undefined')module.exports={alan13,fileShare13};
