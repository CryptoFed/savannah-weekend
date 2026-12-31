"""Makes the app in the folder above from page.html, so the plan is edited in one place. Run: python3 source/build.py"""
import hashlib, json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent; app = root.parent; s = (root / 'page.html').read_text()
# what is already ticked and paid when the app is first opened
seed = {'marks': {f'todo-{k}': True for k in ('improv', 'bona', 'ghost', 'museum', 'garage')},
        'spent': {'ghost': 86.8, 'improv': 45, 'museum': 59.98}}

def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)

def cut(start, end, b):
    i = s.index(start); swap(s[i:s.index(end, i) + len(end)], b)

swap('width=device-width,initial-scale=1"', 'width=device-width,initial-scale=1,viewport-fit=cover"')
cut('<meta name="claude:search"', '">', '''<meta name="robots" content="noindex">
<meta name="theme-color" content="#180a1b">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="Savannah">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">''')
cut('<link rel="preconnect"', '>\n', '')
cut('<link rel="stylesheet"', '>\n', '')
face = lambda fam, w, f: f'@font-face{{font-family:"{fam}";font-weight:{w};font-display:swap;src:url(fonts/{f}.woff2) format("woff2")}}\n'
swap('<style>\n', '<style>\n' + ''.join(face('Alegreya Sans', w, f'as{w}') for w in (400, 500, 700)) + face('Grenze Gotisch', '400 600', 'gg'))
swap('</style>', '''.main{padding-bottom:max(4px,env(safe-area-inset-bottom))}
footer{padding-bottom:calc(90px + env(safe-area-inset-bottom))}
</style>''')
# no shared database here: each phone keeps its own ticks
swap("const S={marks:{},spent:{}},busy={};let db=null,wait={};", f'const S={json.dumps(seed, separators=(",", ":"))};')
cut('function write(col,id){', '\n}\n', '')
swap('S[col][id]=v;local();write(col,id);paint()', 'S[col][id]=v;local();paint()')
swap('S[c]={...o[c],...S[c]}', 'S[c]={...S[c],...o[c]}')
swap('Ticks and hearts are saved on this device only right now.', 'Ticks, hearts and spending are saved on this phone.')
cut('(async()=>{\n  const slow', '\n})();\n', "offline();\nif('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js');\n")
swap('Connecting to saved ticks…', '')
# our own photos: loaded from a file we keep, saved on the phone, never uploaded
swap("let mine=[];", "let mine=[];try{mine=JSON.parse(localStorage.getItem('savannah-photos'))||[]}catch{}")
swap('<div><h3>Food rule</h3>', '<div id="own"><h3>Our own photos</h3><p id="own-say" role="status"></p><p><label class="load">Load photo file<input type="file" id="own-file" accept=".json,application/json"></label></p></div>\n<div><h3>Food rule</h3>')
swap('</style>', '''.load{position:relative;display:inline-flex;align-items:center;min-height:44px;color:var(--rose);font-weight:700;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.load input{position:absolute;inset:0;width:100%;opacity:0;cursor:pointer}
.load:focus-within{outline:3px solid var(--rose);outline-offset:2px}
</style>''')
swap("offline();\n", '''offline();
const own=t=>$('own-say').textContent=t||(mine.length?mine.length+' of our own photos are saved on this phone.':'Load our photo file to see the hotel, the Starland shops and more. It stays on this phone and never goes online.');own();
$('own-file').addEventListener('change',async e=>{const f=e.target.files[0];if(!f)return;
  try{
    const o=JSON.parse(await f.text()),got=Object.keys(o).filter(k=>pics[k]&&!pics[k][4]&&['s','p'].every(x=>String(o[k][x]).startsWith('data:image/webp;base64,')));
    if(!got.length)throw 0;
    const c=await caches.open('our-photos');
    for(const k of got)for(const x of ['s','p'])await c.put('img/'+x+'-'+k+'.webp',await fetch(o[k][x]));
    mine=[...new Set([...mine,...got])];localStorage.setItem('savannah-photos',JSON.stringify(mine));show(day);own('Done. '+got.length+' photos are saved on this phone.');
  }catch{own('That file didn\\'t load. Pick the one called savannah-photos.json and try again.')}
  e.target.value=''});
''')
assert 'claude' not in s.lower() and 'googleapis' not in s

(app / 'index.html').write_text(s)
icon = Image.open(root / 'moon-icon.png')
for n in (180, 192, 512): icon.resize((n, n), Image.LANCZOS).save(app / f'icon-{n}.png', optimize=True)
(app / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Our Savannah weekend', 'short_name': 'Savannah', 'start_url': './', 'scope': './', 'display': 'standalone',
    'background_color': '#180a1b', 'theme_color': '#180a1b',
    'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)]}))
files = sorted(str(p.relative_to(app)) for g in ('index.html', 'manifest.webmanifest', 'icon-*.png', 'fonts/*.woff2', 'img/*') for p in app.glob(g))
ver = hashlib.sha256(b''.join((app / f).read_bytes() for f in files)).hexdigest()[:10]
(app / 'sw.js').write_text('''const V='savannah-%s',FILES=%s;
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
''' % (ver, json.dumps(['./'] + files)))
print(ver, sum((app / f).stat().st_size for f in files) // 1024, 'KB', files)
