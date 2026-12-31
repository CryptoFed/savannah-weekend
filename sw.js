const V='savannah-62bbe91fad',FILES=["./", "fonts/as400.woff2", "fonts/as500.woff2", "fonts/as700.woff2", "fonts/gg.woff2", "icon-180.png", "icon-192.png", "icon-512.png", "img/fri.webp", "img/mon.webp", "img/sat.webp", "img/sun.webp", "index.html", "manifest.webmanifest"];
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('savannah-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
// the page: newest copy if the signal answers within 3 seconds, else the saved one. Everything else: saved first.
addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||!e.request.url.startsWith(registration.scope))return;
  const saved=()=>caches.match(e.request.mode==='navigate'?'./':e.request,{ignoreSearch:true});
  e.respondWith(e.request.mode==='navigate'
    ?fetch(e.request,{signal:AbortSignal.timeout(3000)}).then(r=>r.ok?r:saved()).catch(saved)
    :saved().then(r=>r||fetch(e.request)));
});
