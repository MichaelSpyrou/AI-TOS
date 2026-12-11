const fs = require("node:fs");
const path = require("node:path");
const sharp = require("sharp");
const pngToIco = require("png-to-ico");

const root = path.resolve(__dirname, "..");
const source = path.join(root, "assets", "app-icon.svg");
const assets = path.join(root, "assets");
const androidRes = path.join(root, "android", "app", "src", "main", "res");

async function main() {
  if (!fs.existsSync(source)) throw new Error("Missing eagle emoji icon SVG: " + source);
  const svg = fs.readFileSync(source);
  const master = path.join(assets, "aitos-eagle.png");
  await sharp(svg, { density: 192 }).resize(512, 512).png().toFile(master);
  const ico = await pngToIco(master);
  fs.writeFileSync(path.join(assets, "aitos-eagle.ico"), ico);

  const densities = { mdpi: 48, hdpi: 72, xhdpi: 96, xxhdpi: 144, xxxhdpi: 192 };
  for (const [density, size] of Object.entries(densities)) {
    const dir = path.join(androidRes, "mipmap-" + density);
    fs.mkdirSync(dir, { recursive: true });
    const png = await sharp(svg, { density: 192 }).resize(size, size).png().toBuffer();
    fs.writeFileSync(path.join(dir, "ic_launcher.png"), png);
    fs.writeFileSync(path.join(dir, "ic_launcher_round.png"), png);
  }
  const adaptive = path.join(androidRes, "mipmap-anydpi-v26");
  for (const name of ["ic_launcher.xml", "ic_launcher_round.xml"]) {
    const file = path.join(adaptive, name);
    if (fs.existsSync(file)) fs.unlinkSync(file);
  }
  console.log("Generated eagle emoji PNG/ICO and Android launcher icon densities.");
}
main().catch(error => { console.error(error); process.exit(1); });
