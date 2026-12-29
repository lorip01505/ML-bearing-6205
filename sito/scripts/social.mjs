// Images for the link preview and for LinkedIn, and the text of the post, from social.html.
//   npm run social
// Writes public/og.png (1200 x 630), social/linkedin-en.png and social/linkedin-it.png (1080 x 1350)
// and social/post.md. The link in the post comes from SITE_URL in vite.config.ts.
import { mkdirSync, statSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";
import { createServer } from "vite";

const root = fileURLToPath(new URL("..", import.meta.url));
mkdirSync(`${root}social`, { recursive: true });

const server = await createServer({ root, logLevel: "error", server: { port: 4323, strictPort: false } });
await server.listen();
const base = server.resolvedUrls.local[0];
const browser = await chromium.launch({ channel: "msedge", args: ["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });

try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 1500 }, deviceScaleFactor: 2 });
  const problems = [];
  page.on("pageerror", (error) => problems.push(error.message));
  page.on("console", (message) => message.type() === "error" && problems.push(message.text()));
  await page.goto(`${base}social.html`, { waitUntil: "networkidle" });
  await page.waitForFunction(() => window.__socialReady === true, null, { timeout: 120_000 });
  if (problems.length) throw new Error(`social.html: ${problems.join(" | ")}`);

  const shots = [
    { card: "#card-og", path: "public/og.png" },
    { card: "#card-en", path: "social/linkedin-en.png" },
    { card: "#card-it", path: "social/linkedin-it.png" },
  ];
  for (const shot of shots) {
    await page.locator(shot.card).screenshot({ path: `${root}${shot.path}`, scale: "css" });
    console.log(`${shot.path}: ${(statSync(`${root}${shot.path}`).size / 1024).toFixed(0)} kB`);
  }

  const { post, url } = await page.evaluate(() => ({ post: window.__post, url: window.__socialUrl }));
  const unresolved = `${post.en}\n${post.it}`.match(/\{\w+\}/g);
  if (unresolved) throw new Error(`Post with unfilled placeholders: ${unresolved.join(", ")}`);
  const markdown = [
    "# Post LinkedIn · bozza",
    "",
    "Testo pronto da copiare, in inglese e in italiano. Pubblica tu, quando vuoi.",
    "",
    "- Immagine: `social/linkedin-en.png` per il post in inglese, `social/linkedin-it.png` per quello in italiano (1080 × 1350).",
    `- Link nel testo: ${url}. Se il sottodominio sarà un altro, cambia \`SITE_URL\` in \`sito/vite.config.ts\` e rilancia \`npm run social\`.`,
    "- Quando incolli il testo su LinkedIn, scrivi @Sirio Trentin e scegli il suo profilo dalla lista, così viene taggato.",
    "- I numeri arrivano dai file della v4: non vanno corretti a mano.",
    "",
    "## English",
    "",
    post.en,
    "",
    "## Italiano",
    "",
    post.it,
    "",
  ].join("\n");
  writeFileSync(`${root}social/post.md`, markdown);
  console.log("social/post.md written");
} finally {
  await browser.close();
  await server.close();
}
