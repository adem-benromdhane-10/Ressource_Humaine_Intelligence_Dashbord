import { useEffect, useState } from "react";
import { useApi, nf } from "../api.js";
import Status from "../components/Status.jsx";

const LIMIT = 25;

export default function Indemnite() {
  const [search, setSearch] = useState("");
  const [debounced, setDebounced] = useState("");
  const [only, setOnly] = useState("all");
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    const t = setTimeout(() => setDebounced(search), 300);
    return () => clearTimeout(t);
  }, [search]);
  useEffect(() => setOffset(0), [debounced, only]);

  const qs = new URLSearchParams({ search: debounced, only, limit: LIMIT, offset });
  const { data, error, loading } = useApi(`/api/dashboard/employees?${qs}`);
  const last = data ? Math.min(offset + LIMIT, data.total) : 0;

  return (
    <>
      <h1>Indemnité</h1>
      <div className="toolbar">
        <input placeholder="Rechercher un employé…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select value={only} onChange={(e) => setOnly(e.target.value)}>
          <option value="all">Tous les employés</option>
          <option value="promotion">Promotion due</option>
          <option value="retrenched">Licenciement prévu</option>
        </select>
      </div>
      <Status loading={loading && !data} error={error} />
      {data && (
        <section className="card wide">
          <table>
            <thead>
              <tr><th>N°</th><th>Nom</th><th>Salaire mensuel</th><th>Promotion due</th><th>Licenciement prévu</th></tr>
            </thead>
            <tbody>
              {data.items.map((e) => (
                <tr key={e.employee_number}>
                  <td>{e.employee_number}</td>
                  <td>{e.name}</td>
                  <td className="num">{nf.format(e.monthly_income)}</td>
                  <td>{e.due_to_promotion ? "Oui" : "Non"}</td>
                  <td>{e.retrenched ? "Oui" : "Non"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="pager">
            <span>{data.total === 0 ? "Aucun résultat" : `${offset + 1}–${last} sur ${nf.format(data.total)}`}</span>
            <button disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - LIMIT))}>Précédent</button>
            <button disabled={last >= data.total} onClick={() => setOffset(offset + LIMIT)}>Suivant</button>
          </div>
        </section>
      )}
    </>
  );
}
