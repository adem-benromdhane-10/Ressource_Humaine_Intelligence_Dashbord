import { useApi, nf } from "../api.js";
import Kpi from "../components/Kpi.jsx";
import Card from "../components/Card.jsx";
import Status from "../components/Status.jsx";
import { Columns, Scatterplot, Trend } from "../components/charts.jsx";

export default function Detailed() {
  const { data: k, error, loading } = useApi("/api/dashboard/kpis");
  return (
    <>
      <h1>Detailed</h1>
      <Status loading={loading} error={error} />
      {k && (
        <div className="kpis">
          <Kpi label="Masse salariale mensuelle" value={nf.format(k.payroll_monthly)} />
          <Kpi label="Salaire moyen" value={nf.format(k.average_salary)} />
          <Kpi label="Salaire maximal" value={nf.format(k.max_salary)} />
          {k.top_salary_employee && <Kpi label="Top salary" value={k.top_salary_employee} />}
        </div>
      )}
      <div className="grid">
        <Card title="Salaires par département" path="/api/dashboard/salary/by-department">
          {(d) => <Columns data={d} horizontal height={220} name="Masse salariale" />}
        </Card>
        <Card title="Salaires par domaine d'étude" path="/api/dashboard/salary/by-education-field">
          {(d) => <Columns data={d} name="Masse salariale" />}
        </Card>
        <Card title="Salaires par poste" path="/api/dashboard/salary/by-job-role" wide>
          {(d) => <Columns data={d} horizontal height={340} name="Masse salariale" />}
        </Card>
        <Card title="Masse salariale selon l'ancienneté" path="/api/dashboard/salary/by-years-at-company">
          {(d) => <Trend data={d} name="Masse salariale" />}
        </Card>
        <Card title="Augmentation (%) et salaire mensuel" path="/api/dashboard/salary/vs-hike">
          {(d) => <Scatterplot data={d} />}
        </Card>
      </div>
    </>
  );
}
