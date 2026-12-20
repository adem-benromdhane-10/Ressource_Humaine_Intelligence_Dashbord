import { useApi } from "../api.js";

// Carte avec titre ; affiche chargement / erreur ; passe les données au rendu.
export default function Card({ title, path, children, wide }) {
  const { data, error, loading } = useApi(path);
  return (
    <section className={wide ? "card wide" : "card"}>
      <h3>{title}</h3>
      {loading && <p className="muted">Chargement…</p>}
      {error && <p className="error">{error}</p>}
      {data && children(data)}
    </section>
  );
}
