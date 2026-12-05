import { useEffect, useState } from "react";
import api, { errText, list } from "../../api/api";
import Notice from "../../components/Notice";
import useLoad from "../../hooks/useLoad";

export default function AppointmentBooking() {
  const depts = useLoad(async () => list(await api.get("/departments/?active=1")));
  const [q, setQ] = useState("");
  const [results, setResults] = useState([]);
  const [patient, setPatient] = useState(null);
  const [dept, setDept] = useState("");
  const [doctors, setDoctors] = useState([]);
  const [doctor, setDoctor] = useState("");
  const [when, setWhen] = useState("");
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  const search = async (e) => {
    e.preventDefault();
    try { setResults(list(await api.get("/patients/", { params: { q } }))); setError(""); }
    catch (err) { setError(errText(err)); }
  };

  useEffect(() => {
    setDoctor(""); setDoctors([]);
    if (!dept) return;
    api.get(`/departments/${dept}/doctors/`).then((r) => setDoctors(r.data)).catch((e) => setError(errText(e)));
  }, [dept]);

  const book = async (e) => {
    e.preventDefault();
    setError(""); setOk("");
    try {
      const { data } = await api.post("/appointments/", {
        patient: patient.id, department: Number(dept), doctor: Number(doctor),
        scheduled_at: new Date(when).toISOString(), reason,
      });
      setOk(`Booked ${data.patient_name} with ${data.doctor_name} on ${new Date(data.scheduled_at).toLocaleString()}.`);
      setWhen(""); setReason("");
    } catch (err) { setError(errText(err)); }
  };

  return (
    <>
      <h1>Book appointment</h1>
      <Notice>{error}</Notice><Notice kind="ok">{ok}</Notice>
      <section className="panel">
        <h2>1. Find patient</h2>
        <form className="row" onSubmit={search}>
          <input placeholder="Name, patient ID or phone" value={q} onChange={(e) => setQ(e.target.value)} required />
          <button>Search</button>
        </form>
        {patient ? (
          <p>Selected: <strong>{patient.full_name}</strong> ({patient.patient_id}) <button className="link" onClick={() => setPatient(null)}>Change</button></p>
        ) : (
          <table>
            <tbody>
              {results.map((p) => (
                <tr key={p.id}><td>{p.patient_id}</td><td>{p.full_name}</td><td>{p.date_of_birth}</td><td>{p.phone}</td>
                  <td><button className="link" onClick={() => setPatient(p)}>Select</button></td></tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
      <section className="panel">
        <h2>2. Choose doctor and time</h2>
        <form className="grid" onSubmit={book}>
          <label>Department
            <select value={dept} onChange={(e) => setDept(e.target.value)} required>
              <option value="">Select…</option>
              {(depts.data || []).map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </label>
          <label>Doctor
            <select value={doctor} onChange={(e) => setDoctor(e.target.value)} required disabled={!dept}>
              <option value="">{dept && doctors.length === 0 ? "No active doctors in this department" : "Select…"}</option>
              {doctors.map((d) => <option key={d.id} value={d.id}>{d.name}{d.specialties.length ? ` (${d.specialties.join(", ")})` : ""}</option>)}
            </select>
          </label>
          <label>Date and time<input type="datetime-local" value={when} onChange={(e) => setWhen(e.target.value)} required /></label>
          <label>Reason<input value={reason} onChange={(e) => setReason(e.target.value)} /></label>
          <div><button disabled={!patient}>Book appointment</button></div>
        </form>
      </section>
    </>
  );
}
