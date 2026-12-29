import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { createBearing, type Bearing } from "../scene/bearing";

/*
 * The UNSW bearing test rig, drawn from its published description (millimetres):
 * a SpectraQuest Bearing Prognostics Simulator, 1020 × 610 mm aluminium base on six isolators,
 * AC motor with inverter, jaw coupling, 2 in shaft on an SKF N210 and two NSK 7011 support bearings,
 * the 6205 test bearing overhung in a floating housing, loaded sideways by a hydraulic cylinder
 * through a rod pinned at both ends with a load cell, two accelerometers on the housing,
 * an encoder and a one-pulse-per-revolution tachometer.
 * Proportions follow the specifications; small details are a faithful sketch, not a survey.
 *
 * Axes: x along the shaft (motor at -x, test bearing at +x), y up, z towards the viewer.
 */

export const PART_IDS = [
  "base",
  "motor",
  "drive",
  "coupling",
  "shaft",
  "supports",
  "encoder",
  "tacho",
  "hydraulic",
  "loadcell",
  "housing",
  "accel",
  "bearing",
  "daq",
] as const;
export type PartId = (typeof PART_IDS)[number];

export const AXIS_Y = 170;
export const TEST_X = 350;
export const PLATE = { length: 1020, width: 610, thickness: 12.7 };
export const FLOOR_Y = -50.7;

/**
 * The exploded view, in millimetres: where each part goes when the rig is fully opened.
 * It comes apart the way it is assembled, along the shaft: the motor slides off its shaft end,
 * the coupling opens, the shaft slides out of the encoder and of the drive-end support towards
 * the test end, the 6205 slides off the shaft end and its housing slides off the 6205 (the housing
 * has a through bore, as the real one). The two accelerometers leave the housing, the load cell
 * and the loading system step back along the load, the inverter and the acquisition step aside.
 * The frame (base, supports), the encoder and the tachometer stay on their posts.
 * Every part that starts apart stays apart along the whole motion (tests/rig-explode.test.ts).
 */
export const EXPLODE: Record<PartId, [number, number, number]> = {
  base: [0, 0, 0],
  supports: [0, 0, 0],
  encoder: [0, 0, 0],
  tacho: [0, 0, 0],
  motor: [-150, 0, 0],
  coupling: [-60, 0, 0],
  shaft: [300, 0, 0],
  bearing: [390, 0, 0],
  housing: [500, 0, 0],
  accel: [500, 110, 80],
  loadcell: [0, 0, -120],
  hydraulic: [0, 0, -240],
  drive: [-80, 0, -160],
  daq: [60, 0, 110],
};

type MaterialKey =
  | "alu"
  | "aluDark"
  | "paint"
  | "paintLight"
  | "steel"
  | "satin"
  | "rubber"
  | "black"
  | "accent"
  | "spider"
  | "oil"
  | "lens"
  | "led";

function palette(): Record<MaterialKey, THREE.MeshPhysicalMaterial> {
  const m = (parameters: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(parameters);
  return {
    alu: m({ color: 0xbfc2c6, metalness: 1, roughness: 0.38 }),
    aluDark: m({ color: 0x5b6067, metalness: 0.85, roughness: 0.42 }),
    paint: m({ color: 0x2c2f34, metalness: 0.25, roughness: 0.48, clearcoat: 0.35, clearcoatRoughness: 0.4 }),
    paintLight: m({ color: 0x8d9298, metalness: 0.3, roughness: 0.5, clearcoat: 0.2 }),
    steel: m({ color: 0xdfe1e4, metalness: 1, roughness: 0.12 }),
    satin: m({ color: 0xa9adb3, metalness: 1, roughness: 0.3 }),
    rubber: m({ color: 0x141516, metalness: 0, roughness: 0.82 }),
    black: m({ color: 0x18191b, metalness: 0.3, roughness: 0.5 }),
    accent: m({ color: 0xff4d10, metalness: 0.1, roughness: 0.45 }),
    spider: m({ color: 0xd4612a, metalness: 0, roughness: 0.6 }),
    oil: m({ color: 0xd99a3a, metalness: 0, roughness: 0.15, transparent: true, opacity: 0.55, transmission: 0 }),
    lens: m({ color: 0x220800, metalness: 0, roughness: 0.2, emissive: new THREE.Color(0xff3a00), emissiveIntensity: 0.9 }),
    led: m({ color: 0x0a2a10, metalness: 0, roughness: 0.3, emissive: new THREE.Color(0x35ff6a), emissiveIntensity: 1.2 }),
  };
}

// ---------------------------------------------------------------------------------------------
// Geometry helpers

const box = (w: number, h: number, d: number, r = 2, segments = 2) =>
  new RoundedBoxGeometry(w, h, d, segments, Math.min(r, w / 2 - 0.01, h / 2 - 0.01, d / 2 - 0.01));
const cylX = (r: number, length: number, segments = 48) =>
  new THREE.CylinderGeometry(r, r, length, segments).rotateZ(Math.PI / 2);
const cylY = (r: number, length: number, segments = 40) => new THREE.CylinderGeometry(r, r, length, segments);
const cylZ = (r: number, length: number, segments = 40) =>
  new THREE.CylinderGeometry(r, r, length, segments).rotateX(Math.PI / 2);
const hexX = (r: number, length: number) => new THREE.CylinderGeometry(r, r, length, 6).rotateZ(Math.PI / 2);
const hexY = (r: number, length: number) => new THREE.CylinderGeometry(r, r, length, 6);
const hexZ = (r: number, length: number) => new THREE.CylinderGeometry(r, r, length, 6).rotateX(Math.PI / 2);

/** Hollow ring around the x axis. */
function ringX(outer: number, inner: number, length: number, segments = 56) {
  const h = length / 2;
  const profile = [
    new THREE.Vector2(inner, -h),
    new THREE.Vector2(outer, -h),
    new THREE.Vector2(outer, h),
    new THREE.Vector2(inner, h),
    new THREE.Vector2(inner, -h),
  ];
  return new THREE.LatheGeometry(profile, segments).rotateZ(-Math.PI / 2);
}

/** Pillow block outline in the z–y plane, extruded along x. */
function pillowBlock(length: number, height: number, bodyHalf: number, footHalf: number, bore: number) {
  const shape = new THREE.Shape();
  shape.moveTo(-footHalf, 0);
  shape.lineTo(footHalf, 0);
  shape.lineTo(footHalf, 18);
  shape.lineTo(bodyHalf, 18);
  shape.lineTo(bodyHalf, height);
  shape.absarc(0, height, bodyHalf, 0, Math.PI, false);
  shape.lineTo(-bodyHalf, 18);
  shape.lineTo(-footHalf, 18);
  shape.lineTo(-footHalf, 0);
  const hole = new THREE.Path();
  hole.absarc(0, height, bore, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: length - 6,
    bevelEnabled: true,
    bevelThickness: 3,
    bevelSize: 3,
    bevelSegments: 2,
    curveSegments: 40,
  });
  geometry.translate(0, 0, -(length - 6) / 2);
  return geometry.rotateY(-Math.PI / 2);
}

