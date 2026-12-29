import { en } from "../content/en";
import { it } from "../content/it";
import type { Lang } from "./format";
import { numberVars } from "./vars";

export type Key = keyof typeof en;
export const dictionaries: Record<Lang, Record<Key, string>> = { en, it };

const STORAGE = "spall6205.lang";
let current: Lang = "en";
const varsCache = new Map<Lang, Record<string, string>>();

export function vars(lang: Lang = current) {
  let found = varsCache.get(lang);
  if (!found) {
    found = numberVars(lang);
    varsCache.set(lang, found);
  }
  return found;
}

/** Fills {placeholders} with formatted numbers. Unknown names stay visible, so tests can catch them. */
export function fill(text: string, lang: Lang = current, extra: Record<string, string> = {}) {
  const values = { ...vars(lang), ...extra };
  return text.replace(/\{(\w+)\}/g, (match, name: string) => values[name] ?? match);
}

export function t(key: Key, extra: Record<string, string> = {}, lang: Lang = current) {
  return fill(dictionaries[lang][key], lang, extra);
}

export function lang() {
  return current;
}

export function initialLang(): Lang {
  const asked = new URLSearchParams(location.search).get("lang");
  if (asked === "en" || asked === "it") return asked;
  try {
    const saved = localStorage.getItem(STORAGE);
    if (saved === "en" || saved === "it") return saved;
  } catch {
    // Storage blocked: stay in English
  }
  return "en";
}

/** Writes every [data-i18n] text and [data-i18n-attr] attribute of the page. */
export function apply(root: ParentNode = document) {
  root.querySelectorAll<HTMLElement>("[data-i18n]").forEach((element) => {
    element.textContent = t(element.dataset.i18n as Key);
  });
  root.querySelectorAll<HTMLElement>("[data-i18n-html]").forEach((element) => {
    // Only our own strings reach innerHTML: they hold <em>, <strong>, <br> and links
    element.innerHTML = t(element.dataset.i18nHtml as Key);
  });
  root.querySelectorAll<HTMLElement>("[data-i18n-attr]").forEach((element) => {
    for (const pair of (element.dataset.i18nAttr ?? "").split(";")) {
      const [attribute, key] = pair.split(":").map((part) => part.trim());
      if (attribute && key) element.setAttribute(attribute, t(key as Key));
    }
  });
  // The texts were hidden until now (site.css), so no other language flashes on load
  document.documentElement.classList.add("i18n");
}

export function setLang(next: Lang, remember = true) {
  current = next;
  document.documentElement.lang = next;
  if (remember) {
    try {
      localStorage.setItem(STORAGE, next);
    } catch {
      // Storage blocked: the choice lasts for this page only
    }
  }
  document.querySelectorAll<HTMLButtonElement>("[data-lang]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.lang === next));
  });
  apply();
  document.dispatchEvent(new CustomEvent("langchange", { detail: next }));
}

export function onLangChange(callback: (lang: Lang) => void) {
  document.addEventListener("langchange", (event) => callback((event as CustomEvent<Lang>).detail));
}
