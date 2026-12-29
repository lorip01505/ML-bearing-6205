import { onLangChange, t } from "../engine/i18n";
import { asset, load } from "../engine/data";
import { clamp, easeInOut, lerp, smoothstep } from "../engine/math";
import { DIP_MAGNIFY, summary } from "../engine/vars";
import { GEOMETRY } from "../scene/bearing";
import { createStage, DEFAULT_STATE, type Stage, type StageState } from "../scene/stage";
import { CHAPTERS, HOLD, mixHex } from "./chapters";
import { cloud, dipStrip, lives, physicsStrip, rhythm, twoNumbers, type Overlay } from "./overlays";

const TWO_PI = Math.PI * 2;
const BALL_PITCH = TWO_PI / GEOMETRY.balls;
const EXAMPLE_PIT = summary.examples.twoNumbers.trueL;

function wrapBall(angle: number) {
  return angle - BALL_PITCH * Math.round(angle / BALL_PITCH);
}

function blendStage(a: Partial<StageState>, b: Partial<StageState>, t: number): Partial<StageState> {
  const out: Record<string, unknown> = {};
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]) as Set<keyof StageState>;
  for (const key of keys) {
    const va = a[key] ?? DEFAULT_STATE[key];
    const vb = b[key] ?? DEFAULT_STATE[key];
    if (typeof va === "number" && typeof vb === "number") out[key] = lerp(va, vb, t);
    else if (Array.isArray(va) && Array.isArray(vb)) out[key] = va.map((value, index) => lerp(value, vb[index] as number, t));
    else if (typeof va === "string" && typeof vb === "string" && va.startsWith("#")) out[key] = mixHex(va, vb, t);
    else out[key] = t < 0.5 ? va : vb;
  }
  return out as Partial<StageState>;
}

export interface FilmHandle {
  progress(): number;
  stage: Stage | null;
}

