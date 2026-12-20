import { createContext, useCallback, useContext, useMemo, useState } from "react";

export const FILTER_LABELS = {
  department: "Département",
  job_role: "Poste",
  gender: "Genre",
  age_group: "Tranche d'âge",
  distance_type: "Distance",
  job_level: "Niveau",
  education_field: "Domaine d'étude",
};

const EMPTY = Object.fromEntries(Object.keys(FILTER_LABELS).map((k) => [k, []]));
const FiltersContext = createContext(null);

// Filtres partagés par les pages Home et Detailed (comme les segments d'un rapport Power BI)
export function FiltersProvider({ children }) {
  const [filters, setFilters] = useState(EMPTY);

  const toggle = useCallback((key, value) => {
    setFilters((f) => ({
      ...f,
      [key]: f[key].includes(value) ? f[key].filter((v) => v !== value) : [...f[key], value],
    }));
  }, []);

  const clear = useCallback(() => setFilters(EMPTY), []);

  const value = useMemo(() => {
    const withFilters = (path) => {
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([k, vs]) => vs.forEach((v) => params.append(k, v)));
      const q = params.toString();
      return q ? `${path}${path.includes("?") ? "&" : "?"}${q}` : path;
    };
    const active = Object.values(filters).reduce((n, vs) => n + vs.length, 0);
    return { filters, toggle, clear, withFilters, active };
  }, [filters, toggle, clear]);

  return <FiltersContext.Provider value={value}>{children}</FiltersContext.Provider>;
}

export function useFilters() {
  return useContext(FiltersContext);
}
