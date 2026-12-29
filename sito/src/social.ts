import type { Lang } from "./engine/format";
import { fill, t, type Key } from "./engine/i18n";
import { summary } from "./engine/vars";
import { createStage, type StageState } from "./scene/stage";

declare global {
  interface Window {
    __socialReady?: boolean;
    __post?: Record<Lang, string>;
    __socialUrl?: string;
  }
}

const NIGHT = "#0b0c0e";
const siteUrl = String(import.meta.env.VITE_SITE_URL ?? "").replace(/\/$/, "");
const shortUrl = siteUrl.replace(/^https?:\/\//, "");

/** Chrome bearing as in the opening of the film, for the link preview. */
const HERO: Partial<StageState> = {
  camPos: [-6, 9, 150],
  camTarget: [0, 1, 0],
  fov: 30,
  yaw: -0.62,
  xray: 0,
  reflect: 1,
  grid: 0,
  bg: NIGHT,
  env: 0.62,
  key: 1,
  rim: 0,
  pit: 4.9,
  cageAngle: 0.12,
  shaftAngle: 0.4,
};

/** X-ray bearing with the glowing pit, as in "The spall", for the LinkedIn post. */
const XRAY: Partial<StageState> = {
  camPos: [28.6, 29.8, 120.9],
  camTarget: [0, -1, 0],
  fov: 30,
  yaw: -0.34,
  xray: 1,
  reflect: 0,
  grid: 1,
  bg: NIGHT,
  env: 0.5,
  key: 0.9,
  rim: 1,
  pit: 6.2,
  cageAngle: 0.2,
  shaftAngle: 0.4,
};

interface Render {
  png: string;
  pit: { x: number; y: number };
}

/** Renders the bearing once on a hidden canvas of the given CSS size and returns a PNG. */
function render(width: number, height: number, state: Partial<StageState>): Render {
  const canvas = document.createElement("canvas");
  Object.assign(canvas.style, {
    position: "fixed",
    left: "-20000px",
    top: "0",
    width: `${width}px`,
    height: `${height}px`,
  });
  document.body.append(canvas);
  const stage = createStage(canvas, "high", state);
  stage.resize();
  const png = stage.snapshot("image/png");
  const pit = stage.project(stage.bearing.root.worldToLocal(stage.spallWorld().clone()));
  stage.dispose();
  canvas.remove();
  return { png, pit };
}

function fillCard(card: HTMLElement) {
  const lang = card.dataset.lang as Lang;
  const extra = {
    alarmsRatio: `${summary.exam.alarms[0]}/${summary.exam.alarms[1]}`,
    url: siteUrl,
  };
  card.querySelectorAll<HTMLElement>("[data-k]").forEach((element) => {
    element.textContent = t(element.dataset.k as Key, extra, lang);
  });
  card.querySelectorAll<HTMLElement>("[data-v]").forEach((element) => {
    element.textContent = fill(`{${element.dataset.v}}`, lang, extra);
  });
  card.querySelectorAll<HTMLElement>("[data-url]").forEach((element) => {
    element.textContent = shortUrl;
  });
}

function place(card: HTMLElement, picture: Render, box: { left: number; top: number; width: number; height: number }) {
  const image = card.querySelector<HTMLImageElement>(".card__render")!;
  Object.assign(image.style, {
    left: `${box.left}px`,
    top: `${box.top}px`,
    width: `${box.width}px`,
    height: `${box.height}px`,
  });
  image.src = picture.png;
  const tag = card.querySelector<HTMLElement>(".card__tag");
  if (tag) tag.style.transform = `translate(${Math.round(box.left + picture.pit.x + 26)}px, ${Math.round(box.top + picture.pit.y - 18)}px)`;
  return image.decode();
}

async function main() {
  const cards = [...document.querySelectorAll<HTMLElement>(".card")];
  cards.forEach(fillCard);
  await document.fonts.ready;

  const ogBox = { left: 420, top: 0, width: 780, height: 630 };
  const postBox = { left: 0, top: 340, width: 1080, height: 700 };
  const hero = render(ogBox.width, ogBox.height, HERO);
  const xray = render(postBox.width, postBox.height, XRAY);

  await place(document.getElementById("card-og")!, hero, ogBox);
  await place(document.getElementById("card-en")!, xray, postBox);
  await place(document.getElementById("card-it")!, xray, postBox);

  window.__post = {
    en: t("post.body", { url: siteUrl }, "en"),
    it: t("post.body", { url: siteUrl }, "it"),
  };
  window.__socialUrl = siteUrl;
  window.__socialReady = true;
}

main().catch((error) => {
  console.error(error);
  window.__socialReady = true;
});
