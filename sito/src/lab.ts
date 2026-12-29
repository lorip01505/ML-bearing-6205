import { areaPath, axes, dimension, el, frame, linePath, responsive, text, verticalDimension, type Frame } from "./charts/svg";
import { load } from "./engine/data";
import { num, thousands } from "./engine/format";
import { lang, onLangChange, t } from "./engine/i18n";
import { blendCurves, clamp } from "./engine/math";
import { summary } from "./engine/vars";
import type { Dip, Dips, Film } from "./engine/types";
import { startPage } from "./ui/page";

interface Recording {
  kind: "six" | "exam";
  revs: number;
  speed: number;
  rps: number;
  estimate: number;
  margin: number;
  width20: number;
  depth: number;
  key: string;
  trueL?: number;
  role?: string;
  smoothed?: number;
}

const fmt = (value: number, digits: number) => num(value, digits, lang());
const span = summary.bearing.ballSpacingMm;
const positions = Array.from({ length: 128 }, (_, index) => (index / 128 - 0.5) * span);

startPage();

const state = {
  bearing: new URLSearchParams(location.search).get("bearing") ?? "1",
  six: true,
  exam: true,
  v32: false,
  selected: 0,
  length: 18,
  edge: 1,
  load: "10.5",
};

Promise.all([load("life"), load("dips"), load("physics"), load("film")]).then(([life, dips, physics, film]) => {
  const bearingsBox = document.getElementById("lab-bearings")!;
  const timelineSvg = document.querySelector<SVGSVGElement>("#lab-timeline svg")!;
  const timelineBox = document.getElementById("lab-timeline")!;
  const dipSvg = document.querySelector<SVGSVGElement>("#lab-dip svg")!;
  const cloudSvg = document.querySelector<SVGSVGElement>("#lab-cloud svg")!;
  const physicsSvg = document.querySelector<SVGSVGElement>("#phys-chart svg")!;

  // Bearing buttons
  const writeBearings = () => {
    bearingsBox.replaceChildren(
      ...Object.entries(life.bearings).map(([key, bearing]) => {
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.bearing = key;
        button.setAttribute("aria-pressed", String(key === state.bearing));
        button.textContent = `${key} · ${fmt(bearing.loadKN, bearing.loadKN % 1 ? 1 : 0)} kN`;
        button.addEventListener("click", () => {
          state.bearing = key;
          state.selected = defaultSelection();
          writeBearings();
          refresh();
        });
        return button;
      }),
    );
  };

  const recordings = (): Recording[] => {
    const bearing = life.bearings[state.bearing];
    const microscope = new Map(bearing.microscope.map(([revs, L]) => [revs, L]));
    const list: Recording[] = [];
    if (state.six) {
      for (const row of bearing.six) {
        list.push({
          kind: "six",
          revs: row[0],
          speed: 6,
          rps: row[5],
          estimate: row[1],
          margin: row[2],
          width20: row[3],
          depth: row[4],
          smoothed: row[6],
          key: `6-${state.bearing}-${row[0]}`,
          trueL: microscope.get(row[0]),
        });
      }
    }
    if (state.exam) {
      for (const row of bearing.exam) {
        const fileRevs = Number(row.file.slice(4, 13));
        list.push({
          kind: "exam",
          revs: fileRevs,
          speed: row.speed,
          rps: row.rps,
          estimate: row.estimate,
          margin: row.margin,
          width20: row.width20,
          depth: row.depth,
          key: `x-${state.bearing}-${fileRevs}-${row.speed}`,
          trueL: row.role === "voto" ? row.trueL : undefined,
          role: row.role,
        });
      }
    }
    return list.sort((a, b) => a.revs - b.revs || a.speed - b.speed);
  };

  function defaultSelection() {
    const list = recordings();
    const example = list.findIndex((r) => r.kind === "six" && r.trueL !== undefined && r.trueL >= 4);
    return example >= 0 ? example : 0;
  }

  // Life of the bearing
  let timelineFrame: Frame | null = null;
  let cursor: { line: SVGLineElement; ring: SVGCircleElement } | null = null;
  const drawTimeline = () => {
    const bearing = life.bearings[state.bearing];
    const list = recordings();
    const last = (bearing.six[bearing.six.length - 1][0] / 1000) * 1.02;
    const f = frame(timelineSvg, { top: 20, right: 16, bottom: 46, left: 40 }, [0, last], [0, 10]);
    timelineFrame = f;
    axes(f, { yTicks: [0, 2, 4, 6, 8, 10], xLabel: t("chart.krev"), yLabel: "mm", xFormat: (value) => thousands(value, lang()) });
    const x = (revs: number) => f.x(revs / 1000);
    const y = (mm: number) => f.y(clamp(mm, 0, 10));
    if (state.six) {
      const upper = bearing.six.map((r) => [x(r[0]), y(r[1] + r[2])] as [number, number]);
      const lower = bearing.six.map((r) => [x(r[0]), y(r[1] - r[2])] as [number, number]);
      el("path", { d: areaPath(upper, lower), class: "band" }, f.plot);
    }
    el("line", { x1: f.inner.left, x2: f.inner.left + f.inner.width, y1: y(summary.rules.alarmMm), y2: y(summary.rules.alarmMm), class: "threshold" }, f.plot);
    text(f.plot, f.inner.left + 6, y(summary.rules.alarmMm) - 6, t("chart.alarm"), { class: "threshold-label" });
    if (state.v32) {
      el("path", { d: linePath(bearing.v32.map(([revs, L]) => [x(revs), y(L)] as [number, number])), class: "line-dashed" }, f.plot);
    }
    if (state.six) {
      el("path", { d: linePath(bearing.six.map((r) => [x(r[0]), y(r[6])] as [number, number])), class: "line-main" }, f.plot);
      for (const r of bearing.six) el("circle", { cx: x(r[0]), cy: y(r[1]), r: 1.6, class: "dot-main", opacity: 0.55 }, f.plot);
      const raised = x(bearing.alarm.raised);
      el("line", { x1: raised, x2: raised, y1: y(summary.rules.alarmMm) - 26, y2: y(summary.rules.alarmMm) + 26, class: "playhead" }, f.plot);
    }
    if (state.exam) {
      for (const r of list.filter((item) => item.kind === "exam")) {
        const cx = x(r.revs);
        const cy = y(r.estimate);
        const size = 4.2;
        el("path", { d: `M${cx},${cy - size}l${size},${size}l${-size},${size}l${-size},${-size}z`, class: "dot-ink", opacity: 0.35 + (r.speed - 12) * 0.08 }, f.plot);
      }
    }
    for (const [revs, L] of bearing.microscope) {
      if (revs === 0) continue;
      el("circle", { cx: x(revs), cy: y(L), r: 4.4, class: "dot-micro" }, f.plot);
    }
    const line = el("line", { y1: f.inner.top, y2: f.inner.top + f.inner.height, class: "playhead" }, f.plot);
    const ring = el("circle", { r: 8, class: "focus-ring" }, f.plot);
    cursor = { line, ring };
    const target = el("rect", { x: f.inner.left, y: f.inner.top, width: f.inner.width, height: f.inner.height, class: "hover-target" }, f.svg);
    const pick = (event: PointerEvent) => {
      const box = timelineSvg.getBoundingClientRect();
      const revs = f.x.invert(event.clientX - box.left) * 1000;
      const items = recordings();
      let best = 0;
      items.forEach((item, index) => {
        if (Math.abs(item.revs - revs) < Math.abs(items[best].revs - revs)) best = index;
      });
      select(best);
    };
    target.addEventListener("pointerdown", (event) => {
      target.setPointerCapture(event.pointerId);
      pick(event);
    });
    target.addEventListener("pointermove", (event) => {
      if (event.buttons || event.pointerType === "mouse") pick(event);
    });
    placeCursor();
  };

  const placeCursor = () => {
    const list = recordings();
    const r = list[state.selected];
    if (!r || !timelineFrame || !cursor) return;
    const cx = timelineFrame.x(r.revs / 1000);
    const cy = timelineFrame.y(clamp(r.estimate, 0, 10));
    cursor.line.setAttribute("x1", String(cx));
    cursor.line.setAttribute("x2", String(cx));
    cursor.ring.setAttribute("cx", String(cx));
    cursor.ring.setAttribute("cy", String(cy));
  };

  // The dip of the selected recording, with the simulated one for the estimated length
  const physicsKey = () => (life.bearings[state.bearing].loadKN === 7 ? "7" : "10.5");
  const simulated = (length: number, edge: number, machine = physicsKey()) => {
    const lengths = physics.lengths;
    const L = clamp(length, lengths[0], lengths[lengths.length - 1]);
    let index = lengths.findIndex((value) => value >= L);
    index = Math.max(1, index);
    const t0 = (L - lengths[index - 1]) / (lengths[index] - lengths[index - 1]);
    const curves = physics.machines[machine].curves;
    return blendCurves(curves[index - 1][edge].shape, curves[index][edge].shape, clamp(t0));
  };

  const drawDip = () => {
    const r = recordings()[state.selected];
    const dip: Dip | undefined = r ? (dips as Dips).dips[r.key] : undefined;
    if (!r || !dip) return;
    const low = simulated(r.estimate, 0);
    const high = simulated(r.estimate, 2);
    const mid = simulated(r.estimate, 1);
    const all = [...dip.shape, ...low, ...high];
    const f = frame(dipSvg, { top: 34, right: 70, bottom: 46, left: 40 }, [-span / 2, span / 2], [Math.min(...all) - 1, Math.max(...all) + 3]);
    axes(f, { xTicks: [-8, -4, 0, 4, 8], xLabel: t("chart.position"), yLabel: t("chart.um"), xFormat: (value) => fmt(value, 0), yFormat: (value) => fmt(value, 0) });
    const pts = (values: number[]) => values.map((value, index) => [f.x(positions[index]), f.y(value)] as [number, number]);
    el("path", { d: areaPath(pts(low), pts(high)), class: "band-ink" }, f.plot);
    el("path", { d: linePath(pts(mid)), class: "line-dashed" }, f.plot);
    el("path", { d: linePath(pts(dip.shape)), class: "line-main" }, f.plot);
    const base = (dip.bases[0] + dip.bases[1]) / 2;
    const level = base + 0.2 * (dip.peak - base);
    dimension(f.plot, f.x(dip.left), f.x(dip.right), f.y(level), `${fmt(dip.width20, 2)} mm`);
    verticalDimension(f.plot, f.x(span / 2) + 18, f.y(base), f.y(dip.peak), `${fmt(dip.depth, 1)} µm`);
  };

  const readouts = () => {
    const r = recordings()[state.selected];
    const box = document.getElementById("lab-readouts")!;
    const role = document.getElementById("lab-role")!;
    if (!r) return;
    const rows: [string, string, boolean?][] = [
      [t("lab.revs"), thousands(r.revs, lang())],
      [t("lab.speed"), `${fmt(r.rps, 2)} ${lang() === "it" ? "giri/s" : "rev/s"}`],
      [t("lab.width"), `${fmt(r.width20, 2)} mm`],
      [t("lab.depth"), `${fmt(r.depth, 1)} µm`],
      [t("lab.estimate"), `${fmt(r.estimate, 2)} ± ${fmt(r.margin, 2)} mm`, true],
      [t("lab.microscope"), r.trueL !== undefined ? `${fmt(r.trueL, r.kind === "six" ? 1 : 2)} mm` : "—"],
      [t("lab.error"), r.trueL !== undefined ? `${num(r.estimate - r.trueL, 2, lang(), true)} mm` : "—"],
    ];
    box.replaceChildren(
      ...rows.map(([label, value, accent]) => {
        const item = document.createElement("div");
        const dt = document.createElement("dt");
        dt.textContent = label;
        const dd = document.createElement("dd");
        dd.textContent = value;
        if (accent) dd.className = "accent";
        item.append(dt, dd);
        return item;
      }),
    );
    if (r.kind === "exam") {
      role.textContent = t(r.role === "voto" ? "lab.roleGraded" : r.role === "rumore" ? "lab.roleNoise" : "lab.roleExcluded");
    } else {
      role.textContent = r.trueL === undefined ? t("lab.noMicroscope") : "";
    }
  };

  // Where the recording falls among the simulated pits of the same machine
  const drawCloud = () => {
    const r = recordings()[state.selected];
    const rows = (film as Film).cloud.rows.filter((row) => String(row[3]) === state.bearing);
    const maxDepth = Math.max(...rows.map((row) => row[2])) * 1.05;
    const f = frame(cloudSvg, { top: 14, right: 10, bottom: 42, left: 36 }, [0, 10.5], [0, maxDepth]);
    axes(f, { xTicks: [0, 2, 4, 6, 8, 10], xLabel: t("chart.width20"), yLabel: t("chart.um"), yFormat: (value) => fmt(value, 0) });
    const buckets = ["", "", "", "", "", ""];
    for (const [L, width, depth] of rows) {
      const bucket = Math.min(5, Math.floor(L / 1.7));
      buckets[bucket] += `M${f.x(width).toFixed(1)},${f.y(depth).toFixed(1)}h1.6v1.6h-1.6z`;
    }
    buckets.forEach((d, index) => {
      el("path", { d, fill: index >= 3 ? "var(--filament)" : "currentColor", "fill-opacity": 0.15 + index * 0.12 }, f.plot);
    });
    if (r) el("circle", { cx: f.x(r.width20), cy: f.y(r.depth), r: 9, class: "focus-ring" }, f.plot);
  };

  const legend = () => {
    document.getElementById("lab-legend")!.innerHTML = [
      `<span><i class="main"></i>${t("lab.legendEstimate")}</span>`,
      `<span><i class="band"></i>${t("lab.legendMargin")}</span>`,
      `<span><i class="dot"></i>${t("lab.legendMicroscope")}</span>`,
      `<span><i class="cross"></i>${t("lab.legendExam")}</span>`,
      state.v32 ? `<span><i class="dashed"></i>${t("lab.legendV32")}</span>` : "",
      `<span><i class="dash"></i>${t("chart.alarm")}</span>`,
    ].join("");
    document.getElementById("lab-dip-legend")!.innerHTML = [
      `<span><i class="main"></i>${t("chart.real")}</span>`,
      `<span><i class="dashed"></i>${t("lab.simOverlay")}</span>`,
      `<span><i class="band-ink"></i>${t("lab.simBand")}</span>`,
    ].join("");
    document.getElementById("lab-life-title")!.textContent = t("lab.lifeTitle", { n: state.bearing });
  };

  function select(index: number) {
    const list = recordings();
    state.selected = clamp(index, 0, list.length - 1);
    placeCursor();
    drawDip();
    readouts();
    drawCloud();
  }

  timelineBox.addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") select(state.selected + 1);
    else if (event.key === "ArrowLeft") select(state.selected - 1);
    else return;
    event.preventDefault();
  });

  document.querySelectorAll<HTMLButtonElement>("#lab-speeds button").forEach((button) =>
    button.addEventListener("click", () => {
      const which = button.dataset.speeds as "six" | "exam" | "v32";
      const current = recordings()[state.selected];
      state[which] = !state[which];
      if (!state.six && !state.exam) state[which === "six" ? "exam" : "six"] = true;
      document.querySelectorAll<HTMLButtonElement>("#lab-speeds button").forEach((other) =>
        other.setAttribute("aria-pressed", String(state[other.dataset.speeds as "six" | "exam" | "v32"])),
      );
      const list = recordings();
      const keep = current ? list.findIndex((item) => item.key === current.key) : -1;
      state.selected = keep >= 0 ? keep : Math.min(state.selected, list.length - 1);
      refresh();
    }),
  );

  // Physics playground
  const lengthInput = document.getElementById("phys-length") as HTMLInputElement;
  lengthInput.max = String(physics.lengths.length - 1);
  lengthInput.value = String(state.length);
  const drawPhysics = () => {
    const curve = physics.machines[state.load].curves[state.length][state.edge];
    const all = physics.machines[state.load].curves.flatMap((row) => row.flatMap((item) => [...item.shape, ...item.push]));
    const f = frame(physicsSvg, { top: 20, right: 70, bottom: 46, left: 40 }, [-span / 2, span / 2], [Math.min(...all) - 0.5, Math.max(...all) + 1.5]);
    axes(f, { xTicks: [-8, -4, 0, 4, 8], xLabel: t("chart.position"), yLabel: t("chart.um"), xFormat: (value) => fmt(value, 0), yFormat: (value) => fmt(value, 0) });
    const pts = (values: number[]) => values.map((value, index) => [f.x(positions[index]), f.y(value)] as [number, number]);
    el("path", { d: linePath(pts(curve.push)), class: "line-dashed" }, f.plot);
    el("path", { d: linePath(pts(curve.shape)), class: "line-main" }, f.plot);
    const base = (curve.bases[0] + curve.bases[1]) / 2;
    dimension(f.plot, f.x(curve.left), f.x(curve.right), f.y(base + 0.2 * (curve.peak - base)), `${fmt(curve.width20, 2)} mm`);
    verticalDimension(f.plot, f.x(span / 2) + 18, f.y(base), f.y(curve.peak), `${fmt(curve.depth, 1)} µm`);
    (document.getElementById("phys-length-out") as HTMLOutputElement).textContent = `${fmt(physics.lengths[state.length], 2)} mm`;
    const readout = document.getElementById("phys-readout")!;
    readout.innerHTML = "";
    for (const [label, value] of [
      [t("chart.width20"), `${fmt(curve.width20, 2)} mm`],
      [t("chart.depth"), `${fmt(curve.depth, 1)} µm`],
    ]) {
      const item = document.createElement("div");
      const dt = document.createElement("dt");
      dt.textContent = label;
      const dd = document.createElement("dd");
      dd.textContent = value;
      item.append(dt, dd);
      readout.append(item);
    }
    document.getElementById("phys-legend")!.innerHTML = `<span><i class="main"></i>${t("lab.physicsSeen")}</span><span><i class="dashed"></i>${t("lab.physicsPush")}</span>`;
  };
  lengthInput.addEventListener("input", () => {
    state.length = Number(lengthInput.value);
    physicsChart.redraw();
  });
  document.querySelectorAll<HTMLButtonElement>("#phys-edge button").forEach((button) =>
    button.addEventListener("click", () => {
      state.edge = Number(button.dataset.edge);
      document.querySelectorAll<HTMLButtonElement>("#phys-edge button").forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
      physicsChart.redraw();
    }),
  );
  document.querySelectorAll<HTMLButtonElement>("#phys-load button").forEach((button) => {
    button.textContent = `${fmt(Number(button.dataset.load), Number(button.dataset.load) % 1 ? 1 : 0)} kN`;
    button.addEventListener("click", () => {
      state.load = button.dataset.load ?? "10.5";
      document.querySelectorAll<HTMLButtonElement>("#phys-load button").forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
      physicsChart.redraw();
    });
  });

  state.selected = defaultSelection();
  writeBearings();
  const timeline = responsive(timelineSvg, drawTimeline);
  const dipChart = responsive(dipSvg, drawDip);
  const cloudChart = responsive(cloudSvg, drawCloud);
  const physicsChart = responsive(physicsSvg, drawPhysics);
  legend();
  readouts();

  function refresh() {
    legend();
    timeline.redraw();
    dipChart.redraw();
    cloudChart.redraw();
    readouts();
  }
  onLangChange(() => {
    writeBearings();
    refresh();
    physicsChart.redraw();
  });
  (window as unknown as { __labReady: boolean }).__labReady = true;
});
