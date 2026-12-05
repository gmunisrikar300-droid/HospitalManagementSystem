import { createContext, useCallback, useContext, useEffect, useState } from "react";
import api, { refreshAccess, tokens } from "../api/api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export const HOME = { ADMIN: "/admin", RECEPTIONIST: "/reception", DOCTOR: "/doctor" };

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadMe = useCallback(async () => {
    const { data } = await api.get("/auth/me/");
    setUser(data);
    return data;
  }, []);

  useEffect(() => {
    (async () => {
      try {
        if (tokens.refresh()) {
          await refreshAccess();
          await loadMe();
        }
      } catch {
        tokens.clear();
      } finally {
        setLoading(false);
      }
    })();
    const onLogout = () => setUser(null);
    window.addEventListener("hms:logout", onLogout);
    return () => window.removeEventListener("hms:logout", onLogout);
  }, [loadMe]);

  const login = async (username, password) => {
    const { data } = await api.post("/auth/login/", { username, password });
    tokens.set(data.access, data.refresh);
    return loadMe();
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout/", { refresh: tokens.refresh() });
    } catch {
      /* token may already be invalid */
    }
    tokens.clear();
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>;
}
