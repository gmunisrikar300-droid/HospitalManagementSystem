import { useState } from "react";
import api, { errText, list } from "../../api/api";
import Notice from "../../components/Notice";
import useLoad from "../../hooks/useLoad";

const ROLES = ["RECEPTIONIST", "DOCTOR", "NURSE", "LAB", "PHARMACIST", "BILLING", "ADMIN"];
const EMPTY = { username: "", first_name: "", last_name: "", email: "", password: "", role: "RECEPTIONIST", phone: "", departments: [] };

export default function EmployeeManagement() {
  const emps = useLoad(async () => list(await api.get("/employees/")));
  const depts = useLoad(async () => list(await api.get("/departments/?active=1")));
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const pickDepts = (e) => setForm({ ...form, departments: [...e.target.selectedOptions].map((o) => Number(o.value)) });

  const create = async (e) => {
    e.preventDefault();
    setError(""); setOk("");
    try {
      const { data } = await api.post("/employees/", form);
      setOk(`Created ${data.employee_id} (${data.username}).`);
      setForm(EMPTY);
      emps.reload();
    } catch (err) { setError(errText(err)); }
  };

  const toggle = async (emp) => {
    try {
      await api.post(`/employees/${emp.id}/${emp.is_active_employee ? "deactivate" : "activate"}/`);
      emps.reload();
    } catch (err) { setError(errText(err)); }
  };

  const deptName = (id) => (depts.data || []).find((d) => d.id === id)?.name || id;

  return (
    <>
      <h1>Employees</h1>
      <section className="panel">
        <h2>Add employee</h2>
        <Notice>{error}</Notice><Notice kind="ok">{ok}</Notice>
        <form className="grid" onSubmit={create}>
          <label>Username<input value={form.username} onChange={set("username")} required /></label>
          <label>Temporary password<input type="password" value={form.password} onChange={set("password")} required autoComplete="new-password" /></label>
          <label>First name<input value={form.first_name} onChange={set("first_name")} /></label>
          <label>Last name<input value={form.last_name} onChange={set("last_name")} /></label>
          <label>Email<input type="email" value={form.email} onChange={set("email")} /></label>
          <label>Phone<input value={form.phone} onChange={set("phone")} /></label>
          <label>Role<select value={form.role} onChange={set("role")}>{ROLES.map((r) => <option key={r}>{r}</option>)}</select></label>
          <label>Departments (hold Ctrl/Cmd for several)
            <select multiple value={form.departments.map(String)} onChange={pickDepts}>
              {(depts.data || []).map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </label>
          <div><button>Create employee</button></div>
        </form>
      </section>
      <section className="panel">
        <Notice>{emps.error}</Notice>
        <table>
          <thead><tr><th>ID</th><th>Name</th><th>Username</th><th>Role</th><th>Departments</th><th>Status</th><th /></tr></thead>
          <tbody>
            {(emps.data || []).map((e) => (
              <tr key={e.id}>
                <td>{e.employee_id}</td><td>{e.first_name} {e.last_name}</td><td>{e.username}</td><td>{e.role}</td>
                <td>{e.departments.map(deptName).join(", ") || "—"}</td>
                <td>{e.is_active_employee ? "Active" : "Deactivated"}</td>
                <td><button className="link" onClick={() => toggle(e)}>{e.is_active_employee ? "Deactivate" : "Reactivate"}</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
