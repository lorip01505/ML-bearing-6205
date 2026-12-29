import type { Key } from "../engine/i18n";
import type { StageState } from "../scene/stage";

export type Tone = "dark" | "light";
export type ChartKind = "dip" | "rhythm" | "twoNumbers" | "physics" | "cloud" | "lives" | null;

export interface Chapter {
  id: string;
  label: Key;
  tone: Tone;
  chart: ChartKind;
  /** Shaft speed of the animation, rev/s (not the real one: slowed down to be seen) */
  spin: number;
  /** How much the 3D fades behind the chart, 0..1 */
  veil: number;
  stage: Partial<StageState>;
}

const NIGHT = "#0b0c0e";
const STUDIO = "#d9d8d2";
const PAPER = "#e4e3dd";

export const CHAPTERS: Chapter[] = [
  {
    id: "opening",
    label: "film.c0.label",
    tone: "dark",
    chart: null,
    spin: 0.05,
    veil: 0,
    stage: {
      camPos: [-6, 9, 150],
      camTarget: [0, 1, 0],
      fov: 30,
      yaw: -0.62,
      xray: 0,
      section: false,
      reflect: 1,
      grid: 0,
      shadow: 0,
      bg: NIGHT,
      env: 0.62,
      exposure: 1,
      key: 1,
      rim: 0,
      edgeShow: 0,
    },
  },
  {
    id: "spall",
    label: "film.c1.label",
    tone: "dark",
    chart: null,
    spin: 0.035,
    veil: 0,
    stage: {
      camPos: [40, 4, 98],
      camTarget: [-16, -13, 0],
      fov: 30,
      yaw: -0.3,
      xray: 1,
      section: false,
      reflect: 0,
      grid: 1,
      shadow: 0,
      bg: NIGHT,
      env: 0.5,
      exposure: 1,
      key: 0.9,
      rim: 1,
      edgeShow: 0,
    },
  },
  {
    id: "dip",
    label: "film.c2.label",
    tone: "light",
    chart: "dip",
    spin: 0,
    veil: 0,
    stage: {
      camPos: [-20, -10.5, 86],
      camTarget: [-20, -14.5, 0],
      fov: 30,
      yaw: 0,
      xray: 0,
      section: true,
      reflect: 0,
      grid: 0,
      shadow: 0,
      floor: 0,
      bg: STUDIO,
      env: 0.85,
      exposure: 0.9,
      key: 1,
      rim: 0.7,
      edgeShow: 0,
    },
  },
  {
    id: "rhythm",
    label: "film.c3.label",
    tone: "dark",
    chart: "rhythm",
    spin: 0.32,
    veil: 0.78,
    stage: {
      camPos: [-48, 2, 104],
      camTarget: [-28, -6, 0],
      fov: 30,
      yaw: -0.5,
      xray: 0,
      section: false,
      reflect: 0.6,
      grid: 0,
      shadow: 0,
      bg: NIGHT,
      env: 0.55,
      exposure: 1,
      key: 1,
      rim: 0,
      edgeShow: 0,
    },
  },
  {
    id: "two-numbers",
    label: "film.c4.label",
    tone: "light",
    chart: "twoNumbers",
    spin: 0.03,
    veil: 0.86,
    stage: {
      camPos: [-40, 8, 112],
      camTarget: [-24, -2, 0],
      fov: 30,
      yaw: -0.7,
      xray: 0,
      section: false,
      reflect: 0,
      grid: 0,
      shadow: 0.6,
      bg: PAPER,
      env: 0.95,
      exposure: 0.95,
      key: 1,
      rim: 0,
      edgeShow: 0,
    },
  },
  {
    id: "physics",
    label: "film.c5.label",
    tone: "light",
    chart: "physics",
    spin: 0.02,
    veil: 0,
    stage: {
      camPos: [-20, -10.5, 86],
      camTarget: [-20, -14.5, 0],
      fov: 30,
      yaw: 0,
      xray: 0,
      section: true,
      reflect: 0,
      grid: 0,
      shadow: 0,
      floor: 0,
      bg: STUDIO,
      env: 0.85,
      exposure: 0.9,
      key: 1,
      rim: 0.8,
      edgeShow: 1,
    },
  },
  {
    id: "learning",
    label: "film.c6.label",
    tone: "dark",
    chart: "cloud",
    spin: 0.03,
    veil: 0.8,
    stage: {
      camPos: [-30, 14, 120],
      camTarget: [-22, -4, 0],
      fov: 30,
      yaw: -0.45,
      xray: 1,
      section: false,
      reflect: 0,
      grid: 1,
      shadow: 0,
      bg: NIGHT,
      env: 0.5,
      exposure: 1,
      key: 0.9,
      rim: 1,
      edgeShow: 0,
    },
  },
  {
    id: "real",
    label: "film.c7.label",
    tone: "dark",
    chart: "lives",
    spin: 0.04,
    veil: 0.8,
    stage: {
      camPos: [-36, 12, 132],
      camTarget: [-26, -2, 0],
      fov: 30,
      yaw: -0.8,
      xray: 0,
      section: false,
      reflect: 0.8,
      grid: 0.6,
      shadow: 0,
      bg: NIGHT,
      env: 0.6,
      exposure: 1,
      key: 1,
      rim: 0.6,
      edgeShow: 0,
    },
  },
];

/** Inside a chapter: hold the pose, then blend into the next one over the last part. */
export const HOLD = 0.68;

export function mixHex(a: string, b: string, t: number) {
  const pa = parseInt(a.slice(1), 16);
  const pb = parseInt(b.slice(1), 16);
  const channel = (shift: number) => Math.round(((pa >> shift) & 255) * (1 - t) + ((pb >> shift) & 255) * t);
  return `#${[16, 8, 0].map((shift) => channel(shift).toString(16).padStart(2, "0")).join("")}`;
}
