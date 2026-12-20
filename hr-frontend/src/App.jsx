import { NavLink, Route, Routes } from "react-router-dom";
import Home from "./pages/Home.jsx";
import Detailed from "./pages/Detailed.jsx";
import Indemnite from "./pages/Indemnite.jsx";
import Prediction from "./pages/Prediction.jsx";

const LINKS = [
  { to: "/", label: "Home", end: true },
  { to: "/detailed", label: "Detailed" },
  { to: "/indemnite", label: "Indemnité" },
  { to: "/prediction", label: "Prédiction" },
];

export default function App() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">HR Intelligence</div>
        <nav>
          {LINKS.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.end} className={({ isActive }) => (isActive ? "nav active" : "nav")}>
              {l.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="content">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/detailed" element={<Detailed />} />
          <Route path="/indemnite" element={<Indemnite />} />
          <Route path="/prediction" element={<Prediction />} />
          <Route path="*" element={<p>Page introuvable.</p>} />
        </Routes>
      </main>
    </div>
  );
}
