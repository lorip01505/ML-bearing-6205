import { measureDip } from "../charts/dip";
import { areaPath, axes, dimension, el, frame, linePath, responsive, set, text, verticalDimension, type Frame } from "../charts/svg";
import { num, thousands } from "../engine/format";
import { lang, t } from "../engine/i18n";
import { blendCurves, clamp, interpolate, lerp, smoothstep } from "../engine/math";
import { summary } from "../engine/vars";
import type { Film, Life } from "../engine/types";

export interface Overlay {
  update(local: number): void;
  redraw(): void;
  live?: () => Record<string, string>;
  /** 0..1 position of the ball crossing the pit, for the 3D (chapter "The dip") */
  crossing?: () => number;
  /** Pit length driven by the chart (chapter "Physics") */
  pitLength?: () => number;
  /** Housing movement under the crossing ball, µm */
  push?: () => number;
}

const fmt = (value: number, digits: number) => num(value, digits, lang());
const span = summary.bearing.ballSpacingMm;
const positions = Array.from({ length: 128 }, (_, index) => (index / 128 - 0.5) * span);

function drawProgress(path: SVGPathElement, progress: number) {
  path.style.strokeDasharray = "1";
  path.style.strokeDashoffset = String(1 - clamp(progress));
}

function curveAt(values: number[], x: number) {
  return interpolate(positions, values, x);
}

function pushAt(film: Film, length: number) {
  const lengths = film.physics.lengths;
  const index = Math.max(0, Math.min(lengths.length - 2, lengths.findIndex((value) => value >= length) - 1));
  const t0 = (length - lengths[index]) / (lengths[index + 1] - lengths[index]);
  return {
    push: blendCurves(film.physics.pushes[index], film.physics.pushes[index + 1], clamp(t0)),
    seen: blendCurves(film.physics.shapes[index], film.physics.shapes[index + 1], clamp(t0)),
    width: lerp(film.physics.width20[index], film.physics.width20[index + 1], clamp(t0)),
  };
}

/** Chapter "The dip": the housing movement drawn while a ball crosses the pit. */
export function dipStrip(svg: SVGSVGElement, film: Film): Overlay {
  const curve = pushAt(film, summary.examples.twoNumbers.trueL).push;
  let progress = 0;
  let parts: { f: Frame; drawn: SVGPathElement; marker: SVGCircleElement; head: SVGLineElement } | null = null;
  const draw = () => {
    const top = Math.max(...curve) * 1.25;
    const f = frame(svg, { top: 28, right: 12, bottom: 44, left: 40 }, [-span / 2, span / 2], [-1, top]);
    axes(f, {
      xTicks: [-8, -4, 0, 4, 8],
      yTicks: [0, 5, 10, 15].filter((value) => value <= top),
      xLabel: t("chart.position"),
      yLabel: t("chart.um"),
      xFormat: (value) => fmt(value, 0),
    });
    const points = positions.map((x, index) => [f.x(x), f.y(curve[index])] as [number, number]);
    el("path", { d: linePath(points), class: "line-faint" }, f.plot);
    const drawn = el("path", { d: linePath(points), class: "line-main", pathLength: 1 }, f.plot);
    const head = el("line", { y1: f.inner.top, y2: f.inner.top + f.inner.height, class: "playhead" }, f.plot);
    const marker = el("circle", { r: 5, class: "marker" }, f.plot);
    parts = { f, drawn, marker, head };
    update(progress);
  };
  const update = (p: number) => {
    progress = p;
    if (!parts) return;
    const x = -span / 2 + p * span;
    drawProgress(parts.drawn, p);
    set(parts.marker, { cx: parts.f.x(x), cy: parts.f.y(curveAt(curve, x)) });
    set(parts.head, { x1: parts.f.x(x), x2: parts.f.x(x) });
  };
  const { redraw } = responsive(svg, draw);
  return {
    update: (local) => update(smoothstep(0.1, 0.8, local)),
    redraw,
    crossing: () => progress,
    push: () => curveAt(curve, -span / 2 + progress * span),
  };
}

