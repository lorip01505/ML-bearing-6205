import { areaPath, axes, dimension, el, frame, linePath, responsive, text } from "../charts/svg";
import { load, asset } from "../engine/data";
import { dateTime, num, thousands } from "../engine/format";
import { lang, onLangChange, t, type Key } from "../engine/i18n";
import { clamp } from "../engine/math";
import { summary } from "../engine/vars";
import { pitWidth } from "../scene/bearing";
import type { Life } from "../engine/types";

const fmt = (value: number, digits: number) => num(value, digits, lang());
const s = summary;

function stats() {
  const box = document.getElementById("results-stats");
  if (!box) return;
  const items: { value: string; unit?: string; label: Key; accent?: boolean }[] = [
    { value: fmt(s.six.mae, 2), unit: "mm", label: "results.stat1", accent: true },
    { value: fmt(s.exam.mae, 3), unit: "mm", label: "results.stat2" },
    { value: `${s.six.alarms[0]}/${s.six.alarms[1]}`, label: "results.stat3" },
    { value: fmt(s.v32.rightRuler.mae, 2), unit: "mm", label: "results.stat4" },
  ];
  box.replaceChildren(
    ...items.map((item) => {
      const node = document.createElement("div");
      node.className = `stat${item.accent ? " stat--accent" : ""}`;
      const value = document.createElement("span");
      value.className = "stat__value";
      value.textContent = item.value;
      if (item.unit) {
        const unit = document.createElement("small");
        unit.textContent = item.unit;
        value.append(unit);
      }
      const label = document.createElement("span");
      label.className = "stat__label";
      label.textContent = t(item.label);
      node.append(value, label);
      return node;
    }),
  );
}

function bands() {
  const box = document.getElementById("results-bands");
  if (!box) return;
  const rows: [Key, Key, number][] = [
    ["results.band1", "results.band1Text", s.six.bands[0].n],
    ["results.band2", "results.band2Text", s.six.bands[1].n],
    ["results.band3", "results.band3Text", s.six.bands[2].n],
  ];
  box.replaceChildren(
    ...rows.map(([range, label]) => {
      const row = document.createElement("div");
      const dt = document.createElement("dt");
      dt.textContent = t(range);
      const dd = document.createElement("dd");
      const [value, ...rest] = t(label).split(" mm");
      const strong = document.createElement("strong");
      strong.textContent = `${value} mm`;
      const span = document.createElement("span");
      span.textContent = rest.join(" mm").replace(/^,\s*/, "");
      dd.append(strong, span);
      row.append(dt, dd);
      return row;
    }),
  );
}

interface Point {
  trueL: number;
  estimate: number;
  margin: number;
  label: string;
}

function tooltip(container: HTMLElement) {
  const tip = document.createElement("div");
  tip.className = "chart-tip";
  tip.hidden = true;
  container.style.position = "relative";
  container.append(tip);
  return {
    show(x: number, y: number, html: string) {
      tip.innerHTML = html;
      tip.hidden = false;
      tip.style.left = `${x}px`;
      tip.style.top = `${y}px`;
    },
    hide() {
      tip.hidden = true;
    },
  };
}