/** Block with rounded edges in the y–z plane and a round bore along x, centred on the axis. */
function boredBlock(length: number, side: number, corner: number, bore: number) {
  const h = side / 2;
  const shape = new THREE.Shape();
  shape.moveTo(-h + corner, -h);
  shape.lineTo(h - corner, -h);
  shape.absarc(h - corner, -h + corner, corner, -Math.PI / 2, 0, false);
  shape.lineTo(h, h - corner);
  shape.absarc(h - corner, h - corner, corner, 0, Math.PI / 2, false);
  shape.lineTo(-h + corner, h);
  shape.absarc(-h + corner, h - corner, corner, Math.PI / 2, Math.PI, false);
  shape.lineTo(-h, -h + corner);
  shape.absarc(-h + corner, -h + corner, corner, Math.PI, Math.PI * 1.5, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, bore, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: length - 6,
    bevelEnabled: true,
    bevelThickness: 3,
    bevelSize: 3,
    bevelSegments: 2,
    curveSegments: 40,
  });
  geometry.translate(0, 0, -(length - 6) / 2);
  return geometry.rotateY(-Math.PI / 2);
}

/** Right-angle gusset in the y–z plane, extruded along x. */
function gusset(height: number, depth: number, thickness: number) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  shape.lineTo(depth, 0);
  shape.lineTo(0, height);
  shape.lineTo(0, 0);
  const geometry = new THREE.ExtrudeGeometry(shape, { depth: thickness, bevelEnabled: false });
  geometry.translate(0, 0, -thickness / 2);
  return geometry.rotateY(-Math.PI / 2);
}

function tube(points: [number, number, number][], radius: number, segments = 96) {
  const curve = new THREE.CatmullRomCurve3(points.map(([x, y, z]) => new THREE.Vector3(x, y, z)), false, "centripetal");
  return new THREE.TubeGeometry(curve, segments, radius, 10, false);
}

