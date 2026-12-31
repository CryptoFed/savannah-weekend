const V='savannah-9d4c3622bd',FILES=["./", "fonts/as400.woff2", "fonts/as500.woff2", "fonts/as700.woff2", "fonts/gg.woff2", "icon-180.png", "icon-192.png", "icon-512.png", "img/fri.webp", "img/mon.webp", "img/p-alley.webp", "img/p-bluff.webp", "img/p-bona.webp", "img/p-cathedral.webp", "img/p-clarys.webp", "img/p-colonial.webp", "img/p-conjure.webp", "img/p-factors.webp", "img/p-forsyth.webp", "img/p-improv.webp", "img/p-magic.webp", "img/p-mall.webp", "img/p-records.webp", "img/p-river.webp", "img/p-shaver.webp", "img/p-strange.webp", "img/p-trolley.webp", "img/p-wormsloe.webp", "img/s-alley.webp", "img/s-bluff.webp", "img/s-bona.webp", "img/s-cathedral.webp", "img/s-clarys.webp", "img/s-colonial.webp", "img/s-conjure.webp", "img/s-factors.webp", "img/s-forsyth.webp", "img/s-improv.webp", "img/s-magic.webp", "img/s-mall.webp", "img/s-records.webp", "img/s-river.webp", "img/s-shaver.webp", "img/s-strange.webp", "img/s-trolley.webp", "img/s-wormsloe.webp", "img/sat.webp", "img/sun.webp", "index.html", "manifest.webmanifest"];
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
