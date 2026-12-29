import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { summary } from "../engine/vars";

// 6205 geometry in millimetres. Ring sizes from the catalogue (summary.json), ball set and grooves
// from v4/fisica/cuscinetto.py: 9 balls of 7.94 mm on a 39.04 mm pitch circle, grooves 0.53 and 0.52 x ball.
const b = summary.bearing;
export const GEOMETRY = {
  bore: b.boreMm / 2,
  outer: b.outerMm / 2,
  half: b.widthMm / 2,
  ballR: b.ballMm / 2,
  pitchR: b.pitchDiameterMm / 2,
  outerRaceR: b.outerRaceRadiusMm,
  innerRaceR: b.pitchDiameterMm / 2 - b.ballMm / 2,
  outerGrooveR: b.grooveRatio * b.ballMm,
  innerGrooveR: 0.52 * b.ballMm,
  // Shoulders: groove depth about 0.18 ball diameters, as in standard deep-groove bearings
  outerLand: b.outerRaceRadiusMm - 0.18 * b.ballMm,
  innerLand: b.pitchDiameterMm / 2 - b.ballMm / 2 + 0.2 * b.ballMm,
  balls: b.balls,
  cageRatio: b.cageRatio,
  spacing: b.ballSpacingMm,
};

/** Width of the pit for a given length: widens first, then lengthens (Arakere 2010), mid-range values. */
export function pitWidth(length: number, loadKN = 10.5) {
  const patch = summary.contactPatchMm * Math.cbrt(loadKN / 10.5);
  return Math.min(1.5 * length, patch + 0.5 * (6 - patch));
}

type Pt = [number, number];

function arc(cr: number, cy: number, radius: number, from: number, to: number, steps: number, mirrorR = false): Pt[] {
  const points: Pt[] = [];
  for (let i = 0; i <= steps; i++) {
    const a = from + ((to - from) * i) / steps;
    points.push([cr + (mirrorR ? -1 : 1) * radius * Math.cos(a), cy + radius * Math.sin(a)]);
  }
  return points;
}

/** One lathe per smooth piece of the profile, so that corners stay sharp. */
function lathe(parts: Pt[][], segments: number) {
  const pieces = parts.map(
    (part) => new THREE.LatheGeometry(part.map(([r, y]) => new THREE.Vector2(r, y)), segments),
  );
  const merged = mergeGeometries(pieces, false);
  pieces.forEach((piece) => piece.dispose());
  return merged!;
}

function outerProfile(section: boolean): Pt[][] {
  const { outer: ro, outerLand: rl, half: h, outerRaceR, outerGrooveR: R } = GEOMETRY;
  const c = 0.8;
  const c2 = 0.45;
  const gcr = outerRaceR - R;
  const yEdge = Math.sqrt(R * R - (rl - gcr) ** 2);
  const aTop = Math.atan2(yEdge, rl - gcr);
  if (section) {
    // Back half only (y <= 0): the cut face is added separately, with the notch of the pit
    return [
      arc(gcr, 0, R, 0, -aTop, 24),
      [[rl, -yEdge], [rl, -h + c2]],
      [[rl, -h + c2], [rl + c2, -h]],
      [[rl + c2, -h], [ro - c, -h]],
      [[ro - c, -h], [ro, -h + c]],
      [[ro, -h + c], [ro, 0]],
    ];
  }
  return [
    [[rl + c2, -h], [ro - c, -h]],
    [[ro - c, -h], [ro, -h + c]],
    [[ro, -h + c], [ro, h - c]],
    [[ro, h - c], [ro - c, h]],
    [[ro - c, h], [rl + c2, h]],
    [[rl + c2, h], [rl, h - c2]],
    [[rl, h - c2], [rl, yEdge]],
    arc(gcr, 0, R, aTop, -aTop, 48),
    [[rl, -yEdge], [rl, -h + c2]],
    [[rl, -h + c2], [rl + c2, -h]],
  ];
}

