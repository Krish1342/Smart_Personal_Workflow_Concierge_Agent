import { useState, useEffect } from "react";
import {
  checkHealth,
  getTasks,
  createTask,
  prioritizeTask,
  summarizeText,
  draftEmail,
} from "./api.js";

function App() {
  const [health, setHealth] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [newTask, setNewTask] = useState({
    title: "",
    description: "",
    priority: "medium",
  });

  const [summarizeInput, setSummarizeInput] = useState("");
  const [summary, setSummary] = useState("");

  const [emailContext, setEmailContext] = useState("");
  const [emailDraft, setEmailDraft] = useState("");

  useEffect(() => {
    fetchHealth();
    fetchTasks();
  }, []);

  const fetchHealth = async () => {
    try {
      const data = await checkHealth();
      setHealth(data);
    } catch (err) {
      console.error("Health check failed:", err);
    }
  };

  const fetchTasks = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getTasks();
      setTasks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    if (!newTask.title.trim()) {
      setError("Task title is required");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      await createTask(newTask);
      setNewTask({ title: "", description: "", priority: "medium" });
      await fetchTasks();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handlePrioritize = async (taskId) => {
    try {
      setLoading(true);
      setError(null);
      await prioritizeTask(taskId);
      await fetchTasks();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSummarize = async () => {
    if (!summarizeInput.trim()) {
      setError("Please enter text to summarize");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await summarizeText(summarizeInput);
      setSummary(data.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDraftEmail = async () => {
    if (!emailContext.trim()) {
      setError("Please enter email context");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await draftEmail(emailContext);
      setEmailDraft(data.draft);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header>
        <h1>Smart Concierge</h1>
        {health && (
          <div className="health-status">
            Status: <span className="status-indicator">{health.status}</span>
          </div>
        )}
      </header>

      {error && (
        <div className="error-message">
          {error}
          <button onClick={() => setError(null)} className="close-btn">
            ×
          </button>
        </div>
      )}

      <div className="grid">
        <section className="card">
          <h2>Create Task</h2>
          <form onSubmit={handleCreateTask}>
            <input
              type="text"
              placeholder="Task title"
              value={newTask.title}
              onChange={(e) =>
                setNewTask({ ...newTask, title: e.target.value })
              }
              className="input"
            />
            <textarea
              placeholder="Description (optional)"
              value={newTask.description}
              onChange={(e) =>
                setNewTask({ ...newTask, description: e.target.value })
              }
              className="textarea"
              rows="3"
            />
            <select
              value={newTask.priority}
              onChange={(e) =>
                setNewTask({ ...newTask, priority: e.target.value })
              }
              className="select"
            >
              <option value="low">Low Priority</option>
              <option value="medium">Medium Priority</option>
              <option value="high">High Priority</option>
            </select>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading}
            >
              Create Task
            </button>
          </form>
        </section>

        <section className="card">
          <h2>Tasks</h2>
          {loading && <p>Loading...</p>}
          {tasks.length === 0 && !loading && (
            <p className="empty-state">No tasks yet</p>
          )}
          <div className="task-list">
            {tasks.map((task) => (
              <div key={task.id} className="task-item">
                <div className="task-header">
                  <h3>{task.title}</h3>
                  <span className={`priority-badge priority-${task.priority}`}>
                    {task.priority}
                  </span>
                </div>
                {task.description && (
                  <p className="task-description">{task.description}</p>
                )}
                <div className="task-footer">
                  <span className="task-status">{task.status}</span>
                  <button
                    onClick={() => handlePrioritize(task.id)}
                    className="btn btn-small"
                    disabled={loading}
                  >
                    AI Prioritize
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>

      <div className="grid">
        <section className="card">
          <h2>Summarize Text</h2>
          <textarea
            placeholder="Enter text to summarize..."
            value={summarizeInput}
            onChange={(e) => setSummarizeInput(e.target.value)}
            className="textarea"
            rows="4"
          />
          <button
            onClick={handleSummarize}
            className="btn btn-primary"
            disabled={loading}
          >
            Summarize
          </button>
          {summary && (
            <div className="result-box">
              <h4>Summary:</h4>
              <p>{summary}</p>
            </div>
          )}
        </section>

        <section className="card">
          <h2>Email Assistant</h2>
          <textarea
            placeholder="Enter email context or message to reply to..."
            value={emailContext}
            onChange={(e) => setEmailContext(e.target.value)}
            className="textarea"
            rows="4"
          />
          <button
            onClick={handleDraftEmail}
            className="btn btn-primary"
            disabled={loading}
          >
            Draft Reply
          </button>
          {emailDraft && (
            <div className="result-box">
              <h4>Draft:</h4>
              <p>{emailDraft}</p>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

export default App;
