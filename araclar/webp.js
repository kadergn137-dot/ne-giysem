// Sadece bu projedeki VP8L alt kümesi: green transform, tek Huffman grubu,
// 4 bit kod uzunlukları, piksel başına GRBA. Harici kodlayıcı gerektirmez.
// https://developers.google.com/speed/webp/docs/webp_lossless_bitstream_specification
const assert = require('node:assert/strict')
function encode(w,h,pix){
 const data=Buffer.alloc(4096+w*h*8)
 let bit=160
 function write(n,l){for(let i=0;i<l;i++,bit++)data[bit>>3]|=((n>>i)&1)<<(bit%8)}
 function code(n,l){while(l--)write(n>>l,1)}
 write(0x2f,8);write(w-1,14);write(h-1,14);write(1,1);write(0,3)
 write(1,1);write(2,2);write(0,3)
 let tables=[]
 for(let c=0;c<4;c++){
 let hist=Array(256).fill(0)
 for(let i=c;i<pix.length;i+=4)hist[pix[i]]++
 let nodes=hist.map((v,i)=>({v:v+8,syms:[i]})),len=hist.map(()=>0)
 while(nodes.length>1){
 nodes.sort((a,b)=>a.v-b.v)
 const [a,b]=nodes.splice(0,2),syms=a.syms.concat(b.syms)
 for(let i of syms)len[i]++
 nodes.push({v:a.v+b.v,syms})
 }
 if(Math.max(...len)>15)len.fill(8)
 write(0,1);write(15,4)
 for(let j of [17,18,0,1,2,3,4,5,16,6,7,8,9,10,11,12,13,14,15])write(j<16?4:0,3)
 write(0,1)
 for(let l of len)code(l,4)
 if(!c)for(let j=0;j<24;j++)code(0,4)
 let n=0,codes=[]
 for(let l=1;l<=15;l++){n*=2;for(let i=0;i<256;i++)if(len[i]==l)codes[i]=[n++,l]}
 tables.push(codes)
 }
 write(1,1);write(0,3)
 for(let i=0;i<pix.length;i++)code(...tables[i%4][pix[i]])
 let end=Math.ceil(bit/8)
 data.write('RIFF');data.write('WEBPVP8L',8);data.writeUInt32LE(end-20,16)
 end+=end%2;data.writeUInt32LE(end-8,4)
 return data.subarray(0,end)
}

// Pilot WebP dosyalarını kaynak olarak kullan ve yeni dosyaları piksel düzeyinde doğrula.
function decode(data) {
  assert.equal(data.toString('ascii', 8, 16), 'WEBPVP8L')
  assert.equal(data.readUInt32LE(4), data.length - 8)
  let pos = 160
  function read(n, reverse=false) {
    let v = 0
    for (let i=0; i<n; i++,pos++) {
      const bit = (data[pos >> 3] >> (pos % 8)) & 1
      v |= bit << (reverse ? n-i-1 : i)
    }
    return v
  }
  assert.equal(read(8), 47)
  const width=read(14)+1, height=read(14)+1
  assert.equal(read(4),1)
  assert.equal(read(6),5)
  const tables=[]
  for (let c=0;c<4;c++) {
    assert.equal(read(5),30)
    for(const j of [17,18,0,1,2,3,4,5,16,6,7,8,9,10,11,12,13,14,15]) {
      assert.equal(read(3), j<16?4:0)
    }
    assert.equal(read(1),0)
    const lengths=Array.from({length:256},()=>read(4,true))
    if(!c) for(let i=0;i<24;i++) assert.equal(read(4),0)
    let code=0
    const table=new Uint32Array(32768)
    for(let l=1;l<=15;l++) {
      code*=2
      for(let j=0;j<256;j++) if(lengths[j]===l) {
        table.fill(l*256+j,code<<(15-l),(code+1)<<(15-l))
        code++
      }
    }
    assert.equal(code,32768)
    tables.push(table)
  }
  assert.equal(read(4),1)
  const pixels=Buffer.alloc(width*height*4)
  for(let i=0;i<pixels.length;i+=4) {
    for(const c of [1,2,0,3]) {
      const word=tables[c===1?0:c===2?1:c===0?2:3][read(15,true)]
      pos+=(word>>8)-15
      pixels[i+c]=word&255
    }
    pixels[i]+=pixels[i+1]
    pixels[i+2]+=pixels[i+1]
  }
  assert.equal(Math.ceil(pos/8),data.readUInt32LE(16)+20)
  return {width,height,pixels}
}
module.exports={encode,decode}