function innerProfile(section: boolean): Pt[][] {
  const { bore: ri, innerLand: rl, half: h, innerRaceR, innerGrooveR: R } = GEOMETRY;
  const c = 0.8;
  const c2 = 0.45;
  const gcr = innerRaceR + R;
  const yEdge = Math.sqrt(R * R - (gcr - rl) ** 2);
  const a = Math.atan2(yEdge, gcr - rl);
  if (section) {
    return [
      [[ri, 0], [ri, -h + c]],
      [[ri, -h + c], [ri + c, -h]],
      [[ri + c, -h], [rl - c2, -h]],
      [[rl - c2, -h], [rl, -h + c2]],
      [[rl, -h + c2], [rl, -yEdge]],
      arc(gcr, 0, R, -a, 0, 24, true),
    ];
  }
  return [
    [[ri + c, -h], [rl - c2, -h]],
    [[rl - c2, -h], [rl, -h + c2]],
    [[rl, -h + c2], [rl, -yEdge]],
    arc(gcr, 0, R, -a, a, 48, true),
    [[rl, yEdge], [rl, h - c2]],
    [[rl, h - c2], [rl - c2, h]],
    [[rl - c2, h], [ri + c, h]],
    [[ri + c, h], [ri, h - c]],
    [[ri, h - c], [ri, -h + c]],
    [[ri, -h + c], [ri + c, -h]],
  ];
}

