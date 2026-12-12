const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "..");
const source = path.join(root, "AI-tos_Personal_Learning_Studio_v30.6.html");
const webDir = path.join(root, "www");
if (!fs.existsSync(source)) throw new Error("Missing v30.6 application source: " + source);
fs.mkdirSync(webDir, { recursive: true });
fs.copyFileSync(source, path.join(webDir, "index.html"));
console.log("Prepared v30.6 wrapper web asset.");
