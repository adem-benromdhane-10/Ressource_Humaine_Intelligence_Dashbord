import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En développement, les appels /api/... sont redirigés vers l'API Python (hr-api, port 8000).
// Avantage : pas de problème CORS et une seule adresse à ouvrir dans le navigateur.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
