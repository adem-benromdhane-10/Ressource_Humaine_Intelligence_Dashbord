export default function Status({ loading, error }) {
  if (loading) return <p className="muted">Chargement…</p>;
  if (error) return <p className="error">{error}</p>;
  return null;
}
