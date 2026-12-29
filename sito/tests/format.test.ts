// Number formats: decimal point or comma, true minus sign, rounding half away from zero like the v4 reports.
import { describe, expect, it } from "vitest";
import { fraction, num, percent, roundHalf, sci, thousands } from "../src/engine/format";

describe("formats", () => {
  it("round half away from zero on the decimal value", () => {
    expect(roundHalf(0.245, 2)).toBe(0.25);
    expect(roundHalf(-0.245, 2)).toBe(-0.25);
    expect(roundHalf(0.2592, 3)).toBe(0.259);
    expect(roundHalf(1.1608, 2)).toBe(1.16);
  });

  it("write decimals the English and the Italian way", () => {
    expect(num(0.2592, 3, "en")).toBe("0.259");
    expect(num(0.2592, 3, "it")).toBe("0,259");
  });

  it("use a true minus sign and show the plus only when asked", () => {
    expect(num(-0.3427, 2, "en")).toBe("\u22120.34");
    expect(num(0.04, 2, "en", true)).toBe("+0.04");
    expect(num(0, 2, "en", true)).toBe("0.00");
  });

  it("group thousands", () => {
    expect(thousands(294611, "en")).toBe("294,611");
    expect(thousands(294611, "it")).toBe("294.611");
    expect(thousands(3000, "it")).toBe("3.000");
  });

  it("write fractions and percentages", () => {
    expect(fraction([33, 33], "en")).toBe("33 of 33");
    expect(fraction([2, 18], "it")).toBe("2 su 18");
    expect(percent(42 / 51, "en")).toBe("82%");
    expect(percent(42 / 51, "it")).toBe("82 %");
  });

  it("write stiffnesses in powers of ten", () => {
    expect(sci(3.7e7, "en")).toBe("3.7 \u00d7 10\u2077");
    expect(sci(3.7e7, "it")).toBe("3,7 \u00d7 10\u2077");
    expect(sci(5e8, "en")).toBe("5 \u00d7 10\u2078");
  });
});
