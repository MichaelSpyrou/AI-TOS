#!/usr/bin/env python3
"""Build the AI-TOS PWA shell from the HTML selected by updates/stable.json."""
import hashlib
import base64
import io
import json
import re
import shutil
import struct
import urllib.request
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
MANIFEST = ROOT / "updates" / "stable.json"
RAW_PREFIX = "https://raw.githubusercontent.com/MichaelSpyrou/AI-TOS/"

def make_icon(size, target, safe_scale=0.84):
    """Fit the supplied artwork inside a padded square canvas to prevent launcher cropping."""
    from PIL import Image
    encoded = (ROOT / "pwa" / "assets" / "eagle-graduate.webp.b64").read_text(encoding="ascii").strip()
    source = Image.open(io.BytesIO(base64.b64decode(encoded))).convert("RGBA")
    # Keep the complete rounded-square artwork visible with a modest 8% safe margin.
    inner = int(size * safe_scale)
    source.thumbnail((inner, inner), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (232, 241, 252, 255))
    x = (size - source.width) // 2
    y = (size - source.height) // 2
    canvas.alpha_composite(source, (x, y))
    target.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(target, format="PNG", optimize=True)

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
    navigator.serviceWorker.register("./sw.js", { scope: "./", updateViaCache: "none" })
      .then(function (registration) { return registration.update(); })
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
            {"src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "./icons/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
        ]
    }
    (OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "sw.js").write_text((ROOT / "pwa" / "sw.js").read_text(encoding="utf-8"), encoding="utf-8")
    assets_out = OUT / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "pwa" / "assets" / "three.min.js", assets_out / "three.min.js")
    shutil.copy2(ROOT / "pwa" / "assets" / "THREE-LICENSE.txt", assets_out / "THREE-LICENSE.txt")
    make_icon(180, OUT / "icons" / "apple-touch-icon.png")
    make_icon(192, OUT / "icons" / "icon-192.png")
    make_icon(512, OUT / "icons" / "icon-512.png", 0.84)
    make_icon(512, OUT / "icons" / "icon-512-maskable.png", 0.68)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built AI-TOS PWA v{version}; SHA-256 verified: {actual}")

if __name__ == "__main__":
    main()