/** Chapter "The rhythm": raw signal, the passes one by one, their average. */
export function rhythm(svg: SVGSVGElement, film: Film): Overlay {
  const data = film.rhythm;
  let state = { raw: 0, passes: 0, mean: 0, count: 0 };
  let parts: { raw: SVGPathElement; passes: SVGPathElement[]; mean: SVGPathElement; meanLabel: SVGTextElement } | null = null;
  const draw = () => {
    const box = svg.getBoundingClientRect();
    const height = Math.max(240, box.height);
    const split = Math.round(height * 0.36);
    const f = frame(svg, { top: 26, right: 12, bottom: height - split + 6, left: 40 }, [0, 8], [-2.2, 2.6]);
    text(f.svg, f.inner.left, 14, t("film.c3.raw"), { class: "title" });
    const rawPoints = data.raw.map((value, index) => [f.x(index * data.rawStep), f.y(value)] as [number, number]);
    const raw = el("path", { d: linePath(rawPoints), class: "line-ink", pathLength: 1 }, f.plot);
    for (let pass = 0; pass <= 8; pass++) {
      el("line", { x1: f.x(pass + 0.5), x2: f.x(pass + 0.5), y1: f.inner.top + f.inner.height - 4, y2: f.inner.top + f.inner.height + 4, class: "tick-mark" }, f.plot);
    }
    // Lower panel: the passes on top of each other
    const lowerTop = split + 34;
    const lowerHeight = height - lowerTop - 44;
    const g = el("g", {}, f.svg);
    const x0 = f.inner.left;
    const width = f.inner.width;
    const xs = (x: number) => x0 + ((x + span / 2) / span) * width;
    const ys = (v: number) => lowerTop + lowerHeight * (1 - (v + 2) / 4.4);
    text(g, x0, lowerTop - 12, t("film.c3.passes"), { class: "title" });
    for (const value of [-2, 0, 2]) {
      el("line", { x1: x0, x2: x0 + width, y1: ys(value), y2: ys(value), class: "grid" }, g);
      text(g, x0 - 10, ys(value) + 4, fmt(value, 0), { class: "tick", "text-anchor": "end" });
    }
    text(g, x0 - 10, lowerTop - 12 + 0, "", {});
    for (const value of [-8, -4, 0, 4, 8]) {
      text(g, xs(value), lowerTop + lowerHeight + 20, fmt(value, 0), { class: "tick", "text-anchor": "middle" });
    }
    text(g, x0 + width, lowerTop + lowerHeight + 40, t("chart.position"), { class: "label", "text-anchor": "end" });
    text(g, x0 - 10, lowerTop - 30, "", {});
    const passes = data.single.map((shape) =>
      el("path", { d: linePath(shape.map((v, i) => [xs(positions[i]), ys(v)] as [number, number])), class: "line-faint" }, g),
    );
    const mean = el(
      "path",
      { d: linePath(data.mean.map((v, i) => [xs(positions[i]), ys(v)] as [number, number])), class: "line-main", pathLength: 1 },
      g,
    );
    const peak = data.mean.indexOf(Math.max(...data.mean));
    const meanLabel = text(g, xs(positions[peak]) + 10, ys(data.mean[peak]) - 8, t("film.c3.mean"), { class: "dim-label" });
    parts = { raw, passes, mean, meanLabel };
    apply();
  };
  const apply = () => {
    if (!parts) return;
    drawProgress(parts.raw, state.raw);
    const visible = Math.round(state.passes * parts.passes.length);
    parts.passes.forEach((path, index) => (path.style.opacity = index < visible ? "1" : "0"));
    drawProgress(parts.mean, state.mean);
    parts.meanLabel.style.opacity = String(smoothstep(0.7, 1, state.mean));
  };
  const { redraw } = responsive(svg, draw);
  return {
    update(local) {
      const passes = smoothstep(0.3, 0.72, local);
      state = {
        raw: smoothstep(0.04, 0.3, local),
        passes,
        mean: smoothstep(0.6, 0.8, local),
        count: Math.round(passes * data.passes),
      };
      apply();
    },
    redraw,
    live: () => ({ passes: thousands(Math.max(1, state.count), lang()) }),
  };
}

/** Chapter "Two numbers": the averaged dip with its two dimensions. */
export function twoNumbers(svg: SVGSVGElement, film: Film): Overlay {
  const dip = film.twoNumbers.dip;
  let progress = 0;
  let parts: { curve: SVGPathElement; width: SVGGElement; depth: SVGGElement; levels: SVGGElement } | null = null;
  const draw = () => {
    const low = Math.min(...dip.shape) - 1;
    const high = dip.peak + 3;
    const f = frame(svg, { top: 40, right: 70, bottom: 46, left: 40 }, [-span / 2, span / 2], [low, high]);
    text(f.svg, f.inner.left, 16, t("film.c4.chart"), { class: "title" });
    axes(f, { xTicks: [-8, -4, 0, 4, 8], xLabel: t("chart.position"), yLabel: t("chart.um"), xFormat: (v) => fmt(v, 0), yFormat: (v) => fmt(v, 0) });
    const curve = el(
      "path",
      { d: linePath(dip.shape.map((v, i) => [f.x(positions[i]), f.y(v)] as [number, number])), class: "line-main", pathLength: 1 },
      f.plot,
    );
    const base = (dip.bases[0] + dip.bases[1]) / 2;
    const levels = el("g", {}, f.plot);
    el("line", { x1: f.inner.left, x2: f.inner.left + f.inner.width, y1: f.y(base), y2: f.y(base), class: "level" }, levels);
    el("line", { x1: f.inner.left, x2: f.inner.left + f.inner.width, y1: f.y(dip.peak), y2: f.y(dip.peak), class: "level" }, levels);
    const level20 = base + 0.2 * (dip.peak - base);
    const width = dimension(f.plot, f.x(dip.left), f.x(dip.right), f.y(level20), `${t("chart.width20")} ${fmt(dip.width20, 2)} mm`);
    const depth = verticalDimension(f.plot, f.x(span / 2) + 18, f.y(base), f.y(dip.peak), `${fmt(dip.depth, 1)} µm`);
    parts = { curve, width, depth, levels };
    apply();
  };
  const apply = () => {
    if (!parts) return;
    drawProgress(parts.curve, smoothstep(0.04, 0.34, progress));
    parts.levels.style.opacity = String(smoothstep(0.32, 0.45, progress));
    parts.width.style.opacity = String(smoothstep(0.4, 0.52, progress));
    parts.depth.style.opacity = String(smoothstep(0.54, 0.66, progress));
  };
  const { redraw } = responsive(svg, draw);
  return {
    update(local) {
      progress = local;
      apply();
    },
    redraw,
  };
}

