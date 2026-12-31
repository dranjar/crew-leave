# Membuat versi web (PWA) Crew Leave untuk iPhone/iPad dari ..\crew-leave-record\index.html
# Hasil di folder docs/ (diterbitkan oleh GitHub Pages). Data cuti TIDAK ikut: tetap di localStorage tiap HP.
# Pakai: python -E build-pwa.py   lalu commit & push folder docs/
import base64, hashlib, json
from pathlib import Path

D = Path(__file__).resolve().parent
SRC = D.parent / "crew-leave-record" / "index.html"
LOGO = D / "logo-kanlian.png"  # logo Kanlian (ikon web); ikon APK dibuat terpisah di crew-leave-record-apk
OUT = D / "docs"
import re
VERSION = re.search(r"const VER='([0-9.]+)'", SRC.read_text(encoding="utf-8")).group(1)
(OUT / "icons").mkdir(parents=True, exist_ok=True)

html = SRC.read_text(encoding="utf-8")
ver = hashlib.sha256(html.encode() + Path(__file__).read_bytes() + LOGO.read_bytes()).hexdigest()[:10]

head = """<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<meta name="apple-mobile-web-app-title" content="Crew on Leave">
"""
tail = """<script>
/* PWA: simpan aplikasi untuk dipakai tanpa internet; minta penyimpanan permanen agar data tidak dihapus browser */
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js');
if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
</script>
"""
# CSP: hanya skrip aplikasi ini yang boleh jalan, dan data hanya boleh dikirim ke Google Apps Script
def with_csp(h):
    parts = h.split("<script>")[1:]
    hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(p.split("</script>")[0].encode()).digest()).decode() + "'" for p in parts)
    csp = ("default-src 'none'; script-src 'self' " + hashes + "; style-src 'unsafe-inline'; img-src 'self' data: blob:; manifest-src 'self'; worker-src 'self'; "
           "connect-src 'self' https://script.google.com https://script.googleusercontent.com; base-uri 'none'; form-action 'none'; object-src 'none'")
    assert h.count('<meta charset="UTF-8">') == 1
    return h.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n<meta http-equiv="Content-Security-Policy" content="' + csp + '">\n<meta name="referrer" content="no-referrer">')
assert html.count("</head>") == 1 and html.count("</body>") == 1
html = html.replace("</head>", head + "</head>").replace("</body>", tail + "</body>")
html = with_csp(html)
(OUT / "index.html").write_text(html, encoding="utf-8", newline="\n")

manifest = {
    "name": "Crew on Leave", "short_name": "Crew on Leave", "lang": "id",
    "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
    "background_color": "#1b212c", "theme_color": "#1b212c",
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
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(u=>new Request(u,{{cache:'reload'}})))));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('crew-leave-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
// halaman: coba internet dulu (agar pembaruan cepat masuk); offline, server error, atau lebih dari 4 detik -> pakai simpanan
self.addEventListener('fetch',e=>{{
  if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);if(/\\/(update\\.html|[^/]*\\.apk)$/.test(u.pathname))return; // halaman unduhan & APK selalu dari internet
  if(e.request.mode==='navigate'){{
    const saved=()=>caches.match('index.html');
    const net=fetch(e.request).then(async r=>{{if(!r.ok)return await saved()||r;const c=r.clone();e.waitUntil(caches.open(CACHE).then(x=>x.put('index.html',c)));return r}});
    const slow=new Promise(ok=>setTimeout(ok,4000)).then(saved).then(r=>r||net);
    e.respondWith(Promise.race([net,slow]).catch(()=>saved().then(r=>r||Response.error())));e.waitUntil(net.catch(()=>{{}}));return}}
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
}});
"""
(OUT / "sw.js").write_text(sw, encoding="utf-8")
# halaman unduhan APK
(OUT / "update.html").write_text(f"""<!DOCTYPE html><html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self'"><title>Update Crew on Leave</title><link rel="icon" href="icons/icon-192.png">
<style>body{{margin:0;background:#1b212c;color:#d5dae4;font:16px/1.55 system-ui,sans-serif}}main{{max-width:480px;margin:auto;padding:28px 20px}}img{{width:88px;border-radius:20px}}h1{{font-size:24px;margin:12px 0 2px}}
a.b{{display:block;background:#8ab4cc;color:#17202b;font-weight:700;text-align:center;padding:16px;border-radius:14px;text-decoration:none;margin:20px 0}}a.w{{color:#a3c6da}}ol{{padding-left:22px}}.n{{border:1px solid #6f6348;background:#2a2a2c;border-radius:14px;padding:12px 14px}}.m{{color:#a9b6ca}}h2{{font-size:17px;margin:24px 0 4px}}</style></head><body><main>
<img src="icons/icon-192.png" alt=""><h1>Crew on Leave</h1><div class="m">Android &middot; v{VERSION}</div>
<a class="b" href="Crew-on-Leave.apk?v={VERSION}" download="Crew-on-Leave-v{VERSION}.apk">Download APK v{VERSION}</a>
<p class="n"><b>Jangan hapus aplikasi lama.</b> Pasang langsung di atasnya.<br><b>Do not uninstall the old app.</b> Install over it.<br><b>পুরোনো অ্যাপ মুছবেন না।</b> তার উপরেই ইনস্টল করুন।</p>
<h2>Bahasa Indonesia</h2><ol><li>Ketuk tombol Download di atas.</li><li>Buka file yang sudah diunduh.</li><li>Jika diminta, izinkan pemasangan dari browser ini.</li><li>Ketuk Update / Instal, lalu buka Crew on Leave.</li></ol>
<h2>English</h2><ol><li>Tap the Download button above.</li><li>Open the downloaded file.</li><li>If asked, allow installs from this browser.</li><li>Tap Update / Install, then open Crew on Leave.</li></ol>
<h2>বাংলা</h2><ol><li>উপরের Download বোতামে চাপুন।</li><li>ডাউনলোড করা ফাইলটি খুলুন।</li><li>চাইলে এই ব্রাউজার থেকে ইনস্টলের অনুমতি দিন।</li><li>Update / Install চাপুন, তারপর Crew on Leave খুলুন।</li></ol>
<p class="m">iPhone / komputer: <a class="w" href="./">versi web</a></p></main></body></html>
""", encoding="utf-8", newline="\n")
(OUT / ".nojekyll").write_text("", encoding="utf-8")

# ikon: logo Kanlian di atas latar putih; versi maskable lebih kecil supaya tidak terpotong bentuk bulat
from PIL import Image
logo = Image.open(LOGO).convert("RGB")
def save(n, name, part):
    w = round(n * part); im = Image.new("RGB", (n, n), "white"); l = logo.resize((w, round(w * logo.height / logo.width)), Image.LANCZOS)
    im.paste(l, ((n - l.width) // 2, (n - l.height) // 2)); im.save(OUT / "icons" / name)
save(180, "apple-touch-icon.png", .84); save(192, "icon-192.png", .88); save(512, "icon-512.png", .88); save(512, "icon-maskable-512.png", .64)
print("PWA siap di", OUT, "versi", ver)
