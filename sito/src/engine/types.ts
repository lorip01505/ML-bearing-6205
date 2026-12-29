// Shapes of the JSON files written by scripts/esporta_dati.py

export type Fraction = [number, number];

export interface Band {
  from: number;
  to: number | null;
  n: number;
  mae: number;
  bias: number;
}

export interface Score {
  n: number;
  mae: number;
  median: number;
  max: number;
  bias: number;
  alarms: Fraction;
  false: Fraction;
  inMargin: Fraction;
}

export interface SpeedScore {
  mae: number;
  max: number;
  alarms: Fraction;
  false: Fraction;
  inMargin: Fraction;
  bias: number;
}

export interface TimelineEvent {
  key: "rules" | "firstOpen" | "resume" | "result";
  at: string;
}

export interface RigFacts {
  /** Sampling rate of the UNSW files, read from one of them [Hz] */
  fsHz: number;
  /** Stiffnesses of the v4 machine model, v4/fisica/cuscinetto.py [N/m] */
  kLoad: number;
  kSupports: number;
  kMount: number;
  /** Median number of averaged ball passes, and of revolutions per second, at 6 rev/s */
  passesMedian6: number;
  rpsMedian6: number;
  examSpeeds: number[];
}

export interface Summary {
  generated: string;
  bearing: {
    name: string;
    boreMm: number;
    outerMm: number;
    widthMm: number;
    balls: number;
    ballMm: number;
    pitchDiameterMm: number;
    outerRaceRadiusMm: number;
    grooveRatio: number;
    ballSpacingMm: number;
    cageRatio: number;
    ballPassPerRev: number;
    loadsKN: Record<string, number>;
  };
  rules: { alarmMm: number; examPassMm: number; minGradedMm: number };
  counts: {
    recordings6: number;
    simulated: number;
    examFiles: number;
    examGraded: number;
    examMoments: number;
    microscope: number;
    microscopeFrom2: number;
    below2: number;
    trainPerMachine: number;
    robustnessScenarios: number;
  };
  internal: { n: number; mae: number; max: number };
  six: Score & {
    below2: number;
    perBearing: Record<string, number>;
    within05: number;
    bands: Band[];
    alarmDelays: Record<string, number>;
  };
  exam: Score & {
    passed: boolean;
    complete: boolean;
    perSpeed: Record<string, SpeedScore>;
    perBearing: Record<string, number>;
    below35: number;
    below35Bias: number;
    from35: number;
    sameDefectSpread: number;
    bands: Band[];
    codeAtExam: string;
    timeline: TimelineEvent[];
    dryRun: { mae: number; max: number };
  };
  v32: {
    official: { mae: number; n: number; alarms: Fraction; false: Fraction };
    rightRuler: { n: number; mae: number; max: number; alarms: Fraction; false: Fraction };
  };
  limit: {
    allUncertain: number;
    machineKnown: number;
    shapeKnown: number;
    edgeKnown: number;
    repeatability: number;
    rulers: number;
    fixedCorrection: number;
  };
  rulers: { n: number; mean: number; max: number };
  edge: { min: number; max: number; photos: number };
  robustness: {
    min: number;
    maxWithoutEdgeAtMax: number;
    edgeAtMax: number;
    rows: { scenario: string; mae: number; max: number }[];
  };
  versions: { name: string; mae: number; max: number; fixedBefore: boolean }[];
  simscape: { widthDiffMax: number };
  realPit: { lengthMm: number; accelerometer: number; loadCell: number; calcMin: number; calcMax: number };
  contactPatchMm: number;
  rig: RigFacts;
  dipDepthUm: { min: number; max: number };
  examples: {
    rhythm: { bearing: number; revs: number; trueL: number; passes: number };
    twoNumbers: { bearing: number; revs: number; trueL: number; width20: number; depth: number };
  };
  source: {
    commit: string | null;
    v4Unchanged: boolean | null;
    codeNow: string;
    codeAtExam: string;
    replicaIdentical: boolean;
    files: Record<string, string>;
  };
}

/** One averaged dip, 128 points over one ball spacing, peak in the middle. */
export interface Dip {
  shape: number[];
  width20: number;
  width50: number;
  depth: number;
  peak: number;
  bases: [number, number];
  left: number;
  right: number;
  rps?: number;
  passes?: number;
}

export interface ExamRow {
  moment: number;
  speed: number;
  file: string;
  trueL: number;
  fromStop: number;
  role: "rumore" | "voto" | "escluso";
  rps: number;
  width20: number;
  depth: number;
  estimate: number;
  margin: number;
  error: number;
}

/** [revs, estimate, margin, width20, depth, rps, smoothed] */
export type SixRow = [number, number, number, number, number, number, number];

export interface BearingLife {
  loadKN: number;
  six: SixRow[];
  sixColumns: string[];
  v32: [number, number][];
  microscope: [number, number, string][];
  alarm: { trueCross: number; raised: number; delay: number };
  exam: ExamRow[];
}

export interface VerificationRow {
  bearing: number;
  revs: number;
  trueL: number;
  estimate: number;
  margin: number;
  v32: number;
}

export interface Life {
  bearings: Record<string, BearingLife>;
  verification: VerificationRow[];
  ballSpacingMm: number;
}

export interface Dips {
  points: number;
  spanMm: number;
  dips: Record<string, Dip>;
}

export interface Film {
  rhythm: {
    bearing: number;
    revs: number;
    rps: number;
    ballPassHz: number;
    passes: number;
    raw: number[];
    rawStep: number;
    single: number[][];
    mean: number[];
    noise: number;
    meanPeakToPeak: number;
  };
  twoNumbers: { bearing: number; revs: number; key: string; dip: Dip };
  physics: {
    lengths: number[];
    shapes: number[][];
    pushes: number[][];
    width20: number[];
    depth: number[];
    width20Edges: [number, number][];
  };
  realPit: { x: number[]; authors: number[]; trueRadius: number[]; lengthMm: number };
  cloud: { columns: string[]; rows: [number, number, number, number][] };
}

export interface PhysicsCurve extends Dip {
  push: number[];
}

export interface Physics {
  lengths: number[];
  edges: number[];
  fixed: Record<string, number>;
  machines: Record<string, { bearings: number[]; curves: PhysicsCurve[][] }>;
}
