const CACHE='ne-giysem-v14-rc2';
const shell=['/static/yerel.js','/static/alan13.js','/static/studio13.js','/static/studio13.css','/static/plan.css','/static/plan.js','/static/dolap11.css','/static/dolap11.js','/static/dolap.js','/static/offline.html','/static/stil.css','/static/studio10.css','/static/stil.js',
  '/static/tema.js','/static/studio10.js','/static/app.webmanifest',
  '/static/icon-180.png','/static/icon-192.png','/static/icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(shell.map(path=>new Request(path,{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const key of await caches.keys()){
    if(key.startsWith('ne-giysem-v') && key!==CACHE)await caches.delete(key);
  }
  await self.clients.claim();
})()));
let writes=Promise.resolve();
self.addEventListener('fetch',e=>{
  const req=e.request,url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==location.origin)return;
  if(req.mode==='navigate'){
    e.respondWith(fetch(req).catch(()=>caches.match('/static/offline.html')));
    return;
  }
  const product=/^\/urunler\/\d+\.webp$/.test(url.pathname) && /^\?v=[a-f0-9]{10}$/.test(url.search);
  if(!product&&!shell.includes(url.pathname))return;
  const response=(async()=>{
    const cache=await caches.open(CACHE);
    if(!product){
      try{
        const fresh=await fetch(req,{cache:'no-cache'});
        if(fresh.ok)return fresh;
      }catch{}
      return (await cache.match(req,{ignoreSearch:true})) || Response.error();
    }
    const cached=await cache.match(req);
    if(cached)return cached;
    const r=await fetch(req);
    if(product&&r.ok&&r.headers.get('content-type')?.startsWith('image/webp')){
      const copy=r.clone();
      writes=writes.then(async()=>{
        await cache.put(req,copy);
        const photos=(await cache.keys()).filter(k=>new URL(k.url).pathname.startsWith('/urunler/'));
        for(const old of photos.slice(0,Math.max(0,photos.length-48)))await cache.delete(old);
      }).catch(()=>{});
    }
    return r;
  })();
  e.respondWith(response);
  e.waitUntil(response.then(()=>writes).catch(()=>{}));
});