/** Flat ring at y = 0 facing +y, with an inner edge that can follow the notch of the pit. */
function capGeometry(inner: (phi: number) => number, outer: number, segments: number) {
  const positions: number[] = [];
  const normals: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segments; i++) {
    const phi = -Math.PI + (2 * Math.PI * i) / segments;
    const rin = inner(phi);
    positions.push(rin * Math.sin(phi), 0, rin * Math.cos(phi), outer * Math.sin(phi), 0, outer * Math.cos(phi));
    normals.push(0, 1, 0, 0, 1, 0);
    if (i < segments) {
      const k = 2 * i;
      indices.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
  geometry.setIndex(indices);
  return geometry;
}

/** Pressed-steel ribbon cage: one half, wrapping the balls like a riveted 6205 cage. */
function cageHalf(sign: 1 | -1, segments: number) {
  const { pitchR, balls } = GEOMETRY;
  const pocket = GEOMETRY.ballR + 0.32;
  const thickness = 0.42;
  const halfWidth = 1.65;
  const flat = 0.05;
  const nu = 6;
  const positions: number[] = [];
  const indices: number[] = [];
  const pitch = (2 * Math.PI) / balls;
  const surface = (phi: number, u: number) => {
    const local = ((((phi + pitch / 2) % pitch) + pitch) % pitch) - pitch / 2;
    const s = local * pitchR;
    const inside = pocket * pocket - s * s - u * u;
    return Math.max(flat, inside > 0 ? Math.sqrt(inside) : 0);
  };
  const push = (phi: number, u: number, y: number) => {
    const r = pitchR + u;
    positions.push(r * Math.sin(phi), sign * y, r * Math.cos(phi));
  };
  const rows = segments + 1;
  // Two surfaces (near the ball, then outside) and the two side walls
  for (const offset of [0, thickness]) {
    for (let i = 0; i <= segments; i++) {
      const phi = (2 * Math.PI * i) / segments;
      for (let j = 0; j <= nu; j++) {
        const u = -halfWidth + (2 * halfWidth * j) / nu;
        push(phi, u, surface(phi, u) + offset);
      }
    }
  }
  const grid = (layer: number, i: number, j: number) => layer * rows * (nu + 1) + i * (nu + 1) + j;
  for (let i = 0; i < segments; i++) {
    for (let j = 0; j < nu; j++) {
      const a = grid(0, i, j);
      const bq = grid(0, i + 1, j);
      const c = grid(0, i + 1, j + 1);
      const d = grid(0, i, j + 1);
      indices.push(a, d, bq, bq, d, c);
      const a2 = grid(1, i, j);
      const b2 = grid(1, i + 1, j);
      const c3 = grid(1, i + 1, j + 1);
      const d2 = grid(1, i, j + 1);
      indices.push(a2, b2, d2, b2, c3, d2);
    }
    for (const j of [0, nu]) {
      const a = grid(0, i, j);
      const bq = grid(0, i + 1, j);
      const c = grid(1, i + 1, j);
      const d = grid(1, i, j);
      if (j === 0) indices.push(a, bq, c, a, c, d);
      else indices.push(a, c, bq, a, d, c);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(sign === 1 ? indices : indices.map((_, k, all) => all[k - (k % 3) + (2 - (k % 3))]));
  geometry.computeVertexNormals();
  return geometry;
}

/** Depth of the pit floor, 0 at the rim. rho: 0 centre, 1 rim. */
function floorDepth(rho: number, psi: number, depth: number) {
  const rough = 0.16 * Math.sin(7.3 * psi + 3.1 * rho) * Math.sin(4.1 * rho * 6.3 + psi * 2.0);
  return depth * (1 - Math.pow(rho, 10)) * (1 + rough * (1 - rho * rho));
}

/** Floor of the pit, under the groove surface of the outer ring. */
function craterGeometry(length: number, width: number, depth: number, section: boolean, rings = 14, steps = 72) {
  const { outerRaceR, outerGrooveR: R } = GEOMETRY;
  const gcr = outerRaceR - R;
  const n = 4;
  const a = length / 2;
  const bw = width / 2;
  const positions: number[] = [0, 0, 0];
  const indices: number[] = [];
  const point = (s: number, y: number, d: number) => {
    const rg = gcr + Math.sqrt(Math.max(0, R * R - y * y));
    const r = rg + d;
    const phi = s / rg;
    return [r * Math.sin(phi), y, r * Math.cos(phi)];
  };
  const center = point(0, 0, depth);
  positions[0] = center[0];
  positions[1] = center[1];
  positions[2] = center[2];
  const from = section ? Math.PI : 0;
  const span = section ? Math.PI : 2 * Math.PI;
  const columns = section ? steps / 2 + 1 : steps;
  for (let ring = 1; ring <= rings; ring++) {
    const rho = ring / rings;
    for (let k = 0; k < columns; k++) {
      const psi = from + (span * k) / (section ? columns - 1 : columns);
      const c = Math.cos(psi);
      const s = Math.sin(psi);
      const ex = a * Math.sign(c) * Math.pow(Math.abs(c), 2 / n);
      const ey = bw * Math.sign(s) * Math.pow(Math.abs(s), 2 / n);
      positions.push(...point(rho * ex, rho * ey, floorDepth(rho, psi, depth)));
    }
  }
  const index = (ring: number, k: number) => 1 + (ring - 1) * columns + (section ? k : k % columns);
  const last = section ? columns - 1 : columns;
  for (let k = 0; k < last; k++) indices.push(0, index(1, k), index(1, k + 1));
  for (let ring = 1; ring < rings; ring++) {
    for (let k = 0; k < last; k++) {
      const p = index(ring, k);
      const q = index(ring, k + 1);
      const r2 = index(ring + 1, k + 1);
      const s2 = index(ring + 1, k);
      indices.push(p, s2, q, q, s2, r2);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

/** Laser-marked text around a ring face, drawn on a canvas. */
function markingTexture(text: string, innerR: number, outerR: number, color: string) {
  const size = 1024;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const context = canvas.getContext("2d")!;
  const scale = size / 2 / outerR;
  const radius = ((innerR + outerR) / 2) * scale;
  const fontPx = (outerR - innerR) * scale * 0.42;
  context.translate(size / 2, size / 2);
  context.fillStyle = color;
  context.font = `600 ${fontPx}px "Archivo Variable", Archivo, sans-serif`;
  context.textAlign = "center";
  context.textBaseline = "middle";
  const characters = [...text];
  // Letter spacing from the real width of each glyph, measured along the circle
  const widths = characters.map((character) => context.measureText(character).width + fontPx * 0.12);
  const total = widths.reduce((sum, width) => sum + width, 0);
  let travelled = 0;
  characters.forEach((character, index) => {
    const middle = travelled + widths[index] / 2;
    travelled += widths[index];
    const angle = -Math.PI / 2 + (middle - total / 2) / radius;
    context.save();
    context.rotate(angle + Math.PI / 2);
    context.translate(0, -radius);
    context.fillText(character, 0, 0);
    context.restore();
  });
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

export interface SpallUniforms {
  [key: string]: THREE.IUniform;
  uLength: THREE.IUniform<number>;
  uWidth: THREE.IUniform<number>;
  uEdge: THREE.IUniform<number>;
  uEdgeShow: THREE.IUniform<number>;
  uRim: THREE.IUniform<number>;
  uRaceR: THREE.IUniform<number>;
  uLandR: THREE.IUniform<number>;
  uSection: THREE.IUniform<number>;
}

const SPALL_GLSL = /* glsl */ `
  uniform float uLength;
  uniform float uWidth;
  uniform float uEdge;
  uniform float uEdgeShow;
  uniform float uRim;
  uniform float uRaceR;
  uniform float uLandR;
  uniform float uSection;
  varying vec3 vLocal;
  float spallShape(vec3 p, float grow) {
    float rr = length(p.xz);
    if (rr > uRaceR + 0.05 || rr < uLandR - 0.6) return 9.0;
    float s = atan(p.x, p.z) * rr;
    float a = max(0.05, uLength * 0.5 + grow);
    float b = max(0.05, uWidth * 0.5 + grow * 0.6);
    return pow(abs(s) / a, 4.0) + pow(abs(p.y) / b, 4.0);
  }
`;

export interface Bearing {
  root: THREE.Group;
  spin: THREE.Group;
  outerRing: THREE.Group;
  setTime(seconds: number, shaftRevPerSecond: number): void;
  setCageAngle(angle: number): void;
  setPit(length: number, edge?: number, loadKN?: number): void;
  setSection(on: boolean): void;
  setXray(amount: number): void;
  setRim(amount: number): void;
  setEdgeShow(amount: number): void;
  setHousingShift(mm: number, ballIndex: number): void;
  ballAngle(index: number): number;
  materials: { steel: THREE.MeshStandardMaterial; ball: THREE.MeshStandardMaterial; crater: THREE.MeshStandardMaterial };
  dispose(): void;
}

export interface BearingOptions {
  quality: "high" | "low";
  pitLength: number;
  markings?: boolean;
}

export function createBearing(options: BearingOptions): Bearing {
  const high = options.quality === "high";
  const segments = high ? 180 : 110;
  const root = new THREE.Group();
  root.name = "bearing";
  // The lathe axis is local y; turn it towards the camera
  root.rotation.x = Math.PI / 2;

  const steel = new THREE.MeshStandardMaterial({ color: 0xc3c6cb, metalness: 1, roughness: 0.24, envMapIntensity: 1 });
  const ground = new THREE.MeshStandardMaterial({ color: 0xb7babf, metalness: 1, roughness: 0.36 });
  const ballMaterial = new THREE.MeshStandardMaterial({ color: 0xe3e5e8, metalness: 1, roughness: 0.07 });
  const cageMaterial = new THREE.MeshStandardMaterial({ color: 0x9da2a8, metalness: 0.95, roughness: 0.42, side: THREE.DoubleSide });
  const capMaterial = new THREE.MeshStandardMaterial({ color: 0x2a2d32, metalness: 0.35, roughness: 0.55, side: THREE.DoubleSide });
  const crater = new THREE.MeshStandardMaterial({
    color: 0x2b2a29,
    metalness: 0.7,
    roughness: 0.85,
    side: THREE.DoubleSide,
    emissive: new THREE.Color(0xff4d10),
    emissiveIntensity: 0,
  });

  const uniforms: SpallUniforms = {
    uLength: { value: options.pitLength },
    uWidth: { value: pitWidth(options.pitLength) },
    uEdge: { value: 0.19 },
    uEdgeShow: { value: 0 },
    uRim: { value: 0 },
    uRaceR: { value: GEOMETRY.outerRaceR },
    uLandR: { value: GEOMETRY.outerLand },
    uSection: { value: 0 },
  };

  // The outer ring hides the groove where the pit is, darkens the worn edge and glows on the rim
  const outerMaterial = steel.clone();
  outerMaterial.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vLocal;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvLocal = position;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", `#include <common>\n${SPALL_GLSL}\nfloat gSpall; float gWorn;`)
      .replace(
        "#include <roughnessmap_fragment>",
        `#include <roughnessmap_fragment>
        gSpall = spallShape(vLocal, 0.0);
        if (gSpall < 1.0) discard;
        float wornField = spallShape(vLocal, uEdge);
        gWorn = (1.0 - smoothstep(0.7, 1.0, wornField)) * uEdgeShow;
        diffuseColor.rgb *= mix(1.0, 0.42, gWorn);
        roughnessFactor = mix(roughnessFactor, 0.95, gWorn);`,
      )
      .replace(
        "#include <emissivemap_fragment>",
        `#include <emissivemap_fragment>
        float rimGlow = (1.0 - smoothstep(0.0, 0.35, gSpall - 1.0)) * uRim;
        totalEmissiveRadiance += vec3(1.0, 0.30, 0.06) * rimGlow * 2.2;`,
      );
  };
  outerMaterial.customProgramCacheKey = () => "outer-ring-spall";

  const xray = new THREE.ShaderMaterial({
    uniforms: {
      ...uniforms,
      uColor: { value: new THREE.Color(0xdfe7ef) },
      uOpacity: { value: 0 },
      uSpallColor: { value: new THREE.Color(0xff4d10) },
    },
    vertexShader: /* glsl */ `
      varying vec3 vNormalV;
      varying vec3 vView;
      varying vec3 vLocal;
      void main() {
        vLocal = position;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vView = -mv.xyz;
        vNormalV = normalize(normalMatrix * normal);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform vec3 uSpallColor;
      uniform float uOpacity;
      varying vec3 vNormalV;
      varying vec3 vView;
      ${SPALL_GLSL}
      void main() {
        vec3 n = normalize(vNormalV);
        vec3 v = normalize(vView);
        float f = pow(1.0 - abs(dot(n, v)), 2.2);
        float alpha = (0.05 + 0.75 * f) * uOpacity;
        vec3 color = uColor * (0.25 + 0.9 * f);
        float q = spallShape(vLocal, 0.0);
        if (q < 1.0) {
          color = uSpallColor * 1.6;
          alpha = 0.9 * uOpacity;
        }
        gl_FragColor = vec4(color, alpha);
      }`,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });
  const xrayPlain = xray.clone();
  xrayPlain.uniforms = { ...xray.uniforms, uLength: { value: 0 }, uWidth: { value: 0 } };

  const edgeLines = new THREE.LineBasicMaterial({ color: 0xf5f2ea, transparent: true, opacity: 0, depthWrite: false });

  const outerFull = lathe(outerProfile(false), segments);
  const outerHalf = lathe(outerProfile(true), segments);
  const innerFull = lathe(innerProfile(false), segments);
  const innerHalf = lathe(innerProfile(true), segments);

  const outerRing = new THREE.Group();
  outerRing.name = "outer-ring";
  const outerMesh = new THREE.Mesh(outerFull, outerMaterial);
  const outerSection = new THREE.Mesh(outerHalf, outerMaterial);
  const outerXray = new THREE.Mesh(outerFull, xray);
  outerXray.renderOrder = 2;
  const outerEdges = new THREE.LineSegments(new THREE.EdgesGeometry(outerFull, 25), edgeLines);
  outerSection.visible = false;
  outerRing.add(outerMesh, outerSection, outerXray, outerEdges);

  let capInner = (phi: number) => GEOMETRY.outerRaceR + 0 * phi;
  const outerCap = new THREE.Mesh(capGeometry(capInner, GEOMETRY.outer, segments * 2), capMaterial);
  outerCap.visible = false;
  outerRing.add(outerCap);

  const craterMesh = new THREE.Mesh(craterGeometry(options.pitLength, pitWidth(options.pitLength), 0.45, false), crater);
  outerRing.add(craterMesh);

  const spin = new THREE.Group();
  spin.name = "inner-ring";
  const innerMesh = new THREE.Mesh(innerFull, ground);
  const innerSection = new THREE.Mesh(innerHalf, ground);
  innerSection.visible = false;
  const innerXray = new THREE.Mesh(innerFull, xrayPlain);
  innerXray.renderOrder = 2;
  const innerEdges = new THREE.LineSegments(new THREE.EdgesGeometry(innerFull, 25), edgeLines);
  const innerCap = new THREE.Mesh(
    new THREE.RingGeometry(GEOMETRY.bore, GEOMETRY.innerRaceR, segments, 1).rotateX(-Math.PI / 2),
    capMaterial,
  );
  innerCap.visible = false;
  spin.add(innerMesh, innerSection, innerXray, innerEdges, innerCap);

  // Markings on the faces: the inner one turns with the shaft, so the motion is visible
  const markings: THREE.Mesh[] = [];
  if (options.markings !== false) {
    const markMaterial = (texture: THREE.Texture) =>
      new THREE.MeshStandardMaterial({ map: texture, transparent: true, metalness: 0.6, roughness: 0.55, depthWrite: false });
    const outerMark = new THREE.Mesh(
      new THREE.RingGeometry(GEOMETRY.outerLand + 0.6, GEOMETRY.outer - 0.9, 128, 1).rotateX(-Math.PI / 2),
      markMaterial(markingTexture("6205 · 25×52×15", GEOMETRY.outerLand + 0.6, GEOMETRY.outer - 0.9, "rgba(42,44,48,0.78)")),
    );
    outerMark.position.y = GEOMETRY.half + 0.012;
    const innerMark = new THREE.Mesh(
      new THREE.RingGeometry(GEOMETRY.bore + 0.9, GEOMETRY.innerLand - 0.5, 128, 1).rotateX(-Math.PI / 2),
      markMaterial(markingTexture("6205 C3", GEOMETRY.bore + 0.9, GEOMETRY.innerLand - 0.5, "rgba(42,44,48,0.8)")),
    );
    innerMark.position.y = GEOMETRY.half + 0.012;
    outerRing.add(outerMark);
    spin.add(innerMark);
    markings.push(outerMark, innerMark);
  }

  // Balls and cage turn together, at the cage speed
  const cage = new THREE.Group();
  cage.name = "cage";
  const ballGeometry = new THREE.SphereGeometry(GEOMETRY.ballR, high ? 56 : 32, high ? 40 : 22);
  const ballXrayGeometry = new THREE.SphereGeometry(GEOMETRY.ballR, 32, 20);
  const balls: THREE.Group[] = [];
  for (let i = 0; i < GEOMETRY.balls; i++) {
    const holder = new THREE.Group();
    const angle = (2 * Math.PI * i) / GEOMETRY.balls;
    const ball = new THREE.Mesh(ballGeometry, ballMaterial);
    const ballXray = new THREE.Mesh(ballXrayGeometry, xrayPlain);
    ballXray.renderOrder = 2;
    ball.position.set(GEOMETRY.pitchR * Math.sin(angle), 0, GEOMETRY.pitchR * Math.cos(angle));
    ballXray.position.copy(ball.position);
    holder.add(ball, ballXray);
    holder.userData = { ball, ballXray, angle };
    balls.push(holder);
    cage.add(holder);
  }
  const cageTop = new THREE.Mesh(cageHalf(1, high ? 540 : 324), cageMaterial);
  const cageBottom = new THREE.Mesh(cageHalf(-1, high ? 540 : 324), cageMaterial);
  const cageXrayTop = new THREE.Mesh(cageTop.geometry, xrayPlain);
  const cageXrayBottom = new THREE.Mesh(cageBottom.geometry, xrayPlain);
  cageXrayTop.renderOrder = 2;
  cageXrayBottom.renderOrder = 2;
  const rivetGeometry = new THREE.CylinderGeometry(0.62, 0.62, 2 * 0.47 + 0.5, 14);
  const rivetHeads = new THREE.SphereGeometry(0.85, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2);
  const rivets = new THREE.Group();
  for (let i = 0; i < GEOMETRY.balls; i++) {
    const angle = (2 * Math.PI * (i + 0.5)) / GEOMETRY.balls;
    const x = GEOMETRY.pitchR * Math.sin(angle);
    const z = GEOMETRY.pitchR * Math.cos(angle);
    const rivet = new THREE.Mesh(rivetGeometry, cageMaterial);
    rivet.position.set(x, 0, z);
    const top = new THREE.Mesh(rivetHeads, cageMaterial);
    top.position.set(x, 0.47, z);
    const bottom = new THREE.Mesh(rivetHeads, cageMaterial);
    bottom.position.set(x, -0.47, z);
    bottom.rotation.x = Math.PI;
    rivets.add(rivet, top, bottom);
  }
  cage.add(cageTop, cageBottom, cageXrayTop, cageXrayBottom, rivets);

  root.add(outerRing, spin, cage);

  const xrayMeshes = [outerXray, innerXray, cageXrayTop, cageXrayBottom, ...balls.map((h) => h.userData.ballXray as THREE.Mesh)];
  let section = false;
  let xrayAmount = 0;
  let pitLength = options.pitLength;
  let pitEdge = 0.19;
  let loadKN = 10.5;
  let cageAngle = 0;
  let housingShift = 0;
  let shiftedBall = -1;
  const pitDepth = 0.45;

  function rebuildPit() {
    const width = pitWidth(pitLength, loadKN);
    uniforms.uLength.value = pitLength;
    uniforms.uWidth.value = width;
    craterMesh.geometry.dispose();
    craterMesh.geometry = craterGeometry(pitLength, width, pitDepth, section);
    if (section) {
      const gcr = GEOMETRY.outerRaceR - GEOMETRY.outerGrooveR;
      const rg = gcr + GEOMETRY.outerGrooveR;
      capInner = (phi: number) => {
        const s = phi * rg;
        const rho = Math.abs(s) / (pitLength / 2);
        return rho < 1 ? GEOMETRY.outerRaceR + floorDepth(rho, s >= 0 ? 0 : Math.PI, pitDepth) : GEOMETRY.outerRaceR;
      };
      outerCap.geometry.dispose();
      outerCap.geometry = capGeometry(capInner, GEOMETRY.outer, segments * 4);
    }
  }

  function applyVisibility() {
    const solid = xrayAmount < 0.999;
    outerMesh.visible = solid && !section;
    outerSection.visible = solid && section;
    outerCap.visible = solid && section;
    innerMesh.visible = solid && !section;
    innerSection.visible = solid && section;
    innerCap.visible = solid && section;
    cageTop.visible = solid && !section;
    cageBottom.visible = solid;
    rivets.visible = solid && !section;
    markings.forEach((mark) => (mark.visible = solid && !section));
    for (const holder of balls) (holder.userData.ball as THREE.Mesh).visible = solid;
    for (const mesh of xrayMeshes) mesh.visible = xrayAmount > 0.001;
    cageXrayTop.visible = xrayAmount > 0.001 && !section;
    outerEdges.visible = innerEdges.visible = xrayAmount > 0.001 && !section;
    craterMesh.visible = true;
  }

  function placeBalls() {
    cage.rotation.y = cageAngle;
    balls.forEach((holder, index) => {
      const drop = index === shiftedBall ? housingShift : 0;
      const ball = holder.userData.ball as THREE.Mesh;
      const angle = holder.userData.angle as number;
      const r = GEOMETRY.pitchR + drop;
      ball.position.set(r * Math.sin(angle), 0, r * Math.cos(angle));
      (holder.userData.ballXray as THREE.Mesh).position.copy(ball.position);
    });
    // The housing follows the ball that is over the pit (exaggerated, see DIP_MAGNIFY)
    outerRing.position.set(0, 0, housingShift);
  }

  applyVisibility();

  return {
    root,
    spin,
    outerRing,
    materials: { steel, ball: ballMaterial, crater },
    setTime(seconds, shaftRevPerSecond) {
      const shaft = 2 * Math.PI * shaftRevPerSecond * seconds;
      spin.rotation.y = shaft;
      cageAngle = shaft * GEOMETRY.cageRatio;
      placeBalls();
    },
    setCageAngle(angle) {
      cageAngle = angle;
      placeBalls();
    },
    ballAngle(index) {
      return cageAngle + (2 * Math.PI * index) / GEOMETRY.balls;
    },
    setPit(length, edge = pitEdge, load = loadKN) {
      if (Math.abs(length - pitLength) < 1e-3 && edge === pitEdge && load === loadKN) return;
      pitLength = length;
      pitEdge = edge;
      loadKN = load;
      uniforms.uEdge.value = edge;
      rebuildPit();
    },
    setSection(on) {
      if (on === section) return;
      section = on;
      uniforms.uSection.value = on ? 1 : 0;
      rebuildPit();
      applyVisibility();
    },
    setXray(amount) {
      xrayAmount = amount;
      (xray.uniforms.uOpacity as THREE.IUniform<number>).value = amount;
      (xrayPlain.uniforms.uOpacity as THREE.IUniform<number>).value = amount * 0.85;
      edgeLines.opacity = 0.32 * amount;
      const solidOpacity = 1 - amount;
      for (const material of [outerMaterial, ground, ballMaterial, cageMaterial, capMaterial]) {
        material.transparent = solidOpacity < 0.999;
        material.opacity = solidOpacity;
        material.depthWrite = solidOpacity > 0.5;
      }
      crater.emissiveIntensity = 1.4 * amount;
      applyVisibility();
    },
    setRim(amount) {
      uniforms.uRim.value = amount;
    },
    setEdgeShow(amount) {
      uniforms.uEdgeShow.value = amount;
    },
    setHousingShift(mm, ballIndex) {
      housingShift = mm;
      shiftedBall = ballIndex;
      placeBalls();
    },
    dispose() {
      root.traverse((object) => {
        const mesh = object as THREE.Mesh;
        mesh.geometry?.dispose();
      });
      [steel, ground, ballMaterial, cageMaterial, capMaterial, crater, outerMaterial, xray, xrayPlain, edgeLines].forEach((m) =>
        m.dispose(),
      );
    },
  };
}
