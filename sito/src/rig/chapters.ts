import type { Key } from "../engine/i18n";
import type { PartId } from "./model";
import type { RigLook, RigView } from "./stage";

export interface RigTag {
  /** A named point of the rig (Rig.points) */
  point: string;
  label: Key;
  /** Which side of the point the label goes; right by default */
  side?: "left" | "right";
}

export interface RigChapter {
  id: string;
  label: Key;
  view: RigView;
  look: Partial<RigLook>;
  /** Shaft speed of the animation, rev/s: slowed down so the eye can follow it */
  spin: number;
  tags: RigTag[];
}

const view = (
  focus: [number, number, number],
  yaw: number,
  pitch: number,
  dist: number,
  shiftX = 0.16,
  tall = 1,
): RigView => ({ focus, yaw, pitch, dist, fov: 30, shiftX, shiftY: 0, tall });

export const RIG_CHAPTERS: RigChapter[] = [
  {
    id: "rig",
    label: "rig.c0.label",
    view: view([20, 150, 0], 0.62, 0.3, 2350, 0.17, 1.55),
    look: {},
    spin: 0.4,
    tags: [],
  },
  {
    id: "motor",
    label: "rig.c1.label",
    view: view([-330, 215, -60], -0.55, 0.24, 1650, 0.17),
    look: { highlight: "motor" },
    spin: 0.4,
    tags: [
      { point: "motor", label: "rig.c1.tagMotor" },
      { point: "drive", label: "rig.c1.tagDrive" },
    ],
  },
  {
    id: "shaft",
    label: "rig.c2.label",
    view: view([40, 175, 0], 0.85, 0.3, 1650, 0.16, 1.2),
    look: { highlight: "supports" },
    spin: 0.4,
    tags: [
      { point: "coupling", label: "rig.c2.tagCoupling", side: "left" },
      { point: "supportDrive", label: "rig.c2.tagDrive" },
      { point: "supportFree", label: "rig.c2.tagFree" },
    ],
  },
  {
    id: "revolutions",
    label: "rig.c3.label",
    view: view([120, 200, 0], 1.05, 0.32, 1050, 0.16),
    look: { highlight: "tacho" },
    spin: 0.25,
    tags: [
      { point: "tacho", label: "rig.c3.tagTacho" },
      { point: "encoder", label: "rig.c3.tagEncoder", side: "left" },
    ],
  },
  {
    id: "load",
    label: "rig.c4.label",
    view: view([200, 170, -170], 2.1, 0.34, 1400, 0.16, 1.2),
    look: { highlight: "hydraulic" },
    spin: 0.4,
    tags: [
      { point: "pump", label: "rig.c4.tagPump" },
      { point: "cylinder", label: "rig.c4.tagCylinder", side: "left" },
    ],
  },
  {
    id: "cell",
    label: "rig.c5.label",
    view: view([350, 190, -140], 2.5, 0.62, 900, 0.16),
    look: { highlight: "loadcell" },
    spin: 0.4,
    tags: [{ point: "loadCell", label: "rig.c5.tagCell" }],
  },
  {
    id: "sensors",
    label: "rig.c6.label",
    view: view([350, 190, 30], 1.3, 0.35, 760, 0.16),
    look: { highlight: "accel" },
    spin: 0.4,
    tags: [
      { point: "accH", label: "rig.c6.tagH" },
      { point: "accV", label: "rig.c6.tagV" },
    ],
  },
  {
    id: "bearing",
    label: "rig.c7.label",
    view: view([350, 168, -12], 1.15, 0.32, 270, 0.15),
    look: { ghost: { housing: 0.92, accel: 0.7, loadcell: 0.2 }, pitGlow: 1 },
    spin: 0.12,
    tags: [{ point: "pit", label: "rig.c7.tagPit" }],
  },
  {
    id: "explore",
    label: "rig.c8.label",
    view: view([40, 170, 0], -0.72, 0.34, 2600, 0.17, 1.35),
    look: { explode: 0.6 },
    spin: 0.2,
    tags: [],
  },
];

/** Where the explorer flies when a part is chosen: focus, distance and a good angle to see it. */
export interface PartView {
  focus: [number, number, number];
  dist: number;
  yaw: number;
  pitch: number;
}

export const PART_FOCUS: Record<PartId, PartView> = {
  base: { focus: [0, 40, 0], dist: 2200, yaw: 0.62, pitch: 0.42 },
  motor: { focus: [-330, 215, -60], dist: 1300, yaw: -0.55, pitch: 0.24 },
  drive: { focus: [-430, 340, -230], dist: 950, yaw: -0.3, pitch: 0.22 },
  coupling: { focus: [-90, 170, 0], dist: 480, yaw: 0.35, pitch: 0.3 },
  shaft: { focus: [130, 170, 0], dist: 1100, yaw: 0.45, pitch: 0.34 },
  supports: { focus: [110, 160, 0], dist: 1150, yaw: 0.85, pitch: 0.3 },
  encoder: { focus: [112, 175, 0], dist: 480, yaw: 0.9, pitch: 0.3 },
  tacho: { focus: [175, 215, -30], dist: 560, yaw: 1.05, pitch: 0.35 },
  hydraulic: { focus: [220, 170, -200], dist: 1150, yaw: 2.1, pitch: 0.34 },
  loadcell: { focus: [350, 180, -130], dist: 620, yaw: 2.5, pitch: 0.62 },
  housing: { focus: [350, 170, 0], dist: 650, yaw: 1.3, pitch: 0.35 },
  accel: { focus: [345, 200, 40], dist: 520, yaw: 1.3, pitch: 0.35 },
  bearing: { focus: [350, 168, -12], dist: 300, yaw: 1.15, pitch: 0.32 },
  daq: { focus: [418, 40, 228], dist: 700, yaw: 0.3, pitch: 0.5 },
};

export const OVERVIEW: RigView = view([20, 150, 0], 0.62, 0.3, 2350, 0, 1.5);
