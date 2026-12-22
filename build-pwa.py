# Membuat versi web (PWA) Crew Leave untuk iPhone/iPad dari ..\crew-leave-record\index.html
# Hasil di folder docs/ (diterbitkan oleh GitHub Pages). Data cuti TIDAK ikut: tetap di localStorage tiap HP.
# Pakai: python -E build-pwa.py   lalu commit & push folder docs/
import hashlib, json, re, sys
from pathlib import Path

D = Path(__file__).resolve().parent
SRC = D.parent / "crew-leave-record" / "index.html"
LOGO = D.parent / "crew-leave-record-apk" / "logo"
OUT = D / "docs"
(OUT / "icons").mkdir(parents=True, exist_ok=True)

html = SRC.read_text(encoding="utf-8")
ver = hashlib.sha256(html.encode() + (LOGO / "full.png").read_bytes()).hexdigest()[:10]

head = """<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<meta name="apple-mobile-web-app-title" content="Crew Leave">
"""
tail = """<script>
/* PWA: simpan aplikasi untuk dipakai tanpa internet; minta penyimpanan permanen agar data tidak dihapus browser */
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js');
if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
</script>
"""
assert html.count("</head>") == 1 and html.count("</body>") == 1
html = html.replace("</head>", head + "</head>").replace("</body>", tail + "</body>")
(OUT / "index.html").write_text(html, encoding="utf-8")

manifest = {
    "name": "Crew Leave Record", "short_name": "Crew Leave", "lang": "id",
    "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
    "background_color": "#070b18", "theme_color": "#070b18",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=1), encoding="utf-8")

files = ["./", "index.html", "manifest.webmanifest", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png"]
sw = f"""// Crew Leave service worker — versi {ver} (berubah otomatis tiap index.html berubah)
const CACHE='crew-leave-{ver}', FILES={json.dumps(files)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
// halaman: coba internet dulu (agar pembaruan cepat masuk), kalau offline pakai simpanan
self.addEventListener('fetch',e=>{{
  if(e.request.method!=='GET')return;
  if(e.request.mode==='navigate'){{e.respondWith(fetch(e.request).then(r=>{{const c=r.clone();caches.open(CACHE).then(x=>x.put('index.html',c));return r}}).catch(()=>caches.match('index.html')));return}}
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
}});
"""
(OUT / "sw.js").write_text(sw, encoding="utf-8")
(OUT / ".nojekyll").write_text("", encoding="utf-8")

# ikon: logo yang sama dengan APK (crew-leave-record-apk/logo/full.png)
from PIL import Image
full = Image.open(LOGO / "full.png").convert("RGB")
def maskable():  # gambar penuh, isi utama di zona aman
    a = Image.open(LOGO / "bg.png").convert("RGBA"); a.alpha_composite(Image.open(LOGO / "fg.png").convert("RGBA"))
    m = a.width // 8; return a.crop((m, m, a.width - m, a.height - m)).convert("RGB")
def save(im, n, name): im.resize((n, n), Image.LANCZOS).save(OUT / "icons" / name)
save(full, 180, "apple-touch-icon.png"); save(full, 192, "icon-192.png"); save(full, 512, "icon-512.png"); save(maskable(), 512, "icon-maskable-512.png")
print("PWA siap di", OUT, "versi", ver)
