#!/usr/bin/env python3
"""Build the AI-TOS PWA shell from the HTML selected by updates/stable.json."""
import hashlib
import json
import re
import struct
import urllib.request
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
MANIFEST = ROOT / "updates" / "stable.json"
RAW_PREFIX = "https://raw.githubusercontent.com/MichaelSpyrou/AI-TOS/"

def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

def make_icon(size, target):
    # Draw a simple eagle-wing monogram with the app's dark/gold palette.
    bg = (16, 18, 26, 255)
    gold = (226, 183, 76, 255)
    pixels = bytearray(bg * (size * size))
    def put(x, y, color):
        if 0 <= x < size and 0 <= y < size:
            i = (y * size + x) * 4
            pixels[i:i+4] = bytes(color)
    def polygon(points, color):
        scale = size / 512
        pts = [(int(x*scale), int(y*scale)) for x,y in points]
        ymin, ymax = min(y for _,y in pts), max(y for _,y in pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for j in range(len(pts)):
                x1,y1 = pts[j]
                x2,y2 = pts[(j+1) % len(pts)]
                if y1 == y2 or y < min(y1,y2) or y >= max(y1,y2):
                    continue
                xs.append(int(x1 + (y-y1) * (x2-x1) / (y2-y1)))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                for x in range(max(0,xs[k]), min(size,xs[k+1]+1)):
                    put(x,y,color)
    polygon([(256,224),(205,180),(74,132),(148,238),(218,286)], gold)
    polygon([(256,224),(307,180),(438,132),(364,238),(294,286)], gold)
    polygon([(256,184),(225,282),(256,360),(287,282)], gold)
    polygon([(256,345),(225,382),(256,372),(287,382)], gold)
    raw = b"".join(b"\x00" + bytes(pixels[y*size*4:(y+1)*size*4]) for y in range(size))
    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    data += png_chunk(b"IDAT", zlib.compress(raw, 9))
    data += png_chunk(b"IEND", b"")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)

def main():
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    version = str(spec["version"])
    url = str(spec["htmlUrl"])
    expected = str(spec["sha256"]).lower()
    if not url.startswith(RAW_PREFIX) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise SystemExit("stable.json URL or SHA-256 is invalid.")
    request = urllib.request.Request(url, headers={"User-Agent": "AI-TOS-PWA-Build"})
    with urllib.request.urlopen(request, timeout=60) as response:
        html = response.read().decode("utf-8")
    actual = hashlib.sha256(html.encode("utf-8")).hexdigest()
    if actual != expected:
        raise SystemExit(f"SHA-256 mismatch: expected {expected}, got {actual}")
    meta = re.search(r'<meta\s+name=["\']aitos-app-version["\']\s+content=["\']([^"\']+)', html, re.I)
    app = re.search(r'\bAPP_VERSION\s*=\s*["\']([^"\']+)', html)
    if not meta or meta.group(1) != version or not app or app.group(1) != version:
        raise SystemExit("HTML version, APP_VERSION and stable.json do not agree.")
    if "</head>" not in html.lower() or "</body>" not in html.lower():
        raise SystemExit("HTML document is incomplete.")
    pwa_head = """
  <!-- AI-TOS PWA integration -->
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="AI-TOS">
  <link rel="manifest" href="./manifest.webmanifest">
  <link rel="apple-touch-icon" sizes="180x180" href="./icons/apple-touch-icon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="./icons/icon-192.png">
"""
    html = re.sub(r"</head>", pwa_head + "\n</head>", html, count=1, flags=re.I)
    registration = """
<script id="aitos-pwa-registration">
if ("serviceWorker" in navigator) {
  window.addEventListener("load", function () {
    navigator.serviceWorker.register("./sw.js", { scope: "./" })
      .catch(function (error) { console.warn("AI-TOS PWA service worker:", error); });
  });
}
</script>
"""
    html = re.sub(r"</body>", registration + "\n</body>", html, count=1, flags=re.I)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    manifest = {
        "id": "./",
        "name": "AI-TOS Personal Learning Studio",
        "short_name": "AI-TOS",
        "description": "Personal Learning Studio",
        "lang": "el",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#10121a",
        "theme_color": "#11131b",
        "orientation": "any",
        "icons": [
            {"src": "./icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
        ]
    }
    (OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "sw.js").write_text((ROOT / "pwa" / "sw.js").read_text(encoding="utf-8"), encoding="utf-8")
    make_icon(180, OUT / "icons" / "apple-touch-icon.png")
    make_icon(192, OUT / "icons" / "icon-192.png")
    make_icon(512, OUT / "icons" / "icon-512.png")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built AI-TOS PWA v{version}; SHA-256 verified: {actual}")

if __name__ == "__main__":
    main()
