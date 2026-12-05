import { useState } from "react";
import { Link } from "react-router-dom";
import api, { errText } from "../../api/api";
import Notice from "../../components/Notice";

const EMPTY = {
  full_name: "", date_of_birth: "", gender: "F", phone: "", email: "", address: "",
  emergency_contact_name: "", emergency_contact_phone: "", allergies: "",
};

export default function PatientRegistration() {
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const [dupes, setDupes] = useState(null);
  const [created, setCreated] = useState(null);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e, confirm = false) => {
    e?.preventDefault();
    setError(""); setCreated(null);
    try {
      const { data } = await api.post("/patients/", { ...form, confirm_not_duplicate: confirm });
      setCreated(data); setDupes(null); setForm(EMPTY);
    } catch (err) {
      if (err.response?.status === 409) { setDupes(err.response.data.duplicates); setError(err.response.data.detail); }
      else setError(errText(err));
    }
  };

  return (
    <>
      <h1>Register patient</h1>
      {created && (
        <Notice kind="ok">
          Registered {created.full_name} as <strong>{created.patient_id}</strong>. <Link to="/reception/book">Book an appointment</Link>
        </Notice>
      )}
      <section className="panel">
        <Notice>{error}</Notice>
        {dupes && (
          <div className="dupes">
            <table>
              <thead><tr><th>ID</th><th>Name</th><th>Date of birth</th><th>Phone</th></tr></thead>
              <tbody>{dupes.map((d) => <tr key={d.id}><td>{d.patient_id}</td><td>{d.full_name}</td><td>{d.date_of_birth}</td><td>{d.phone}</td></tr>)}</tbody>
            </table>
            <button type="button" onClick={() => submit(null, true)}>This is a new patient, register anyway</button>
          </div>
        )}
        <form className="grid" onSubmit={submit}>
          <label>Full name<input value={form.full_name} onChange={set("full_name")} required /></label>
          <label>Date of birth<input type="date" value={form.date_of_birth} onChange={set("date_of_birth")} required /></label>
          <label>Gender<select value={form.gender} onChange={set("gender")}><option value="F">Female</option><option value="M">Male</option><option value="O">Other</option></select></label>
          <label>Phone<input value={form.phone} onChange={set("phone")} required /></label>
          <label>Email<input type="email" value={form.email} onChange={set("email")} /></label>
          <label>Address<input value={form.address} onChange={set("address")} /></label>
          <label>Emergency contact name<input value={form.emergency_contact_name} onChange={set("emergency_contact_name")} /></label>
          <label>Emergency contact phone<input value={form.emergency_contact_phone} onChange={set("emergency_contact_phone")} /></label>
          <label className="wide">Allergies<textarea value={form.allergies} onChange={set("allergies")} rows={2} /></label>
          <div><button>Register patient</button></div>
        </form>
      </section>
    </>
  );
}
