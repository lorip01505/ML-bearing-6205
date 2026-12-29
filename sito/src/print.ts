import { load } from "./engine/data";
import { apply, initialLang, setLang } from "./engine/i18n";
import { rhythm, twoNumbers } from "./film/overlays";
import { OVERVIEW } from "./rig/chapters";
import { createRigStage, NO_LOOK } from "./rig/stage";
import { createStage } from "./scene/stage";
import { startSections } from "./sections/sections";

declare global {
  interface Window {
    __printReady?: boolean;
    __bearingPng?: string;
    __rigWebp?: string;
  }
}

/** Render of the bearing on a transparent background, for the cover and the no-3D fallback. */
function renderBearing(width: number, height: number) {
  const canvas = document.createElement("canvas");
  canvas.style.position = "fixed";
  canvas.style.left = "-20000px";
  canvas.style.top = "0";
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  document.body.append(canvas);
  const stage = createStage(canvas, "high", {
    camPos: [-30, 24, 150],
    camTarget: [0, -1, 0],
    fov: 28,
    yaw: -0.72,
    reflect: 0,
    floor: 0,
    env: 0.95,
    exposure: 1.04,
    pit: 4.9,
    cageAngle: 0.12,
    shaftAngle: 0.4,
  });
  stage.resize();
  const png = stage.snapshot("image/png");
  stage.dispose();
  canvas.remove();
  return png;
}

/** Render of the test rig on a transparent background, for the PDF, the story teaser and the no-3D fallback. */
function renderRig(width: number, height: number) {
  const canvas = document.createElement("canvas");
  canvas.style.position = "fixed";
  canvas.style.left = "-20000px";
  canvas.style.top = "0";
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  // The page is narrower than the picture: no max-width, or the render is squeezed
  canvas.style.maxWidth = "none";
  document.body.append(canvas);
  const stage = createRigStage(canvas, "high", { ...OVERVIEW, dist: 2000, shiftX: 0, shiftY: 0.03, tall: 1 });
  stage.setLook(NO_LOOK);
  stage.resize();
  stage.frame(1, 0.3, 0.4);
  const webp = stage.snapshot("image/webp", 0.9);
  stage.dispose();
  canvas.remove();
  return webp;
}

async function main() {
  setLang(initialLang(), false);
  apply();
  const siteUrl = document.getElementById("site-url");
  if (siteUrl) siteUrl.textContent = String(import.meta.env.VITE_SITE_URL ?? "").replace(/^https?:\/\//, "");
  const repoUrl = document.getElementById("repo-url");
  if (repoUrl) repoUrl.textContent = String(import.meta.env.VITE_REPO_URL ?? "").replace(/^https?:\/\//, "");
  await document.fonts.ready;
  const png = renderBearing(1600, 1150);
  window.__bearingPng = png;
  (document.getElementById("cover-render") as HTMLImageElement).src = png;
  const rig = renderRig(1600, 900);
  window.__rigWebp = rig;
  (document.getElementById("rig-render") as HTMLImageElement).src = rig;
  await startSections();
  const film = await load("film");
  const rhythmChart = rhythm(document.getElementById("print-rhythm") as unknown as SVGSVGElement, film);
  rhythmChart.update(0.84);
  const twoChart = twoNumbers(document.getElementById("print-two") as unknown as SVGSVGElement, film);
  twoChart.update(0.8);
  await new Promise((resolve) => setTimeout(resolve, 400));
  rhythmChart.update(0.84);
  twoChart.update(0.8);
  window.__printReady = true;
}

main().catch((error) => {
  console.error(error);
  window.__printReady = true;
});
