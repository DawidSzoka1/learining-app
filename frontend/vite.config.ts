import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

// base "./" + routing po hashu: ta sama paczka działa na GitHub Pages (pod /<repo>/), na Caddy i z dysku.
export default defineConfig({
  base: "./",
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      includeAssets: ["icon.svg"],
      manifest: {
        name: "Nauka: algorytmy, DevOps, SRE",
        short_name: "Nauka",
        description: "Lekcje, quizy, powtórki FSRS i plan do czerwca 2028",
        lang: "pl",
        theme_color: "#1f4fd8",
        background_color: "#f5f6f8",
        display: "standalone",
        start_url: "./",
        scope: "./",
        icons: [
          { src: "icon-192.png", sizes: "192x192", type: "image/png" },
          { src: "icon-512.png", sizes: "512x512", type: "image/png" },
          { src: "icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any maskable" },
        ],
      },
      workbox: {
        // content.json też trafia do cache: cała treść działa offline po pierwszym otwarciu.
        globPatterns: ["**/*.{js,css,html,svg,png,json,woff2}"],
        maximumFileSizeToCacheInBytes: 8 * 1024 * 1024,
        navigateFallbackDenylist: [/^\/api\//],
      },
    }),
  ],
  server: { proxy: { "/api": "http://localhost:8080" } },
});