function scatter(life: Life) {
  const root = document.getElementById("results-chart");
  const svg = root?.querySelector("svg");
  if (!root || !svg) return;
  let set6 = true;
  let model: "v4" | "v32" = "v4";
  const tip = tooltip(svg.parentElement as HTMLElement);
  let hit: { x: number; y: number; point: Point }[] = [];

  const data = () => {
    if (set6) {
      return life.verification.map((row) => ({
        trueL: row.trueL,
        estimate: model === "v4" ? row.estimate : row.v32,
        margin: model === "v4" ? row.margin : 0,
        label: `${t("chart.bearing", { n: String(row.bearing) })} · ${thousands(row.revs, lang())}`,
      }));
    }
    return Object.entries(life.bearings).flatMap(([bearing, item]) =>
      item.exam
        .filter((row) => row.role === "voto")
        .map((row) => ({
          trueL: row.trueL,
          estimate: row.estimate,
          margin: row.margin,
          label: `${t("chart.bearing", { n: bearing })} · ${t("exam.speed", { speed: String(row.speed) })}`,
        })),
    );
  };

  const draw = () => {
    const points = data();
    const f = frame(svg, { top: 20, right: 18, bottom: 54, left: 46 }, [0, 10], [0, 10]);
    axes(f, { xTicks: [0, 2, 4, 6, 8, 10], yTicks: [0, 2, 4, 6, 8, 10], xLabel: t("results.axisX"), yLabel: t("results.axisY") });
    el("line", { x1: f.x(0), y1: f.y(0), x2: f.x(10), y2: f.y(10), class: "diag" }, f.plot);
    const alarm = s.rules.alarmMm;
    el("line", { x1: f.x(alarm), x2: f.x(alarm), y1: f.y(0), y2: f.y(10), class: "threshold", opacity: 0.45 }, f.plot);
    el("line", { x1: f.x(0), x2: f.x(10), y1: f.y(alarm), y2: f.y(alarm), class: "threshold", opacity: 0.45 }, f.plot);
    text(f.plot, f.x(10), f.y(alarm) - 6, t("chart.alarm"), { class: "threshold-label", "text-anchor": "end" });
    hit = [];
    for (const point of points) {
      const x = f.x(point.trueL);
      const y = f.y(clamp(point.estimate, 0, 10));
      if (model === "v4") {
        el("line", { x1: x, x2: x, y1: f.y(clamp(point.estimate - point.margin, 0, 10)), y2: f.y(clamp(point.estimate + point.margin, 0, 10)), class: "bar-error" }, f.plot);
        el("circle", { cx: x, cy: y, r: 4.6, class: "dot-main" }, f.plot);
      } else {
        el("path", { d: `M${x - 4},${y - 4}l8,8M${x - 4},${y + 4}l8,-8`, class: "cross" }, f.plot);
      }
      hit.push({ x, y, point });
    }
    const target = el("rect", { x: f.inner.left, y: f.inner.top, width: f.inner.width, height: f.inner.height, class: "hover-target" }, f.svg);
    target.addEventListener("pointermove", (event) => {
      const box = svg.getBoundingClientRect();
      const px = event.clientX - box.left;
      const py = event.clientY - box.top;
      let best = hit[0];
      let distance = Infinity;
      for (const candidate of hit) {
        const d = (candidate.x - px) ** 2 + (candidate.y - py) ** 2;
        if (d < distance) {
          distance = d;
          best = candidate;
        }
      }
      if (!best || distance > 900) return tip.hide();
      const p = best.point;
      const estimate = model === "v4" ? `${fmt(p.estimate, 2)} ± ${fmt(p.margin, 2)} mm` : `${fmt(p.estimate, 2)} mm`;
      tip.show(best.x, best.y, `<strong>${p.label}</strong><br>${t("chart.microscope")} ${fmt(p.trueL, 2)} mm<br>${t("chart.estimate")} ${estimate}`);
    });
    target.addEventListener("pointerleave", () => tip.hide());
  };

  const buttons = [...root.querySelectorAll<HTMLButtonElement>("[data-set], [data-model]")];
  const sync = () => {
    buttons.forEach((button) => {
      if (button.dataset.set) button.setAttribute("aria-pressed", String((button.dataset.set === "six") === set6));
      if (button.dataset.model) {
        button.setAttribute("aria-pressed", String(button.dataset.model === model));
        button.disabled = !set6 && button.dataset.model === "v32";
      }
    });
  };
  buttons.forEach((button) =>
    button.addEventListener("click", () => {
      if (button.dataset.set) {
        set6 = button.dataset.set === "six";
        if (!set6) model = "v4";
      }
      if (button.dataset.model) model = button.dataset.model as "v4" | "v32";
      sync();
      draw();
    }),
  );
  sync();
  const chart = responsive(svg, draw);
  onLangChange(() => chart.redraw());
}

