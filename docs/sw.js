// Crew Leave service worker — versi 36fb2c499d (berubah otomatis tiap index.html berubah)
const CACHE='crew-leave-36fb2c499d', FILES=["./", "index.html", "manifest.webmanifest", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('crew-leave-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
// halaman: coba internet dulu (agar pembaruan cepat masuk); offline, server error, atau lebih dari 4 detik -> pakai simpanan
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);if(/\/(update\.html|[^/]*\.apk)$/.test(u.pathname))return; // halaman unduhan & APK selalu dari internet
  if(e.request.mode==='navigate'){
    const saved=()=>caches.match('index.html');
    const net=fetch(e.request).then(async r=>{if(!r.ok)return await saved()||r;const c=r.clone();e.waitUntil(caches.open(CACHE).then(x=>x.put('index.html',c)));return r});
    const slow=new Promise(ok=>setTimeout(ok,4000)).then(saved).then(r=>r||net);
    e.respondWith(Promise.race([net,slow]).catch(()=>saved().then(r=>r||Response.error())));e.waitUntil(net.catch(()=>{}));return}
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
