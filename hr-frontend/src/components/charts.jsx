import {
  Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart,
  ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, Legend,
} from "recharts";
import { nf } from "../api.js";

export const COLORS = ["#2f6b3a", "#c9a227", "#6aa84f", "#8a6d1d", "#4d8f5b", "#e0c15a", "#1f4d2b", "#b08d1a"];
const fmt = (v) => nf.format(v);

const dim = (selected, label) => (selected?.length && !selected.includes(label) ? 0.3 : 1);

export function Donut({ data, selected, onSelect }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie data={data} dataKey="value" nameKey="label" innerRadius={60} outerRadius={100} label={(e) => fmt(e.value)}
          cursor={onSelect ? "pointer" : undefined} onClick={(_, i) => onSelect?.(data[i].label)}>
          {data.map((d, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} fillOpacity={dim(selected, d.label)} />)}
        </Pie>
        <Tooltip formatter={fmt} />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  );
}

export function Columns({ data, horizontal = false, height = 280, name = "Valeur", selected, onSelect }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout={horizontal ? "vertical" : "horizontal"} margin={{ left: horizontal ? 40 : 0 }}>
        <CartesianGrid strokeDasharray="3 3" />
        {horizontal ? (
          <>
            <XAxis type="number" tickFormatter={fmt} />
            <YAxis type="category" dataKey="label" width={150} />
          </>
        ) : (
          <>
            <XAxis dataKey="label" interval="preserveStartEnd" />
            <YAxis tickFormatter={fmt} />
          </>
        )}
        <Tooltip formatter={fmt} />
        <Bar dataKey="value" name={name} fill={COLORS[0]} cursor={onSelect ? "pointer" : undefined}
          onClick={(_, i) => onSelect?.(data[i].label)}>
          {data.map((d, i) => <Cell key={i} fill={COLORS[0]} fillOpacity={dim(selected, d.label)} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function Trend({ data, name = "Valeur" }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="label" />
        <YAxis tickFormatter={fmt} />
        <Tooltip formatter={fmt} />
        <Line type="monotone" dataKey="value" name={name} stroke={COLORS[1]} strokeWidth={2} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function Scatterplot({ data }) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <ScatterChart>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis type="number" dataKey="hike" name="Augmentation (%)" unit=" %" />
        <YAxis type="number" dataKey="income" name="Salaire mensuel" tickFormatter={fmt} />
        <Tooltip cursor={{ strokeDasharray: "3 3" }} formatter={fmt} />
        <Scatter data={data} fill={COLORS[0]} fillOpacity={0.5} />
      </ScatterChart>
    </ResponsiveContainer>
  );
}