export async function startFilm(root: HTMLElement, nav: HTMLElement | null): Promise<FilmHandle> {
  const stageEl = root.querySelector<HTMLElement>(".film__stage")!;
  const canvas = root.querySelector<HTMLCanvasElement>(".film__canvas")!;
  const captions = [...root.querySelectorAll<HTMLElement>(".caption")];
  const figures = [...root.querySelectorAll<HTMLElement>(".film__chart")];
  const tag = root.querySelector<HTMLElement>(".film__tag");
  const track = root.querySelector<HTMLOListElement>(".chapters__track")!;
  const playButtons = [...document.querySelectorAll<HTMLButtonElement>("[data-action='watch']")];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const small = matchMedia("(max-width: 860px)").matches || matchMedia("(pointer: coarse)").matches;
  const count = CHAPTERS.length;
  root.style.setProperty("--chapters", String(count));

  // Chapter bar
  const items = CHAPTERS.map((chapter, index) => {
    const item = document.createElement("li");
    item.className = "chapters__item";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "chapters__button";
    const line = document.createElement("span");
    line.className = "chapters__line";
    button.append(line);
    const label = document.createElement("span");
    label.className = "chapters__label";
    item.append(button, label);
    track.append(item);
    button.addEventListener("click", () => goTo(index + 0.18));
    return { item, button, line, label, chapter };
  });
  const writeLabels = () => {
    items.forEach(({ button, label, chapter }, index) => {
      label.textContent = t(chapter.label);
      button.setAttribute("aria-label", t("film.chapter", { n: String(index + 1), title: t(chapter.label) }));
    });
  };
  writeLabels();
  onLangChange(writeLabels);

  // 3D
  let stage: Stage | null = null;
  try {
    stage = createStage(canvas, small ? "low" : "high", { ...CHAPTERS[0].stage, pit: EXAMPLE_PIT });
  } catch (error) {
    console.warn("3D not available", error);
    const fallback = root.querySelector<HTMLElement>(".film__fallback");
    fallback?.style.setProperty("--fallback-image", `url("${asset("img/bearing.png")}")`);
    fallback?.removeAttribute("hidden");
    canvas.hidden = true;
    stageEl.dataset.ready = "";
  }

  // Charts
  const overlays: (Overlay | null)[] = CHAPTERS.map(() => null);
  const ready = Promise.all([load("film"), load("life")]).then(([film, life]) => {
    CHAPTERS.forEach((chapter, index) => {
      const svg = figures.find((figure) => Number(figure.dataset.chapter) === index)?.querySelector("svg");
      if (!svg || !chapter.chart) return;
      const make = {
        dip: () => dipStrip(svg, film),
        rhythm: () => rhythm(svg, film),
        twoNumbers: () => twoNumbers(svg, film),
        physics: () => physicsStrip(svg, film),
        cloud: () => cloud(svg, film, life),
        lives: () => lives(svg, life),
      }[chapter.chart];
      overlays[index] = make();
    });
    onLangChange(() => overlays.forEach((overlay) => overlay?.redraw()));
  });

  // Scroll geometry
  let top = 0;
  let span = 1;
  const measure = () => {
    top = root.getBoundingClientRect().top + scrollY;
    span = Math.max(1, root.offsetHeight - innerHeight);
    stage?.resize();
  };
  measure();
  addEventListener("resize", measure);
  const progressNow = () => clamp((scrollY - top) / span) * count;

  function goTo(chapterPosition: number) {
    stopPlaying();
    scrollTo({ top: top + (chapterPosition / count) * span, behavior: reduced ? "auto" : "smooth" });
  }

  // Autoplay: one chapter every 7.5 seconds
  let playing = false;
  const setPlaying = (value: boolean) => {
    playing = value && !reduced;
    playButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(playing));
      const label = button.querySelector("span");
      if (label) label.textContent = playing ? t("film.pause") : t("film.watch");
    });
  };
  function stopPlaying() {
    if (playing) setPlaying(false);
  }
  playButtons.forEach((button) =>
    button.addEventListener("click", () => {
      if (playing) return setPlaying(false);
      if (progressNow() > count - 0.05) scrollTo({ top, behavior: "auto" });
      setPlaying(true);
    }),
  );
  for (const type of ["wheel", "touchstart", "keydown", "mousedown"]) {
    addEventListener(type, (event) => {
      if (event.type === "mousedown" && (event.target as Element).closest("[data-action='watch']")) return;
      stopPlaying();
    }, { passive: true });
  }
  onLangChange(() => setPlaying(playing));

  // Render only while the film is on screen
  let visible = true;
  new IntersectionObserver(([entry]) => (visible = entry.isIntersecting)).observe(root);

  let last = performance.now();
  let shaftAngle = 0;
  let cageTime = 0;
  let firstFrame = true;

  function tick(now: number) {
    const dt = Math.min(0.06, (now - last) / 1000);
    last = now;
    if (playing) {
      const speed = span / count / 7.5;
      const target = Math.min(top + span, scrollY + speed * dt);
      scrollTo(0, target);
      if (target >= top + span - 1) setPlaying(false);
    }
    const p = progressNow();
    const index = Math.min(count - 1, Math.floor(p));
    const local = p - index;
    const next = Math.min(count - 1, index + 1);
    const blend = easeInOut(smoothstep(HOLD, 1, local));
    const current = CHAPTERS[index];
    const upcoming = CHAPTERS[next];
    const state = blendStage(current.stage, upcoming.stage, blend);
    const weight = (id: string) => (current.id === id ? 1 - blend : 0) + (upcoming.id === id && next !== index ? blend : 0);

    // Motion: slow shaft, cage at its real ratio to the shaft
    const spin = reduced ? 0 : lerp(current.spin, upcoming.spin, blend);
    shaftAngle += TWO_PI * spin * dt;
    cageTime += TWO_PI * spin * GEOMETRY.cageRatio * dt;
    let cageAngle = cageTime;

    // "The dip": the ball crosses the pit with the scroll, the housing follows
    const dipOverlay = overlays[CHAPTERS.findIndex((chapter) => chapter.id === "dip")];
    const wDip = weight("dip");
    let housingShift = 0;
    if (dipOverlay?.crossing && wDip > 0) {
      const s = (dipOverlay.crossing() - 0.5) * summary.bearing.ballSpacingMm;
      const wanted = s / GEOMETRY.outerRaceR;
      cageAngle = cageTime + wDip * wrapBall(wanted - cageTime);
      housingShift = wDip * ((dipOverlay.push?.() ?? 0) * DIP_MAGNIFY) / 1000;
    }
    const nearest = (((Math.round(-cageAngle / BALL_PITCH) % GEOMETRY.balls) + GEOMETRY.balls) % GEOMETRY.balls) as number;

    // "Physics": the pit grows with the chart
    const physicsOverlay = overlays[CHAPTERS.findIndex((chapter) => chapter.id === "physics")];
    const wPhysics = weight("physics");
    const pit = physicsOverlay?.pitLength ? lerp(EXAMPLE_PIT, physicsOverlay.pitLength(), wPhysics) : EXAMPLE_PIT;

    // "The rhythm": the rim flashes every time a ball rolls over the pit
    const wRhythm = weight("rhythm");
    const offset = Math.abs(wrapBall(cageAngle)) * GEOMETRY.outerRaceR;
    const flash = Math.exp(-((offset / 1.1) ** 2)) * wRhythm;

    if (stage) {
      stage.set({
        ...state,
        pit,
        shaftAngle,
        cageAngle,
        housingShift,
        shiftedBall: nearest,
        rim: Math.max(state.rim ?? 0, flash * 1.4),
      });
      if (visible || firstFrame) stage.frame(dt);
      if (firstFrame) {
        firstFrame = false;
        stageEl.dataset.ready = "";
      }
    }

    // Page around the 3D
    const tone = blend < 0.5 ? current.tone : upcoming.tone;
    stageEl.dataset.tone = tone;
    stageEl.dataset.chapter = String(index);
    stageEl.style.setProperty("--stage-bg", state.bg ?? "#0b0c0e");
    stageEl.style.setProperty("--veil", String(lerp(current.veil, upcoming.veil, blend)));
    stageEl.style.setProperty("--name", String(1 - smoothstep(0.42, 0.86, p)));
    if (nav && "inFilm" in nav.dataset) nav.dataset.tone = tone === "light" ? "light" : "dark";

    captions.forEach((caption) => {
      const at = Number(caption.dataset.chapter);
      let amount = 0;
      if (at === index) {
        amount = at === 0 ? 1 - smoothstep(0.5, 0.72, local) : smoothstep(0.02, 0.12, local) * (1 - smoothstep(0.72, 0.86, local));
      }
      caption.style.setProperty("--in", amount.toFixed(3));
      caption.toggleAttribute("data-active", amount > 0.01);
    });
    figures.forEach((figure) => {
      const at = Number(figure.dataset.chapter);
      const amount = at === index ? smoothstep(0.03, 0.13, local) * (1 - smoothstep(0.74, 0.88, local)) : 0;
      figure.style.setProperty("--in", amount.toFixed(3));
      figure.toggleAttribute("data-active", amount > 0.01);
    });
    const overlay = overlays[index];
    if (overlay) {
      overlay.update(local);
      const live = overlay.live?.();
      if (live) {
        captions[index]?.querySelectorAll<HTMLElement>("[data-live]").forEach((node) => {
          const value = live[node.dataset.live ?? ""];
          if (value !== undefined && node.textContent !== value) node.textContent = value;
        });
      }
    }

    // Label on the pit, chapter "The spall"
    if (tag && stage) {
      const amount = index === 1 ? smoothstep(0.08, 0.2, local) * (1 - smoothstep(0.66, 0.8, local)) : 0;
      tag.style.setProperty("--in", amount.toFixed(3));
      if (amount > 0.01) {
        const spot = stage.project(stage.bearing.root.worldToLocal(stage.spallWorld().clone()));
        tag.style.transform = `translate(${Math.round(spot.x + 14)}px, ${Math.round(spot.y - 12)}px)`;
      }
    }

    items.forEach(({ item, line }, at) => {
      line.style.setProperty("--fill", clamp(p - at).toFixed(3));
      item.toggleAttribute("data-current", at === index);
    });
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  await ready;
  return { progress: progressNow, stage };
}
