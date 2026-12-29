// The site in a browser that cannot draw 3D: the film is replaced by a still picture.
import { expect, test } from "@playwright/test";

test.use({ launchOptions: { args: ["--disable-webgl", "--disable-webgl2", "--disable-3d-apis"] } });

test("shows a still picture instead of the film", async ({ page }, info) => {
  await page.goto("./");
  const fallback = page.locator(".film__fallback");
  await expect(fallback).toBeVisible();
  const background = await fallback.evaluate((element) => getComputedStyle(element).backgroundImage);
  const url = background.match(/url\("?(.+?)"?\)/)?.[1];
  expect(url).toContain("img/bearing.png");
  const response = await page.request.get(url!);
  expect(response.status()).toBe(200);
  await page.locator("#results").scrollIntoViewIfNeeded();
  await expect(page.locator("#results svg circle").first()).toBeAttached();
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(300);
  await page.screenshot({ path: `test-results/e2e-shots/${info.project.name}-no-webgl.png` });
});

test("the rig page shows a still picture and keeps its table", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./rig.html");
  const fallback = page.locator(".film__fallback");
  await expect(fallback).toBeVisible();
  const background = await fallback.evaluate((element) => getComputedStyle(element).backgroundImage);
  const url = background.match(/url\("?(.+?)"?\)/)?.[1];
  expect(url).toContain("img/rig.webp");
  const response = await page.request.get(url!);
  expect(response.status()).toBe(200);
  // Nothing to explore without 3D: the buttons go, the names in the table stay
  await expect(page.locator(".rig-opening [data-action='explore']")).toBeHidden();
  await expect(page.locator(".twin__part").first()).toBeDisabled();
  await expect(page.locator(".twin__part").first()).toBeVisible();
  expect(errors).toEqual([]);
});
