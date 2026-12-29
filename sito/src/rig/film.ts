import { asset } from "../engine/data";
import { onLangChange, t, type Key } from "../engine/i18n";
import { clamp, easeInOut, lerp, smoothstep } from "../engine/math";
import { HOLD } from "../film/chapters";
import { OVERVIEW, PART_FOCUS, RIG_CHAPTERS } from "./chapters";
import { PART_IDS, type PartId } from "./model";
import { createRigStage, NO_LOOK, type RigLook, type RigStage, type RigView } from "./stage";

const STUDIO = "#dcdbd5";
/** With no part chosen, how the explorer overview follows the rig as it opens (mm, and extra distance). */
const OPEN_OVERVIEW_SHIFT = { x: 230, y: 0, z: -40 };
const OPEN_OVERVIEW_ZOOM = 0.45;

function shortAngle(from: number, to: number) {
  return Math.atan2(Math.sin(to - from), Math.cos(to - from));
}

function blendView(a: RigView, b: RigView, t: number): RigView {
  return {
    focus: [lerp(a.focus[0], b.focus[0], t), lerp(a.focus[1], b.focus[1], t), lerp(a.focus[2], b.focus[2], t)],
    yaw: a.yaw + shortAngle(a.yaw, b.yaw) * t,
    pitch: lerp(a.pitch, b.pitch, t),
    dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), t)),
    fov: lerp(a.fov, b.fov, t),
    shiftX: lerp(a.shiftX, b.shiftX, t),
    shiftY: lerp(a.shiftY, b.shiftY, t),
    tall: lerp(a.tall ?? 1, b.tall ?? 1, t),
  };
}

function fullLook(look: Partial<RigLook>): RigLook {
  return { ...NO_LOOK, ...look, ghost: { ...(look.ghost ?? {}) } };
}

function blendLook(a: RigLook, b: RigLook, t: number): RigLook {
  const ghost: Partial<Record<PartId, number>> = {};
  for (const id of PART_IDS) ghost[id] = lerp(a.ghost[id] ?? 0, b.ghost[id] ?? 0, t);
  return {
    ghost,
    xray: lerp(a.xray, b.xray, t),
    explode: lerp(a.explode, b.explode, t),
    pitGlow: lerp(a.pitGlow, b.pitGlow, t),
    highlight: t < 0.5 ? a.highlight : b.highlight,
  };
}

