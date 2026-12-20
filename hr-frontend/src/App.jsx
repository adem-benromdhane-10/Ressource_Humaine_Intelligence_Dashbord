import { NavLink, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { ROLE_LABELS, useAuth } from "./auth.jsx";
import { FiltersProvider } from "./filters.jsx";
import RequireAuth from "./components/RequireAuth.jsx";
import Home from "./pages/Home.jsx";
import Detailed from "./pages/Detailed.jsx";
import Indemnite from "./pages/Indemnite.jsx";
import Prediction from "./pages/Prediction.jsx";
import Login from "./pages/Login.jsx";

const NAMES_ROLES = ["admin", "hr"]; // rôles autorisés à voir les noms d'employés

const LINKS = [
  { to: "/", label: "Home", end: true },
  { to: "/detailed", label: "Detailed" },
  { to: "/indemnite", label: "Indemnité", roles: NAMES_ROLES },
  { to: "/prediction", label: "Prédiction" },
];

export default function App() {
  const { user, logout } = useAuth();
  const location = useLocation();

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace state={{ from: location.pathname }} />} />
      </Routes>
    );
  }

  return (
    <FiltersProvider>
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">HR Intelligence</div>
        <nav>
          {LINKS.filter((l) => !l.roles || l.roles.includes(user.role)).map((l) => (
            <NavLink key={l.to} to={l.to} end={l.end} className={({ isActive }) => (isActive ? "nav active" : "nav")}>
              {l.label}
            </NavLink>
          ))}
        </nav>
        <div className="userbox">
          <div className="user-name">{user.username}</div>
          <div className="user-role">{ROLE_LABELS[user.role] ?? user.role}</div>
          <button onClick={logout}>Se déconnecter</button>
        </div>
      </aside>
      <main className="content">
        <Routes>
          <Route path="/login" element={<Navigate to="/" replace />} />
          <Route path="/" element={<RequireAuth><Home /></RequireAuth>} />
          <Route path="/detailed" element={<RequireAuth><Detailed /></RequireAuth>} />
          <Route path="/indemnite" element={<RequireAuth roles={NAMES_ROLES}><Indemnite /></RequireAuth>} />
          <Route path="/prediction" element={<RequireAuth><Prediction /></RequireAuth>} />
          <Route path="*" element={<p>Page introuvable.</p>} />
        </Routes>
      </main>
    </div>
    </FiltersProvider>
  );
}
