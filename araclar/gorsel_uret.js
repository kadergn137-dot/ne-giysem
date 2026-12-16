// Çevrimdışı üretim. İlk 32 görsel hiçbir zaman yeniden yazılmaz.
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const assert = require('node:assert/strict')
const {execFileSync} = require('node:child_process')
const {encode,decode} = require('./webp')
const {split} = require('./atlas')
const root = path.resolve(__dirname, '..')
const folder = path.join(root, 'public/urunler')
const cache = path.join(root, 'venv/studio')
fs.mkdirSync(cache,{recursive:true})
const read = file => JSON.parse(fs.readFileSync(path.join(root,file),'utf8'))
const hash = data => crypto.createHash('sha256').update(data).digest('hex')
const write = (file,data) => {
  fs.writeFileSync(file+'.tmp',data)
  for(let attempt=0;;attempt++){
    try { fs.renameSync(file+'.tmp',file); break }
    catch(err){
      if(attempt>=8 || !['EBUSY','EPERM','EACCES'].includes(err.code)) throw err
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,50*(attempt+1))
    }
  }
}
const manifest = read('veri/gorseller.json')
const items = read('veri/urunler.json')
const models = read('veri/modeller.json')
const entries = new Map(manifest.gorseller.map(g=>[g.id,g]))
const sources = new Map()
const filename = id => path.join(folder,id+'.webp')
const palette = JSON.parse(execFileSync(process.argv[2] || 'python',
  ['-B','-c','import json,katalog;print(json.dumps(katalog.RENK))'],{cwd:root,encoding:'utf8'}))
// Değişmeyen dönüşüm için ilk üretimdeki önbellek kimliğini koru.
const atlasHash = hash(fs.readFileSync(path.join(__dirname,'atlas.js')))
const version = 'b4c259f9f5017b601c4cf774cfd3d4fd017c32da431f083723d1d720b4a0543e' + atlasHash
const leather = new Set([1002,1003,1004,1007,1008,1009,1012,1014,1017,1018,1019,
  1032,1033,1034,1122,1124,1125,1422,1424,1425,1428,1430,1431,1434,1435,1436,1437,1452,1454,1455])
const dyes = {Lacivert:[37,45,61],Bordo:[91,39,44],Camel:[163,111,62],Gri:[90,87,85]}
const leatherVersion = hash(fs.readFileSync(__filename)) + atlasHash
const rgb = name => palette[name].slice(1).match(/../g).map(h=>parseInt(h,16))
const light = (px,i) => Math.round(.2126*px[i+2]+.7152*px[i+1]+.0722*px[i])
const limit = v => Math.max(0,Math.min(255,Math.round(v)))

function tones({pixels}) {
  const hist = new Uint32Array(256)
  let n=0
  for(let i=0;i<pixels.length;i+=4) if(pixels[i+3]>210) {
    hist[light(pixels,i)]++
    n++
  }
  function percentile(rate) {
    let total=0
    return hist.findIndex(count=>(total+=count)>=n*rate)
  }
  const mid=percentile(.5)
  return {mid,spread:Math.max(12,percentile(.94)-percentile(.06))}
}

function colorize(base,target,model,hide) {
  const {width,height,pixels}=base
  const {mid,spread}=tones(base)
  const [r,g,b]=target
  const y=.2126*r+.7152*g+.0722*b
  // Orta ton katalog rengidir. Gölge ve parlaklık kumaşın kendi
  // dağılımından gelir. Açık renklerde doku için üstte pay bırak.
  const gain=Math.min(2.8,Math.max(.48,(y<70?42:68)/spread))
  const tint=[b,g,r].map(v=>v*Math.min(1,223/y))
  const out=Buffer.alloc(pixels.length)
  for(let i=0;i<pixels.length;i+=4) {
    if(!pixels[i+3])continue
    const v=light(pixels,i), delta=(v-mid)*gain
    const row=Math.floor(i/4/width)/height
    const contrast=Math.max(...pixels.subarray(i,i+3))-Math.min(...pixels.subarray(i,i+3))
    // Kontrast taban, metal, açık bağcık ve parlak dikişleri ayrı tut.
    const smooth=t=>{const x=Math.max(0,Math.min(1,t));return x*x*(3-2*x)}
    const detail=smooth((v-Math.max(135,mid+spread*.7))/55)*smooth((40-contrast)/25)
    const sole=model.kategori==='ayakkabi' ? smooth((row-.79)/.12)*Math.max(
      smooth((mid*.72-v)/Math.max(10,mid*.38)),smooth((v-155)/60)):0
    const trim=model.model_id==='M-0072' ? smooth((v-mid-32)/40):0
    for(let c=0;c<3;c++){
      const baseTone=tint[c]
      const shade=delta<0?baseTone*Math.exp(delta/Math.max(42,y)):
          baseTone+(255-baseTone)*(1-Math.exp(-delta/Math.max(35,255-y)))
      const keep=.018+.88*Math.max(detail,sole,trim)
      let tone=shade*(1-keep)+pixels[i+c]*keep
      if(hide){
        // Derinin gölgelerini derinleştir, koyu taban ve ökçeyi nötr tut.
        const mask=smooth((row-.76)/.14)*smooth((mid*1.35-v)/Math.max(12,mid*.8))
        tone=(tone+.24*delta)*(1-mask)+mask*(22+.33*v)
      }
      out[i+c]=limit(tone)
    }
    out[i+3]=pixels[i+3]
  }
  return out
}

