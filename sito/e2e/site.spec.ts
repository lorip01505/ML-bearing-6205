// The built site in Edge, on a desktop screen and on a phone.
//   npm run e2e
// Screenshots for a human look go to test-results/e2e-shots/.
import { expect, test, type Page, type TestInfo } from "@playwright/test";

declare global {
  interface Window {
    __printReady?: boolean;
    __socialReady?: boolean;
  }
}

function collectErrors(page: Page) {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(`pageerror: ${error.message}`));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(`console: ${message.text()}`);
  });
  return errors;
}

async function shot(page: Page, info: TestInfo, name: string) {
  await page.screenshot({ path: `test-results/e2e-shots/${info.project.name}-${name}.png` });
}

/** Scrolls the film to a chapter (0-7), a little after its start. */
async function goToChapter(page: Page, index: number) {
  await page.evaluate((chapter) => {
    const film = document.querySelector<HTMLElement>(".film")!;
    const top = film.getBoundingClientRect().top + window.scrollY;
    const span = film.offsetHeight - window.innerHeight;
    window.scrollTo(0, top + ((chapter + 0.32) / 8) * span);
  }, index);
}

test.describe("story", () => {
  test("opens with the 3D film and no errors", async ({ page }, info) => {
    const errors = collectErrors(page);
    await page.goto("./");
    await expect(page.locator(".film__stage")).toHaveAttribute("data-ready", "", { timeout: 30_000 });
    await expect(page.locator(".caption--opening .caption__lede")).toContainText("bearing");
    await page.waitForTimeout(800);
    await shot(page, info, "opening");
    expect(errors).toEqual([]);
  });

  test("every chapter shows its caption", async ({ page }, info) => {
    const errors = collectErrors(page);
    await page.goto("./");
    await expect(page.locator(".film__stage")).toHaveAttribute("data-ready", "", { timeout: 30_000 });
    for (let index = 0; index < 8; index++) {
      await goToChapter(page, index);
      await expect(page.locator(`.caption[data-chapter="${index}"]`)).toHaveAttribute("data-active", "");
      if (index === 2 || index === 6) {
        await page.waitForTimeout(700);
        await shot(page, info, `chapter-${index}`);
      }
    }
    expect(errors).toEqual([]);
  });

  test("switches to Italian and remembers it", async ({ page }, info) => {
    await page.goto("./");
    await page.locator('[data-lang="it"]').click();
    await expect(page.locator("html")).toHaveAttribute("lang", "it");
    await expect(page.locator('[data-lang="it"]')).toHaveAttribute("aria-pressed", "true");
    await expect(page.locator(".caption--opening .caption__lede")).toContainText("cuscinetto");
    await page.reload();
    await expect(page.locator("html")).toHaveAttribute("lang", "it");
    await page.locator("#exam").scrollIntoViewIfNeeded();
    await expect(page.locator("#exam")).toContainText("0,259");
    await page.waitForTimeout(500);
    await shot(page, info, "exam-it");
  });

  test("results, exam and error charts are drawn", async ({ page }, info) => {
    await page.goto("./");
    for (const id of ["results", "lives", "exam", "error"]) {
      const section = page.locator(`#${id}`);
      await section.scrollIntoViewIfNeeded();
      await expect(section.locator("svg").first()).toBeVisible();
    }
    await expect(page.locator("#results svg circle").first()).toBeAttached();
    await expect(page.locator("#results")).toContainText("0.24");
    await expect(page.locator("#exam")).toContainText("0.259");
    await page.locator("#results").scrollIntoViewIfNeeded();
    await page.waitForTimeout(500);
    await shot(page, info, "results");
  });

  test("the downloads are real PDFs", async ({ page, request }) => {
    await page.goto("./");
    const links = await page.locator('a[href$=".pdf"]').evaluateAll((anchors) =>
      [...new Set(anchors.map((anchor) => (anchor as HTMLAnchorElement).href))],
    );
    expect(links.length).toBeGreaterThanOrEqual(2);
    for (const link of links) {
      const response = await request.get(link);
      expect(response.status(), link).toBe(200);
      expect((await response.body()).subarray(0, 5).toString()).toBe("%PDF-");
    }
  });
});

test.describe("lab", () => {
  test("pick a bearing and step through its recordings", async ({ page }, info) => {
    const errors = collectErrors(page);
    await page.goto("./lab.html");
    const readouts = page.locator("#lab-readouts");
    await expect(readouts).toContainText("mm");
    await page.locator('#lab-bearings [data-bearing="2"]').click();
    await expect(page.locator("#lab-life-title")).toContainText("2");
    const before = await readouts.innerText();
    await page.locator("#lab-timeline").focus();
    await page.keyboard.press("ArrowLeft");
    await page.keyboard.press("ArrowLeft");
    await expect.poll(() => readouts.innerText()).not.toBe(before);
    const length = page.locator("#phys-length-out");
    const lengthBefore = await length.innerText();
    await page.locator("#phys-length").fill("30");
    await expect(length).not.toHaveText(lengthBefore);
    await page.waitForTimeout(400);
    await shot(page, info, "lab");
    expect(errors).toEqual([]);
  });
});

test.describe("generated pages", () => {
  test("the technical sheet and the social images render", async ({ page }) => {
    const errors = collectErrors(page);
    await page.goto("./print.html");
    await page.waitForFunction(() => window.__printReady === true, null, { timeout: 60_000 });
    await expect(page.locator(".cover")).toBeVisible();
    await page.goto("./social.html");
    await page.waitForFunction(() => window.__socialReady === true, null, { timeout: 60_000 });
    await expect(page.locator("#card-en .card__headline")).toContainText("bearing");
    await expect(page.locator("#card-it .card__headline")).toContainText("cuscinetto");
    expect(errors).toEqual([]);
  });
});

test.describe("top bar", () => {
  test("stays on one line in both languages, from phone to desktop", async ({ page }, info) => {
    test.skip(info.project.name !== "desktop", "one run is enough: the test sets each width itself");
    for (const path of ["./", "./rig.html", "./lab.html"]) {
      await page.goto(path);
      for (const language of ["en", "it"]) {
        await page.locator(`[data-lang="${language}"]`).click();
        for (const width of [360, 390, 900, 1000, 1100, 1440]) {
          await page.setViewportSize({ width, height: 800 });
          await expect
            .poll(
              () =>
                page.evaluate(() => {
                  const boxes = [...document.querySelectorAll(".nav > *")]
                    .map((child) => child.getBoundingClientRect())
                    .filter((box) => box.width > 0);
                  const firstLineEnd = Math.min(...boxes.map((box) => box.bottom));
                  return boxes.some((box) => box.top >= firstLineEnd);
                }),
              { message: `${path} ${language} ${width}px: the top bar wraps` },
            )
            .toBe(false);
        }
      }
    }
  });
});