export async function startRigFilm(root: HTMLElement, nav: HTMLElement | null) {
  const stageEl = root.querySelector<HTMLElement>(".film__stage")!;
  const canvas = root.querySelector<HTMLCanvasElement>(".film__canvas")!;
  const captions = [...root.querySelectorAll<HTMLElement>(".caption")];
  const tagLayer = root.querySelector<HTMLElement>(".rig-tags")!;
  const track = root.querySelector<HTMLOListElement>(".chapters__track")!;
  const playButtons = [...document.querySelectorAll<HTMLButtonElement>("[data-action='watch']")];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const small = matchMedia("(max-width: 860px)").matches || matchMedia("(pointer: coarse)").matches;
  const count = RIG_CHAPTERS.length;
  const looks = RIG_CHAPTERS.map((chapter) => fullLook(chapter.look));
  root.style.setProperty("--chapters", String(count));
  stageEl.style.setProperty("--stage-bg", STUDIO);
  stageEl.dataset.tone = "light";

  // Chapter bar
  const items = RIG_CHAPTERS.map((chapter, index) => {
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
    return { item, line, label, button, chapter };
  });
  const writeLabels = () => {
    items.forEach(({ label, button, chapter }, index) => {
      label.textContent = t(chapter.label);
      button.setAttribute("aria-label", t("film.chapter", { n: String(index + 1), title: t(chapter.label) }));
    });
  };
  writeLabels();
  onLangChange(writeLabels);

  // Labels that follow the parts
  const tags = RIG_CHAPTERS.flatMap((chapter, index) =>
    chapter.tags.map((tag) => {
      const element = document.createElement("div");
      element.className = "rig-tag";
      element.dataset.chapter = String(index);
      element.dataset.side = tag.side ?? "right";
      const dot = document.createElement("span");
      dot.className = "rig-tag__dot";
      const text = document.createElement("span");
      text.className = "rig-tag__label";
      text.dataset.i18n = tag.label;
      text.textContent = t(tag.label as Key);
      element.append(dot, text);
      tagLayer.append(element);
      return { element, chapter: index, point: tag.point, left: tag.side === "left" };
    }),
  );

  // 3D
  let stage: RigStage | null = null;
  try {
    stage = createRigStage(canvas, small ? "low" : "high", RIG_CHAPTERS[0].view);
    stage.setLook(looks[0]);
  } catch (error) {
    console.warn("3D not available", error);
    const fallback = root.querySelector<HTMLElement>(".film__fallback");
    fallback?.style.setProperty("--fallback-image", `url("${asset("img/rig.webp")}")`);
    fallback?.removeAttribute("hidden");
    canvas.hidden = true;
    tagLayer.hidden = true;
    stageEl.dataset.ready = "";
    // Without 3D there is nothing to explore: the table keeps its names, the other buttons go
    document.querySelectorAll<HTMLButtonElement>("[data-action='explore']").forEach((button) => {
      if (button.classList.contains("twin__part")) button.disabled = true;
      else button.hidden = true;
    });
  }

  // Scroll geometry
  let top = 0;
  let span = 1;
  const measure = () => {
    top = root.getBoundingClientRect().top + scrollY;
    span = Math.max(1, root.offsetHeight - innerHeight);
    stage?.resize();
  };
  addEventListener("resize", measure);
  const progressNow = () => clamp((scrollY - top) / span) * count;

  function goTo(chapterPosition: number) {
    stopPlaying();
    scrollTo({ top: top + (chapterPosition / count) * span, behavior: reduced ? "auto" : "smooth" });
  }

  // Autoplay, one chapter every 7.5 seconds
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

  let visible = true;
  new IntersectionObserver(([entry]) => (visible = entry.isIntersecting)).observe(root);

  // The explorer drives the same stage when it is open
  let mode: "film" | "explore" = "film";
  const explorer = stage ? startExplorer(stage, canvas, {
    open: () => {
      mode = "explore";
      stopPlaying();
    },
    close: () => {
      mode = "film";
      measure();
    },
  }) : null;
  document.querySelectorAll<HTMLButtonElement>("[data-action='explore']").forEach((button) =>
    button.addEventListener("click", () => explorer?.open(button.dataset.part as PartId | undefined)),
  );

  measure();
  let last = performance.now();
  let seconds = 0;
  let firstFrame = true;

  function tick(now: number) {
    const dt = Math.min(0.06, (now - last) / 1000);
    last = now;
    if (playing) {
      const target = Math.min(top + span, scrollY + (span / count / 7.5) * dt);
      scrollTo(0, target);
      if (target >= top + span - 1) setPlaying(false);
    }
    const p = progressNow();
    const index = Math.min(count - 1, Math.floor(p));
    const local = p - index;
    const next = Math.min(count - 1, index + 1);
    const blend = easeInOut(smoothstep(HOLD, 1, local));
    const current = RIG_CHAPTERS[index];
    const upcoming = RIG_CHAPTERS[next];
    const spin = reduced ? 0 : mode === "explore" ? 0.3 : lerp(current.spin, upcoming.spin, blend);

    if (stage) {
      if (mode === "film") {
        const view = blendView(current.view, upcoming.view, blend);
        // A slow breath of the camera, so the rig never looks frozen
        if (!reduced) view.yaw += 0.035 * Math.sin(now / 4200);
        stage.setView(view, firstFrame);
        stage.setLook(blendLook(looks[index], looks[next], blend));
      } else {
        explorer?.update(dt);
      }
      seconds += dt * (reduced ? 0 : 1);
      if (visible || mode === "explore" || firstFrame) stage.frame(dt, seconds, spin);
      if (firstFrame) {
        firstFrame = false;
        stageEl.dataset.ready = "";
      }
    }

    if (nav && "inFilm" in nav.dataset) nav.dataset.tone = "light";
    stageEl.dataset.chapter = String(index);

    captions.forEach((caption) => {
      const at = Number(caption.dataset.chapter);
      let amount = 0;
      if (at === index) {
        amount = at === 0 ? 1 - smoothstep(0.55, 0.74, local) : smoothstep(0.02, 0.12, local) * (1 - smoothstep(0.72, 0.86, local));
      }
      caption.style.setProperty("--in", amount.toFixed(3));
      caption.toggleAttribute("data-active", amount > 0.01);
    });

    for (const tag of tags) {
      const amount = tag.chapter === index && mode === "film" ? smoothstep(0.1, 0.22, local) * (1 - smoothstep(0.66, 0.8, local)) : 0;
      tag.element.style.setProperty("--in", amount.toFixed(3));
      if (amount > 0.01 && stage) {
        const spot = stage.project(stage.rig.points[tag.point]);
        tag.element.style.transform = `translate(${Math.round(spot.x)}px, ${Math.round(spot.y)}px)${tag.left ? " translateX(-100%)" : ""}`;
        tag.element.hidden = !spot.visible;
      }
    }

    items.forEach(({ item, line }, at) => {
      line.style.setProperty("--fill", clamp(p - at).toFixed(3));
      item.toggleAttribute("data-current", at === index);
    });
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  return { progress: progressNow, stage };
}

// ---------------------------------------------------------------------------------------------
// Explorer: the same rig, free to turn, open and click

interface ExplorerHooks {
  open(): void;
  close(): void;
}

/** Parts that hide others: chosen, they make the covering parts see-through. */
const REVEAL: Partial<Record<PartId, Partial<Record<PartId, number>>>> = {
  bearing: { housing: 0.92, accel: 0.75, loadcell: 0.35 },
  shaft: { supports: 0.8, housing: 0.8, coupling: 0.5, tacho: 0.5 },
  encoder: { supports: 0.6 },
  housing: { accel: 0.4 },
};

function startExplorer(stage: RigStage, canvas: HTMLCanvasElement, hooks: ExplorerHooks) {
  const panel = document.getElementById("explorer")!;
  const holder = panel.querySelector<HTMLElement>(".explorer__stage")!;
  const list = panel.querySelector<HTMLOListElement>(".explorer__list")!;
  const markers = panel.querySelector<HTMLElement>(".explorer__markers")!;
  const card = panel.querySelector<HTMLElement>(".explorer__card")!;
  const xrayButton = panel.querySelector<HTMLButtonElement>("[data-xray]")!;
  const explodeInput = panel.querySelector<HTMLInputElement>("[data-explode]")!;
  const closeButton = panel.querySelector<HTMLButtonElement>("[data-close]")!;
  const home = canvas.parentElement!;
  const homeNext = canvas.nextSibling;
  let opener: HTMLElement | null = null;

  let selected: PartId | null = null;
  let hovered: PartId | null = null;
  const view: RigView = structuredClone(OVERVIEW);
  let focusBase: [number, number, number] = [...OVERVIEW.focus];
  // What the user asked for, and what is drawn: the drawing follows smoothly
  const wanted = { xray: 0, explode: 0 };
  const shown = { xray: 0, explode: 0, ghost: {} as Partial<Record<PartId, number>> };

  // Part list and numbered markers
  const entries = PART_IDS.map((id, index) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "explorer__part";
    button.dataset.part = id;
    button.setAttribute("aria-pressed", "false");
    const number = document.createElement("span");
    number.className = "explorer__num";
    number.textContent = String(index + 1).padStart(2, "0");
    const name = document.createElement("span");
    name.dataset.i18n = `rig.part.${id}.name`;
    name.textContent = t(`rig.part.${id}.name` as Key);
    button.append(number, name);
    button.addEventListener("click", () => select(id));
    button.addEventListener("mouseenter", () => (hovered = id));
    button.addEventListener("mouseleave", () => (hovered = null));
    item.append(button);
    list.append(item);

    const marker = document.createElement("button");
    marker.type = "button";
    marker.className = "explorer__marker";
    marker.textContent = String(index + 1);
    marker.setAttribute("aria-label", t(`rig.part.${id}.name` as Key));
    marker.addEventListener("click", () => select(id));
    marker.addEventListener("mouseenter", () => (hovered = id));
    marker.addEventListener("mouseleave", () => (hovered = null));
    markers.append(marker);
    return { id, button, marker };
  });

  function writeCard() {
    const number = card.querySelector<HTMLElement>(".explorer__number")!;
    const name = card.querySelector<HTMLElement>(".explorer__name")!;
    const rows = [...card.querySelectorAll<HTMLElement>(".explorer__row")];
    if (!selected) {
      card.dataset.empty = "";
      number.textContent = "";
      name.textContent = t("rig.ex.pick");
      rows.forEach((row) => (row.hidden = true));
      return;
    }
    delete card.dataset.empty;
    number.textContent = String(PART_IDS.indexOf(selected) + 1).padStart(2, "0");
    name.textContent = t(`rig.part.${selected}.name` as Key);
    for (const field of ["spec", "use", "data"] as const) {
      const value = t(`rig.part.${selected}.${field}` as Key);
      const element = card.querySelector<HTMLElement>(`[data-field="${field}"]`)!;
      element.textContent = value;
      element.closest<HTMLElement>(".explorer__row")!.hidden = value === "—";
    }
  }

  function select(id: PartId | null) {
    selected = id;
    entries.forEach((entry) => {
      entry.button.setAttribute("aria-pressed", String(entry.id === id));
      entry.marker.toggleAttribute("data-active", entry.id === id);
    });
    if (id) {
      const target = PART_FOCUS[id];
      focusBase = [...target.focus];
      view.dist = target.dist;
      view.yaw = target.yaw;
      view.pitch = target.pitch;
      // Close views need no extra distance on a phone; the whole base does.
      // On a phone the card covers the bottom: the part goes higher.
      view.tall = id === "base" ? 1.4 : 1;
      view.lift = 0.22;
      entries.find((entry) => entry.id === id)?.button.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
    } else {
      focusBase = [...OVERVIEW.focus];
      view.lift = 0.06;
    }
    writeCard();
  }

  function setXray(on: boolean) {
    wanted.xray = on ? 1 : 0;
    xrayButton.setAttribute("aria-pressed", String(on));
  }

  function reset() {
    Object.assign(view, structuredClone(OVERVIEW), { lift: 0.06 });
    setXray(false);
    wanted.explode = 0;
    explodeInput.value = "0";
    select(null);
  }

  xrayButton.addEventListener("click", () => setXray(wanted.xray < 0.5));
  explodeInput.addEventListener("input", () => (wanted.explode = Number(explodeInput.value) / 100));
  panel.querySelector<HTMLButtonElement>("[data-reset]")!.addEventListener("click", reset);
  closeButton.addEventListener("click", () => close());
  panel.addEventListener("keydown", (event) => {
    const typing = (event.target as Element).matches("input[type='range']");
    if (event.key === "Escape") {
      event.preventDefault();
      close();
    } else if (event.key === "Tab") {
      // Keep the keyboard inside the dialog
      const focusable = [...panel.querySelectorAll<HTMLElement>("button:not([hidden]), input")].filter((element) => element.offsetParent !== null);
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    } else if (!typing && event.key === "ArrowLeft") view.yaw -= 0.12;
    else if (!typing && event.key === "ArrowRight") view.yaw += 0.12;
    else if (!typing && event.key === "ArrowUp") view.pitch = clamp(view.pitch + 0.08, -0.05, 1.25);
    else if (!typing && event.key === "ArrowDown") view.pitch = clamp(view.pitch - 0.08, -0.05, 1.25);
    else if (event.key === "+" || event.key === "=") view.dist = clamp(view.dist / 1.15, 220, 4200);
    else if (event.key === "-") view.dist = clamp(view.dist * 1.15, 220, 4200);
  });

  // One finger or the mouse turns, two fingers zoom, a tap or a click picks a part
  const pointers = new Map<number, { x: number; y: number }>();
  let drag: { x: number; y: number; yaw: number; pitch: number; moved: boolean } | null = null;
  let pinch: { gap: number; dist: number } | null = null;
  const gap = () => {
    const [a, b] = [...pointers.values()];
    return Math.hypot(a.x - b.x, a.y - b.y) || 1;
  };
  holder.addEventListener("pointerdown", (event) => {
    if ((event.target as Element).closest(".explorer__marker")) return;
    holder.setPointerCapture(event.pointerId);
    pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointers.size === 2) {
      pinch = { gap: gap(), dist: view.dist };
      drag = null;
    } else if (pointers.size === 1) {
      drag = { x: event.clientX, y: event.clientY, yaw: view.yaw, pitch: view.pitch, moved: false };
    }
  });
  holder.addEventListener("pointermove", (event) => {
    if (pointers.has(event.pointerId)) pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pinch && pointers.size === 2) {
      view.dist = clamp(pinch.dist * (pinch.gap / gap()), 220, 4200);
    } else if (drag) {
      const dx = event.clientX - drag.x;
      const dy = event.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 5) drag.moved = true;
      view.yaw = drag.yaw - dx * 0.006;
      view.pitch = clamp(drag.pitch + dy * 0.005, -0.05, 1.25);
    } else if (event.pointerType === "mouse") {
      hovered = stage.pick(event.clientX, event.clientY);
      holder.style.cursor = hovered ? "pointer" : "grab";
    }
  });
  const release = (event: PointerEvent) => {
    if (event.type === "pointerup" && drag && !drag.moved && pointers.size === 1) {
      const part = stage.pick(event.clientX, event.clientY);
      if (part) select(part);
    }
    pointers.delete(event.pointerId);
    if (pointers.size < 2) pinch = null;
    drag = null;
  };
  holder.addEventListener("pointerup", release);
  holder.addEventListener("pointercancel", release);
  holder.addEventListener("pointerleave", () => {
    if (!drag) hovered = null;
  });
  holder.addEventListener("wheel", (event) => {
    event.preventDefault();
    view.dist = clamp(view.dist * Math.exp(event.deltaY * 0.0012), 220, 4200);
  }, { passive: false });

  function open(part?: PartId) {
    if (!panel.hidden) return;
    opener = document.activeElement as HTMLElement | null;
    panel.hidden = false;
    document.documentElement.classList.add("is-exploring");
    holder.prepend(canvas);
    hooks.open();
    reset();
    if (part && PART_IDS.includes(part)) select(part);
    // Start from where the film is, then fly to the overview or to the chosen part
    Object.assign(shown, { xray: 0, explode: 0, ghost: {} });
    requestAnimationFrame(() => stage.resize());
    closeButton.focus();
  }

  function close() {
    if (panel.hidden) return;
    panel.hidden = true;
    document.documentElement.classList.remove("is-exploring");
    home.insertBefore(canvas, homeNext);
    hovered = null;
    hooks.close();
    requestAnimationFrame(() => stage.resize());
    opener?.focus();
  }

  onLangChange(() => {
    writeCard();
    entries.forEach(({ id, marker }) => marker.setAttribute("aria-label", t(`rig.part.${id}.name` as Key)));
  });
  writeCard();

  return {
    open,
    close,
    update(dt: number) {
      const k = 1 - Math.exp(-dt * 7);
      shown.xray += (wanted.xray - shown.xray) * k;
      shown.explode += (wanted.explode - shown.explode) * k;
      const reveal = (selected && REVEAL[selected]) || {};
      for (const id of PART_IDS) {
        const goal = reveal[id] ?? 0;
        shown.ghost[id] = (shown.ghost[id] ?? 0) + (goal - (shown.ghost[id] ?? 0)) * k;
      }
      // The chosen part keeps the camera on it, also when the rig opens up;
      // with no part chosen, the overview follows the opened rig, which grows towards the test end
      const offset = selected ? stage.rig.parts[selected].explode : OPEN_OVERVIEW_SHIFT;
      view.focus = [
        focusBase[0] + offset.x * shown.explode,
        focusBase[1] + offset.y * shown.explode,
        focusBase[2] + offset.z * shown.explode,
      ];
      stage.setView(selected ? view : { ...view, dist: view.dist * (1 + OPEN_OVERVIEW_ZOOM * shown.explode) });
      stage.setLook({
        ghost: shown.ghost,
        xray: shown.xray,
        explode: shown.explode,
        pitGlow: selected === "bearing" ? 1 : 0,
        highlight: hovered ?? selected,
      });
      for (const entry of entries) {
        const part = stage.rig.parts[entry.id];
        const anchor = part.anchor.clone().addScaledVector(part.explode, shown.explode);
        const spot = stage.project(anchor);
        entry.marker.hidden = !spot.visible;
        entry.marker.style.transform = `translate(${Math.round(spot.x)}px, ${Math.round(spot.y)}px)`;
        entry.marker.toggleAttribute("data-dim", Boolean(selected) && entry.id !== selected);
      }
    },
  };
}
