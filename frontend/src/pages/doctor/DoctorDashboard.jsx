import { useState } from "react";
import api, { errText, list } from "../../api/api";
import Notice from "../../components/Notice";
import StatusChip from "../../components/StatusChip";
import useLoad from "../../hooks/useLoad";

export default function DoctorDashboard() {
  const [date, setDate] = useState(new Date().toLocaleDateString("en-CA"));
  const [error, setError] = useState("");
  const appts = useLoad(async () => list(await api.get(`/appointments/?date=${date}`)), [date]);

  const act = async (id, action) => {
    try { await api.post(`/appointments/${id}/${action}/`); setError(""); appts.reload(); }
    catch (e) { setError(errText(e)); }
  };

  return (
    <>
      <h1>My appointments</h1>
      <section className="panel">
        <div className="row"><label>Date<input type="date" value={date} onChange={(e) => setDate(e.target.value)} /></label></div>
        <Notice>{error || appts.error}</Notice>
        {appts.data?.length === 0 && <p className="muted">Nothing scheduled for this date.</p>}
        <table>
          <thead><tr><th>Time</th><th>Patient</th><th>Reason</th><th>Queue</th><th>Status</th><th /></tr></thead>
          <tbody>
            {(appts.data || []).map((a) => (
              <tr key={a.id}>
                <td>{new Date(a.scheduled_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</td>
                <td>{a.patient_name}<br /><small className="muted">{a.patient_code}</small></td>
                <td>{a.reason || "—"}</td><td>{a.queue_number ?? "—"}</td>
                <td><StatusChip status={a.status} /></td>
                <td className="actions">
                  {a.status === "CHECKED_IN" && <button onClick={() => act(a.id, "start")}>Start consultation</button>}
                  {a.status === "IN_CONSULTATION" && <button onClick={() => act(a.id, "complete")}>Complete</button>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
