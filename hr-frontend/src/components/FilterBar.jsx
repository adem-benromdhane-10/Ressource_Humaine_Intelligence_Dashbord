import { useApi } from "../api.js";
import { FILTER_LABELS, useFilters } from "../filters.jsx";

export default function FilterBar() {
  const { filters, toggle, clear, active } = useFilters();
  const { data: options } = useApi("/api/dashboard/filters/options");

  return (
    <div className="filterbar">
      <div className="filter-row">
        <span className="muted">Filtrer :</span>
        {options &&
          Object.keys(FILTER_LABELS).map((key) => (
            <details className="filter" key={key}>
              <summary className={filters[key].length ? "on" : ""}>
                {FILTER_LABELS[key]}
                {filters[key].length ? ` (${filters[key].length})` : ""}
              </summary>
              <div className="filter-menu">
                {options[key].map((v) => (
                  <label key={v} className="check">
                    <input type="checkbox" checked={filters[key].includes(v)} onChange={() => toggle(key, v)} />
                    {v}
                  </label>
                ))}
              </div>
            </details>
          ))}
        {active > 0 && <button onClick={clear}>Réinitialiser</button>}
      </div>
      {active > 0 && (
        <div className="chips">
          {Object.entries(filters).flatMap(([key, vs]) =>
            vs.map((v) => (
              <button key={key + v} className="chip" onClick={() => toggle(key, v)} title="Retirer ce filtre">
                {FILTER_LABELS[key]} : {v} ✕
              </button>
            ))
          )}
        </div>
      )}
      <p className="muted small">Astuce : cliquez sur une barre ou une part de graphique pour filtrer tout le tableau de bord.</p>
    </div>
  );
}
