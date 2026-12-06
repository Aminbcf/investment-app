import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

// The production build is emitted straight into the Python package so
// `uv run invest-agent serve` serves it without needing Node at runtime.
export default defineConfig({
  plugins: [react()],
  base: "/",
  server: {
    port: 5173,
    proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: true } },
  },
  build: {
    outDir: fileURLToPath(new URL("../src/investment_agent/static", import.meta.url)),
    emptyOutDir: true,
  },
});
