export const clamp = (value: number, low = 0, high = 1) => Math.min(high, Math.max(low, value));

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export const smoothstep = (edge0: number, edge1: number, x: number) => {
  const t = clamp((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
};

/** Same curve as the site's CSS --ease, close enough for scroll-driven motion. */
export const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

export const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);

/** 0 outside [start, end], 1 inside, with soft edges of width `soft`. */
export const windowed = (t: number, start: number, end: number, soft = 0.08) =>
  smoothstep(start - soft, start, t) * (1 - smoothstep(end, end + soft, t));

export function linear(domain: [number, number], range: [number, number]) {
  const [d0, d1] = domain;
  const [r0, r1] = range;
  const scale = (value: number) => r0 + ((value - d0) / (d1 - d0 || 1)) * (r1 - r0);
  scale.invert = (pixel: number) => d0 + ((pixel - r0) / (r1 - r0 || 1)) * (d1 - d0);
  scale.domain = domain;
  scale.range = range;
  return scale;
}

export type Scale = ReturnType<typeof linear>;

/** Round tick values: 1, 2 or 5 times a power of ten. */
export function ticks(low: number, high: number, count = 5): number[] {
  const span = high - low;
  if (!(span > 0)) return [low];
  const raw = span / Math.max(1, count);
  const power = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * power).find((s) => span / s <= count + 0.5) ?? 10 * power;
  const first = Math.ceil(low / step - 1e-9) * step;
  const values: number[] = [];
  for (let value = first; value <= high + step * 1e-9; value += step) values.push(Number(value.toFixed(10)));
  return values;
}

export function mean(values: number[]) {
  return values.reduce((sum, value) => sum + value, 0) / (values.length || 1);
}

/** Linear interpolation inside sorted x values. */
export function interpolate(xs: number[], ys: number[], x: number) {
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  let i = 1;
  while (xs[i] < x) i++;
  const t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]);
  return lerp(ys[i - 1], ys[i], t);
}

/** Blend two curves point by point. */
export function blendCurves(a: number[], b: number[], t: number) {
  return a.map((value, index) => lerp(value, b[index], t));
}

/** Seeded random numbers, so that every visit draws the same picture. */
export function seeded(seed: number) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let x = state;
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
