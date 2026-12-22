import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Relative asset paths: pfb.api serves app/web/dist from its own root, and the page never needs a base path.
export default defineConfig({
  base: "./",
  plugins: [react()],
  build: { outDir: "dist", emptyOutDir: true, sourcemap: false, chunkSizeWarningLimit: 900 },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    css: false,
  },
});
