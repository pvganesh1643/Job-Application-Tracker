import { useEffect, useState } from "react";

const API = "http://localhost:8000";
const STATUSES = ["Applied", "Interview", "Offer", "Rejected"];
const today = () => new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD
const emptyForm = () => ({ company: "", role: "", applied_on: today(), status: "Applied" });

export default function App() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(emptyForm());
  const [filter, setFilter] = useState("All");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function request(path, options) {
    try {
      const res = await fetch(API + path, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        setError(typeof body.detail === "string" ? body.detail : "The server rejected the request.");
        return null;
      }
      setError("");
      return await res.json();
    } catch {
      setError("Request failed. Check that the backend is running on port 8000.");
      return null;
    }
  }

  async function load() {
    const data = await request("/applications");
    if (data) setItems(data);
  }

  useEffect(() => { load(); }, []);

  async function add(e) {
    e.preventDefault();
    const saved = await request("/applications", { method: "POST", body: JSON.stringify(form) });
    if (saved) { setForm(emptyForm()); load(); }
  }

  async function importCsv(e) {
    const input = e.target;
    const file = input.files[0];
    if (!file) return;
    setMessage("");
    const result = await request("/import", { method: "POST", body: JSON.stringify({ text: await file.text() }) });
    input.value = ""; // lets you pick the same file again
    if (result) {
      setMessage(`Added ${result.added}, skipped ${result.skipped}.`);
      load();
    }
  }

  async function changeStatus(item, status) {
    const { id, ...rest } = item;
    if (await request(`/applications/${id}`, { method: "PUT", body: JSON.stringify({ ...rest, status }) })) load();
  }

  async function remove(item) {
    if (!window.confirm(`Delete ${item.company}?`)) return;
    if (await request(`/applications/${item.id}`, { method: "DELETE" })) load();
  }

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const shown = filter === "All" ? items : items.filter((i) => i.status === filter);

  return (
    <main>
      <h1>Job Application Tracker</h1>
      {error && <p className="error">{error}</p>}

      <form onSubmit={add}>
        <input name="company" placeholder="Company" value={form.company} onChange={update} required />
        <input name="role" placeholder="Role" value={form.role} onChange={update} required />
        <input name="applied_on" type="date" value={form.applied_on} onChange={update} required />
        <button>Add application</button>
      </form>

      <p>
        <label>Import CSV: <input type="file" accept=".csv" onChange={importCsv} /></label> {message}
      </p>

      <nav>
        {["All", ...STATUSES].map((s) => (
          <button key={s} className={filter === s ? "active" : ""} onClick={() => setFilter(s)}>
            {s} ({s === "All" ? items.length : items.filter((i) => i.status === s).length})
          </button>
        ))}
      </nav>

      {shown.length === 0 ? (
        <p>No applications here yet.</p>
      ) : (
        <div className="table">
          <table>
            <thead>
              <tr><th>Company</th><th>Role</th><th>Applied on</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {shown.map((item) => (
                <tr key={item.id}>
                  <td>{item.company}</td>
                  <td>{item.role}</td>
                  <td>{item.applied_on}</td>
                  <td>
                    <select value={item.status} onChange={(e) => changeStatus(item, e.target.value)}>
                      {STATUSES.map((s) => <option key={s}>{s}</option>)}
                    </select>
                  </td>
                  <td><button onClick={() => remove(item)}>Delete</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
