import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { createRig, FLOOR_Y, PART_IDS, type PartId, type Rig } from "./model";

/** Where the camera looks from: orbit angles around a focus point, in millimetres and radians. */
export interface RigView {
  focus: [number, number, number];
  /** 0 = from the front (+z), positive towards the test bearing (+x) */
  yaw: number;
  /** Positive = from above */
  pitch: number;
  dist: number;
  fov: number;
  /** Where the focus sits on a wide screen, from the centre, as a fraction of width and height */
  shiftX: number;
  shiftY: number;
  /** On a tall phone screen the camera moves this many times farther (default 1) */
  tall?: number;
  /** On a tall phone screen the focus is lifted by this fraction of the height (default 0.13) */
  lift?: number;
}

export interface RigLook {
  ghost: Partial<Record<PartId, number>>;
  xray: number;
  explode: number;
  highlight: PartId | null;
  pitGlow: number;
}

export const NO_LOOK: RigLook = { ghost: {}, xray: 0, explode: 0, highlight: null, pitGlow: 0 };

export interface RigStage {
  rig: Rig;
  canvas: HTMLCanvasElement;
  setView(view: RigView, immediate?: boolean): void;
  setLook(look: RigLook): void;
  frame(dt: number, seconds: number, revPerSecond: number): void;
  resize(): void;
  pick(clientX: number, clientY: number): PartId | null;
  project(point: THREE.Vector3): { x: number; y: number; visible: boolean };
  current(): RigView;
  snapshot(type?: string, quality?: number): string;
  dispose(): void;
}

const clamp01 = (value: number) => Math.min(1, Math.max(0, value));

function wrapAngle(angle: number) {
  return Math.atan2(Math.sin(angle), Math.cos(angle));
}

function shadowBlob() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const context = canvas.getContext("2d")!;
  const gradient = context.createRadialGradient(128, 128, 0, 128, 128, 128);
  gradient.addColorStop(0, "rgba(0,0,0,0.5)");
  gradient.addColorStop(0.55, "rgba(0,0,0,0.22)");
  gradient.addColorStop(1, "rgba(0,0,0,0)");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(canvas);
}

