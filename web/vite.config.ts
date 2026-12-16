import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// En développement, l'API FastAPI tourne sur le port 8000 (uvicorn api.main:app --reload)
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Recharts représente l'essentiel du paquet (≈ 290 ko compressé) : acceptable pour une appli interne
  build: { chunkSizeWarningLimit: 1100 },
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/figures": "http://127.0.0.1:8000",
    },
  },
});
