import { apply, initialLang, onLangChange, setLang } from "../engine/i18n";
import type { Lang } from "../engine/format";

/** Language buttons, first translation of the page, nav colour over the sections. */
export function startPage() {
  const lang = initialLang();
  setLang(lang, new URLSearchParams(location.search).has("lang"));
  apply();
  document.querySelectorAll<HTMLButtonElement>("[data-lang]").forEach((button) =>
    button.addEventListener("click", () => setLang(button.dataset.lang as Lang)),
  );

  const nav = document.querySelector<HTMLElement>(".nav");
  const film = document.getElementById("film");
  const sheets = [...document.querySelectorAll<HTMLElement>("[data-nav]")];
  const links = [...document.querySelectorAll<HTMLAnchorElement>(".nav__link")];
  let pending = 0;
  const update = () => {
    pending = 0;
    if (!nav) return;
    const probe = nav.offsetHeight / 2;
    const filmBottom = film ? film.getBoundingClientRect().bottom : -1;
    if (film && filmBottom > probe) {
      nav.dataset.inFilm = "";
    } else {
      delete nav.dataset.inFilm;
      const under = sheets.find((sheet) => {
        const box = sheet.getBoundingClientRect();
        return box.top <= probe && box.bottom > probe;
      });
      nav.dataset.tone = under?.dataset.nav === "dark" ? "sheet-dark" : "sheet";
    }
    // Current section in the nav
    const middle = innerHeight * 0.35;
    let current = "";
    for (const sheet of sheets) {
      const box = sheet.getBoundingClientRect();
      if (box.top <= middle && box.bottom > middle) current = sheet.id;
    }
    links.forEach((link) => {
      const on = link.getAttribute("href") === `#${current}`;
      if (on) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  };
  addEventListener("scroll", () => {
    if (!pending) pending = requestAnimationFrame(update);
  }, { passive: true });
  addEventListener("resize", update);
  update();
  if (nav) keepNavOnOneLine(nav);
  return nav;
}

/**
 * Keeps the top bar on one line when the window is too narrow for the labels of the
 * current language: first the GitHub button keeps only its icon, then the section links
 * hide (as they already do on phones), then the GitHub button leaves the bar (it stays in
 * the footer and in the PDF section).
 */
function keepNavOnOneLine(nav: HTMLElement) {
  const wraps = () => {
    const boxes = [...nav.children]
      .map((child) => child.getBoundingClientRect())
      .filter((box) => box.width > 0);
    const firstLineEnd = Math.min(...boxes.map((box) => box.bottom));
    return boxes.some((box) => box.top >= firstLineEnd);
  };
  const fit = () => {
    nav.classList.remove("nav--tight", "nav--compact", "nav--minimal");
    if (wraps()) nav.classList.add("nav--tight");
    if (wraps()) nav.classList.add("nav--compact");
    if (wraps()) nav.classList.add("nav--minimal");
  };
  fit();
  addEventListener("resize", fit);
  onLangChange(fit);
  document.fonts.ready.then(fit);
}
