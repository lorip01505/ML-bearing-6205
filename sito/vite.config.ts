import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

// Address of the published site, used by the link previews (og:image) and by the LinkedIn post.
// Change it here when the subdomain is chosen, or set VITE_SITE_URL in the Vercel project, which wins.
// (No .env file: the project's pre-commit check rejects files called .env.)
const SITE_URL = "https://bearing.lorenzopirini.com";
process.env.VITE_SITE_URL ??= SITE_URL;

const page = (name: string) => fileURLToPath(new URL(`./${name}.html`, import.meta.url));

export default defineConfig({
  // Relative paths: the site works from any folder or subdomain
  base: "./",
  build: {
    target: "es2022",
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      input: {
        index: page("index"),
        rig: page("rig"),
        lab: page("lab"),
        print: page("print"),
        social: page("social"),
      },
    },
  },
  server: { port: 4316, strictPort: true },
  preview: { port: 4317, strictPort: true },
  test: {
    include: ["tests/**/*.test.ts"],
    environment: "node",
  },
});
