import { defineConfig } from "vite";
export default defineConfig({
  server: {
    proxy: {
      "/api": {
        target: process.env.API || "http://127.0.0.1:8000",
        ws: true,
        rewrite: (p) => p.slice(4),
      },
    },
  },
});
