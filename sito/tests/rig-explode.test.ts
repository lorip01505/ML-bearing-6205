// The exploded rig (last chapter of the film and the explorer): the parts come apart
// without cutting through one another. Checked at a hundred steps of the motion, on the
// bounding box of every mesh, which is stricter than the real shapes.
import * as THREE from "three";
import { beforeAll, describe, expect, it } from "vitest";
import type { PartId, Rig } from "../src/rig/model";

/** The model draws labels on canvases: in Node a canvas that ignores every drawing call is enough. */
function fakeCanvas() {
  const context = new Proxy(
    {},
    {
      get: (_target, property) => (property === "measureText" ? () => ({ width: 10 }) : () => undefined),
      set: () => true,
    },
  );
  return { width: 0, height: 0, getContext: () => context };
}

/** Contact is allowed: two boxes clash only if they overlap by more than this in all three axes (mm). */
const CONTACT = 0.5;

/** Pairs still fitted together when the rig is fully open: the base carries the supports,
 * and the shaft stays in its free-end support. */
const STILL_FITTED = ["base/supports", "shaft/supports"];

function meshBoxes(rig: Rig, amount: number) {
  rig.setExplode(amount);
  rig.root.updateMatrixWorld(true);
  const boxes: { part: PartId; box: THREE.Box3 }[] = [];
  for (const part of Object.values(rig.parts)) {
    for (const mesh of part.meshes) boxes.push({ part: part.id, box: new THREE.Box3().setFromObject(mesh) });
  }
  return boxes;
}

function depth(a: THREE.Box3, b: THREE.Box3) {
  return Math.min(
    Math.min(a.max.x, b.max.x) - Math.max(a.min.x, b.min.x),
    Math.min(a.max.y, b.max.y) - Math.max(a.min.y, b.min.y),
    Math.min(a.max.z, b.max.z) - Math.max(a.min.z, b.min.z),
  );
}

/** Pairs of different parts with overlapping meshes, as "a/b" in alphabetical order. */
function clashes(rig: Rig, amount: number): Set<string> {
  const boxes = meshBoxes(rig, amount);
  const found = new Set<string>();
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      if (boxes[i].part === boxes[j].part) continue;
      if (depth(boxes[i].box, boxes[j].box) > CONTACT) found.add([boxes[i].part, boxes[j].part].sort().join("/"));
    }
  }
  return found;
}

describe("exploded rig", () => {
  let steps: Set<string>[];

  beforeAll(async () => {
    (globalThis as { document?: unknown }).document = { createElement: () => fakeCanvas() };
    const { createRig } = await import("../src/rig/model");
    const rig = createRig("low");
    steps = Array.from({ length: 101 }, (_, step) => clashes(rig, step / 100));
  });

  it("parts that start apart never touch while the rig opens", () => {
    const fitted = steps[0];
    steps.forEach((found, step) => {
      expect([...found].filter((pair) => !fitted.has(pair)), `at ${step}%`).toEqual([]);
    });
  });

  it("parts fitted together come apart once and stay apart", () => {
    for (const pair of steps[0]) {
      if (STILL_FITTED.includes(pair)) continue;
      const apart = steps.findIndex((found) => !found.has(pair));
      expect(apart, pair).toBeGreaterThan(0);
      for (let step = apart; step < steps.length; step++) expect(steps[step].has(pair), `${pair} at ${step}%`).toBe(false);
    }
  });

  it("fully open, only the supports are still fitted", () => {
    expect([...steps[100]].sort()).toEqual([...STILL_FITTED].sort());
  });
});
