const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const API_KEY = "your-secret-api-key-change-this";

async function fetchAPI(endpoint, options = {}) {
  const url = `${API_URL}${endpoint}`;
  const headers = {
    "Content-Type": "application/json",
    "x-api-key": API_KEY,
    ...options.headers,
  };

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response
      .json()
      .catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${API_URL}/health`);
  return response.json();
}

export async function getTasks() {
  return fetchAPI("/tasks");
}

export async function createTask(taskData) {
  return fetchAPI("/tasks", {
    method: "POST",
    body: JSON.stringify(taskData),
  });
}

export async function prioritizeTask(taskId) {
  return fetchAPI(`/tasks/${taskId}/prioritize`, {
    method: "POST",
  });
}

export async function summarizeText(text, maxLength = 200) {
  return fetchAPI("/summarize", {
    method: "POST",
    body: JSON.stringify({ text, max_length: maxLength }),
  });
}

export async function draftEmail(context, tone = "professional") {
  return fetchAPI("/email/draft", {
    method: "POST",
    body: JSON.stringify({ context, tone }),
  });
}
