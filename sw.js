const C='p2002-perf-v6';
const F=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png','aip/UKLL.pdf','aip/UKMC.pdf','aip/UKLL-1.jpg','aip/UKLL-2.jpg','aip/UKLL-3.jpg','aip/UKLL-4.jpg','aip/UKLL-5.jpg','aip/UKLL-6.jpg','aip/UKLL-7.jpg','aip/UKMC-1.jpg','aip/UKMC-2.jpg','aip/UKMC-3.jpg','aip/UKMC-4.jpg','aip/UKMC-5.jpg','aip/UKMC-6.jpg','aip/UKMC-7.jpg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
// network first (3 s), cache fallback: updates arrive when online, works offline
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
  e.respondWith(new Promise(res=>{let done=false;
    const fb=()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html')).then(r=>{if(!done&&r){done=true;res(r)}});
    const t=setTimeout(fb,3000);
    fetch(e.request).then(r=>{clearTimeout(t);if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}if(!done){done=true;res(r)}}).catch(()=>{clearTimeout(t);fb()});
  }))});
