// The rig page in Edge, on a desktop screen and on a phone.
//   npm run e2e
// Screenshots for a human look go to test-results/e2e-shots/.
import { expect, test, type Page, type TestInfo } from "@playwright/test";

const CHAPTERS = 9;

function collectErrors(page: Page) {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(`pageerror: ${error.message}`));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(`console: ${message.text()}`);
  });
  return errors;
}

async function shot(page: Page, info: TestInfo, name: string) {
  await page.screenshot({ path: `test-results/e2e-shots/${info.project.name}-rig-${name}.png` });
}

/** Scrolls the rig film to a chapter (0-8), a little after its start. */
async function goToChapter(page: Page, index: number) {
  await page.evaluate(
    ([chapter, count]) => {
      const film = document.querySelector<HTMLElement>(".film")!;
      const top = film.getBoundingClientRect().top + window.scrollY;
      const span = film.offsetHeight - window.innerHeight;
      window.scrollTo(0, top + ((chapter + 0.32) / count) * span);
    },
    [index, CHAPTERS],
  );
}

async function ready(page: Page) {
  await page.goto("./rig.html");
  await expect(page.locator(".film__stage")).toHaveAttribute("data-ready", "", { timeout: 30_000 });
}

test.describe("rig", () => {
  test("opens with the 3D rig and no errors", async ({ page }, info) => {
    const errors = collectErrors(page);
    await ready(page);
    await expect(page.locator(".rig-opening h1")).toContainText("machine");
    await expect(page.locator('.nav__subject[aria-current="page"]')).toHaveAttribute("href", "./rig.html");
    await page.waitForTimeout(800);
    await shot(page, info, "opening");
    expect(errors).toEqual([]);
  });

  test("every chapter shows its caption, and the parts are labelled", async ({ page }, info) => {
    const errors = collectErrors(page);
    await ready(page);
    for (let index = 0; index < CHAPTERS; index++) {
      await goToChapter(page, index);
      await expect(page.locator(`.caption[data-chapter="${index}"]`)).toHaveAttribute("data-active", "");
      if (index === 4 || index === 7) {
        await page.waitForTimeout(900);
        // The label box has the size; the tag itself is a zero-height anchor
        const tag = page.locator(`.rig-tag[data-chapter="${index}"]`).first();
        await expect(tag.locator(".rig-tag__label")).toBeVisible();
        await expect.poll(() => tag.evaluate((element) => Number(element.style.getPropertyValue("--in")))).toBeGreaterThan(0.9);
        await shot(page, info, `chapter-${index}`);
      }
    }
    expect(errors).toEqual([]);
  });

  test("the explorer opens, picks a part, and closes", async ({ page }, info) => {
    const errors = collectErrors(page);
    await ready(page);
    await page.locator(".rig-opening [data-action='explore']").click();
    const explorer = page.locator("#explorer");
    await expect(explorer).toBeVisible();
    await expect(page.locator("html")).toHaveClass(/is-exploring/);
    await expect(explorer.locator(".explorer__part")).toHaveCount(14);

    await explorer.locator(".explorer__part[data-part='accel']").click();
    const card = explorer.locator(".explorer__card");
    await expect(card).not.toHaveAttribute("data-empty", "");
    await expect(card.locator(".explorer__name")).toContainText("Accelerometers");
    await expect(card.locator('[data-field="data"]')).toContainText("accH");

    await explorer.locator("[data-xray]").click();
    await expect(explorer.locator("[data-xray]")).toHaveAttribute("aria-pressed", "true");
    await explorer.locator("[data-explode]").fill("60");
    await page.waitForTimeout(900);
    await shot(page, info, "explorer");

    await page.keyboard.press("Escape");
    await expect(explorer).toBeHidden();
    await expect(page.locator("html")).not.toHaveClass(/is-exploring/);
    await expect(page.locator(".film__stage .film__canvas")).toBeAttached();
    expect(errors).toEqual([]);
  });

  test("a row of the table opens its part in 3D", async ({ page }) => {
    const errors = collectErrors(page);
    await ready(page);
    const row = page.locator(".twin__part[data-part='loadcell']");
    await row.scrollIntoViewIfNeeded();
    await row.click();
    await expect(page.locator("#explorer")).toBeVisible();
    await expect(page.locator(".explorer__part[data-part='loadcell']")).toHaveAttribute("aria-pressed", "true");
    await page.locator("#explorer [data-close]").click();
    await expect(page.locator("#explorer")).toBeHidden();
    expect(errors).toEqual([]);
  });

  test("switches to Italian", async ({ page }) => {
    await ready(page);
    await page.locator('[data-lang="it"]').click();
    await expect(page.locator(".rig-opening h1")).toContainText("macchina");
    await expect(page.locator("#twin")).toContainText("Cella di carico");
    await expect(page.locator("#flow")).toContainText("0,259");
  });

  test("every file named in the table exists in the v4", async ({ page }) => {
    const { existsSync } = await import("node:fs");
    await page.goto("./rig.html");
    const files = await page.locator(".twin__files code").allInnerTexts();
    expect(files.length).toBeGreaterThanOrEqual(10);
    for (const file of files) {
      expect(existsSync(new URL(`../../${file}`, import.meta.url)), file).toBe(true);
    }
  });
});
