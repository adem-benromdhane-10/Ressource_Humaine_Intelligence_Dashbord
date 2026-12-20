import { useState } from "react";
import { apiPost, useApi, pct } from "../api.js";

const ROLES = [
  "Healthcare Representative", "Human Resources", "Laboratory Technician", "Manager",
  "Manufacturing Director", "Research Director", "Research Scientist", "Sales Executive", "Sales Representative",
];

const SELECTS = [
  { name: "OverTime", label: "Heures supplémentaires", options: ["No", "Yes"] },
  { name: "BusinessTravel", label: "Déplacements", options: ["Non-Travel", "Travel_Rarely", "Travel_Frequently"] },
  { name: "JobRole", label: "Poste", options: ROLES },
];

const NUMBERS = [
  { name: "JobLevel", label: "Niveau de poste (1-5)", min: 1, max: 5 },
  { name: "MonthlyIncome", label: "Salaire mensuel", min: 0, max: 100000 },
  { name: "StockOptionLevel", label: "Stock options (0-3)", min: 0, max: 3 },
  { name: "JobSatisfaction", label: "Satisfaction au travail (1-4)", min: 1, max: 4 },
  { name: "EnvironmentSatisfaction", label: "Satisfaction environnement (1-4)", min: 1, max: 4 },
  { name: "JobInvolvement", label: "Implication (1-4)", min: 1, max: 4 },
  { name: "WorkLifeBalance", label: "Équilibre vie pro/perso (1-4)", min: 1, max: 4 },
  { name: "NumCompaniesWorked", label: "Entreprises précédentes", min: 0, max: 20 },
  { name: "TotalWorkingYears", label: "Années d'expérience totale", min: 0, max: 50 },
  { name: "YearsAtCompany", label: "Années dans l'entreprise", min: 0, max: 50 },
  { name: "YearsInCurrentRole", label: "Années dans le poste actuel", min: 0, max: 50 },
  { name: "YearsSinceLastPromotion", label: "Années depuis la dernière promotion", min: 0, max: 50 },
  { name: "YearsWithCurrManager", label: "Années avec le manager actuel", min: 0, max: 50 },
  { name: "DistanceFromHome", label: "Distance domicile-travail (km)", min: 0, max: 100 },
];

const DEFAULTS = {
  OverTime: "No", BusinessTravel: "Travel_Rarely", JobRole: "Sales Executive",
  JobLevel: 2, MonthlyIncome: 5000, StockOptionLevel: 1, JobSatisfaction: 3, EnvironmentSatisfaction: 3,
  JobInvolvement: 3, WorkLifeBalance: 3, NumCompaniesWorked: 2, TotalWorkingYears: 8, YearsAtCompany: 5,
  YearsInCurrentRole: 3, YearsSinceLastPromotion: 1, YearsWithCurrManager: 3, DistanceFromHome: 8,
};

export default function Prediction() {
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
    <>
      <h1>Prédiction du risque de départ</h1>
      <p className="muted">
        Outil d'aide à l'analyse, à usage expérimental. Le résultat ne doit jamais servir seul à décider du sort d'un employé.
      </p>
      <div className="split">
        <form className="card" onSubmit={submit}>
          <h3>Profil de l'employé</h3>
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
                justes (ROC-AUC {info.data.test_metrics.roc_auc}).
              </p>
            </section>
          )}
        </div>
      </div>
    </>
  );
}
