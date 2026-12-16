// ImageGen çıktısı olan 8-bit, geçişsiz RGBA PNG tabloları için çevrimdışı ayırıcı.
const {inflateSync} = require('node:zlib')
const assert = require('node:assert/strict')

function rgba(png) {
  const w = png.readUInt32BE(16), h = png.readUInt32BE(20)
  assert(w === h && w < 4096 && png[24] === 8 && png[25] === 6 && png[28] === 0)
  const chunks = []
  for(let i=8; i<png.length;) {
    const size=png.readUInt32BE(i)
    if (png.toString('ascii',i+4,i+8)==='IDAT') chunks.push(png.subarray(i+8,i+8+size))
    i+=size+12
  }
  const data=inflateSync(Buffer.concat(chunks)), stride=w*4
  assert.equal(data.length,(stride+1)*h)
  const out=Buffer.alloc(w*h*4)
  let i=0
  for (let y=0;y<h;y++) {
    const filter=data[i++]
    assert(filter<=4)
    for (let x=0;x<stride;x++) {
      const j=y*stride+x, a=x>=4?out[j-4]:0, b=y?out[j-stride]:0, c=x>=4&&y?out[j-stride-4]:0
      const da=Math.abs(b-c), db=Math.abs(a-c), dc=Math.abs(a+b-2*c)
      const paeth=da<=db && da<=dc?a:db<=dc?b:c
      out[j]=data[i++]+[0,a,b,(a+b)>>1,paeth][filter]
    }
  }
  return {out,w}
}

function split(png) {
  const {out,w}=rgba(png)
  const labels=new Uint32Array(w*w), q=new Uint32Array(w*w)
  const cells=Array.from({length:16},()=>[])
  let label=0
  for(let i=0;i<w*w;i++) {
    if(labels[i]||out[4*i+3]<48) continue
    let pos=0,n=1,x=w,y=w,r=0,b=0
    q[0]=i;labels[i]=++label
    while(pos<n) {
      const j=q[pos++],u=j%w,v=Math.floor(j/w)
      x=Math.min(x,u);r=Math.max(r,u);y=Math.min(y,v);b=Math.max(b,v)
      for(const k of [j-1,j+1,j-w,j+w]) {
        if(Math.abs(k%w-u)>1 || labels[k] || !(out[4*k+3]>=48)) continue
        q[n++]=k;labels[k]=label
      }
    }
    if(n>75) cells[Math.floor(2*(y+b)/w)*4+Math.floor(2*(x+r)/w)].push({x,y,r,b,n,label})
  }
  return cells.map((parts,index)=>{
    parts.sort((a,b)=>b.n-a.n)
    assert(parts.length && parts[0].n>2000, 'Boş hücre '+index)
    const {x,y,r,b,n}=parts[0]
    const width=r-x+9,height=b-y+9
    assert(width<w*.33&&height<w*.33,'Bitişik ürünler '+index)
    const pixels=Buffer.alloc(width*height*4)
    for(let v=y-3;v<=b+3;v++)for(let u=x-3;u<=r+3;u++){
      if(u<0||u>=w||v<0||v>=w)continue
      const j=v*w+u,p=4*j,i=4*((v-y+4)*width+u-x+4)
      if(labels[j]!==parts[0].label && !(out[p+3]>16 && out[p+3]<48))continue
      pixels[i]=out[p+2];pixels[i+1]=out[p+1];pixels[i+2]=out[p]
      pixels[i+3]=out[p+3]>235?255:out[p+3]
    }
    return {pixels,width,height,n,edge:Math.min(x,y,w-r-1,w-b-1),second:parts[1]?.n||0}
  })
}
module.exports={split}