export function createRigStage(canvas: HTMLCanvasElement, quality: "high" | "low", initial: RigView): RigStage {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, quality === "high" ? 1.75 : 1.25));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.02;
  renderer.setClearColor(0x000000, 0);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = environment;
  scene.environmentIntensity = 0.85;
  pmrem.dispose();

  const key = new THREE.DirectionalLight(0xffffff, 2.3);
  key.position.set(-700, 1500, 1000);
  key.castShadow = true;
  key.shadow.mapSize.set(quality === "high" ? 2048 : 1024, quality === "high" ? 2048 : 1024);
  Object.assign(key.shadow.camera, { left: -1000, right: 1000, top: 1000, bottom: -1000, near: 200, far: 4200 });
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.6;
  key.shadow.radius = 4;
  const rim = new THREE.DirectionalLight(0xfff1e4, 0.9);
  rim.position.set(900, 600, -1200);
  const fill = new THREE.HemisphereLight(0xf4f6f8, 0x6b6a66, 0.55);
  scene.add(key, key.target, rim, fill);

  const rig = createRig(quality);
  scene.add(rig.root);

  // Soft ground: a shadow catcher and a contact blob, on a transparent canvas over the page colour
  const floorMaterial = new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.16 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(9000, 9000).rotateX(-Math.PI / 2), floorMaterial);
  floor.position.y = FLOOR_Y;
  floor.receiveShadow = true;
  scene.add(floor);
  const blobTexture = shadowBlob();
  const blob = new THREE.Mesh(
    new THREE.PlaneGeometry(1500, 1050).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: blobTexture, transparent: true, depthWrite: false, opacity: 0.6 }),
  );
  blob.position.y = FLOOR_Y + 0.4;
  scene.add(blob);

  const camera = new THREE.PerspectiveCamera(initial.fov, 1, 10, 20000);
  const target: RigView = structuredClone(initial);
  const now: RigView = structuredClone(initial);
  const lookAt = new THREE.Vector3();
  let highlightId: PartId | null = null;
  let highlightAmount = -1;

  function resize() {
    const width = canvas.clientWidth || 1;
    const height = canvas.clientHeight || 1;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }

  function placeCamera() {
    const width = canvas.clientWidth || 1;
    const height = canvas.clientHeight || 1;
    // Tall screens: centre the subject, widen the lens, lift the picture above the captions
    const tall = clamp01((1 - camera.aspect) / 0.5);
    const widen = 1 + 0.75 * tall;
    camera.fov = (2 * Math.atan(Math.tan((now.fov * Math.PI) / 360) * widen) * 180) / Math.PI;
    const shiftX = now.shiftX * (1 - tall);
    const shiftY = now.shiftY * (1 - tall) + (now.lift ?? 0.13) * tall;
    camera.setViewOffset(width, height, -shiftX * width, shiftY * height, width, height);
    const [fx, fy, fz] = now.focus;
    const cosPitch = Math.cos(now.pitch);
    const dist = now.dist * (1 + ((now.tall ?? 1) - 1) * tall);
    camera.position.set(
      fx + dist * cosPitch * Math.sin(now.yaw),
      fy + dist * Math.sin(now.pitch),
      fz + dist * cosPitch * Math.cos(now.yaw),
    );
    lookAt.set(fx, fy, fz);
    camera.lookAt(lookAt);
    camera.updateProjectionMatrix();
  }

  function frame(dt: number, seconds: number, revPerSecond: number) {
    const k = 1 - Math.exp(-dt * 5.5);
    for (let i = 0; i < 3; i++) now.focus[i] += (target.focus[i] - now.focus[i]) * k;
    now.yaw += wrapAngle(target.yaw - now.yaw) * k;
    now.pitch += (target.pitch - now.pitch) * k;
    now.dist += (target.dist - now.dist) * k;
    now.fov += (target.fov - now.fov) * k;
    now.shiftX += (target.shiftX - now.shiftX) * k;
    now.shiftY += (target.shiftY - now.shiftY) * k;
    now.tall = (now.tall ?? 1) + ((target.tall ?? 1) - (now.tall ?? 1)) * k;
    now.lift = (now.lift ?? 0.13) + ((target.lift ?? 0.13) - (now.lift ?? 0.13)) * k;
    rig.tick(seconds, revPerSecond);
    placeCamera();
    renderer.render(scene, camera);
  }

  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();

  resize();
  placeCamera();

  return {
    rig,
    canvas,
    setView(view, immediate = false) {
      Object.assign(target, structuredClone(view));
      if (immediate) Object.assign(now, structuredClone(view));
    },
    setLook(look) {
      for (const id of PART_IDS) rig.setGhost(id, look.ghost[id] ?? 0);
      rig.setXray(look.xray);
      rig.setExplode(look.explode);
      rig.setPitGlow(look.pitGlow);
      const amount = look.highlight ? 1 : 0;
      if (look.highlight !== highlightId || amount !== highlightAmount) {
        highlightId = look.highlight;
        highlightAmount = amount;
        rig.setHighlight(highlightId, amount);
      }
    },
    frame,
    resize,
    pick(clientX, clientY) {
      const box = canvas.getBoundingClientRect();
      pointer.set(((clientX - box.left) / box.width) * 2 - 1, -((clientY - box.top) / box.height) * 2 + 1);
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObject(rig.root, true);
      for (const hit of hits) {
        const part = hit.object.userData.part as PartId | undefined;
        if (!part) continue;
        const materialOpacity = (hit.object as THREE.Mesh).material as THREE.Material;
        if (materialOpacity.opacity < 0.3) continue;
        return part;
      }
      return null;
    },
    project(point) {
      const projected = point.clone().project(camera);
      return {
        x: ((projected.x + 1) / 2) * canvas.clientWidth,
        y: ((1 - projected.y) / 2) * canvas.clientHeight,
        visible: projected.z < 1 && Math.abs(projected.x) < 1.2 && Math.abs(projected.y) < 1.2,
      };
    },
    current() {
      return structuredClone(now);
    },
    snapshot(type = "image/png", quality = 0.92) {
      placeCamera();
      renderer.render(scene, camera);
      return canvas.toDataURL(type, quality);
    },
    dispose() {
      rig.dispose();
      floor.geometry.dispose();
      floorMaterial.dispose();
      blob.geometry.dispose();
      (blob.material as THREE.Material).dispose();
      blobTexture.dispose();
      environment.dispose();
      renderer.dispose();
    },
  };
}
