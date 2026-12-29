import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { createBearing, GEOMETRY, type Bearing } from "./bearing";

export const FLOOR_Y = -GEOMETRY.outer - 0.05;

export interface StageState {
  camPos: [number, number, number];
  camTarget: [number, number, number];
  fov: number;
  yaw: number;
  xray: number;
  section: boolean;
  reflect: number;
  grid: number;
  shadow: number;
  bg: string;
  gridColor: string;
  env: number;
  exposure: number;
  key: number;
  rim: number;
  edgeShow: number;
  pit: number;
  edge: number;
  cageAngle: number;
  shaftAngle: number;
  housingShift: number;
  shiftedBall: number;
  floor: number;
}

export const DEFAULT_STATE: StageState = {
  camPos: [-60, 8, 150],
  camTarget: [0, 0, 0],
  fov: 30,
  yaw: -0.42,
  xray: 0,
  section: false,
  reflect: 1,
  grid: 0,
  shadow: 0,
  bg: "#0b0c0e",
  gridColor: "#f5f2ea",
  env: 0.7,
  exposure: 1,
  key: 1,
  rim: 0,
  edgeShow: 0,
  pit: 4.9,
  edge: 0.19,
  cageAngle: 0,
  shaftAngle: 0,
  housingShift: 0,
  shiftedBall: -1,
  floor: 1,
};

const clamp01 = (value: number) => Math.min(1, Math.max(0, value));

function srgb(hex: string) {
  const value = parseInt(hex.replace("#", ""), 16);
  return new THREE.Vector3(((value >> 16) & 255) / 255, ((value >> 8) & 255) / 255, (value & 255) / 255);
}

function floorMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: srgb("#0b0c0e") },
      uGridColor: { value: srgb("#f5f2ea") },
      uAlphaNear: { value: 0.72 },
      uGrid: { value: 0 },
      uShadow: { value: 0 },
      uFadeStart: { value: 30 },
      uFadeEnd: { value: 260 },
      uOpacity: { value: 1 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vWorld;
      void main() {
        vec4 world = modelMatrix * vec4(position, 1.0);
        vWorld = world.xyz;
        gl_Position = projectionMatrix * viewMatrix * world;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform vec3 uGridColor;
      uniform float uAlphaNear;
      uniform float uGrid;
      uniform float uShadow;
      uniform float uFadeStart;
      uniform float uFadeEnd;
      uniform float uOpacity;
      varying vec3 vWorld;
      float gridLine(vec2 p, float size, float width) {
        vec2 c = p / size;
        vec2 g = abs(fract(c - 0.5) - 0.5) / fwidth(c);
        return 1.0 - min(min(g.x, g.y) / width, 1.0);
      }
      void main() {
        float d = length(vWorld.xz);
        float fade = smoothstep(uFadeStart, uFadeEnd, d);
        float base = uAlphaNear * (1.0 - fade);
        float lines = max(gridLine(vWorld.xz, 10.0, 1.0) * 0.45, gridLine(vWorld.xz, 50.0, 1.3));
        float lineAlpha = lines * uGrid * 0.34 * (1.0 - fade);
        float contact = (1.0 - smoothstep(4.0, 70.0, length(vWorld.xz * vec2(0.55, 1.8)))) * uShadow;
        float shade = contact * 0.42;
        float alpha = clamp(base + lineAlpha + shade, 0.0, 1.0);
        vec3 color = uColor * (1.0 - 0.45 * shade / max(alpha, 1e-3));
        color = mix(color, uGridColor, lineAlpha / max(alpha, 1e-3));
        gl_FragColor = vec4(color, alpha * uOpacity);
      }`,
    transparent: true,
    depthWrite: false,
  });
}

export interface Stage {
  canvas: HTMLCanvasElement;
  bearing: Bearing;
  set(state: Partial<StageState>): void;
  frame(dt: number): void;
  resize(): void;
  snapshot(type?: string, quality?: number): string;
  project(local: THREE.Vector3): { x: number; y: number; visible: boolean };
  spallWorld(): THREE.Vector3;
  dispose(): void;
}

export function createStage(canvas: HTMLCanvasElement, quality: "high" | "low", initial: Partial<StageState> = {}): Stage {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: "high-performance",
    preserveDrawingBuffer: false,
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, quality === "high" ? 1.75 : 1.25));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.setClearColor(0x000000, 0);
  renderer.autoClear = false;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(new RoomEnvironment(), 0.035).texture;
  scene.environment = environment;
  pmrem.dispose();

  const key = new THREE.DirectionalLight(0xffffff, 2.4);
  key.position.set(-80, 140, 120);
  const rim = new THREE.DirectionalLight(0xffe6d2, 2.2);
  rim.position.set(120, 60, -140);
  const fill = new THREE.HemisphereLight(0xdfe6ee, 0x1a1b1d, 0.35);
  scene.add(key, rim, fill);

  const camera = new THREE.PerspectiveCamera(30, 1, 1, 5000);

  const bearing = createBearing({ quality, pitLength: initial.pit ?? DEFAULT_STATE.pit });
  const pivot = new THREE.Group();
  pivot.position.y = FLOOR_Y;
  const holder = new THREE.Group();
  holder.position.y = -FLOOR_Y;
  holder.add(bearing.root);
  pivot.add(holder);
  scene.add(pivot);

  const floorMat = floorMaterial();
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000).rotateX(-Math.PI / 2), floorMat);
  floor.position.y = FLOOR_Y;
  floor.renderOrder = 1;
  scene.add(floor);

  const target: StageState = { ...DEFAULT_STATE, ...initial };
  const current = {
    camPos: new THREE.Vector3(...target.camPos),
    camTarget: new THREE.Vector3(...target.camTarget),
    fov: target.fov,
  };
  const desiredPos = new THREE.Vector3();
  const desiredTarget = new THREE.Vector3();
  let first = true;

  function applyState() {
    holder.rotation.y = target.yaw;
    bearing.setSection(target.section);
    bearing.setXray(target.xray);
    bearing.setPit(target.pit, target.edge);
    bearing.setRim(target.rim);
    bearing.setEdgeShow(target.edgeShow);
    bearing.spin.rotation.y = target.shaftAngle;
    bearing.setCageAngle(target.cageAngle);
    bearing.setHousingShift(target.housingShift, target.shiftedBall);
    scene.environmentIntensity = target.env;
    key.intensity = 2.4 * target.key;
    rim.intensity = 2.2 * target.key;
    renderer.toneMappingExposure = target.exposure;
    const u = floorMat.uniforms;
    (u.uColor.value as THREE.Vector3).copy(srgb(target.bg));
    (u.uGridColor.value as THREE.Vector3).copy(srgb(target.gridColor));
    u.uGrid.value = target.grid;
    u.uShadow.value = target.shadow;
    u.uAlphaNear.value = 0.55 + 0.4 * (1 - target.reflect);
    u.uOpacity.value = Math.min(1, Math.max(0, target.floor));
    floor.visible = target.floor > 0.01;
  }

  function resize() {
    const width = canvas.clientWidth || 1;
    const height = canvas.clientHeight || 1;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }

  function render() {
    renderer.clear();
    const mirror = target.reflect * Math.min(1, target.floor);
    if (mirror > 0.01 && !target.section && target.xray < 0.5) {
      floor.visible = false;
      pivot.scale.y = -1;
      scene.environmentIntensity = target.env * 0.6 * mirror;
      renderer.render(scene, camera);
      pivot.scale.y = 1;
      floor.visible = target.floor > 0.01;
      scene.environmentIntensity = target.env;
    }
    renderer.render(scene, camera);
  }

  const lookAt = new THREE.Vector3();

  function frame(dt: number) {
    desiredPos.set(...target.camPos);
    desiredTarget.set(...target.camTarget);
    const k = first ? 1 : 1 - Math.exp(-dt * 7);
    first = false;
    current.camPos.lerp(desiredPos, k);
    current.camTarget.lerp(desiredTarget, k);
    current.fov += (target.fov - current.fov) * k;

    // The poses are drawn for a wide screen with the text on the left. On a tall screen
    // the bearing goes back to the middle, the camera widens and the picture moves up,
    // above the captions. 0 on landscape screens, 1 on a phone held upright.
    const tall = clamp01((1 - camera.aspect) / 0.5);
    const shiftX = -current.camTarget.x * tall;
    camera.position.copy(current.camPos);
    camera.position.x += shiftX;
    lookAt.copy(current.camTarget);
    lookAt.x += shiftX;
    const widen = 1 + 0.8 * tall;
    camera.fov = (2 * Math.atan(Math.tan((current.fov * Math.PI) / 360) * widen) * 180) / Math.PI;
    const width = canvas.clientWidth || 1;
    const height = canvas.clientHeight || 1;
    if (tall > 0) camera.setViewOffset(width, height, 0, height * 0.14 * tall, width, height);
    else camera.clearViewOffset();
    camera.updateProjectionMatrix();
    camera.lookAt(lookAt);
    render();
  }

  resize();
  applyState();

  return {
    canvas,
    bearing,
    set(state) {
      Object.assign(target, state);
      applyState();
    },
    frame,
    resize,
    snapshot(type = "image/png", quality = 0.92) {
      frame(1);
      return canvas.toDataURL(type, quality);
    },
    project(local) {
      const world = bearing.root.localToWorld(local.clone());
      const projected = world.project(camera);
      return {
        x: ((projected.x + 1) / 2) * canvas.clientWidth,
        y: ((1 - projected.y) / 2) * canvas.clientHeight,
        visible: projected.z < 1,
      };
    },
    spallWorld() {
      return bearing.root.localToWorld(new THREE.Vector3(0, 0, GEOMETRY.outerRaceR));
    },
    dispose() {
      bearing.dispose();
      floor.geometry.dispose();
      floorMat.dispose();
      environment.dispose();
      renderer.dispose();
    },
  };
}
