// Technical sheet in PDF, English and Italian, printed by Edge from print.html.
//   npm run pdf
// Writes public/downloads/*.pdf, their covers and the renders in public/img/, and public/downloads/manifest.json.
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";
import { createServer } from "vite";

const root = fileURLToPath(new URL("..", import.meta.url));
const editions = [
  { lang: "en", file: "6205-technical-sheet-en.pdf", cover: "cover-en.jpg" },
  { lang: "it", file: "6205-scheda-tecnica-it.pdf", cover: "cover-it.jpg" },
];
mkdirSync(`${root}public/downloads`, { recursive: true });
mkdirSync(`${root}public/img`, { recursive: true });

const server = await createServer({ root, logLevel: "error", server: { port: 4321, strictPort: false } });
await server.listen();
const base = server.resolvedUrls.local[0];
const browser = await chromium.launch({ channel: "msedge", args: ["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const manifest = {};

try {
  for (const edition of editions) {
    const page = await browser.newPage({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 2 });
    const problems = [];
    page.on("pageerror", (error) => problems.push(error.message));
    page.on("console", (message) => message.type() === "error" && problems.push(message.text()));
    await page.goto(`${base}print.html?lang=${edition.lang}`, { waitUntil: "networkidle" });
    await page.waitForFunction(() => window.__printReady === true, null, { timeout: 120_000 });
    if (problems.length) throw new Error(`print.html (${edition.lang}): ${problems.join(" | ")}`);

    // Cover for the downloads section, and the render of the bearing for browsers without 3D
    await page.locator(".cover").screenshot({ path: `${root}public/img/${edition.cover}`, type: "jpeg", quality: 86 });
    if (edition.lang === "en") {
      const png = await page.evaluate(() => window.__bearingPng ?? "");
      writeFileSync(`${root}public/img/bearing.png`, Buffer.from(png.split(",")[1], "base64"));
      // The rig, for the story teaser and for browsers without 3D on the rig page
      const webp = await page.evaluate(() => window.__rigWebp ?? "");
      if (!webp.startsWith("data:image/webp")) throw new Error("print.html: no WebP render of the rig");
      writeFileSync(`${root}public/img/rig.webp`, Buffer.from(webp.split(",")[1], "base64"));
    }

    const path = `${root}public/downloads/${edition.file}`;
    await page.emulateMedia({ media: "print" });
    await page.pdf({ path, format: "A4", printBackground: true, preferCSSPageSize: true });
    const bytes = statSync(path).size;
    const pages = (readFileSync(path).toString("latin1").match(/\/Type\s*\/Page[^s]/g) ?? []).length;
    manifest[edition.lang] = { file: edition.file, pages, bytes };
    console.log(`${edition.file}: ${pages} pages, ${(bytes / 1024).toFixed(0)} kB`);
    await page.close();
  }
  writeFileSync(`${root}public/downloads/manifest.json`, `${JSON.stringify(manifest, null, 2)}\n`);
} finally {
  await browser.close();
  await server.close();
}
