const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "..");
const source = path.join(root, "AI-tos_Personal_Learning_Studio_v30.7.html");
const webDir = path.join(root, "www");
if (!fs.existsSync(source)) throw new Error("Missing v30.7 application source: " + source);
fs.mkdirSync(webDir, { recursive: true });
fs.copyFileSync(source, path.join(webDir, "index.html"));
console.log("Prepared v30.7 wrapper web asset with live HTML updater.");
