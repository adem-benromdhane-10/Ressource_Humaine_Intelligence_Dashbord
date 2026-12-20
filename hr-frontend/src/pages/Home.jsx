import { useApi, nf, pct } from "../api.js";
import Kpi from "../components/Kpi.jsx";
import Card from "../components/Card.jsx";
import Status from "../components/Status.jsx";
import { Columns, Donut } from "../components/charts.jsx";

export default function Home() {
  const { data: k, error, loading } = useApi("/api/dashboard/kpis");
  return (
    <>
      <h1>Home</h1>
      <Status loading={loading} error={error} />
      {k && (
        <div className="kpis">
          <Kpi label="Total employees" value={nf.format(k.total_employees)} />
          <Kpi label="Total Male" value={nf.format(k.male)} sub={pct(k.pct_male)} />
          <Kpi label="Total Female" value={nf.format(k.female)} sub={pct(k.pct_female)} />
          <Kpi label="On service" value={nf.format(k.on_service)} sub={pct(k.pct_on_service)} />
          <Kpi label="Retrenchment" value={nf.format(k.off_services)} sub={pct(k.pct_retrenchement)} />
          <Kpi label="Due to promotion" value={nf.format(k.due_to_promotion)} sub={pct(k.pct_due_to_promotion)} />
          <Kpi label="Not due to promotion" value={nf.format(k.not_due_to_promotion)} sub={pct(k.pct_not_due_to_promotion)} />
        </div>
      )}
      <div className="grid">
        <Card title="Distance from office" path="/api/dashboard/distance">{(d) => <Donut data={d} />}</Card>
        <Card title="Total Employees by JobLevel" path="/api/dashboard/job-level">
          {(d) => <Columns data={d} name="Employés" />}
        </Card>
        <Card title="Total Employees by Service (ancienneté)" path="/api/dashboard/service" wide>
          {(d) => <Columns data={d} name="Employés" />}
        </Card>
        <Card title="Employés par tranche d'âge" path="/api/dashboard/age-groups">
          {(d) => <Columns data={d} name="Employés" />}
        </Card>
      </div>
    </>
  );
}
