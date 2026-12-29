import summaryJson from "../data/summary.json";
import { dateTime, fraction, num, percent, roundHalf, sci, shortDate, thousands, type Lang } from "./format";
import type { Summary } from "./types";

export const summary = summaryJson as unknown as Summary;

/** How much the 3D dip is magnified in the film. A display choice, said in the text. */
export const DIP_MAGNIFY = 50;

const trim = (value: number, lang: Lang) => num(value, Number.isInteger(value) ? 0 : 1, lang);
const list = (items: string[], lang: Lang) =>
  items.length < 2 ? items.join("") : `${items.slice(0, -1).join(", ")} ${lang === "it" ? "e" : "and"} ${items[items.length - 1]}`;

/**
 * Every number the texts can show, formatted for the language. The texts use {name} placeholders,
 * so no result is ever typed by hand: they all come from the v4 files through summary.json.
 */
export function numberVars(lang: Lang, s: Summary = summary): Record<string, string> {
  const n = (value: number, digits: number, signed = false) => num(value, digits, lang, signed);
  const f = (value: [number, number]) => fraction(value, lang);
  const at = Object.fromEntries(s.exam.timeline.map((event) => [event.key, event.at]));
  const reportedExam = roundHalf(s.exam.mae, 3);
  const examGapUm = Math.round((reportedExam - s.rules.examPassMm) * 1000);
  const delay = (bearing: string) => s.six.alarmDelays[bearing];

  return {
    name: s.bearing.name,
    balls: String(s.bearing.balls),
    ballMm: n(s.bearing.ballMm, 2),
    boreMm: trim(s.bearing.boreMm, lang),
    outerMm: trim(s.bearing.outerMm, lang),
    widthMm: trim(s.bearing.widthMm, lang),
    pitchMm: n(s.bearing.pitchDiameterMm, 2),
    spacing: n(s.bearing.ballSpacingMm, 1),
    ballPass: n(s.bearing.ballPassPerRev, 2),
    alarm: n(s.rules.alarmMm, 1),
    minGraded: trim(s.rules.minGradedMm, lang),
    load1: trim(s.bearing.loadsKN["1"], lang),
    load2: trim(s.bearing.loadsKN["2"], lang),
    load3: trim(s.bearing.loadsKN["3"], lang),

    rec6: thousands(s.counts.recordings6, lang),
    sim: thousands(s.counts.simulated, lang),
    simPer: thousands(s.counts.trainPerMachine, lang),
    examFiles: String(s.counts.examFiles),
    examGraded: String(s.counts.examGraded),
    examMoments: String(s.counts.examMoments),
    micro: String(s.counts.microscope),
    micro2: String(s.counts.microscopeFrom2),
    below2Count: String(s.counts.below2),
    scenarios: String(s.counts.robustnessScenarios),

    sixMae: n(s.six.mae, 2),
    sixMae3: n(s.six.mae, 3),
    sixMax: n(s.six.max, 2),
    sixMedian: n(s.six.median, 2),
    sixAlarms: f(s.six.alarms),
    sixFalse: f(s.six.false),
    sixInMargin: f(s.six.inMargin),
    sixWithin05: String(s.six.within05),
    sixBelow2: n(s.six.below2, 2),
    six1: n(s.six.perBearing["1"], 2),
    six2: n(s.six.perBearing["2"], 2),
    six3: n(s.six.perBearing["3"], 2),
    band1: n(s.six.bands[0].mae, 2),
    band1Bias: n(s.six.bands[0].bias, 2, true),
    band2: n(s.six.bands[1].mae, 2),
    band3: n(s.six.bands[2].mae, 2),
    band1Count: String(s.six.bands[0].n),
    band2Count: String(s.six.bands[1].n),
    band3Count: String(s.six.bands[2].n),
    bandEdge: trim(s.six.bands[1].to ?? 6, lang),
    delay1: n(delay("1"), 0, true),
    delay2: n(delay("2"), 0, true),
    delay3: n(delay("3"), 0, true),
    delay1Abs: thousands(Math.abs(delay("1")), lang),
    delay2Abs: thousands(Math.abs(delay("2")), lang),
    delay3Abs: thousands(Math.abs(delay("3")), lang),

    intMae: n(s.internal.mae, 2),
    intMax: n(s.internal.max, 2),

    examMae: n(s.exam.mae, 3),
    examMae2: n(s.exam.mae, 2),
    examPass: n(s.rules.examPassMm, 2),
    examGapUm: String(examGapUm),
    examMax: n(s.exam.max, 2),
    examAlarms: f(s.exam.alarms),
    examFalse: f(s.exam.false),
    examInMargin: f(s.exam.inMargin),
    examInMarginPct: percent(s.exam.inMargin[0] / s.exam.inMargin[1], lang),
    sixInMarginPct: percent(s.six.inMargin[0] / s.six.inMargin[1], lang),
    speed12: n(s.exam.perSpeed["12"].mae, 3),
    speed15: n(s.exam.perSpeed["15"].mae, 3),
    speed20: n(s.exam.perSpeed["20"].mae, 3),
    exam1: n(s.exam.perBearing["1"], 2),
    exam2: n(s.exam.perBearing["2"], 2),
    exam3: n(s.exam.perBearing["3"], 2),
    below35: n(s.exam.below35, 2),
    below35Bias: n(s.exam.below35Bias, 2, true),
    from35: n(s.exam.from35, 2),
    spread: n(s.exam.sameDefectSpread, 2),
    dryRun: n(s.exam.dryRun.mae, 3),
    timeRules: dateTime(at.rules, lang),
    timeFirst: dateTime(at.firstOpen, lang),
    timeResume: dateTime(at.resume, lang, false),
    timeResult: dateTime(at.result, lang, false),
    codeExam: s.exam.codeAtExam,
    codeNow: s.source.codeNow,

    v32Mae: n(s.v32.rightRuler.mae, 2),
    v32Max: n(s.v32.rightRuler.max, 1),
    v32Alarms: f(s.v32.rightRuler.alarms),
    v32False: f(s.v32.rightRuler.false),
    v32Official: n(s.v32.official.mae, 2),
    v32OfficialN: String(s.v32.official.n),
    v32OfficialAlarms: f(s.v32.official.alarms),
    v32OfficialFalse: f(s.v32.official.false),
    gain: n(s.v32.rightRuler.mae / s.six.mae, 1),

    limAll: n(s.limit.allUncertain, 2),
    limMachine: n(s.limit.machineKnown, 2),
    limShape: n(s.limit.shapeKnown, 2),
    limEdge: n(s.limit.edgeKnown, 2),
    repeat: n(s.limit.repeatability, 2),
    rulers: n(s.rulers.mean, 2),
    rulersMax: n(s.rulers.max, 2),
    rulersN: String(s.rulers.n),
    fixed: n(s.limit.fixedCorrection, 2),
    robMin: n(s.robustness.min, 2),
    robMax: n(s.robustness.maxWithoutEdgeAtMax, 2),
    robEdge: n(s.robustness.edgeAtMax, 2),
    edgeMin: n(s.edge.min, 2, true),
    edgeMax: n(s.edge.max, 2, true),
    photos: String(s.edge.photos),
    contactPatch: n(s.contactPatchMm, 1),
    dipMin: n(s.dipDepthUm.min, 0),
    dipMax: n(s.dipDepthUm.max, 0),
    simscapeDiff: n(s.simscape.widthDiffMax, 2),
    pitL: n(s.realPit.lengthMm, 1),
    pitAcc: n(s.realPit.accelerometer, 1),
    pitCell: n(s.realPit.loadCell, 1),
    pitCalcMin: n(s.realPit.calcMin, 1),
    pitCalcMax: n(s.realPit.calcMax, 1),

    rhBearing: String(s.examples.rhythm.bearing),
    rhRevs: thousands(s.examples.rhythm.revs, lang),
    rhL: n(s.examples.rhythm.trueL, 1),
    rhPasses: String(s.examples.rhythm.passes),
    exBearing: String(s.examples.twoNumbers.bearing),
    exRevs: thousands(s.examples.twoNumbers.revs, lang),
    exL: n(s.examples.twoNumbers.trueL, 1),
    exWidth: n(s.examples.twoNumbers.width20, 2),
    exDepth: n(s.examples.twoNumbers.depth, 1),

    magnify: thousands(DIP_MAGNIFY, lang),
    rigFsKHz: n(s.rig.fsHz / 1000, 1),
    rigFs: thousands(s.rig.fsHz, lang),
    rigKLoad: sci(s.rig.kLoad, lang),
    rigKSupports: sci(s.rig.kSupports, lang),
    rigPasses: thousands(Math.round(s.rig.passesMedian6), lang),
    rigRps: n(s.rig.rpsMedian6, 2),
    rigRpm: thousands(Math.round(s.rig.rpsMedian6 * 60), lang),
    rigSpeeds: list(s.rig.examSpeeds.map(String), lang),
    rigTopSpeed: String(Math.max(...s.rig.examSpeeds)),
    generated: shortDate(s.generated, lang),
    year: s.generated.slice(0, 4),
    commit: (s.source.commit ?? "").slice(0, 7),
  };
}