/** Chapter "Physics": the computed dip widening while the pit grows. */
export function physicsStrip(svg: SVGSVGElement, film: Film): Overlay {
  const lengths = film.physics.lengths;
  let length = lengths[0];
  let parts: { f: Frame; curve: SVGPathElement; width: SVGGElement | null } | null = null;
  const maxPeak = Math.max(...film.physics.shapes.flat());
  const minValue = Math.min(...film.physics.shapes.flat());
  const draw = () => {
    const f = frame(svg, { top: 28, right: 12, bottom: 44, left: 40 }, [-span / 2, span / 2], [minValue - 0.5, maxPeak + 2]);
    axes(f, { xTicks: [-8, -4, 0, 4, 8], xLabel: t("chart.position"), yLabel: t("chart.um"), xFormat: (v) => fmt(v, 0), yFormat: (v) => fmt(v, 0) });
    const curve = el("path", { class: "line-main" }, f.plot);
    parts = { f, curve, width: null };
    apply();
  };
  const apply = () => {
    if (!parts) return;
    const { seen } = pushAt(film, length);
    const { f } = parts;
    set(parts.curve, { d: linePath(seen.map((v, i) => [f.x(positions[i]), f.y(v)] as [number, number])) });
    const measured = measureDip(seen, span);
    parts.width?.remove();
    const level = (measured.bases[0] + measured.bases[1]) / 2 + 0.2 * measured.depth;
    parts.width = dimension(f.plot, f.x(measured.left), f.x(measured.right), f.y(level), `${fmt(measured.width, 1)} mm`);
  };
  const { redraw } = responsive(svg, draw);
  return {
    update(local) {
      const next = lerp(lengths[0], lengths[lengths.length - 1], smoothstep(0.08, 0.8, local));
      if (Math.abs(next - length) > 1e-3 || !parts?.width) {
        length = next;
        apply();
      }
    },
    redraw,
    pitLength: () => length,
    live: () => ({
      pit: `${fmt(length, 1)} mm`,
      width: `${fmt(pushAt(film, length).width, 1)} mm`,
    }),
  };
}

