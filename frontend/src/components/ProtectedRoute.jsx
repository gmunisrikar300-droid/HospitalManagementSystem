import { Navigate } from "react-router-dom";
import { HOME, useAuth } from "../context/AuthContext";

// UI convenience only. The API enforces permissions independently.
export default function ProtectedRoute({ roles, children }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="muted pad">Loading…</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to={HOME[user.role] || "/login"} replace />;
  return children;
}
