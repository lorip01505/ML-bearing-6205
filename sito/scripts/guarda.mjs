// Screenshots of pages from the dev server, to look at the site while building it.
//   node scripts/guarda.mjs "debug.html?p=hero" "index.html" --size=1440x900 --scroll=0.5 --wait=1500
//   node scripts/guarda.mjs "rig.html" --click="[data-action='explore']" --fill="[data-explode]=>60" --name=explorer
// --click and --fill run in the order given, after the page has loaded. Images go to test-results/shots/.
import { mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";
import { createServer } from "vite";

const root = fileURLToPath(new URL("..", import.meta.url));
const args = process.argv.slice(2);
const option = (name, fallback) => {
  const found = args.find((arg) => arg.startsWith(`--${name}=`));
  return found ? found.split("=")[1] : fallback;
};
const pages = args.filter((arg) => !arg.startsWith("--"));
const actions = args
  .filter((arg) => arg.startsWith("--click=") || arg.startsWith("--fill="))
  .map((arg) => {
    const [kind, ...rest] = arg.slice(2).split("=");
    const value = rest.join("=");
    if (kind === "click") return { kind, selector: value };
    const [selector, text] = value.split("=>");
    return { kind, selector, text };
  });
const label = option("name", "");
const [width, height] = option("size", "1440x900").split("x").map(Number);
const waitMs = Number(option("wait", "1200"));
const scrolls = option("scroll", "").split(",").filter(Boolean).map(Number);
const selector = option("el", "");
const elements = option("els", "").split(",").filter(Boolean);
const scale = Number(option("dpr", "1"));
const out = `${root}test-results/shots`;
mkdirSync(out, { recursive: true });

const server = await createServer({ root, logLevel: "error", server: { port: 4319, strictPort: false } });
await server.listen();
const base = server.resolvedUrls.local[0];
const browser = await chromium.launch({ channel: "msedge", args: ["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
const errors = [];
page.on("console", (message) => {
  if (message.type() === "error" || message.type() === "warning") errors.push(`${message.type()}: ${message.text()}`);
});
page.on("pageerror", (error) => errors.push(`pageerror: ${error.message}`));

let count = 0;
for (const path of pages) {
  await page.goto(base + path, { waitUntil: "networkidle" });
  await page.waitForTimeout(waitMs);
  for (const action of actions) {
    const target = page.locator(action.selector).first();
    if (action.kind === "click") await target.click();
    else await target.fill(action.text);
    await page.waitForTimeout(Math.min(waitMs, 1500));
  }
  if (actions.length) await page.waitForTimeout(waitMs);
  const name = label || path.replace(/[^a-z0-9]+/gi, "_").replace(/_+$/, "");
  for (const element of elements) {
    const locator = page.locator(element).first();
    await locator.scrollIntoViewIfNeeded();
    await page.waitForTimeout(waitMs);
    const file = `${out}/${name}_${element.replace(/[^a-z0-9]+/gi, "")}_${width}.png`;
    await locator.screenshot({ path: file });
    console.log(file);
    count++;
  }
  if (elements.length) continue;
  const positions = scrolls.length ? scrolls : [null];
  for (const position of positions) {
    if (position !== null) {
      await page.evaluate((fraction) => {
        const film = document.querySelector(".film");
        const top = film ? film.getBoundingClientRect().top + window.scrollY : 0;
        const span = film ? film.scrollHeight - window.innerHeight : document.body.scrollHeight - window.innerHeight;
        window.scrollTo(0, fraction > 1 ? fraction : top + fraction * span);
      }, position);
      await page.waitForTimeout(waitMs);
    }
    const file = `${out}/${name}${position !== null ? `_${String(position).replace(".", "-")}` : ""}_${width}.png`;
    if (selector) await page.locator(selector).first().screenshot({ path: file });
    else await page.screenshot({ path: file, fullPage: args.includes("--full") });
    console.log(file);
    count++;
  }
}
console.log(`${count} screenshots`);
if (errors.length) console.log(errors.slice(0, 30).join("\n"));
await browser.close();
await server.close();