/** Chapter "Learning": the simulated pits, then the real ones on top. */
export function cloud(svg: SVGSVGElement, film: Film, life: Life): Overlay {
  let progress = 0;
  let parts: { dots: SVGGElement; real: SVGGElement } | null = null;
  const real = life.verification.map((row) => {
    const six = life.bearings[String(row.bearing)].six.find((r) => r[0] === row.revs);
    return { L: row.trueL, width: six ? six[3] : NaN };
  });
  const draw = () => {
    const f = frame(svg, { top: 58, right: 16, bottom: 50, left: 44 }, [0, 10.5], [0, 10]);
    axes(f, { xTicks: [0, 2, 4, 6, 8, 10], yTicks: [0, 2, 4, 6, 8, 10], xLabel: t("film.c6.x"), yLabel: t("film.c6.y") });
    text(f.svg, f.inner.left - 44, 14, t("film.c6.models"), { class: "title" });
    const buckets = [2, 4, 6, 8, 10, 12, Infinity];
    const paths = buckets.map(() => "");
    for (const [L, width, depth] of film.cloud.rows) {
      const bucket = buckets.findIndex((limit) => depth < limit);
      const x = f.x(width).toFixed(1);
      const y = f.y(L).toFixed(1);
      paths[bucket] += `M${x},${y}h1.6v1.6h-1.6z`;
    }
    const dots = el("g", {}, f.plot);
    paths.forEach((d, index) => {
      const share = index / (paths.length - 1);
      el("path", { d, fill: share > 0.6 ? "var(--filament)" : "currentColor", "fill-opacity": 0.18 + 0.5 * share, stroke: "none" }, dots);
    });
    const realGroup = el("g", {}, f.plot);
    for (const point of real) {
      if (!Number.isFinite(point.width)) continue;
      el("circle", { cx: f.x(point.width), cy: f.y(point.L), r: 4.5, class: "dot-micro" }, realGroup);
    }
    const legendX = f.inner.left + 12;
    const legendY = f.inner.top + 12;
    el("circle", { cx: legendX + 4, cy: legendY, r: 4.5, class: "dot-micro" }, realGroup);
    text(realGroup, legendX + 16, legendY + 4, `${t("chart.real")}: ${t("chart.microscope").toLowerCase()}`, { class: "label" });
    el("rect", { x: legendX, y: legendY + 16, width: 8, height: 8, fill: "var(--filament)", opacity: 0.6 }, dots);
    text(dots, legendX + 16, legendY + 24, `${t("chart.simulated")} · ${t("film.c6.legend").toLowerCase()}`, { class: "label" });
    parts = { dots, real: realGroup };
    apply();
  };
  const apply = () => {
    if (!parts) return;
    parts.dots.style.opacity = String(smoothstep(0.05, 0.35, progress));
    parts.real.style.opacity = String(smoothstep(0.5, 0.68, progress));
  };
  const { redraw } = responsive(svg, draw);
  return {
    update(local) {
      progress = local;
      apply();
    },
    redraw,
  };
}

/** Chapter "Real bearings": the three lives, estimate against microscope. */
export function lives(svg: SVGSVGElement, life: Life): Overlay {
  let progress = 0;
  let parts: { lines: SVGPathElement[]; dots: { node: SVGCircleElement; share: number }[] } | null = null;
  const draw = () => {
    const box = svg.getBoundingClientRect();
    const width = Math.max(200, box.width);
    const height = Math.max(240, box.height);
    const f = frame(svg, { top: 0, right: 0, bottom: 0, left: 0 }, [0, 1], [0, 1]);
    const lines: SVGPathElement[] = [];
    const dots: { node: SVGCircleElement; share: number }[] = [];
    const rowHeight = (height - 24) / 3;
    ["1", "2", "3"].forEach((key, row) => {
      const bearing = life.bearings[key];
      const top = row * rowHeight + 26;
      const bottom = top + rowHeight - 44;
      const left = 40;
      const right = width - 12;
      const lastRev = bearing.six[bearing.six.length - 1][0];
      const x = (rev: number) => left + (rev / lastRev) * (right - left);
      const y = (mm: number) => bottom - (clamp(mm, 0, 10) / 10) * (bottom - top);
      const g = el("g", {}, f.plot);
      text(g, left, top - 4, `${t("chart.bearing", { n: key })} · ${fmt(bearing.loadKN, bearing.loadKN % 1 ? 1 : 0)} kN`, { class: "title" });
      for (const value of [0, 5, 10]) {
        el("line", { x1: left, x2: right, y1: y(value), y2: y(value), class: "grid" }, g);
        text(g, left - 10, y(value) + 4, fmt(value, 0), { class: "tick", "text-anchor": "end" });
      }
      el("line", { x1: left, x2: right, y1: y(summary.rules.alarmMm), y2: y(summary.rules.alarmMm), class: "threshold" }, g);
      text(g, right, bottom + 15, `${thousands(Math.round(lastRev / 1000), lang())}k`, { class: "tick", "text-anchor": "end" });
      text(g, left, bottom + 15, "0", { class: "tick", "text-anchor": "start" });
      const line = el("path", { d: linePath(bearing.six.map((r) => [x(r[0]), y(r[6])] as [number, number])), class: "line-main", pathLength: 1 }, g);
      lines.push(line);
      for (const [rev, L] of bearing.microscope) {
        if (rev === 0) continue;
        const node = el("circle", { cx: x(rev), cy: y(L), r: 4, class: "dot-micro" }, g);
        dots.push({ node, share: rev / lastRev });
      }
    });
    text(f.svg, width - 12, height - 2, t("chart.krev"), { class: "label", "text-anchor": "end" });
    parts = { lines, dots };
    apply();
  };
  const apply = () => {
    if (!parts) return;
    const p = smoothstep(0.06, 0.62, progress);
    parts.lines.forEach((line) => drawProgress(line, p));
    parts.dots.forEach(({ node, share }) => (node.style.opacity = share <= p + 0.02 ? "1" : "0"));
  };
  const { redraw } = responsive(svg, draw);
  return {
    update(local) {
      progress = local;
      apply();
    },
    redraw,
  };
}

export { areaPath };
