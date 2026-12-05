import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const LINKS = {
  ADMIN: [["/admin", "Dashboard"], ["/admin/employees", "Employees"]],
  RECEPTIONIST: [["/reception", "Today’s queue"], ["/reception/register", "Register patient"], ["/reception/book", "Book appointment"]],
  DOCTOR: [["/doctor", "My appointments"], ["/doctor/patients", "My patients"]],
};

export default function Sidebar() {
  const { user, logout } = useAuth();
  return (
    <aside className="sidebar">
      <div className="brand">HMS</div>
      <nav>
        {(LINKS[user.role] || []).map(([to, label]) => (
          <NavLink key={to} to={to} end>{label}</NavLink>
        ))}
      </nav>
      <div className="who">
        <strong>{user.first_name || user.username} {user.last_name}</strong>
        <span>{user.employee_id} · {user.role.toLowerCase()}</span>
        <button className="link" onClick={logout}>Sign out</button>
      </div>
    </aside>
  );
}
