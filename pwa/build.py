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
import urllib.parse
import mimetypes
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
MANIFEST = ROOT / "updates" / "stable.json"
RAW_PREFIX = "https://raw.githubusercontent.com/MichaelSpyrou/AI-TOS/"
POLYHAVEN_MODELS = ("metal_office_desk", "modern_arm_chair_01", "sofa_02", "potted_plant_04", "tool_cart")
POLYHAVEN_UA = "AI-TOS/30.93 (https://github.com/MichaelSpyrou/AI-TOS; offline 3D clinic assets)"

def fetch_bytes(url, user_agent=POLYHAVEN_UA):
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()

def find_gltf_entry(node):
    if isinstance(node, dict):
        url = node.get("url")
        if isinstance(url, str) and urllib.parse.urlparse(url).path.lower().endswith(".gltf"):
            return node
        for value in node.values():
            found = find_gltf_entry(value)
            if found:
                return found
    elif isinstance(node, list):
        for value in node:
            found = find_gltf_entry(value)
            if found:
                return found
    return None

def download_polyhaven_model(asset_id, target_root):
    """Fetch a 1K Poly Haven glTF model and inline its buffer/images for reliable offline use."""
    api_url = "https://api.polyhaven.com/files/" + asset_id
    tree = json.loads(fetch_bytes(api_url).decode("utf-8"))
    gltf_tree = tree.get("gltf", {})
    variant = gltf_tree.get("1k") or gltf_tree.get("2k") or gltf_tree
    main = variant.get("gltf") if isinstance(variant, dict) else None
    if not isinstance(main, dict) or not main.get("url"):
        main = find_gltf_entry(variant)
    if not main or not main.get("url"):
        raise SystemExit("Poly Haven did not provide a glTF 1K file for " + asset_id)
    main_url = main["url"]
    raw_gltf = fetch_bytes(main_url)
    document = json.loads(raw_gltf.decode("utf-8"))
    dependencies = {}
    include = main.get("include", {})
    if isinstance(include, dict):
        dependencies.update(include)
    if isinstance(variant, dict):
        if isinstance(variant.get("include"), dict):
            dependencies.update(variant["include"])
        for key, entry in variant.items():
            if key != "gltf" and isinstance(entry, dict) and entry.get("url"):
                dependencies.setdefault(key, entry)
    dependency_data = {}
    by_basename = {}
    for relative_name, entry in dependencies.items():
        if not isinstance(entry, dict) or not entry.get("url"):
            continue
        data = fetch_bytes(entry["url"])
        clean_name = relative_name.replace("\\", "/").lstrip("./")
        dependency_data[clean_name] = data
        by_basename[clean_name.rsplit("/", 1)[-1]] = data
        url_name = urllib.parse.unquote(urllib.parse.urlparse(entry["url"]).path.rsplit("/", 1)[-1])
        by_basename[url_name] = data

    def embedded(uri, kind):
        if uri.startswith("data:"):
            return uri
        clean_uri = urllib.parse.unquote(uri).replace("\\", "/").lstrip("./")
        payload = dependency_data.get(clean_uri) or by_basename.get(clean_uri.rsplit("/", 1)[-1])
        if payload is None:
            payload = fetch_bytes(urllib.parse.urljoin(main_url, uri))
        mime = mimetypes.guess_type(clean_uri)[0] or ("application/octet-stream" if kind == "buffer" else "image/jpeg")
        import base64 as _base64
        return "data:" + mime + ";base64," + _base64.b64encode(payload).decode("ascii")

    for buffer in document.get("buffers", []):
        if buffer.get("uri"):
            buffer["uri"] = embedded(buffer["uri"], "buffer")
    for image in document.get("images", []):
        if image.get("uri"):
            image["uri"] = embedded(image["uri"], "image")

    target = target_root / asset_id
    target.mkdir(parents=True, exist_ok=True)
    output = target / (asset_id + ".gltf")
    output.write_text(json.dumps(document, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print("Downloaded Poly Haven CC0 model:", asset_id, f"({output.stat().st_size / 1024:.0f} KB)")
    return output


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
    sw_text = (ROOT / "pwa" / "sw.js").read_text(encoding="utf-8")
    model_cache = ",\n    ".join('new URL("./assets/models/' + asset_id + "/" + asset_id + ".gltf", self.location.href).toString()" for asset_id in POLYHAVEN_MODELS)
    sw_text = sw_text.replace("/*__POLYHAVEN_MODEL_CACHE__*/", model_cache)
    (OUT / "sw.js").write_text(sw_text, encoding="utf-8")
    assets_out = OUT / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "pwa" / "assets" / "three.min.js", assets_out / "three.min.js")
    shutil.copy2(ROOT / "pwa" / "assets" / "GLTFLoader.js", assets_out / "GLTFLoader.js")
    shutil.copy2(ROOT / "pwa" / "assets" / "THREE-LICENSE.txt", assets_out / "THREE-LICENSE.txt")
    models_out = assets_out / "models"
    for asset_id in POLYHAVEN_MODELS:
        download_polyhaven_model(asset_id, models_out)
    make_icon(180, OUT / "icons" / "apple-touch-icon.png")
    make_icon(192, OUT / "icons" / "icon-192.png")
    make_icon(512, OUT / "icons" / "icon-512.png", 0.84)
    make_icon(512, OUT / "icons" / "icon-512-maskable.png", 0.68)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built AI-TOS PWA v{version}; SHA-256 verified: {actual}")

if __name__ == "__main__":
    main()
