import { useApi } from "../api.js";
import { useFilters } from "../filters.jsx";

// Carte avec titre ; applique les filtres en cours ; affiche chargement / erreur.
export default function Card({ title, path, children, wide }) {
  const { withFilters } = useFilters();
  const { data, error, loading } = useApi(withFilters(path));
  return (
    <section className={wide ? "card wide" : "card"}>
      <h3>{title}</h3>
      {loading && !data && <p className="muted">Chargement…</p>}
      {error && <p className="error">{error}</p>}
      {data && children(data)}
    </section>
  );
}
