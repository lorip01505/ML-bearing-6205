// The pages under the same Content-Security-Policy that vercel.json sends in production:
// nothing may be blocked (inline styles, eval, outside fonts or scripts).
import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const vercel = JSON.parse(readFileSync(new URL("../vercel.json", import.meta.url), "utf8"));
const policy: string = vercel.headers[0].headers.find((header: { key: string }) => header.key === "Content-Security-Policy").value;

for (const path of ["./", "./rig.html", "./lab.html", "./print.html", "./social.html"]) {
  test(`no CSP violation on ${path}`, async ({ page }) => {
    const violations: string[] = [];
    page.on("console", (message) => {
      if (/Content Security Policy|Refused to/i.test(message.text())) violations.push(message.text());
    });
    await page.route("**/*", async (route) => {
      const request = route.request();
      if (request.resourceType() !== "document") return route.continue();
      const response = await route.fetch();
      await route.fulfill({ response, headers: { ...response.headers(), "content-security-policy": policy } });
    });
    await page.goto(path);
    await page.waitForLoadState("networkidle");
    await page.waitForTimeout(1500);
    expect(violations).toEqual([]);
  });
}
