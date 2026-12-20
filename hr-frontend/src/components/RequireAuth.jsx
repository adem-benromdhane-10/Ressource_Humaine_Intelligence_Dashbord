import { Navigate, useLocation } from "react-router-dom";
import { ROLE_LABELS, useAuth } from "../auth.jsx";

// Protège une page : connexion obligatoire, et rôles autorisés si `roles` est fourni.
export default function RequireAuth({ roles, children }) {
  const { user } = useAuth();
  const location = useLocation();
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (roles && !roles.includes(user.role)) {
    return (
      <section className="card">
        <h3>Accès refusé</h3>
        <p>Votre rôle ({ROLE_LABELS[user.role] ?? user.role}) ne permet pas d'ouvrir cette page.</p>
      </section>
    );
  }
  return children;
}
