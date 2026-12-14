# -*- coding: utf-8 -*-
"""Busca externa (só pro card sem imagem aproveitável no post da V4, regra M37).

Uso:
  py -3 -I buscar_imagens.py og <pasta destino> <arquivo com 1 URL de matéria por linha>
      baixa a og:image de cada matéria (og_NN.ext). Conferir uso/crédito e escrever no README.
  py -3 -I buscar_imagens.py commons "<termo 1>" "<termo 2>" ...
      lista fotos do Wikimedia Commons (JPEG/PNG) com tamanho, licença e thumburl.
  py -3 -I buscar_imagens.py baixar <arquivo1>=<url1> <arquivo2>=<url2> ...
      baixa com 3 tentativas. Commons: só larguras padrão de thumb (3840 ok, 2560 dá HTTP 400);
      cada uma leva ~1 min, rodar em segundo plano."""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
NAV = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
GEN = {"User-Agent": "research-script/1.0 (generic)"}
modo = sys.argv[1] if len(sys.argv) > 1 else ""

if modo == "og":
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    urls = [l.strip() for l in open(sys.argv[3], encoding="utf-8") if l.strip()]
    for i, u in enumerate(urls):
        try:
            h = urllib.request.urlopen(urllib.request.Request(u, headers=NAV), timeout=25).read().decode("utf-8", "ignore")
            m = (re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', h)
                 or re.search(r'content=["\']([^"\']+)["\'][^>]+property=["\']og:image', h))
            img = m.group(1) if m else ""; fn = ""
            if img:
                d = urllib.request.urlopen(urllib.request.Request(img, headers=NAV), timeout=30).read()
                ext = os.path.splitext(img.split("?")[0])[1][:5] or ".jpg"
                fn = f"og_{i:02d}{ext}"; open(os.path.join(out, fn), "wb").write(d)
            print(i, u, "->", img, fn)
        except Exception as e:
            print(i, u, "ERRO", e)
elif modo == "commons":
    for q in sys.argv[2:]:
        u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "format": "json", "generator": "search", "gsrsearch": q + " filetype:bitmap",
            "gsrnamespace": 6, "gsrlimit": 10, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 3840})
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=GEN), timeout=30))
        print("==", q)
        for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
            ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
            if ii["mime"] not in ("image/jpeg", "image/png"):
                continue
            print(f"  {p['title'][5:][:70]} | {ii['width']}x{ii['height']} | {m.get('LicenseShortName', {}).get('value', '')} | {ii.get('thumburl', ii['url'])}")
elif modo == "baixar":
    for a in sys.argv[2:]:
        fn, u = a.split("=", 1)
        for t in range(3):
            try:
                d = urllib.request.urlopen(urllib.request.Request(u, headers=GEN), timeout=120).read()
                open(fn, "wb").write(d); print(fn, len(d)); break
            except Exception as e:
                print(fn, "ERRO", e); time.sleep(3)
else:
    sys.exit(__doc__)
