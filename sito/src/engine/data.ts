import type { Dips, Film, Life, Physics } from "./types";

type Files = { life: Life; dips: Dips; film: Film; physics: Physics };

const cache = new Map<keyof Files, Promise<unknown>>();

/** JSON files from public/data, relative to the page so the site works from any folder. */
export function load<K extends keyof Files>(name: K): Promise<Files[K]> {
  let found = cache.get(name);
  if (!found) {
    const url = new URL(`${import.meta.env.BASE_URL}data/${name}.json`, document.baseURI);
    found = fetch(url).then((response) => {
      if (!response.ok) throw new Error(`${name}.json: ${response.status}`);
      return response.json();
    });
    cache.set(name, found);
  }
  return found as Promise<Files[K]>;
}

export function asset(path: string) {
  return new URL(`${import.meta.env.BASE_URL}${path}`, document.baseURI).href;
}

/** x positions (mm) of the 128 points of a dip, ball on the pit at 0. */
export function dipPositions(span: number, points = 128) {
  return Array.from({ length: points }, (_, index) => (index / points - 0.5) * span);
}
