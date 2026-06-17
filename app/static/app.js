let token = localStorage.getItem("token");
let activeBoardId = localStorage.getItem("activeBoardId");
let username = localStorage.getItem("username") || "";

const api = async (url, options = {}) => {
  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {})
    }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
};

function showApp() {
  document.getElementById("authCard").classList.add("hidden");
  document.getElementById("appCard").classList.remove("hidden");
  document.getElementById("welcome").textContent = `Συνδεδεμένος χρήστης: ${username}`;
  loadBoards();
}

function showAuth() {
  document.getElementById("authCard").classList.remove("hidden");
  document.getElementById("appCard").classList.add("hidden");
}

async function register() {
  try {
    const data = await api("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ username: usernameInput(), password: passwordInput() })
    });
    saveSession(data);
  } catch (e) { alert(e.message); }
}

async function login() {
  try {
    const data = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username: usernameInput(), password: passwordInput() })
    });
    saveSession(data);
  } catch (e) { alert(e.message); }
}

function usernameInput() { return document.getElementById("username").value.trim(); }
function passwordInput() { return document.getElementById("password").value; }

function saveSession(data) {
  token = data.token;
  username = data.username;
  localStorage.setItem("token", token);
  localStorage.setItem("username", username);
  showApp();
}

function logout() {
  localStorage.clear();
  token = null;
  activeBoardId = null;
  showAuth();
}

async function loadBoards() {
  const data = await api("/api/boards");
  const container = document.getElementById("boards");
  container.innerHTML = "";
  data.items.forEach(board => {
    const btn = document.createElement("button");
    btn.textContent = board.title;
    btn.className = `board-pill ${String(board.id) === String(activeBoardId) ? "active" : ""}`;
    btn.onclick = () => selectBoard(board.id);
    container.appendChild(btn);
  });
  if (!activeBoardId && data.items.length > 0) selectBoard(data.items[0].id);
  else if (activeBoardId) loadBoard(activeBoardId);
}

async function createBoard() {
  const title = document.getElementById("boardTitle").value.trim();
  if (!title) return alert("Γράψε τίτλο board");
  const board = await api("/api/boards", { method: "POST", body: JSON.stringify({ title }) });
  document.getElementById("boardTitle").value = "";
  selectBoard(board.id);
  loadBoards();
}

function selectBoard(id) {
  activeBoardId = id;
  localStorage.setItem("activeBoardId", id);
  loadBoards();
  loadBoard(id);
}

async function loadBoard(id) {
  const data = await api(`/api/boards/${id}`);
  ["todo", "in_progress", "done"].forEach(status => document.getElementById(status).innerHTML = "");
  data.tasks.forEach(task => renderTask(task));
  loadStats(id);
}

function renderTask(task) {
  const el = document.createElement("div");
  el.className = "task";
  el.innerHTML = `
    <strong>${escapeHtml(task.title)}</strong>
    <small>Priority: ${task.priority === 1 ? "High" : task.priority === 2 ? "Medium" : "Low"}</small>
    <div class="actions">
      <button class="secondary" onclick="moveTask(${task.id}, 'todo')">To Do</button>
      <button class="secondary" onclick="moveTask(${task.id}, 'in_progress')">In Progress</button>
      <button class="secondary" onclick="moveTask(${task.id}, 'done')">Done</button>
      <button class="danger" onclick="deleteTask(${task.id})">Delete</button>
    </div>`;
  document.getElementById(task.status).appendChild(el);
}

async function createTask() {
  if (!activeBoardId) return alert("Πρώτα διάλεξε ή δημιούργησε board");
  const title = document.getElementById("taskTitle").value.trim();
  const priority = Number(document.getElementById("taskPriority").value);
  if (!title) return alert("Γράψε τίτλο task");
  await api(`/api/boards/${activeBoardId}/tasks`, { method: "POST", body: JSON.stringify({ title, priority }) });
  document.getElementById("taskTitle").value = "";
  loadBoard(activeBoardId);
}

async function moveTask(id, status) {
  await api(`/api/tasks/${id}/move`, { method: "PATCH", body: JSON.stringify({ status }) });
  loadBoard(activeBoardId);
}

async function deleteTask(id) {
  if (!confirm("Να διαγραφεί το task;")) return;
  await api(`/api/tasks/${id}`, { method: "DELETE" });
  loadBoard(activeBoardId);
}

async function loadStats(id) {
  const stats = await api(`/api/boards/${id}/stats`);
  document.getElementById("stats").textContent = `Σύνολο: ${stats.total} | To Do: ${stats.todo} | In Progress: ${stats.in_progress} | Done: ${stats.done}`;
}

function escapeHtml(text) {
  return text.replace(/[&<>'"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[c]));
}

if (token) showApp(); else showAuth();
