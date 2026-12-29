// The numbers on the site must be the v4 numbers. These tests read the v4 files (read only)
// and compare them with src/data/summary.json, which every text and chart uses.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import summaryJson from "../src/data/summary.json";
import type { Summary } from "../src/engine/types";

const summary = summaryJson as unknown as Summary;
const repository = new URL("../../", import.meta.url);
const read = (path: string) => readFileSync(new URL(path, repository), "utf8");
const json = (path: string) => JSON.parse(read(path));

function csv(path: string) {
  const [head, ...lines] = read(path).trim().split(/\r?\n/);
  const columns = head.split(",");
  return lines.map((line) => Object.fromEntries(line.split(",").map((value, index) => [columns[index], value])));
}

const ratio = (text: string) => text.split("/").map(Number);
const near = (actual: number, expected: number, tolerance = 0.0005) =>
  expect(Math.abs(actual - expected), `${actual} vs ${expected}`).toBeLessThanOrEqual(tolerance);

describe("blind test", () => {
  const exam = json("v4/risultati/esame_finale.json");

  it("matches esame_finale.json", () => {
    expect(summary.exam.n).toBe(exam.registrazioni_con_voto);
    expect(summary.exam.complete).toBe(exam.campione_completo);
    expect(summary.exam.passed).toBe(exam.passato);
    near(summary.exam.mae, exam.errore_medio_mm);
    near(summary.exam.max, exam.tutte.errore_massimo_mm);
    expect(summary.exam.alarms).toEqual(ratio(exam.tutte.allarmi_visti));
    expect(summary.exam.false).toEqual(ratio(exam.tutte.falsi_allarmi));
    expect(summary.exam.inMargin).toEqual(ratio(exam.tutte.dentro_il_margine));
    for (const speed of ["12", "15", "20"]) {
      near(summary.exam.perSpeed[speed].mae, exam.per_velocita[speed].errore_medio_mm);
    }
    for (const bearing of ["1", "2", "3"]) {
      near(summary.exam.perBearing[bearing], exam.tutte.errore_per_cuscinetto_mm[bearing]);
    }
    expect(summary.exam.codeAtExam).toBe(exam.codice);
  });

  it("is recomputed row by row from esame_finale.csv", () => {
    const graded = csv("v4/risultati/esame_finale.csv").filter((row) => row.ruolo === "voto");
    expect(graded).toHaveLength(summary.counts.examGraded);
    for (const row of graded) {
      near(Number(row.stima_mm) - Number(row.L_mm), Number(row.errore_mm), 0.002);
    }
    const mae = graded.reduce((sum, row) => sum + Math.abs(Number(row.errore_mm)), 0) / graded.length;
    near(mae, summary.exam.mae);
    expect(mae).toBeGreaterThan(summary.rules.examPassMm);

    const alarm = summary.rules.alarmMm;
    const large = graded.filter((row) => Number(row.L_mm) > alarm);
    const small = graded.filter((row) => Number(row.L_mm) <= alarm);
    expect([large.filter((row) => Number(row.stima_mm) > alarm).length, large.length]).toEqual(summary.exam.alarms);
    expect([small.filter((row) => Number(row.stima_mm) > alarm).length, small.length]).toEqual(summary.exam.false);
  });

  it("missed the pass line by the gap the texts say", () => {
    const gapUm = Math.round((Math.round(summary.exam.mae * 1000) / 1000 - summary.rules.examPassMm) * 1000);
    expect(gapUm).toBe(9);
  });
});

describe("6 rev/s check and internal test", () => {
  const report = json("v4/risultati/riassunto.json");

  it("matches riassunto.json", () => {
    const six = report.unsw_6hz_gia_visti;
    expect(summary.six.n).toBe(six.misure_da_2_mm);
    near(summary.six.mae, six.errore_medio_mm);
    near(summary.six.max, six.errore_massimo_mm);
    expect(summary.six.alarms).toEqual(ratio(six.allarmi_visti));
    expect(summary.six.false).toEqual(ratio(six.falsi_allarmi));
    expect(summary.six.inMargin).toEqual(ratio(six.dentro_il_margine));
    for (const bearing of ["1", "2", "3"]) near(summary.six.perBearing[bearing], six.errore_per_cuscinetto_mm[bearing]);

    near(summary.internal.mae, report.prova_interna.errore_medio_mm);
    expect(summary.internal.n).toBe(report.prova_interna.prove_da_2_mm);
  });
});

describe("source", () => {
  it("was exported from an unchanged v4 whose code fingerprint is the published one", () => {
    expect(summary.source.v4Unchanged).toBe(true);
    expect(summary.source.codeNow).toBe("3c0d0eb590b07129");
    expect(summary.source.replicaIdentical).toBe(true);
  });

  it("training used only simulated pits, 3,000 of them", () => {
    expect(summary.counts.simulated).toBe(3000);
    expect(summary.counts.trainPerMachine * 3).toBe(summary.counts.simulated);
  });
});

describe("the test rig", () => {
  const model = read("v4/fisica/cuscinetto.py");
  const field = (name: string) => Number(model.match(new RegExp(`${name}: float = ([0-9.e+-]+)`))?.[1]);

  it("uses the stiffnesses of the v4 machine model", () => {
    expect(summary.rig.kLoad).toBe(field("k_carico"));
    expect(summary.rig.kSupports).toBe(field("k_sostegni"));
    expect(summary.rig.kMount).toBe(field("k_montaggio"));
  });

  it("uses the loads of the v4 machine model", () => {
    const loads = model.match(/CARICHI = \{1: ([0-9.e]+), 2: ([0-9.e]+), 3: ([0-9.e]+)\}/);
    expect(loads).not.toBeNull();
    for (const [index, bearing] of ["1", "2", "3"].entries()) {
      near(summary.bearing.loadsKN[bearing], Number(loads![index + 1]) / 1000, 1e-9);
    }
  });

  it("samples like the UNSW files and turns at the exam speeds", () => {
    expect(summary.rig.fsHz).toBe(51200);
    expect(summary.rig.examSpeeds).toEqual([12, 15, 20]);
    expect(summary.rig.rpsMedian6).toBeGreaterThan(5.5);
    expect(summary.rig.rpsMedian6).toBeLessThan(6.0);
    expect(summary.rig.passesMedian6).toBeGreaterThan(100);
  });
});
