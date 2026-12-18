import { useState, useEffect } from "react";
import {
  BrainCircuit, LayoutDashboard, PlusCircle,
  Brain, History, Database, MessageSquare,
  FlaskConical, Lightbulb, Activity,
  CheckCircle, AlertTriangle, RefreshCw
} from "lucide-react";
import {
  BarChart, Bar, XAxis, YAxis,
  Tooltip, ResponsiveContainer
} from "recharts";
import api from "./api";
import "./App.css";

const navigation = [
  ["Dashboard", LayoutDashboard],
  ["New Incident", PlusCircle],
  ["AI Analysis", Brain],
  ["Incident History", History],
  ["Memory Bank", Database],
  ["Resolution Feedback", MessageSquare],
  ["Memory Impact Lab", FlaskConical],
  ["Learned Insights", Lightbulb]
];

const emptyIncident = {
  title: "",
  service: "",
  environment: "Production simulation",
  error_logs: "",
  description: ""
};

const emptyFeedback = {
  actual_root_cause: "",
  successful_fix: "",
  failed_attempts: "",
  verified: false
};

function Analysis({ result }) {
  if (!result) return null;

  const data = result.analysis || {};

  return (
    <div className="analysis-result">
      <div className="result-header">
        <span className="tag">
          {data.severity || "Unknown"}
        </span>
        <span>
          {result.response_time_seconds} seconds
        </span>
      </div>

      <p>
        Historical memories retrieved:
        {" "}<strong>{result.retrieved_count}</strong>
      </p>

      {Object.entries(data).map(([key, value]) => (
        <div className="result-section" key={key}>
          <h3>{key.replaceAll("_", " ")}</h3>

          {Array.isArray(value) ? (
            <ul>
              {value.map((item, i) => (
                <li key={i}>
                  {typeof item === "object"
                    ? JSON.stringify(item)
                    : String(item)}
                </li>
              ))}
            </ul>
          ) : (
            <p>
              {typeof value === "object"
                ? JSON.stringify(value)
                : String(value)}
            </p>
          )}
        </div>
      ))}

      {result.retrieved_memories?.length > 0 && (
        <div className="result-section">
          <h3>Retrieved Hindsight Evidence</h3>

          {result.retrieved_memories.map((m, i) => (
            <div className="memory-item" key={i}>
              {m.text}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState("Dashboard");
  const [stats, setStats] = useState(null);
  const [incidents, setIncidents] = useState([]);
  const [memories, setMemories] = useState([]);
  const [operations, setOperations] = useState([]);
  const [selected, setSelected] = useState("");
  const [incident, setIncident] = useState(emptyIncident);
  const [feedback, setFeedback] = useState(emptyFeedback);
  const [result, setResult] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [query, setQuery] = useState("");
  const [recalled, setRecalled] = useState(null);
  const [insights, setInsights] = useState("");
  const [useMemory, setUseMemory] = useState(true);
  const [online, setOnline] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function refresh() {
    const responses = await Promise.allSettled([
      api.get("/health"),
      api.get("/api/dashboard"),
      api.get("/api/incidents"),
      api.get("/api/memory"),
      api.get("/api/memory/operations")
    ]);

    setOnline(responses[0].status === "fulfilled");

    if (responses[1].status === "fulfilled")
      setStats(responses[1].value.data);

    if (responses[2].status === "fulfilled")
      setIncidents(responses[2].value.data);

    if (responses[3].status === "fulfilled")
      setMemories(responses[3].value.data);

    if (responses[4].status === "fulfilled")
      setOperations(responses[4].value.data);
  }

  useEffect(() => {
    refresh();
  }, []);

  async function run(action) {
    setBusy(true);
    setError("");
    setMessage("");

    try {
      await action();
      await refresh();
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : detail
          ? JSON.stringify(detail)
          : err.message
      );
    } finally {
      setBusy(false);
    }
  }

  function navigate(name) {
    setPage(name);
    setError("");
    setMessage("");
  }

  function chooseIncident(id, destination) {
    setSelected(id);
    setResult(null);
    setComparison(null);
    setFeedback(emptyFeedback);
    navigate(destination);
  }

  function loadDemo() {
    setIncident({
      title: "Database connection pool exhausted",
      service: "Payment API",
      environment: "Production simulation",
      error_logs:
        "ERROR: Database connection pool exhausted. Unable to acquire connection.",
      description:
        "Synthetic incident: Payment requests are failing."
    });
  }

  function createIncident(e) {
    e.preventDefault();

    run(async () => {
      const { data } = await api.post(
        "/api/incidents", incident
      );

     chooseIncident(data.id, "AI Analysis");
setIncident(emptyIncident);
      setMessage("Incident created: " + data.id);
    });
  }

  function analyze() {
    run(async () => {
      setResult(null);

      const { data } = await api.post(
        `/api/incidents/${selected}/analyze`,
        null,
        { params: { use_memory: useMemory } }
      );

      setResult(data);
      setMessage("Incident analysis completed.");
    });
  }

  function submitFeedback(e) {
    e.preventDefault();

    run(async () => {
      const { data } = await api.post(
        `/api/incidents/${selected}/feedback`,
        feedback
      );

      if (data.memory_retained) {
        setMessage("Verified experience retained in Hindsight.");
        setFeedback(emptyFeedback);
      } else {
        setError(data.message || "Memory retention failed.");
      }
    });
  }

  function compare() {
    run(async () => {
      setComparison(null);

      const { data } = await api.post(
        `/api/evaluate/${selected}`
      );

      setComparison(data);
      setMessage("Memory comparison completed.");
    });
  }

  function recall() {
    run(async () => {
      const { data } = await api.post(
        "/api/memory/recall", { query }
      );

      setRecalled(data);
    });
  }

  function reflect() {
    run(async () => {
      const { data } = await api.get(
        "/api/memory/insights"
      );

      setInsights(
        typeof data.insights === "string"
          ? data.insights
          : JSON.stringify(data.insights, null, 2)
      );
    });
  }

  const incidentSelector = (
    <div className="field">
      <label>Select incident</label>
      <select
        value={selected}
        disabled={busy}
        onChange={e => {
          setSelected(e.target.value);
          setResult(null);
          setComparison(null);
          setFeedback(emptyFeedback);
        }}
      >
        <option value="">Choose an incident</option>

        {incidents.map(item => (
          <option key={item.id} value={item.id}>
            {item.id} — {item.title}
          </option>
        ))}
      </select>
    </div>
  );

  function incidentTable(rows) {
    return (
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Incident</th>
              <th>Service</th>
              <th>Severity</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {rows.map(item => (
              <tr key={item.id}>
                <td>
                  <strong>{item.title}</strong>
                  <small>{item.id}</small>
                </td>
                <td>{item.service}</td>
                <td>{item.severity}</td>
                <td>
                  <span className="tag">
                    {item.status}
                  </span>
                </td>
                <td>
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() =>
                      chooseIncident(item.id, "AI Analysis")
                    }
                  >
                    Analyze
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {!rows.length && (
          <p className="muted">No incidents recorded yet.</p>
        )}
      </div>
    );
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <BrainCircuit size={36} />
          <div>
            <h2>RecallOps AI</h2>
            <small>Incident Intelligence</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navigation.map(([name, Icon]) => (
            <button
              key={name}
              disabled={busy}
              className={page === name ? "active" : ""}
              onClick={() => navigate(name)}
            >
              <Icon size={19} />
              {name}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className={online ? "online" : "offline"}>
            ● {online ? "Backend connected" : "Backend offline"}
          </span>
          <p>Powered by Hindsight + Groq</p>
          <small>RecallOps AI v1.0</small>
        </div>
      </aside>

      <main>
        <header className="topbar">
          <div>
            <small>RECALLOPS / WORKSPACE</small>
            <h1>{page}</h1>
          </div>

          <button
            className="secondary"
            disabled={busy}
            onClick={() => run(refresh)}
          >
            <RefreshCw size={16} /> Refresh
          </button>
        </header>

        {busy && (
          <div className="notice loading">
            Processing request... Please wait.
          </div>
        )}

        {message && (
          <div className="notice success">{message}</div>
        )}

        {error && (
          <div className="notice error">{error}</div>
        )}

        {page === "Dashboard" && (
          <>
            <section className="hero">
              <div>
                <span className="eyebrow">
                  EXPERIENCE-DRIVEN INTELLIGENCE
                </span>
                <h2>Every incident makes us smarter.</h2>
                <p>
                  Diagnose incidents, recall past experiences,
                  and learn from verified resolutions.
                </p>

                <button
                  disabled={busy}
                  onClick={() => navigate("New Incident")}
                >
                  <PlusCircle size={18} /> Create Incident
                </button>
              </div>

              <BrainCircuit className="hero-icon" size={125} />
            </section>

            <div className="stats-grid">
              {[
                ["Total Incidents", stats?.total_incidents, Activity],
                ["Resolved", stats?.resolved_incidents, CheckCircle],
                ["Verified Memories", stats?.verified_memories, Database],
                ["Active Incidents", stats?.active_incidents, AlertTriangle]
              ].map(([label, value, Icon]) => (
                <div className="panel stat" key={label}>
                  <Icon size={24} />
                  <p>{label}</p>
                  <h2>{value ?? "—"}</h2>
                </div>
              ))}
            </div>

            <div className="two-columns">
              <section className="panel">
                <h2>Service Distribution</h2>

                {stats?.service_distribution?.length ? (
                  <ResponsiveContainer width="100%" height={230}>
                    <BarChart data={stats.service_distribution}>
                      <XAxis dataKey="service" stroke="#94a3b8" />
                      <YAxis allowDecimals={false} stroke="#94a3b8" />
                      <Tooltip />
                      <Bar
                        dataKey="count"
                        fill="#818cf8"
                        radius={[6, 6, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="muted">No service data yet.</p>
                )}
              </section>

              <section className="panel">
                <h2>Resolution Rate</h2>

                <div className="rate">
                  {stats ? `${stats.resolution_rate}%` : "—"}
                </div>

                <progress
                  max="100"
                  value={stats?.resolution_rate || 0}
                />

                <p className="muted">
                  Based on engineer-confirmed local records.
                </p>
              </section>
            </div>

            <section className="panel">
              <h2>Recent Incidents</h2>
              {incidentTable(stats?.recent_incidents || [])}
            </section>
          </>
        )}

        {page === "New Incident" && (
          <section className="panel">
            <h2>Report a New Incident</h2>

            <p className="muted">
              Use synthetic or sanitized logs. Do not submit
              passwords, API keys or personal information.
            </p>

            <button
              className="secondary"
              disabled={busy}
              onClick={loadDemo}
            >
              Load Demo Incident
            </button>

            <form onSubmit={createIncident}>
              {Object.entries(incident).map(([key, value]) => (
                <div className="field" key={key}>
                  <label>{key.replaceAll("_", " ")}</label>

                  {["error_logs", "description"].includes(key) ? (
                    <textarea
                      value={value}
                      required={key === "error_logs"}
                      rows={5}
                      onChange={e =>
                        setIncident({
                          ...incident,
                          [key]: e.target.value
                        })
                      }
                    />
                  ) : (
                    <input
                      required
                      value={value}
                      onChange={e =>
                        setIncident({
                          ...incident,
                          [key]: e.target.value
                        })
                      }
                    />
                  )}
                </div>
              ))}

              <button disabled={busy} type="submit">
                Create Incident
              </button>
            </form>
          </section>
        )}

        {page === "AI Analysis" && (
          <section className="panel">
            <h2>Intelligent Incident Diagnosis</h2>

            {incidentSelector}

            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={useMemory}
                onChange={e => setUseMemory(e.target.checked)}
              />
              Enable Hindsight historical memory
            </label>

            <button disabled={busy || !selected} onClick={analyze}>
              <Brain size={18} /> Analyze Incident
            </button>

            <Analysis result={result} />

            {result && (
              <button
                disabled={busy}
                onClick={() => navigate("Resolution Feedback")}
              >
                Submit Resolution Feedback
              </button>
            )}
          </section>
        )}

        {page === "Incident History" && (
          <section className="panel">
            <h2>All Recorded Incidents</h2>
            {incidentTable(incidents)}
          </section>
        )}

        {page === "Memory Bank" && (
          <>
            <section className="panel">
              <h2>Hindsight Semantic Recall</h2>

              <p className="muted">
                Search historical experiences using natural language.
              </p>

              <div className="field">
                <textarea
                  rows={3}
                  value={query}
                  placeholder="What worked during previous database failures?"
                  onChange={e => setQuery(e.target.value)}
                />
              </div>

              <button
                disabled={busy || query.trim().length < 3}
                onClick={recall}
              >
                Recall Memories
              </button>

              {recalled && (
                <div className="result-section">
                  <h3>{recalled.count} memories retrieved</h3>

                  {recalled.memories.map((m, i) => (
                    <div className="memory-item" key={i}>
                      {m.text}
                    </div>
                  ))}
                </div>
              )}
            </section>

            <section className="panel">
              <h2>Verified Feedback Records</h2>

              {!memories.length && (
                <p className="muted">
                  No local verified feedback records yet.
                </p>
              )}

              {memories.map(m => (
                <div className="memory-item" key={m.id}>
                  <h3>{m.title}</h3>
                  <p>{m.incident_id} · {m.service}</p>
                  <p><b>Root cause:</b> {m.actual_root_cause}</p>
                  <p><b>Successful fix:</b> {m.successful_fix}</p>
                  <p><b>Failed attempts:</b> {m.failed_attempts}</p>
                  <span className="tag">
                    {m.retained ? "Retained" : "Pending retention"}
                  </span>

                  {!m.retained && (
                    <button
                      disabled={busy}
                      onClick={() => run(async () => {
                        await api.post(`/api/feedback/${m.id}/retry`);
                        setMessage("Retention retry successful.");
                      })}
                    >
                      Retry Retention
                    </button>
                  )}
                </div>
              ))}
            </section>

            <section className="panel">
              <h2>Memory Operations</h2>

              {operations.map(op => (
                <div className="operation" key={op.id}>
                  <strong>{op.operation}</strong>
                  <span>{op.status}</span>
                  <small>{op.created_at}</small>
                </div>
              ))}
            </section>
          </>
        )}

        {page === "Resolution Feedback" && (
          <section className="panel">
            <h2>Teach RecallOps AI</h2>

            <p className="muted">
              Store verified successful and unsuccessful
              troubleshooting experiences in Hindsight.
            </p>

            {incidentSelector}

            <form onSubmit={submitFeedback}>
              {[
                ["actual_root_cause", "Actual Root Cause"],
                ["successful_fix", "Successful Resolution"],
                ["failed_attempts", "Failed Troubleshooting Attempts"]
              ].map(([key, label]) => (
                <div className="field" key={key}>
                  <label>{label}</label>
                  <textarea
                    rows={4}
                    required={key !== "failed_attempts"}
                    value={feedback[key]}
                    onChange={e =>
                      setFeedback({
                        ...feedback,
                        [key]: e.target.value
                      })
                    }
                  />
                </div>
              ))}

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={feedback.verified}
                  onChange={e =>
                    setFeedback({
                      ...feedback,
                      verified: e.target.checked
                    })
                  }
                />
                I confirm this resolution for the selected incident
                or synthetic test scenario.
              </label>

              <button
                type="submit"
                disabled={busy || !selected || !feedback.verified}
              >
                Save Feedback & Learn
              </button>
            </form>
          </section>
        )}

        {page === "Memory Impact Lab" && (
          <>
            <section className="panel">
              <h2>Measure the Impact of Memory</h2>

              <p className="muted">
                Compare the same incident using the same AI model,
                with and without historical memory.
              </p>

              {incidentSelector}

              <button disabled={busy || !selected} onClick={compare}>
                <FlaskConical size={18} /> Run Comparison
              </button>
            </section>

            {comparison && (
              <>
                <div className="two-columns">
                  <section className="panel">
                    <h2>Without Hindsight</h2>
                    <Analysis result={comparison.without_memory} />
                  </section>

                  <section className="panel enhanced">
                    <h2>With Hindsight</h2>
                    <Analysis result={comparison.with_memory} />
                  </section>
                </div>

                <section className="panel">
                  <h2>Measured Results</h2>
                  <p>
                    Memories retrieved:
                    {" "}{comparison.comparison.memories_retrieved}
                  </p>
                  <p>
                    Baseline response time:
                    {" "}{comparison.comparison.baseline_response_time}s
                  </p>
                  <p>
                    Memory response time:
                    {" "}{comparison.comparison.memory_response_time}s
                  </p>
                  <p className="muted">
                    Recommendation quality requires human evaluation.
                    Response time alone does not measure accuracy.
                  </p>
                </section>
              </>
            )}
          </>
        )}

        {page === "Learned Insights" && (
          <section className="panel">
            <h2>Experience-Based Insights</h2>

            <p className="muted">
              Use Hindsight Reflect to identify recurring patterns,
              successful resolutions and preventive measures.
            </p>

            <button disabled={busy} onClick={reflect}>
              <Lightbulb size={18} /> Generate Insights
            </button>

            {insights && (
              <div className="insight-content">{insights}</div>
            )}
          </section>
        )}

        <footer>
          RecallOps AI · Human-verified continuous learning
        </footer>
      </main>
    </div>
  );
}