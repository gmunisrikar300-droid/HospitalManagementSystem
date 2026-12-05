import { useState } from "react";
import api, { errText, list } from "../../api/api";
import Notice from "../../components/Notice";
import useLoad from "../../hooks/useLoad";

export default function AdminDashboard() {
  const depts = useLoad(async () => list(await api.get("/departments/")));
  const logs = useLoad(async () => list(await api.get("/audit-logs/")).slice(0, 10));
  const [form, setForm] = useState({ name: "", code: "" });
  const [error, setError] = useState("");

  const add = async (e) => {
    e.preventDefault();
    try {
      await api.post("/departments/", form);
      setForm({ name: "", code: "" });
      setError("");
      depts.reload();
    } catch (err) { setError(errText(err)); }
  };
  const toggle = async (d) => {
    await api.patch(`/departments/${d.id}/`, { is_active: !d.is_active });
    depts.reload();
  };

  return (
    <>
      <h1>Administration</h1>
      <section className="panel">
        <h2>Departments</h2>
        <p className="muted">New departments appear in reception booking immediately. No code change needed.</p>
        <Notice>{error || depts.error}</Notice>
        <form className="row" onSubmit={add}>
          <input placeholder="Department name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          <input placeholder="Code (e.g. NEURO)" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} required />
          <button>Add department</button>
        </form>
        <table>
          <thead><tr><th>Name</th><th>Code</th><th>Status</th><th /></tr></thead>
          <tbody>
            {(depts.data || []).map((d) => (
              <tr key={d.id}>
                <td>{d.name}</td><td>{d.code}</td>
                <td>{d.is_active ? "Active" : "Inactive"}</td>
                <td><button className="link" onClick={() => toggle(d)}>{d.is_active ? "Deactivate" : "Activate"}</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Recent audit events</h2>
        <Notice>{logs.error}</Notice>
        <table>
          <thead><tr><th>Time</th><th>User</th><th>Action</th><th>Object</th></tr></thead>
          <tbody>
            {(logs.data || []).map((l) => (
              <tr key={l.id}>
                <td>{new Date(l.created_at).toLocaleString()}</td><td>{l.username || "—"}</td>
                <td>{l.action}</td><td>{l.object_type} {l.object_id}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
