export type Lang = "en" | "it";

const locales: Record<Lang, string> = { en: "en-GB", it: "it-IT" };
const cache = new Map<string, Intl.NumberFormat>();

function formatter(lang: Lang, digits: number, signed = false) {
  const key = `${lang}-${digits}-${signed}`;
  let found = cache.get(key);
  if (!found) {
    found = new Intl.NumberFormat(locales[lang], {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      signDisplay: signed ? "exceptZero" : "auto",
      useGrouping: true,
    });
    cache.set(key, found);
  }
  return found;
}

/**
 * Rounds half away from zero on the decimal value, as the v4 reports do (0.245 -> 0.25),
 * instead of on the binary value that Intl would see (0.24499999...).
 */
export function roundHalf(value: number, digits: number) {
  const factor = Math.pow(10, digits);
  const scaled = Math.abs(value) * factor;
  const rounded = Math.round(Number(scaled.toPrecision(12)));
  return (Math.sign(value) * rounded) / factor;
}

export function num(value: number, digits: number, lang: Lang, signed = false) {
  // Minus sign as a true minus (U+2212) for typography
  return formatter(lang, digits, signed).format(roundHalf(value, digits)).replace("-", "\u2212");
}

export function fraction([part, total]: [number, number], lang: Lang) {
  return lang === "it" ? `${part} su ${total}` : `${part} of ${total}`;
}

export function percent(value: number, lang: Lang, digits = 0) {
  return `${num(value * 100, digits, lang)}${lang === "it" ? " %" : "%"}`;
}

export function thousands(value: number, lang: Lang) {
  return num(value, 0, lang);
}

export function dateTime(iso: string, lang: Lang, withDay = true) {
  const [day, time] = iso.split("T");
  const [year, month, date] = day.split("-").map(Number);
  const [hour, minute] = time.split(":").map(Number);
  const when = new Date(Date.UTC(year, month - 1, date, hour, minute));
  const options: Intl.DateTimeFormatOptions = withDay
    ? { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC" }
    : { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC" };
  return new Intl.DateTimeFormat(locales[lang], options).format(when);
}

const SUPERSCRIPT: Record<string, string> = {
  "0": "\u2070", "1": "\u00b9", "2": "\u00b2", "3": "\u00b3", "4": "\u2074",
  "5": "\u2075", "6": "\u2076", "7": "\u2077", "8": "\u2078", "9": "\u2079", "-": "\u207b",
};

/** Scientific notation for readers: 3.7 × 10⁷ (3,7 × 10⁷ in Italian). */
export function sci(value: number, lang: Lang, digits = 1) {
  const exponent = Math.floor(Math.log10(Math.abs(value)));
  const mantissa = roundHalf(value / Math.pow(10, exponent), digits);
  const shown = Number.isInteger(mantissa) ? num(mantissa, 0, lang) : num(mantissa, digits, lang);
  const power = String(exponent).split("").map((char) => SUPERSCRIPT[char]).join("");
  return `${shown} \u00d7 10${power}`;
}

export function shortDate(iso: string, lang: Lang) {
  const [year, month, date] = iso.slice(0, 10).split("-").map(Number);
  return new Intl.DateTimeFormat(locales[lang], { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(
    new Date(Date.UTC(year, month - 1, date)),
  );
}
