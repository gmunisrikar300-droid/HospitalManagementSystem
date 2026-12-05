import { useState } from "react";
import api, { list } from "../../api/api";
import Notice from "../../components/Notice";
import useLoad from "../../hooks/useLoad";

export default function MyPatients() {
  const [q, setQ] = useState("");
  const pts = useLoad(async () => list(await api.get("/patients/", { params: { q } })), [q]);
  const [open, setOpen] = useState(null);

  const view = async (id) => setOpen((await api.get(`/patients/${id}/`)).data);

  return (
    <>
      <h1>My patients</h1>
      <p className="muted">Only patients allocated to you are listed. Each record you open is written to the audit log.</p>
      <section className="panel">
        <input placeholder="Search name, ID or phone" value={q} onChange={(e) => setQ(e.target.value)} />
        <Notice>{pts.error}</Notice>
        <table>
          <thead><tr><th>ID</th><th>Name</th><th>Date of birth</th><th>Gender</th><th /></tr></thead>
          <tbody>
            {(pts.data || []).map((p) => (
              <tr key={p.id}><td>{p.patient_id}</td><td>{p.full_name}</td><td>{p.date_of_birth}</td><td>{p.gender}</td>
                <td><button className="link" onClick={() => view(p.id)}>Open record</button></td></tr>
            ))}
          </tbody>
        </table>
      </section>
      {open && (
        <section className="panel">
          <h2>{open.full_name} <small className="muted">{open.patient_id}</small></h2>
          <p><strong>Allergies:</strong> {open.allergies || "None recorded"}</p>
          <p><strong>Medical history:</strong> {open.medical_history || "None recorded"}</p>
          <p className="muted">Clinical notes, prescriptions and lab requests are the next modules to build.</p>
          <button className="link" onClick={() => setOpen(null)}>Close</button>
        </section>
      )}
    </>
  );
}