/** Text or a dial drawn on a canvas, used as a small decal. */
function decal(draw: (context: CanvasRenderingContext2D, width: number, height: number) => void, width: number, height: number) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  draw(canvas.getContext("2d")!, width, height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

// ---------------------------------------------------------------------------------------------

export interface RigPart {
  id: PartId;
  group: THREE.Group;
  materials: THREE.Material[];
  meshes: THREE.Mesh[];
  /** Where the label of the part points, in rig coordinates */
  anchor: THREE.Vector3;
  /** Where the part goes in the exploded view */
  explode: THREE.Vector3;
}

export interface Rig {
  root: THREE.Group;
  parts: Record<PartId, RigPart>;
  bearing: Bearing;
  cables: THREE.Group;
  /** Points used by the chapter labels, in rig coordinates */
  points: Record<string, THREE.Vector3>;
  tick(seconds: number, revPerSecond: number): void;
  setGhost(id: PartId, amount: number): void;
  setHighlight(id: PartId | null, amount: number): void;
  setExplode(amount: number): void;
  setXray(amount: number): void;
  setPitGlow(amount: number): void;
  dispose(): void;
}

export function createRig(quality: "high" | "low"): Rig {
  const high = quality === "high";
  const seg = high ? 56 : 32;
  const H = AXIS_Y;
  const root = new THREE.Group();
  root.name = "rig";
  const base = palette();
  const parts = {} as Record<PartId, RigPart>;
  const spinGroups: THREE.Group[] = [];

  for (const id of PART_IDS) {
    const group = new THREE.Group();
    group.name = id;
    root.add(group);
    parts[id] = { id, group, materials: [], meshes: [], anchor: new THREE.Vector3(), explode: new THREE.Vector3() };
  }

  // One clone of each material per part, so a part can fade or glow on its own
  const cache = new Map<string, THREE.MeshPhysicalMaterial>();
  const material = (id: PartId, key: MaterialKey) => {
    const name = `${id}:${key}`;
    let found = cache.get(name);
    if (!found) {
      found = base[key].clone();
      found.userData.baseOpacity = found.opacity;
      found.userData.baseTransparent = found.transparent;
      cache.set(name, found);
      parts[id].materials.push(found);
    }
    return found;
  };

  const add = (
    id: PartId,
    geometry: THREE.BufferGeometry,
    key: MaterialKey | THREE.Material,
    position: [number, number, number] = [0, 0, 0],
    parent?: THREE.Object3D,
  ) => {
    let chosen: THREE.Material;
    if (typeof key === "string") {
      chosen = material(id, key);
    } else {
      chosen = key;
      if (!parts[id].materials.includes(key)) {
        key.userData.baseOpacity = key.opacity;
        key.userData.baseTransparent = key.transparent;
        parts[id].materials.push(key);
      }
    }
    const mesh = new THREE.Mesh(geometry, chosen);
    mesh.position.set(...position);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData.part = id;
    (parent ?? parts[id].group).add(mesh);
    parts[id].meshes.push(mesh);
    return mesh;
  };

  const spin = (id: PartId) => {
    const group = new THREE.Group();
    group.position.set(0, H, 0);
    parts[id].group.add(group);
    spinGroups.push(group);
    return group;
  };

  // --- Base plate, stiffeners, six isolators --------------------------------------------------
  {
    const { length, width, thickness } = PLATE;
    add("base", box(length, thickness, width, 4, 3), "alu", [0, -thickness / 2, 0]);
    for (const z of [-200, 200]) add("base", box(length - 40, 30, 16, 3), "aluDark", [0, -thickness - 15, z]);
    for (const x of [-470, 470]) add("base", box(16, 30, 400, 3), "aluDark", [x, -thickness - 15, 0]);
    for (const x of [-440, 0, 440]) {
      for (const z of [-250, 250]) {
        add("base", cylY(30, 26, 32), "rubber", [x, -thickness - 13, z]);
        add("base", cylY(38, 6, 32), "satin", [x, -thickness - 29, z]);
      }
    }
    parts.base.anchor.set(-470, 2, 270);
  }

  // --- Motor ----------------------------------------------------------------------------------
  {
    const cx = -300;
    add("motor", box(330, 14, 250, 3), "aluDark", [cx, 7, 0]);
    for (const x of [cx - 95, cx + 95]) add("motor", box(46, 58, 210, 4), "paint", [x, 43, 0]);
    add("motor", cylX(100, 270, seg * 2), "paint", [cx, H, 0]);
    // Cooling fins, skipping the bottom where the feet are
    const fins: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 30; i++) {
      const angle = (i / 30) * Math.PI * 2;
      if (Math.cos(angle) < -0.72) continue;
      const fin = box(250, 11, 3.4, 1.2, 1);
      fin.rotateX(-angle);
      fin.translate(0, 104 * Math.cos(angle), 104 * Math.sin(angle));
      fins.push(fin);
    }
    add("motor", mergeGeometries(fins)!, "paint", [cx, H, 0]);
    add("motor", cylX(98, 70, seg * 2), "paint", [cx - 170, H, 0]);
    const grille: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 7; i++) grille.push(new THREE.TorusGeometry(18 + i * 11, 2.2, 8, 64).rotateY(Math.PI / 2));
    add("motor", mergeGeometries(grille)!, "black", [cx - 206, H, 0]);
    add("motor", cylX(16, 6), "black", [cx - 206, H, 0]);
    add("motor", cylX(98, 16, seg * 2), "paint", [cx + 143, H, 0]);
    add("motor", cylX(42, 14), "alu", [cx + 158, H, 0]);
    // Motor shaft end, up to the face of the first coupling hub
    add("motor", cylX(14, 49.5), "steel", [-144.75, H, 0]);
    // Terminal box, lid and gland
    add("motor", box(110, 62, 100, 6), "paint", [cx + 15, H + 128, 0]);
    add("motor", box(116, 7, 106, 3), "paint", [cx + 15, H + 162, 0]);
    add("motor", cylY(10, 18), "black", [cx + 62, H + 150, 36]);
    // Lifting eye and nameplate
    add("motor", new THREE.TorusGeometry(13, 3.6, 10, 32), "satin", [cx - 70, H + 118, 0]);
    const plate = decal((c, w, h) => {
      c.fillStyle = "#c9ccd0";
      c.fillRect(0, 0, w, h);
      c.fillStyle = "#2c2f34";
      c.font = "600 30px Archivo, sans-serif";
      c.fillText("3 ~ AC MOTOR", 22, 52);
      c.font = "22px Archivo, sans-serif";
      c.fillText("230 V · 3 HP · 0–3600 rpm", 22, 92);
      c.fillRect(22, 112, w - 44, 3);
      c.fillText("TEFC · IP55", 22, 150);
    }, 420, 180);
    const nameplate = add("motor", new THREE.PlaneGeometry(84, 36), new THREE.MeshPhysicalMaterial({ map: plate, metalness: 0.6, roughness: 0.4 }), [cx + 10, H + 32, 103]);
    nameplate.castShadow = false;
    parts.motor.anchor.set(cx, H + 170, 0);
  }

  // --- Inverter (variable frequency drive) and the tachometer display, on a column ----------
  {
    const cx = -430;
    const cz = -270;
    add("drive", box(56, 420, 56, 4), "paint", [cx, 210, cz]);
    add("drive", box(110, 14, 110, 3), "aluDark", [cx, 7, cz]);
    add("drive", box(170, 230, 112, 10), "paintLight", [cx, 285, cz + 84]);
    add("drive", box(140, 196, 6, 3), "paint", [cx, 285, cz + 141]);
    const screen = decal((c, w, h) => {
      c.fillStyle = "#0d0e10";
      c.fillRect(0, 0, w, h);
      c.fillStyle = "#ff6a2a";
      c.font = "600 64px Archivo, sans-serif";
      c.fillText("RUN", 26, 84);
      c.font = "26px Archivo, sans-serif";
      c.fillStyle = "#c9ccd0";
      c.fillText("FWD · LOCAL", 26, 130);
    }, 300, 160);
    const display = add("drive", new THREE.PlaneGeometry(96, 50), new THREE.MeshBasicMaterial({ map: screen, toneMapped: false }), [cx, 330, cz + 144.5]);
    display.castShadow = false;
    for (let i = 0; i < 6; i++) add("drive", cylZ(7, 6, 20), i === 0 ? "accent" : "black", [cx - 50 + (i % 3) * 50, 262 - Math.floor(i / 3) * 34, cz + 145]);
    // Tachometer read-out on top: one pulse per revolution, shown in rpm
    add("drive", box(120, 54, 76, 6), "paint", [cx, 447, cz + 6]);
    const tachoScreen = decal((c, w, h) => {
      c.fillStyle = "#0a0b0c";
      c.fillRect(0, 0, w, h);
      c.fillStyle = "#ff6a2a";
      c.font = "600 78px Archivo, sans-serif";
      c.fillText("360", 24, 92);
      c.font = "30px Archivo, sans-serif";
      c.fillStyle = "#c9ccd0";
      c.fillText("RPM", 196, 92);
    }, 300, 120);
    const tachoDisplay = add("drive", new THREE.PlaneGeometry(90, 36), new THREE.MeshBasicMaterial({ map: tachoScreen, toneMapped: false }), [cx, 449, cz + 44.5]);
    tachoDisplay.castShadow = false;
    parts.drive.anchor.set(cx, 476, cz + 20);
  }

  // --- Shaft (rotating) ------------------------------------------------------------------------
  {
    const rotor = spin("shaft");
    add("shaft", cylX(12.5, 25), "steel", [-47.5, 0, 0], rotor);
    add("shaft", cylX(25, 335, seg), "steel", [132.5, 0, 0], rotor);
    add("shaft", cylX(12.5, 74, seg), "steel", [337, 0, 0], rotor);
    add("shaft", cylX(19, 7), "satin", [302, 0, 0], rotor);
    // Reflective strip read by the tachometer
    add("shaft", box(14, 1, 12, 0.4, 1), "alu", [175, 25.2, 0], rotor);
    parts.shaft.anchor.set(150, H + 26, 0);
  }

  // --- Jaw coupling (rotating) -------------------------------------------------------------------
  {
    const rotor = spin("coupling");
    add("coupling", cylX(27, 22, 40), "alu", [-109, 0, 0], rotor);
    add("coupling", cylX(27, 22, 40), "alu", [-71, 0, 0], rotor);
    add("coupling", cylX(25, 10, 40), "spider", [-90, 0, 0], rotor);
    for (let i = 0; i < 6; i++) {
      const angle = (i / 6) * Math.PI * 2;
      const jaw = box(17, 12, 16, 2, 1);
      jaw.rotateX(-angle);
      jaw.translate(i % 2 ? -84 : -96, 18 * Math.cos(angle), 18 * Math.sin(angle));
      add("coupling", jaw, "alu", [0, 0, 0], rotor);
    }
    add("coupling", cylY(3, 8, 12), "black", [-109, 27, 0], rotor);
    add("coupling", cylY(3, 8, 12), "black", [-71, 27, 0], rotor);
    parts.coupling.anchor.set(-90, H + 30, 0);
  }

  // --- Support bearings: SKF N210 at the drive end, two NSK 7011 at the other end ------------
  {
    const blocks: [number, number, string][] = [
      [-10, 70, "N210 ECP"],
      [250, 96, "2 × 7011 AW"],
    ];
    for (const [x, length, label] of blocks) {
      add("supports", pillowBlock(length, H, 75, 115, 46), "paint", [x, 0, 0]);
      for (const side of [-1, 1]) {
        add("supports", ringX(58, 26, 8, 48), "aluDark", [x + side * (length / 2 + 3), H, 0]);
        for (let b = 0; b < 4; b++) {
          const angle = (b / 4) * Math.PI * 2 + Math.PI / 4;
          add("supports", hexX(4.2, 4), "satin", [x + side * (length / 2 + 8), H + 46 * Math.cos(angle), 46 * Math.sin(angle)]);
        }
      }
      for (const z of [-96, 96]) {
        for (const dx of [-length / 4, length / 4]) add("supports", hexY(7, 7), "satin", [x + dx, 22, z]);
      }
      add("supports", cylY(3.5, 12, 12), "satin", [x, H + 79, 0]);
      add("supports", new THREE.SphereGeometry(4.5, 12, 10), "satin", [x, H + 86, 0]);
      const tag = decal((c, w, h) => {
        c.fillStyle = "#c9ccd0";
        c.fillRect(0, 0, w, h);
        c.fillStyle = "#1d1f22";
        c.font = "600 44px Archivo, sans-serif";
        c.textAlign = "center";
        c.fillText(label, w / 2, 62);
      }, 360, 90);
      const plate = add("supports", new THREE.PlaneGeometry(64, 16), new THREE.MeshPhysicalMaterial({ map: tag, metalness: 0.5, roughness: 0.45 }), [x, 92, 75.6]);
      plate.castShadow = false;
    }
    parts.supports.anchor.set(250, H + 92, 0);
  }

  // --- Encoder (Heidenhain ERN 120, hollow shaft) -------------------------------------------
  {
    const x = 112;
    add("encoder", ringX(44, 26.5, 40, 64), "black", [x, H, 0]);
    add("encoder", ringX(44, 34, 2.5, 64), "alu", [x + 21, H, 0]);
    add("encoder", ringX(44.5, 41, 30, 64), "aluDark", [x, H, 0]);
    add("encoder", cylY(7.5, 20, 20), "satin", [x, H + 52, 0]);
    add("encoder", cylY(9, 8, 20), "black", [x, H + 64, 0]);
    // Torque arm to a post on the base: it stops the body turning with the shaft
    add("encoder", box(10, 58, 34, 2), "aluDark", [x - 12, H - 70, 0]);
    add("encoder", box(26, 84, 26, 3), "aluDark", [x - 12, 42, 0]);
    add("encoder", box(60, 8, 50, 2), "aluDark", [x - 12, 4, 0]);
    parts.encoder.anchor.set(x, H + 66, 0);
  }

  // --- Tachometer: optical sensor over a reflective strip, one pulse per revolution ----------
  {
    const x = 175;
    add("tacho", box(22, H + 96, 22, 3), "aluDark", [x, (H + 96) / 2, -96]);
    add("tacho", box(22, 14, 108, 3), "aluDark", [x, H + 96, -45]);
    add("tacho", cylY(9.5, 46, 28), "satin", [x, H + 66, 0]);
    add("tacho", cylY(10.5, 6, 6), "satin", [x, H + 80, 0]);
    add("tacho", cylY(6, 2, 20), "lens", [x, H + 42.5, 0]);
    add("tacho", box(54, 8, 54, 2), "aluDark", [x, 4, -96]);
    parts.tacho.anchor.set(x, H + 104, -10);
  }

  // --- Floating housing of the test bearing -----------------------------------------------
  {
    const x = TEST_X;
    // Body with a through bore: the 6205 sits in it and slides out along the axis when the rig is opened
    add("housing", boredBlock(64, 118, 8, 28), "alu", [x, H, 0]);
    add("housing", cylX(46, 8, 56), "satin", [x + 36, H, 0]);
    for (let b = 0; b < 4; b++) {
      const angle = (b / 4) * Math.PI * 2 + Math.PI / 4;
      add("housing", hexX(4.2, 4), "steel", [x + 42, H + 36 * Math.cos(angle), 36 * Math.sin(angle)]);
    }
    add("housing", ringX(34, 27.5, 6, 48), "aluDark", [x - 35, H, 0]);
    // Clevis for the loading rod, on the side of the cylinder
    for (const dx of [-15, 15]) add("housing", box(11, 44, 30, 2), "alu", [x + dx, H, -77]);
    add("housing", cylX(5, 44, 20), "steel", [x, H, -80]);
    add("housing", cylY(4, 10, 16), "satin", [x + 18, H + 66, 40]);
    parts.housing.anchor.set(x + 32, H - 62, 62);
  }

  // --- The 6205 inside the housing: the bearing of the story, pit towards the cylinder -------
  const bearing = createBearing({ quality, pitLength: 4.9, markings: true });
  {
    const turn = new THREE.Group();
    turn.rotation.y = Math.PI / 2;
    turn.add(bearing.root);
    const roll = new THREE.Group();
    roll.rotation.x = Math.PI / 2;
    roll.add(turn);
    roll.position.set(TEST_X, H, 0);
    parts.bearing.group.add(roll);
    bearing.root.traverse((object) => {
      object.userData.part = "bearing";
      if ((object as THREE.Mesh).isMesh) {
        object.castShadow = true;
        parts.bearing.meshes.push(object as THREE.Mesh);
      }
    });
    parts.bearing.anchor.set(TEST_X, H, -25);
  }

  // --- Two accelerometers on the housing: horizontal (along the load) and vertical ------------
  const accelerometer = (position: [number, number, number]) => {
    add("accel", box(15, 15, 15, 1.6, 2), "satin", position);
    const [x, y, z] = position;
    const connector: [number, number, number] = [x + 12, y, z];
    add("accel", cylX(4, 10, 16), "satin", connector);
    add("accel", cylX(4.6, 3, 16), "accent", [connector[0] + 6, connector[1], connector[2]]);
    add("accel", cylX(3.6, 10, 12), "black", [connector[0] + 12, connector[1], connector[2]]);
  };
  accelerometer([TEST_X - 10, H + 69.5, 12]);
  accelerometer([TEST_X - 10, H + 14, 69.5]);
  parts.accel.anchor.set(TEST_X - 10, H + 80, 40);

  // --- Load cell on the push rod, pinned at both ends -----------------------------------------
  {
    const x = TEST_X;
    const eye = () => new THREE.TorusGeometry(10, 4, 12, 28).rotateY(Math.PI / 2);
    add("loadcell", eye(), "satin", [x, H, -80]);
    add("loadcell", cylZ(7, 34, 24), "satin", [x, H, -105]);
    add("loadcell", cylZ(24, 32, 48), "satin", [x, H, -137]);
    add("loadcell", cylZ(25, 4, 48), "aluDark", [x, H, -129]);
    add("loadcell", cylZ(25, 4, 48), "aluDark", [x, H, -145]);
    add("loadcell", cylY(5, 12, 16), "black", [x, H + 28, -137]);
    add("loadcell", cylZ(7, 22, 24), "satin", [x, H, -164]);
    add("loadcell", eye(), "satin", [x, H, -180]);
    parts.loadcell.anchor.set(x, H + 36, -137);
  }

  // --- Hydraulic loading: reaction frame, cylinder, hand pump, oil, gauge, hoses --------------
  {
    const x = TEST_X;
    add("hydraulic", box(150, 272, 22, 4), "paint", [x, 136, -282]);
    add("hydraulic", box(170, 14, 70, 3), "aluDark", [x, 7, -268]);
    for (const dx of [-62, 62]) add("hydraulic", gusset(150, 64, 14), "paint", [x + dx, 14, -271]);
    for (const dx of [-60, 60]) for (const dz of [-292, -246]) add("hydraulic", hexY(6.5, 6), "satin", [x + dx, 17, dz]);
    // Tie-rod cylinder pushing along +z
    add("hydraulic", cylZ(36, 54, 48), "paint", [x, H, -238]);
    for (const z of [-265, -209]) add("hydraulic", box(84, 84, 12, 4), "alu", [x, H, z]);
    for (const dx of [-30, 30]) {
      for (const dy of [-30, 30]) {
        add("hydraulic", cylZ(3.5, 70, 12), "steel", [x + dx, H + dy, -237]);
        add("hydraulic", hexZ(6, 5), "satin", [x + dx, H + dy, -201]);
      }
    }
    add("hydraulic", cylZ(10, 22, 24), "steel", [x, H, -192]);
    for (const dx of [-10, 10]) add("hydraulic", box(6, 26, 18, 1.5), "alu", [x + dx, H, -182]);
    add("hydraulic", cylX(4, 30, 12), "steel", [x, H, -181]);
    for (const dz of [-255, -219]) add("hydraulic", cylY(6, 16, 16), "satin", [x + 20, H + 48, dz]);
    // Hand pump with reservoir, lever and gauge
    const px = 120;
    const pz = -238;
    add("hydraulic", box(118, 78, 84, 8), "paint", [px, 39, pz]);
    add("hydraulic", cylY(34, 112, 40), "oil", [px - 22, 78 + 56, pz]);
    add("hydraulic", cylY(36, 8, 40), "alu", [px - 22, 78 + 114, pz]);
    add("hydraulic", cylY(36, 6, 40), "alu", [px - 22, 80, pz]);
    add("hydraulic", box(22, 22, 30, 3), "aluDark", [px + 36, 90, pz]);
    const lever = new THREE.Group();
    lever.position.set(px + 36, 96, pz);
    lever.rotation.z = 0.62;
    parts.hydraulic.group.add(lever);
    add("hydraulic", cylY(6, 230, 16), "steel", [0, 115, 0], lever);
    add("hydraulic", cylY(11, 74, 24), "accent", [0, 236, 0], lever);
    add("hydraulic", cylZ(9, 14, 20), "black", [px + 40, 44, pz + 44]);
    // Pressure gauge, facing the front
    add("hydraulic", cylY(5, 46, 12), "satin", [px + 46, 101, pz + 20]);
    add("hydraulic", cylZ(33, 22, 48), "satin", [px + 46, 150, pz + 26]);
    const dial = decal((c, w, h) => {
      c.fillStyle = "#f3f1ea";
      c.beginPath();
      c.arc(w / 2, h / 2, w / 2, 0, Math.PI * 2);
      c.fill();
      c.strokeStyle = "#1d1f22";
      c.lineWidth = 4;
      for (let i = 0; i <= 10; i++) {
        const a = Math.PI * 0.75 + (i / 10) * Math.PI * 1.5;
        c.beginPath();
        c.moveTo(w / 2 + Math.cos(a) * w * 0.36, h / 2 + Math.sin(a) * h * 0.36);
        c.lineTo(w / 2 + Math.cos(a) * w * 0.44, h / 2 + Math.sin(a) * h * 0.44);
        c.stroke();
      }
      c.strokeStyle = "#ff4d10";
      c.lineWidth = 7;
      const needle = Math.PI * 0.75 + 0.42 * Math.PI * 1.5;
      c.beginPath();
      c.moveTo(w / 2, h / 2);
      c.lineTo(w / 2 + Math.cos(needle) * w * 0.38, h / 2 + Math.sin(needle) * h * 0.38);
      c.stroke();
      c.fillStyle = "#1d1f22";
      c.font = "600 30px Archivo, sans-serif";
      c.textAlign = "center";
      c.fillText("bar", w / 2, h * 0.74);
    }, 256, 256);
    const face = add("hydraulic", new THREE.CircleGeometry(29, 48), new THREE.MeshPhysicalMaterial({ map: dial, roughness: 0.25, clearcoat: 1 }), [px + 46, 150, pz + 37.2]);
    face.castShadow = false;
    // Hoses from the pump to the two ports of the cylinder
    add("hydraulic", tube([[px + 60, 40, pz + 10], [px + 120, 26, pz + 30], [x - 90, 40, -215], [x - 20, H + 80, -250], [x + 20, H + 56, -255]], 5.5), "rubber");
    add("hydraulic", tube([[px + 60, 56, pz - 10], [px + 140, 60, pz - 34], [x - 80, 90, -250], [x - 4, H + 90, -222], [x + 20, H + 56, -219]], 5.5), "rubber");
    parts.hydraulic.anchor.set(px - 22, 210, pz);
  }

  // --- Data acquisition: every channel at the same sampling rate ----------------------------
  {
    const x = 418;
    const z = 228;
    add("daq", box(170, 54, 116, 8), "paint", [x, 27, z]);
    add("daq", box(150, 4, 96, 2), "paintLight", [x, 56, z]);
    for (let i = 0; i < 6; i++) add("daq", cylY(5, 12, 16), "satin", [x - 55 + i * 22, 64, z - 30]);
    add("daq", box(8, 4, 8, 1), "led", [x + 60, 58, z + 34]);
    parts.daq.anchor.set(x, 70, z);
  }

  for (const id of PART_IDS) parts[id].explode.set(...EXPLODE[id]);

  // --- Cables from the sensors to the acquisition --------------------------------------------
  const cables = new THREE.Group();
  cables.name = "cables";
  root.add(cables);
  const cableMaterial = base.black.clone();
  const cableRoutes: [number, number, number][][] = [
    [[TEST_X + 14, H + 69.5, 12], [TEST_X + 30, H + 72, 30], [TEST_X + 44, H + 10, 72], [TEST_X + 46, 8, 110], [363, 6, 150], [363, 42, 176], [363, 86, 194], [363, 64, 198]],
    [[TEST_X + 14, H + 14, 69.5], [TEST_X + 30, H + 4, 86], [TEST_X + 36, 30, 112], [385, 6, 140], [385, 42, 174], [385, 86, 194], [385, 64, 198]],
    [[TEST_X, H + 34, -137], [TEST_X + 24, H + 56, -122], [440, 30, -96], [472, 6, -20], [472, 6, 120], [407, 42, 172], [407, 86, 194], [407, 64, 198]],
    [[112, H + 68, 0], [112, H + 92, 26], [130, 50, 110], [200, 6, 150], [330, 6, 160], [429, 42, 174], [429, 86, 194], [429, 64, 198]],
    [[175, H + 89, 8], [186, H + 98, 28], [212, 46, 110], [300, 6, 172], [451, 42, 176], [451, 86, 194], [451, 64, 198]],
  ];
  for (const route of cableRoutes) {
    const mesh = new THREE.Mesh(tube(route, 2.6, 140), cableMaterial);
    mesh.castShadow = true;
    cables.add(mesh);
  }
  // Motor power, from the inverter
  const power = new THREE.Mesh(tube([[-430, 400, -186], [-400, 410, -140], [-320, 390, -40], [-250, H + 190, 20], [-238, H + 159, 36]], 4.5, 80), cableMaterial);
  power.castShadow = true;
  cables.add(power);

  const points = {
    accH: new THREE.Vector3(TEST_X - 10, H + 14, 77),
    accV: new THREE.Vector3(TEST_X - 10, H + 77, 12),
    tacho: new THREE.Vector3(175, H + 66, 10),
    encoder: new THREE.Vector3(112, H + 44, 30),
    pump: new THREE.Vector3(120, 120, -200),
    cylinder: new THREE.Vector3(TEST_X, H + 40, -238),
    loadCell: new THREE.Vector3(TEST_X, H + 26, -137),
    pit: new THREE.Vector3(TEST_X, H - 4, -24),
    supportDrive: new THREE.Vector3(-10, H + 80, 40),
    supportFree: new THREE.Vector3(250, H + 80, 40),
    coupling: new THREE.Vector3(-90, H + 28, 20),
    motor: new THREE.Vector3(-300, H + 104, 40),
    drive: new THREE.Vector3(-430, 400, -130),
    load: new THREE.Vector3(TEST_X, H, -60),
  };

  // --- Behaviour ----------------------------------------------------------------------------
  let edges: THREE.LineSegments[] | null = null;
  const edgeMaterial = new THREE.LineBasicMaterial({ color: 0x1b1d20, transparent: true, opacity: 0, depthWrite: false });
  function buildEdges() {
    edges = [];
    root.updateMatrixWorld(true);
    for (const id of PART_IDS) {
      if (id === "bearing") continue;
      const part = parts[id];
      const inverse = new THREE.Matrix4().copy(part.group.matrixWorld).invert();
      const list: THREE.BufferGeometry[] = [];
      for (const mesh of part.meshes) {
        if (!(mesh.geometry instanceof THREE.BufferGeometry) || mesh.geometry.type === "PlaneGeometry" || mesh.geometry.type === "CircleGeometry") continue;
        const lines = new THREE.EdgesGeometry(mesh.geometry, 32);
        lines.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inverse, mesh.matrixWorld));
        list.push(lines);
      }
      if (!list.length) continue;
      const merged = mergeGeometries(list);
      list.forEach((geometry) => geometry.dispose());
      if (!merged) continue;
      const segments = new THREE.LineSegments(merged, edgeMaterial);
      segments.renderOrder = 3;
      part.group.add(segments);
      edges.push(segments);
    }
  }

  const ghosts = new Map<PartId, number>();
  let xray = 0;
  let exploded = 0;
  let pitGlow = 0;
  /** Cables fade with the x-ray and vanish when the rig is opened up */
  function applyCables() {
    const opacity = (1 - 0.85 * xray) * (1 - Math.min(1, exploded * 3));
    const transparent = opacity < 0.999;
    if (cableMaterial.transparent !== transparent) {
      cableMaterial.transparent = transparent;
      cableMaterial.needsUpdate = true;
    }
    cableMaterial.opacity = opacity;
    cables.visible = exploded < 0.33;
  }
  function applyOpacity(id: PartId) {
    const amount = Math.max(ghosts.get(id) ?? 0, id === "bearing" ? 0 : xray * 0.86);
    for (const m of parts[id].materials) {
      const baseOpacity = (m.userData.baseOpacity as number) ?? 1;
      const opacity = baseOpacity * (1 - 0.9 * amount);
      const transparent = amount > 0.002 || (m.userData.baseTransparent as boolean);
      if (m.transparent !== transparent) {
        m.transparent = transparent;
        m.needsUpdate = true;
      }
      m.opacity = opacity;
      m.depthWrite = amount < 0.4;
    }
    for (const mesh of parts[id].meshes) mesh.castShadow = amount < 0.5;
  }

  return {
    root,
    parts,
    bearing,
    cables,
    points,
    tick(seconds, revPerSecond) {
      const angle = 2 * Math.PI * revPerSecond * seconds;
      for (const group of spinGroups) group.rotation.x = angle;
      bearing.setTime(seconds, revPerSecond);
    },
    setGhost(id, amount) {
      if (Math.abs((ghosts.get(id) ?? 0) - amount) < 1e-4) return;
      ghosts.set(id, amount);
      applyOpacity(id);
    },
    setHighlight(id, amount) {
      for (const partId of PART_IDS) {
        const glow = partId === id ? amount : 0;
        for (const item of parts[partId].materials) {
          if (!("emissive" in item)) continue;
          const m = item as THREE.MeshPhysicalMaterial;
          if (!m.userData.baseEmissive) m.userData.baseEmissive = { color: m.emissive.clone(), intensity: m.emissiveIntensity };
          const baseEmissive = m.userData.baseEmissive as { color: THREE.Color; intensity: number };
          if (glow > 0.001) {
            m.emissive.setHex(0xff4d10);
            m.emissiveIntensity = 0.075 * glow;
          } else {
            m.emissive.copy(baseEmissive.color);
            m.emissiveIntensity = baseEmissive.intensity;
          }
        }
      }
    },
    setExplode(amount) {
      if (Math.abs(amount - exploded) < 1e-4) return;
      exploded = amount;
      for (const id of PART_IDS) parts[id].group.position.copy(parts[id].explode).multiplyScalar(amount);
      applyCables();
    },
    setXray(amount) {
      if (Math.abs(amount - xray) < 1e-4) return;
      xray = amount;
      if (amount > 0.001 && !edges) buildEdges();
      edgeMaterial.opacity = 0.5 * amount;
      for (const segments of edges ?? []) segments.visible = amount > 0.001;
      for (const id of PART_IDS) applyOpacity(id);
      applyCables();
    },
    setPitGlow(amount) {
      if (Math.abs(amount - pitGlow) < 1e-4) return;
      pitGlow = amount;
      // The bearing turns to glass and the pit lights up, as in the story
      bearing.setXray(0.8 * amount);
      bearing.materials.crater.emissiveIntensity = 1.6 * amount;
    },
    dispose() {
      root.traverse((object) => {
        const mesh = object as THREE.Mesh;
        if (mesh.geometry) mesh.geometry.dispose();
      });
      for (const m of cache.values()) m.dispose();
      edgeMaterial.dispose();
      cableMaterial.dispose();
      bearing.dispose();
    },
  };
}