function livesGrid(life: Life) {
  const grid = document.getElementById("lives-grid");
  if (!grid) return;
  const cards = Object.entries(life.bearings).map(([key, bearing]) => {
    const card = document.createElement("article");
    card.className = "life";
    const title = document.createElement("h3");
    title.className = "wide";
    const meta = document.createElement("p");
    meta.className = "life__meta";
    const box = document.createElement("div");
    box.className = "chart chart-box";
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    box.append(svg);
    card.append(title, meta, box);
    const writeText = () => {
      title.textContent = t("chart.bearing", { n: key });
      const delay = bearing.alarm.delay;
      const alarmKey: Key = delay < 0 ? "lives.early" : "lives.late";
      meta.innerHTML = "";
      const load = document.createElement("span");
      load.textContent = t("lives.load", { load: fmt(bearing.loadKN, bearing.loadKN % 1 ? 1 : 0) });
      const alarm = document.createElement("strong");
      alarm.textContent = t(alarmKey, { abs: thousands(Math.abs(delay), lang()) });
      meta.append(load, alarm);
    };
    const draw = () => {
      const last = bearing.six[bearing.six.length - 1][0] / 1000;
      const f = frame(svg, { top: 14, right: 10, bottom: 40, left: 34 }, [0, last], [0, 10]);
      axes(f, { yTicks: [0, 2, 4, 6, 8, 10], xLabel: t("chart.krev"), xFormat: (value) => thousands(value, lang()) });
      const upper = bearing.six.map((r) => [f.x(r[0] / 1000), f.y(clamp(r[1] + r[2], 0, 10))] as [number, number]);
      const lower = bearing.six.map((r) => [f.x(r[0] / 1000), f.y(clamp(r[1] - r[2], 0, 10))] as [number, number]);
      el("path", { d: areaPath(upper, lower), class: "band" }, f.plot);
      el("line", { x1: f.inner.left, x2: f.inner.left + f.inner.width, y1: f.y(s.rules.alarmMm), y2: f.y(s.rules.alarmMm), class: "threshold" }, f.plot);
      el("path", { d: linePath(bearing.six.map((r) => [f.x(r[0] / 1000), f.y(clamp(r[6], 0, 10))] as [number, number])), class: "line-main" }, f.plot);
      const raised = f.x(bearing.alarm.raised / 1000);
      el("line", { x1: raised, x2: raised, y1: f.y(s.rules.alarmMm) - 22, y2: f.y(s.rules.alarmMm) + 22, class: "playhead" }, f.plot);
      for (const [rev, L] of bearing.microscope) {
        if (rev === 0) continue;
        el("circle", { cx: f.x(rev / 1000), cy: f.y(L), r: 4, class: "dot-micro" }, f.plot);
      }
    };
    writeText();
    const chart = responsive(svg, draw);
    onLangChange(() => {
      writeText();
      chart.redraw();
    });
    return card;
  });
  const legend = document.createElement("p");
  legend.className = "legend";
  const writeLegend = () => {
    legend.innerHTML = `<span><i class="main"></i>${t("chart.estimate")}</span><span><i class="band"></i>${t("chart.margin")}</span><span><i class="dot"></i>${t("chart.microscope")}</span><span><i class="dash"></i>${t("chart.alarm")}</span>`;
  };
  writeLegend();
  onLangChange(writeLegend);
  grid.replaceChildren(...cards);
  grid.after(legend);
}

function examGauge() {
  const svg = document.querySelector<SVGSVGElement>("#exam-gauge svg");
  if (!svg) return;
  const draw = () => {
    const f = frame(svg, { top: 30, right: 24, bottom: 30, left: 24 }, [0.2, 0.3], [0, 1]);
    const y = f.inner.top + f.inner.height * 0.58;
    const pass = s.rules.examPassMm;
    el("rect", { x: f.x(0.2), y: y - 7, width: f.x(pass) - f.x(0.2), height: 14, class: "band-ink" }, f.plot);
    el("line", { x1: f.x(0.2), x2: f.x(0.3), y1: y, y2: y, class: "baseline" }, f.plot);
    for (let step = 0; step <= 10; step++) {
      const value = 0.2 + step / 100;
      const x = f.x(value);
      el("line", { x1: x, x2: x, y1: y + 9, y2: y + 15, class: "tick-mark" }, f.plot);
      if (step % 2 === 0) text(f.plot, x, y + 34, fmt(value, 2), { class: "tick", "text-anchor": "middle" });
    }
    text(f.plot, f.x(0.3), y + 56, "mm", { class: "label", "text-anchor": "end" });
    // Pass line, with its label on the left
    el("line", { x1: f.x(pass), x2: f.x(pass), y1: y - 70, y2: y + 20, class: "threshold" }, f.plot);
    text(f.plot, f.x(pass) - 10, y - 58, t("exam.threshold"), { class: "threshold-label", "text-anchor": "end" });
    // The 6 rev/s check, below the line
    const six = f.x(s.six.mae);
    el("circle", { cx: six, cy: y, r: 6, class: "dot-micro" }, f.plot);
    text(f.plot, six, y - 18, t("results.toggleSix"), { class: "label", "text-anchor": "middle" });
    // The result
    const exam = f.x(s.exam.mae);
    el("circle", { cx: exam, cy: y, r: 11, class: "dot-main" }, f.plot);
    text(f.plot, exam + 18, y - 52, `${fmt(s.exam.mae, 3)} mm`, { class: "bar-value", "font-size": 28 });
    text(f.plot, exam + 18, y - 30, t("exam.notPassed"), { class: "threshold-label" });
  };
  const chart = responsive(svg, draw);
  onLangChange(() => chart.redraw());
}

