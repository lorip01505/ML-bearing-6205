/** Port of v4/misure/inseguimento.py `misura` and of the export's `lati_del_calo`, for curves computed in the page. */
export function measureDip(shape: number[], span: number, level = 0.2) {
  const n = shape.length;
  let peakIndex = 0;
  for (let i = 1; i < n; i++) if (shape[i] > shape[peakIndex]) peakIndex = i;
  const sorted = [...shape].sort((a, b) => a - b);
  const percentile30 = sorted[Math.floor(0.3 * (n - 1))];
  const half = 0.5 * (shape[peakIndex] + percentile30);
  const near = Math.floor((3.0 / span) * n);
  const distances: number[] = [];
  const bases: number[] = [];
  for (const direction of [-1, 1]) {
    const side = Array.from({ length: n }, (_, k) => shape[(((peakIndex + direction * k) % n) + n) % n]);
    let start = side.findIndex((value) => value < half);
    if (start <= 0) start = Math.floor(n / 2);
    const base = Math.min(...side.slice(start, start + near));
    const threshold = base + level * (shape[peakIndex] - base);
    let below = side.findIndex((value) => value < threshold);
    if (below <= 0) below = Math.floor(n / 2);
    distances.push(below - 1 + (side[below - 1] - threshold) / (side[below - 1] - side[below]));
    bases.push(base);
  }
  const centre = (peakIndex / n - 0.5) * span;
  const left = centre - (distances[0] / n) * span;
  const right = centre + (distances[1] / n) * span;
  return {
    peak: shape[peakIndex],
    bases: bases as [number, number],
    left,
    right,
    width: Math.min(right - left, span),
    depth: shape[peakIndex] - (bases[0] + bases[1]) / 2,
  };
}
