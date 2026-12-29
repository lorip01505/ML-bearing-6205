// Shapes of the exported data files: every recording is there, once.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import summaryJson from "../src/data/summary.json";
import type { Summary } from "../src/engine/types";

const summary = summaryJson as unknown as Summary;
const data = (name: string) => JSON.parse(readFileSync(new URL(`../public/data/${name}.json`, import.meta.url), "utf8"));

describe("exported data", () => {
  const life = data("life");
  const dips = data("dips");
  const film = data("film");

  it("life.json holds every 6 rev/s recording and every exam file", () => {
    const bearings = ["1", "2", "3"].map((key) => life.bearings[key]);
    const six = bearings.reduce((total, bearing) => total + bearing.six.length, 0);
    const exam = bearings.reduce((total, bearing) => total + bearing.exam.length, 0);
    expect(six).toBe(summary.counts.recordings6);
    expect(exam).toBe(summary.counts.examFiles);
    const graded = bearings.flatMap((bearing) => bearing.exam).filter((row: { role: string }) => row.role === "voto");
    expect(graded).toHaveLength(summary.counts.examGraded);
    for (const bearing of bearings) {
      expect(bearing.v32).toHaveLength(bearing.six.length);
      expect(bearing.sixColumns[0]).toBe("revs");
    }
  });

  it("dips.json has one dip of 128 points per recording", () => {
    const keys = Object.keys(dips.dips);
    expect(keys).toHaveLength(summary.counts.recordings6 + summary.counts.examFiles);
    expect(new Set(keys).size).toBe(keys.length);
    expect(dips.points).toBe(128);
    for (const key of keys) {
      const dip = dips.dips[key];
      const values: number[] = Array.isArray(dip) ? dip : dip.real ?? dip.values ?? Object.values(dip).find(Array.isArray);
      expect(values?.length, key).toBe(128);
    }
  });

  it("film.json has the simulated cloud and the physics sweep", () => {
    expect(film.cloud.rows).toHaveLength(summary.counts.simulated);
    expect(film.cloud.columns).toEqual(["L", "width20", "depth", "bearing"]);
    expect(film.physics.lengths.length).toBe(film.physics.shapes.length);
  });

  it("microscope checks match the 6 rev/s count", () => {
    expect(life.verification).toHaveLength(summary.counts.microscope);
  });
});