function inspect({pixels,width,height}) {
  let n=0,edge=0,grad=0
  const sum=[0,0,0]
  for(let i=0;i<pixels.length;i+=4) {
    if(pixels[i+3]<220)continue
    const x=i/4%width, y=Math.floor(i/4/width)
    if(!x||!y||x===width-1||y===height-1)edge++
    for(let c=0;c<3;c++)sum[c]+=pixels[i+2-c]
    if(x && pixels[i-1]>220)grad+=Math.abs(light(pixels,i)-light(pixels,i-4))
    n++
  }
  assert(n>2000 && edge===0,'Kırpma veya doluluk hatası')
  return {rgb:sum.map(v=>Math.round(v/n)),netlik:+(grad/n).toFixed(2)}
}

function pack(width,height,px){
  const data=Buffer.alloc(px.length)
  for(let i=0;i<px.length;i+=4) {
    data[i]=px[i+1]
    data[i+1]=px[i+2]-px[i+1]
    data[i+2]=px[i]-px[i+1]
    data[i+3]=px[i+3]
  }
  const webp=encode(width,height,data)
  assert(decode(webp).pixels.equals(px),'WebP doğrulaması başarısız')
  return webp
}

function checkpoint(){
  manifest.gorseller=[...entries.values()].sort((a,b)=>a.id-b.id)
  write(path.join(root,'veri/gorseller.json'),JSON.stringify(manifest,null,2)+'\n')
}

for(const g of entries.values()){
  if(g.temel_model)continue
  const raw=fs.readFileSync(filename(g.id))
  assert.equal(hash(raw),g.sha256)
  const model=items.find(u=>u.id===g.id).model_id
  sources.set(model,{...decode(raw),source:g.kaynak,cell:g.cell,original:g.id,key:g.sha256})
}
assert.equal(sources.size,32)
for(const a of read('araclar/atlaslar/kaynak.json')){
  const raw=fs.readFileSync(path.join(__dirname,'atlaslar',a.png))
  assert.equal(hash(raw),a.sha256)
  const source='atlas-'+a.no
  manifest.kaynaklar[source]={...manifest.kaynaklar['atlas-1'],kaynak_kimligi:a.kaynak_kimligi,
    sha256:a.sha256,islem:'Alfa ayrıştırma, kırpma, yerel tonlama ve WebP'}
  const cells=split(raw)
  cells.forEach((base,i)=>{
    assert(base.edge>1 && base.second<150,'Kaynak hücre yeniden incelenmeli')
    assert(!sources.has(a.modeller[i]))
    sources.set(a.modeller[i],{...base,source,cell:i+1,key:a.sha256+':'+i})
  })
}

let created=0, reused=0
const audit=[]
for(const model of models) {
  const base=sources.get(model.model_id)
  assert(base,model.model_id)
  const {width,height}=base
  for(const item of items.filter(i=>i.model_id===model.model_id)){
    const id=item.id, previous=entries.get(id), target=rgb(item.renk)
    const hide=leather.has(id)
    const key=hash(JSON.stringify([hide?leatherVersion:version,base.key,model,item,target]))
    let pixels
    if(id===base.original || (previous?.islem_ozeti===key && fs.existsSync(filename(id))
        && hash(fs.readFileSync(filename(id)))===previous.sha256)){
      pixels=decode(fs.readFileSync(filename(id))).pixels
      reused++
    }else{
      pixels=colorize(base,hide?dyes[item.renk]:target,model,hide)
      const out=pack(width,height,pixels)
      const info=inspect({pixels,width,height})
      write(filename(id),out)
      entries.set(id,{id,width,height,cell:base.cell,...info,sha256:hash(out),bytes:out.length,
        dosya:'/urunler/'+id+'.webp',kaynak:base.source,durum:'onayli',temel_model:model.model_id,
        renk:item.renk,islem_ozeti:key,...(hide?{tonlama:"mat deri ve nötr taban"}:{})})
      created++
    }
    const info=inspect({pixels,width,height})
    const dist=Math.hypot(...target.map((v,i)=>info.rgb[i]-v))
    audit.push({id,model:model.model_id,renk:item.renk,...info,sapma:Math.round(dist)})
    fs.writeFileSync(path.join(cache,id+'.bgra'),pixels)
  }
  checkpoint()
}
write(path.join(cache,'kontrol.json'),JSON.stringify(audit))
console.log({created,reused,models:sources.size,bytes:manifest.gorseller.reduce((a,g)=>a+g.bytes,0)})
console.log('İnceleme',audit.filter(x=>x.netlik<1 || x.sapma>65).map(x=>x.id))
