import { useState } from "react";
import api, { errText, list } from "../../api/api";
import Notice from "../../components/Notice";
import StatusChip from "../../components/StatusChip";
import useLoad from "../../hooks/useLoad";

const today = () => new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD, local

export default function ReceptionDashboard() {
  const [date, setDate] = useState(today());
  const [error, setError] = useState("");
  const appts = useLoad(async () => list(await api.get(`/appointments/?date=${date}`)), [date]);

  const act = async (id, action, body) => {
    try {
      await api.post(`/appointments/${id}/${action}/`, body);
      setError("");
      appts.reload();
    } catch (e) { setError(errText(e)); }
  };

  return (
    <>
      <h1>Appointments</h1>
      <section className="panel">
        <div className="row"><label>Date<input type="date" value={date} onChange={(e) => setDate(e.target.value)} /></label></div>
        <Notice>{error || appts.error}</Notice>
        {appts.data?.length === 0 && <p className="muted">No appointments on this date. Book one from “Book appointment”.</p>}
        <table>
          <thead><tr><th>Time</th><th>Patient</th><th>Doctor</th><th>Department</th><th>Queue</th><th>Status</th><th /></tr></thead>
          <tbody>
            {(appts.data || []).map((a) => (
              <tr key={a.id}>
                <td>{new Date(a.scheduled_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</td>
                <td>{a.patient_name}<br /><small className="muted">{a.patient_code}</small></td>
                <td>{a.doctor_name}</td><td>{a.department_name}</td>
                <td>{a.queue_number ?? "—"}</td>
                <td><StatusChip status={a.status} /></td>
                <td className="actions">
                  {a.status === "SCHEDULED" && <button className="link" onClick={() => act(a.id, "check-in")}>Check in</button>}
                  {["SCHEDULED", "CHECKED_IN"].includes(a.status) && (
                    <button className="link danger" onClick={() => window.confirm("Cancel this appointment?") && act(a.id, "cancel", { reason: "Cancelled at reception" })}>Cancel</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
