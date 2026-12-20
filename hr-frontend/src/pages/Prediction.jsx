import { useState } from "react";
import { apiPost, useApi, pct } from "../api.js";
import { DEFAULTS, NUMBERS, SELECTS } from "../model.js";

function Single() {
  const [form, setForm] = useState(DEFAULTS);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const info = useApi("/api/model-info");

  const set = (name, value) => setForm((f) => ({ ...f, [name]: value }));

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const payload = { ...form };
      NUMBERS.forEach((n) => (payload[n.name] = Number(payload[n.name])));
      setResult(await apiPost("/api/predict", payload));
    } catch (err) {
      setResult(null);
      setError(err instanceof TypeError ? "API injoignable. Lancez hr-api (port 8000)." : err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="split">
      <form className="card" onSubmit={submit}>
        <h3>Profil de l'employé</h3>
        <p className="muted small">N'importe quel employé : il n'a pas besoin d'appartenir au jeu de données d'origine.</p>
        <div className="form-grid">
          {SELECTS.map((f) => (
            <label key={f.name}>
              {f.label}
              <select value={form[f.name]} onChange={(e) => set(f.name, e.target.value)}>
                {f.options.map((o) => <option key={o}>{o}</option>)}
              </select>
            </label>
          ))}
          {NUMBERS.map((f) => (
            <label key={f.name}>
              {f.label}
              <input type="number" min={f.min} max={f.max} value={form[f.name]} onChange={(e) => set(f.name, e.target.value)} required />
            </label>
          ))}
        </div>
        <button className="primary" disabled={busy}>{busy ? "Calcul…" : "Prédire"}</button>
      </form>

      <div>
        <section className="card">
          <h3>Résultat</h3>
          {error && <p className="error">{error}</p>}
          {!result && !error && <p className="muted">Remplissez le formulaire puis cliquez sur « Prédire ».</p>}
          {result && (
            <>
              <div className={result.prediction === "Yes" ? "verdict risk" : "verdict ok"}>
                {result.prediction === "Yes" ? "Risque de départ élevé" : "Risque de départ faible"}
              </div>
              <div className="gauge">
                <div className="gauge-fill" style={{ width: `${result.attrition_score * 100}%` }} />
                <div className="gauge-threshold" style={{ left: `${result.threshold * 100}%` }} />
              </div>
              <p>Score : <strong>{pct(result.attrition_score)}</strong> · seuil de décision : {pct(result.threshold)}</p>
              <p>{result.explanation}</p>
              {result.factors?.length > 0 && (
                <>
                  <h3>Ce qui pèse le plus</h3>
                  <ul className="factors">
                    {result.factors.map((f) => (
                      <li key={f.group} className={f.direction === "increase" ? "up" : "down"}>
                        <span className="arrow">{f.direction === "increase" ? "▲" : "▼"}</span>
                        <span>
                          <strong>{f.label}</strong>
                          <small>{f.direction === "increase" ? "augmente" : "diminue"} le score · {f.details.join(", ")}</small>
                        </span>
                      </li>
                    ))}
                  </ul>
                  <p className="muted small">
                    Comparaison avec un employé moyen du jeu d'entraînement. Ce sont des associations statistiques,
                    pas des causes.
                  </p>
                </>
              )}
              <p className="muted">{result.disclaimer}</p>
            </>
          )}
        </section>
        {info.data && (
          <section className="card">
            <h3>À propos du modèle</h3>
            <p>{info.data.model_name} · {info.data.features.length} variables</p>
            <p className="muted">
              Sur le jeu de test : {pct(info.data.test_metrics.recall)} des départs détectés, {pct(info.data.test_metrics.precision)} d'alertes
              justes (ROC-AUC {info.data.test_metrics.roc_auc}). Entraîné sur 1 470 employés : le résultat est moins fiable
              pour des profils très différents de ceux-là.
            </p>
          </section>
        )}
      </div>
    </div>
  );
}

export default function Prediction() {
  return (
    <>
      <h1>Prédiction du risque de départ</h1>
      <p className="muted">
        Outil d'aide à l'analyse, à usage expérimental. Le résultat ne doit jamais servir seul à décider du sort d'un employé.
      </p>
      <Single />
    </>
  );
}
