// English and Italian texts: same keys, same placeholders, and every number placeholder resolved.
import { describe, expect, it } from "vitest";
import { en } from "../src/content/en";
import { it as italian } from "../src/content/it";
import { fill, t, type Key } from "../src/engine/i18n";
import { numberVars } from "../src/engine/vars";

/** Placeholders filled by the page at run time, not from summary.json. */
const RUNTIME: Record<string, string[]> = {
  "chart.bearing": ["n"],
  "film.chapter": ["n", "title"],
  "lab.bearingN": ["n"],
  "lab.lifeTitle": ["n"],
  "lab.load": ["load"],
  "lives.load": ["load"],
  "lives.early": ["abs"],
  "lives.late": ["abs"],
  "exam.speed": ["speed"],
  "downloads.meta": ["pages", "size"],
  "post.body": ["url"],
};

const placeholders = (text: string) => [...text.matchAll(/\{(\w+)\}/g)].map((match) => match[1]).sort();
const keys = Object.keys(en) as Key[];

describe("texts", () => {
  it("have the same keys in English and Italian", () => {
    expect(Object.keys(italian).sort()).toEqual([...keys].sort());
  });

  it("are never empty", () => {
    for (const key of keys) {
      expect(en[key].trim(), `en ${key}`).not.toBe("");
      expect(italian[key].trim(), `it ${key}`).not.toBe("");
    }
  });

  it("use the same placeholders in both languages", () => {
    for (const key of keys) {
      expect(placeholders(italian[key]), key).toEqual(placeholders(en[key]));
    }
  });

  it("leave no number placeholder unfilled", () => {
    for (const lang of ["en", "it"] as const) {
      const dictionary = lang === "en" ? en : italian;
      for (const key of keys) {
        const left = placeholders(fill(dictionary[key], lang));
        expect(left, `${lang} ${key}`).toEqual([...(RUNTIME[key] ?? [])].sort());
      }
    }
  });

  it("fill every number from summary.json", () => {
    for (const lang of ["en", "it"] as const) {
      const values = numberVars(lang);
      for (const [name, value] of Object.entries(values)) {
        expect(value, `${lang} ${name}`).not.toMatch(/NaN|undefined|Infinity/);
      }
    }
  });
});

describe("key results as the reader sees them", () => {
  it("in English", () => {
    const values = numberVars("en");
    expect(values.examMae).toBe("0.259");
    expect(values.examPass).toBe("0.25");
    expect(values.examGapUm).toBe("9");
    expect(values.sixMae).toBe("0.24");
    expect(values.v32Mae).toBe("1.16");
    expect(values.examAlarms).toBe("33 of 33");
    expect(values.examFalse).toBe("2 of 18");
    expect(values.sim).toBe("3,000");
  });

  it("in Italian", () => {
    const values = numberVars("it");
    expect(values.examMae).toBe("0,259");
    expect(values.sixMae).toBe("0,24");
    expect(values.examAlarms).toBe("33 su 33");
    expect(values.sim).toBe("3.000");
  });

  it("the LinkedIn post carries the link and no unfilled placeholder", () => {
    for (const lang of ["en", "it"] as const) {
      const post = t("post.body", { url: "https://example.org" }, lang);
      expect(post).toContain("https://example.org");
      expect(post).not.toMatch(/\{\w+\}/);
    }
  });
});