function examTimeline() {
  const list = document.getElementById("exam-timeline");
  if (!list) return;
  const entries: Record<string, [Key, Key]> = {
    rules: ["exam.rulesTitle", "exam.rulesText"],
    firstOpen: ["exam.firstTitle", "exam.firstText"],
    resume: ["exam.resumeTitle", "exam.resumeText"],
    result: ["exam.resultTitle", "exam.resultText"],
  };
  const write = () => {
    list.replaceChildren(
      ...s.exam.timeline.map((event) => {
        const item = document.createElement("li");
        item.dataset.key = event.key;
        const time = document.createElement("time");
        time.dateTime = event.at;
        time.textContent = dateTime(event.at, lang());
        const title = document.createElement("h3");
        title.textContent = t(entries[event.key][0]);
        const body = document.createElement("p");
        body.textContent = t(entries[event.key][1]);
        item.append(time, title, body);
        return item;
      }),
    );
  };
  write();
  onLangChange(write);
}

function speedBars() {
  const svg = document.querySelector<SVGSVGElement>("#exam-speeds svg");
  if (!svg) return;
  const draw = () => {
    const speeds = Object.entries(s.exam.perSpeed);
    const f = frame(svg, { top: 30, right: 96, bottom: 36, left: 40 }, [0, speeds.length], [0, 0.3]);
    axes(f, { xTicks: [], yTicks: [0, 0.1, 0.2, 0.3], yFormat: (value) => fmt(value, 1), yLabel: "mm" });
    const band = f.inner.width / speeds.length;
    speeds.forEach(([speed, value], index) => {
      const x = f.inner.left + band * index + band * 0.22;
      const width = band * 0.56;
      el("rect", { x, y: f.y(value.mae), width, height: f.y(0) - f.y(value.mae), class: value.mae > s.rules.examPassMm ? "bar-accent" : "bar" }, f.plot);
      text(f.plot, x + width / 2, f.y(value.mae) - 8, fmt(value.mae, 3), { class: "bar-value", "text-anchor": "middle" });
      text(f.plot, x + width / 2, f.y(0) + 20, t("exam.speed", { speed }), { class: "tick", "text-anchor": "middle" });
    });
    el("line", { x1: f.inner.left, x2: f.inner.left + f.inner.width, y1: f.y(s.rules.examPassMm), y2: f.y(s.rules.examPassMm), class: "threshold" }, f.plot);
    text(f.plot, f.inner.left + f.inner.width + 8, f.y(s.rules.examPassMm) + 4, t("exam.threshold"), { class: "threshold-label" });
  };
  const chart = responsive(svg, draw);
  onLangChange(() => chart.redraw());
}

function errorBars() {
  const svg = document.querySelector<SVGSVGElement>("#error-bars svg");
  if (!svg) return;
  const draw = () => {
    const rows: [Key, number, boolean][] = [
      ["error.barAll", s.limit.allUncertain, false],
      ["error.barMachine", s.limit.machineKnown, false],
      ["error.barShape", s.limit.shapeKnown, false],
      ["error.barEdge", s.limit.edgeKnown, true],
    ];
    const f = frame(svg, { top: 8, right: 64, bottom: 30, left: 10 }, [0, 0.3], [0, rows.length]);
    const step = f.inner.height / rows.length;
    rows.forEach(([key, value, accent], index) => {
      const y = f.inner.top + step * index;
      text(f.plot, f.inner.left, y + 14, t(key), { class: "label" });
      el("rect", { x: f.inner.left, y: y + 22, width: f.x(value) - f.x(0), height: Math.min(16, step - 34), class: accent ? "bar-accent" : "bar" }, f.plot);
      text(f.plot, f.x(value) + 8, y + 22 + Math.min(16, step - 34) - 2, `${fmt(value, 2)} mm`, { class: "bar-value" });
    });
    for (const value of [0, 0.1, 0.2, 0.3]) {
      text(f.plot, f.x(value), f.inner.top + f.inner.height + 20, fmt(value, 1), { class: "tick", "text-anchor": "middle" });
    }
  };
  const chart = responsive(svg, draw);
  onLangChange(() => chart.redraw());
}

