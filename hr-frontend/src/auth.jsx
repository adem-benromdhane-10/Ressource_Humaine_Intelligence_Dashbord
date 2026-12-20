import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiLogin, getToken, setToken } from "./api.js";

const USER_KEY = "hr_user";
const AuthContext = createContext(null);

export const ROLE_LABELS = { admin: "Administrateur", hr: "Ressources humaines", manager: "Manager" };

// La session est gardée dans sessionStorage : elle disparaît quand l'onglet est fermé.
export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return getToken() ? JSON.parse(sessionStorage.getItem(USER_KEY)) : null;
    } catch {
      return null;
    }
  });

  const logout = useCallback(() => {
    setToken(null);
    sessionStorage.removeItem(USER_KEY);
    setUser(null);
  }, []);

  useEffect(() => {
    window.addEventListener("auth:expired", logout);
    return () => window.removeEventListener("auth:expired", logout);
  }, [logout]);

  const login = useCallback(async (username, password) => {
    const data = await apiLogin(username, password);
    setToken(data.access_token);
    sessionStorage.setItem(USER_KEY, JSON.stringify(data.user));
    setUser(data.user);
  }, []);

  return <AuthContext.Provider value={{ user, login, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
