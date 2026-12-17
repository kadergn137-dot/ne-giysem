// node araclar/gorsel_izolasyon.js — renk bağımsız siluet ve yüzey karşılaştırması
const fs = require('fs'), crypto = require('crypto'), assert = require('assert/strict')
const {decode} = require('./webp')
const models = new Map(require('../veri/modeller.json').map(m => [m.model_id,m]))
const items = new Map(require('../veri/urunler.json').map(p => [p.id,p]))
const manifest = require('../veri/gorseller.json')
const hash = b => crypto.createHash('sha256').update(b).digest('hex')
const N = 32
function signature(g) {
  const buf = fs.readFileSync(__dirname+'/../public'+g.dosya)
  assert.equal(hash(buf),g.sha256)
  const {width:w,height:h,pixels:p} = decode(buf)
  const m = models.get(items.get(g.id).model_id)
  let l=w,r=0,t=h,b=0
  for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
    if(p[4*(y*w+x)+3]<128) continue
    l=Math.min(l,x); r=Math.max(r,x); t=Math.min(t,y); b=Math.max(b,y)
  }
  assert(r>l && b>t)
  const a=new Float32Array(N*N), z=new Float32Array(N*N)
  let sum=0,count=0,sq=0
  for(let y=t;y<=b;y++) for(let x=l;x<=r;x++) {
    const i=4*(y*w+x)
    if(p[i+3]<128) continue
    const j=Math.floor((y-t)*N/(b-t+1))*N+Math.floor((x-l)*N/(r-l+1))
    const v=.3*p[i+2]+.59*p[i+1]+.11*p[i]
    a[j]++; z[j]+=v; sum+=v; sq+=v*v; count++
  }
  const mean=sum/count, sd=Math.max(1,Math.sqrt(sq/count-mean*mean))
  for(let i=0;i<a.length;i++) {
    if(a[i]) z[i]=(z[i]/a[i]-mean)/sd
    a[i]=Math.min(1,a[i]*N*N/((r-l+1)*(b-t+1)))
  }
  return {a,z,m,id:g.id,ratio:(r-l+1)/(b-t+1)}
}
const all=manifest.gorseller.map(signature)
assert.equal(all.length,items.size)
const pairs=new Map()
for(const x of all.filter(x=>x.m.cinsiyet==='kadin'))
  for(const y of all.filter(x=>x.m.cinsiyet==='erkek')) {
    if(x.m.kategori!==y.m.kategori) continue
    let d=0,texture=0
    for(let i=0;i<N*N;i++) {
      d+=Math.abs(x.a[i]-y.a[i])
      texture+=Math.min(x.a[i],y.a[i])*Math.abs(x.z[i]-y.z[i])
    }
    const score=(d+.22*texture)/(N*N)+.15*Math.abs(Math.log(x.ratio/y.ratio))
    const key=x.m.model_id+'/'+y.m.model_id
    if(!pairs.has(key)||score<pairs.get(key).score) pairs.set(key,{key,score,a:x.id,b:y.id})
  }
const list=[...pairs.values()].sort((x,y)=>x.score-y.score)
console.log(all.length,pairs.size,list.slice(0,12))
assert(!list.some(x=>x.score<0.012),'Çok yakın görsel eşleşmesi, manuel inceleme gerekli')