/** Top view of the raceway: the pit, the worn edge around it, and what the ball feels. */
function edgeDrawing() {
  const svg = document.querySelector<SVGSVGElement>("#edge-drawing svg");
  if (!svg) return;
  const L = s.examples.twoNumbers.trueL;
  const W = pitWidth(L);
  const edgeMax = s.edge.max;
  const edgeMid = (s.edge.min + s.edge.max) / 2;
  const draw = () => {
    const f = frame(svg, { top: 40, right: 20, bottom: 66, left: 20 }, [-6.4, 6.4], [-4.6, 4.6]);
    const scale = (f.x(1) - f.x(0)) / 1;
    const sy = (f.y(0) - f.y(1)) / 1;
    const k = Math.min(scale, sy);
    const cx = f.x(0);
    const cy = f.y(0);
    const defs = el("defs", {}, f.svg);
    const pattern = el("pattern", { id: "worn-hatch", width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    el("rect", { width: 6, height: 6, fill: "var(--paper-deep)" }, pattern);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: "var(--ink)", "stroke-width": 1.6, "stroke-opacity": 0.55 }, pattern);
    const track = 6.0 * k;
    el("rect", { x: f.inner.left, y: cy - track / 2, width: f.inner.width, height: track, class: "race" }, f.plot);
    const superellipse = (a: number, b: number) => {
      const points: [number, number][] = [];
      for (let i = 0; i <= 96; i++) {
        const angle = (i / 96) * Math.PI * 2;
        const c = Math.cos(angle);
        const s2 = Math.sin(angle);
        points.push([cx + a * k * Math.sign(c) * Math.abs(c) ** 0.5, cy + b * k * Math.sign(s2) * Math.abs(s2) ** 0.5]);
      }
      return `${linePath(points)}Z`;
    };
    el("path", { d: superellipse(L / 2 + edgeMax, W / 2 + edgeMax * 0.6), class: "worn" }, f.plot);
    el("path", { d: superellipse(L / 2, W / 2), class: "pit" }, f.plot);
    el("path", { d: superellipse(L / 2 + edgeMid, W / 2 + edgeMid * 0.6), class: "felt" }, f.plot);
    // The ball contact, about to roll onto the pit
    const contactX = cx - (L / 2 + 1.6) * k;
    el("ellipse", { cx: contactX, cy, rx: 0.33 * k, ry: (s.contactPatchMm / 2) * k, class: "contact" }, f.plot);
    el("path", { d: `M${contactX + 0.6 * k},${cy}l${0.7 * k},0`, class: "callout", "marker-end": "" }, f.plot);
    // Dimensions and labels
    const below = cy + track / 2 + 26;
    dimension(f.plot, cx - (L / 2) * k, cx + (L / 2) * k, below, `${t("error.pit")} · L`);
    const above = cy - track / 2 - 14;
    dimension(f.plot, cx - (L / 2 + edgeMid) * k, cx + (L / 2 + edgeMid) * k, above, t("error.felt"));
    text(f.plot, contactX, cy + track / 2 + 58, t("error.contact", {}), { class: "label", "text-anchor": "middle" });
    text(f.plot, cx + (L / 2 + edgeMax) * k + 8, cy - (W / 2) * k + 4, t("error.edge"), { class: "label" });
    text(f.plot, f.inner.left, f.inner.top + f.inner.height + 52, t("error.range"), { class: "label" });
  };
  const chart = responsive(svg, draw);
  onLangChange(() => chart.redraw());
}

async function downloads() {
  try {
    const response = await fetch(asset("downloads/manifest.json"));
    if (!response.ok) return;
    const manifest = (await response.json()) as Record<string, { pages: number; bytes: number }>;
    const write = () => {
      document.querySelectorAll<HTMLElement>("[data-doc-meta]").forEach((node) => {
        const info = manifest[node.dataset.docMeta ?? ""];
        if (!info) return;
        const size = info.bytes > 1e6 ? `${fmt(info.bytes / 1e6, 1)} MB` : `${fmt(info.bytes / 1e3, 0)} kB`;
        node.textContent = t("downloads.meta", { pages: String(info.pages), size });
      });
    };
    write();
    onLangChange(write);
  } catch {
    // No manifest yet: the PDFs have not been generated
  }
}

export async function startSections() {
  stats();
  bands();
  onLangChange(() => {
    stats();
    bands();
  });
  examGauge();
  examTimeline();
  speedBars();
  errorBars();
  edgeDrawing();
  void downloads();
  const life = await load("life");
  scatter(life);
  livesGrid(life);
}
