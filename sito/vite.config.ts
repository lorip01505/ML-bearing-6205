import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

// Address of the published site, used by the link previews (og:image) and by the LinkedIn post.
// Change it here when the subdomain is chosen, or set VITE_SITE_URL in the Vercel project, which wins.
// (No .env file: the project's pre-commit check rejects files called .env.)
const SITE_URL = "https://bearing.lorenzopirini.com";
process.env.VITE_SITE_URL ??= SITE_URL;

// The project's code on GitHub: every "Code on GitHub" link points here (%VITE_REPO_URL% in the pages).
// Change it here if the repository gets another name, or set VITE_REPO_URL in the Vercel project.
const REPO_URL = "https://github.com/lorip01505/diagnostica-AI";
process.env.VITE_REPO_URL ??= REPO_URL;

// The 6205 logo, written into the pages wherever they say <!-- logo -->: drawn with the page,
// so it never flashes, and coloured by the text around it (currentColor).
const LOGO = readFileSync(new URL("./src/brand/logo-6205.svg", import.meta.url), "utf8").trim();

const page = (name: string) => fileURLToPath(new URL(`./${name}.html`, import.meta.url));

export default defineConfig({
  // Relative paths: the site works from any folder or subdomain
  base: "./",
  plugins: [{ name: "logo-6205", transformIndexHtml: (html: string) => html.replaceAll("<!-- logo -->", LOGO) }],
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
