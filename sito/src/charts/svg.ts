import { linear, ticks, type Scale } from "../engine/math";

const NS = "http://www.w3.org/2000/svg";

type Attrs = Record<string, string | number | undefined>;

export function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Attrs = {}, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, tag);
  for (const [name, value] of Object.entries(attrs)) {
    if (value !== undefined) node.setAttribute(name, String(value));
  }
  parent?.appendChild(node);
  return node;
}

export function set(node: Element, attrs: Attrs) {
  for (const [name, value] of Object.entries(attrs)) {
    if (value !== undefined) node.setAttribute(name, String(value));
  }
}

export function clear(node: Element) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

export function text(parent: Element, x: number, y: number, content: string, attrs: Attrs = {}) {
  const node = el("text", { x, y, ...attrs }, parent);
  node.textContent = content;
  return node;
}

export function linePath(points: [number, number][]) {
  let d = "";
  for (let i = 0; i < points.length; i++) {
    const [x, y] = points[i];
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
    d += `${d ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
  }
  return d;
}

export function areaPath(upper: [number, number][], lower: [number, number][]) {
  const top = linePath(upper);
  const bottom = lower
    .slice()
    .reverse()
    .map(([x, y]) => `L${x.toFixed(1)},${y.toFixed(1)}`)
    .join("");
  return `${top}${bottom}Z`;
}

export interface Margins {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export interface Frame {
  svg: SVGSVGElement;
  width: number;
  height: number;
  inner: { left: number; top: number; width: number; height: number };
  x: Scale;
  y: Scale;
  plot: SVGGElement;
}

/** Draws in real pixels: the viewBox follows the element size, so text never shrinks. */
export function frame(svg: SVGSVGElement, margins: Margins, xDomain: [number, number], yDomain: [number, number]): Frame {
  const box = svg.getBoundingClientRect();
  const width = Math.max(120, Math.round(box.width || svg.clientWidth || 600));
  const height = Math.max(90, Math.round(box.height || svg.clientHeight || 360));
  clear(svg);
  set(svg, { viewBox: `0 0 ${width} ${height}`, width, height });
  const inner = {
    left: margins.left,
    top: margins.top,
    width: Math.max(10, width - margins.left - margins.right),
    height: Math.max(10, height - margins.top - margins.bottom),
  };
  const x = linear(xDomain, [inner.left, inner.left + inner.width]);
  const y = linear(yDomain, [inner.top + inner.height, inner.top]);
  const plot = el("g", { class: "plot" }, svg);
  return { svg, width, height, inner, x, y, plot };
}

export interface AxisOptions {
  xTicks?: number[];
  yTicks?: number[];
  xFormat?: (value: number) => string;
  yFormat?: (value: number) => string;
  xLabel?: string;
  yLabel?: string;
  grid?: boolean;
  zeroLine?: boolean;
}

export function axes(f: Frame, options: AxisOptions = {}) {
  const group = el("g", { class: "axes" }, f.svg);
  f.svg.insertBefore(group, f.plot);
  const { inner } = f;
  const xTicks = options.xTicks ?? ticks(f.x.domain[0], f.x.domain[1], Math.max(3, Math.round(inner.width / 110)));
  const yTicks = options.yTicks ?? ticks(f.y.domain[0], f.y.domain[1], Math.max(3, Math.round(inner.height / 70)));
  const xFormat = options.xFormat ?? ((value: number) => String(value));
  const yFormat = options.yFormat ?? ((value: number) => String(value));
  for (const value of yTicks) {
    const y = f.y(value);
    if (options.grid !== false) el("line", { x1: inner.left, x2: inner.left + inner.width, y1: y, y2: y, class: "grid" }, group);
    text(group, inner.left - 10, y + 4, yFormat(value), { class: "tick", "text-anchor": "end" });
  }
  for (const value of xTicks) {
    const x = f.x(value);
    el("line", { x1: x, x2: x, y1: inner.top + inner.height, y2: inner.top + inner.height + 5, class: "tick-mark" }, group);
    text(group, x, inner.top + inner.height + 20, xFormat(value), { class: "tick", "text-anchor": "middle" });
  }
  el("line", { x1: inner.left, x2: inner.left + inner.width, y1: inner.top + inner.height, y2: inner.top + inner.height, class: "baseline" }, group);
  if (options.zeroLine) {
    const y0 = f.y(0);
    el("line", { x1: inner.left, x2: inner.left + inner.width, y1: y0, y2: y0, class: "zero" }, group);
  }
  if (options.xLabel) {
    text(group, inner.left + inner.width, inner.top + inner.height + 40, options.xLabel, { class: "label", "text-anchor": "end" });
  }
  if (options.yLabel) {
    text(group, inner.left - 10, inner.top - 14, options.yLabel, { class: "label", "text-anchor": "start" });
  }
  return group;
}

/** Calls draw() now, on resize and when fonts finish loading. */
export function responsive(svg: SVGSVGElement, draw: () => void) {
  let pending = 0;
  let lastWidth = 0;
  let lastHeight = 0;
  const schedule = () => {
    if (pending) return;
    pending = requestAnimationFrame(() => {
      pending = 0;
      const box = svg.getBoundingClientRect();
      if (Math.abs(box.width - lastWidth) < 1 && Math.abs(box.height - lastHeight) < 1) return;
      lastWidth = box.width;
      lastHeight = box.height;
      draw();
    });
  };
  const observer = new ResizeObserver(schedule);
  observer.observe(svg);
  draw();
  const box = svg.getBoundingClientRect();
  lastWidth = box.width;
  lastHeight = box.height;
  document.fonts?.ready.then(() => draw());
  return {
    redraw: () => draw(),
    disconnect: () => observer.disconnect(),
  };
}

/** Dimension line in CAD style: two ticks, an arrowed line and a label. */
export function dimension(parent: Element, x1: number, x2: number, y: number, label: string, attrs: Attrs = {}) {
  const group = el("g", { class: "dimension", ...attrs }, parent);
  el("line", { x1, x2, y1: y, y2: y, class: "dim-line" }, group);
  for (const x of [x1, x2]) el("line", { x1: x, x2: x, y1: y - 7, y2: y + 7, class: "dim-tick" }, group);
  const arrow = 6;
  el("path", { d: `M${x1},${y}l${arrow},-3.2v6.4z`, class: "dim-arrow" }, group);
  el("path", { d: `M${x2},${y}l${-arrow},-3.2v6.4z`, class: "dim-arrow" }, group);
  text(group, (x1 + x2) / 2, y - 10, label, { class: "dim-label", "text-anchor": "middle" });
  return group;
}

export function verticalDimension(parent: Element, x: number, y1: number, y2: number, label: string, attrs: Attrs = {}) {
  const group = el("g", { class: "dimension", ...attrs }, parent);
  el("line", { x1: x, x2: x, y1, y2, class: "dim-line" }, group);
  for (const y of [y1, y2]) el("line", { x1: x - 7, x2: x + 7, y1: y, y2: y, class: "dim-tick" }, group);
  const arrow = 6;
  const top = Math.min(y1, y2);
  const bottom = Math.max(y1, y2);
  el("path", { d: `M${x},${top}l-3.2,${arrow}h6.4z`, class: "dim-arrow" }, group);
  el("path", { d: `M${x},${bottom}l-3.2,${-arrow}h6.4z`, class: "dim-arrow" }, group);
  text(group, x + 12, (y1 + y2) / 2 + 4, label, { class: "dim-label", "text-anchor": "start" });
  return group;
}
