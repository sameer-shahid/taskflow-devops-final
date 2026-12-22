const taskList = document.getElementById("taskList");
const emptyState = document.getElementById("emptyState");
const addForm = document.getElementById("addTaskForm");
const addBtn = document.getElementById("addBtn");
const apiStatus = document.getElementById("apiStatus");

function formatDate(isoValue) {
  if (!isoValue) return "";
  const date = new Date(isoValue);
  return date.toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function renderStats(tasks) {
  const total = tasks.length;
  const done = tasks.filter((task) => task.completed).length;
  document.getElementById("statTotal").textContent = String(total);
  document.getElementById("statDone").textContent = String(done);
  document.getElementById("statPending").textContent = String(total - done);
}

function renderTasks(tasks) {
  renderStats(tasks);
  taskList.innerHTML = "";

  if (!tasks.length) {
    taskList.hidden = true;
    emptyState.hidden = false;
    return;
  }

  emptyState.hidden = true;
  taskList.hidden = false;

  tasks.forEach((task, index) => {
    const item = document.createElement("li");
    item.className = `task-item fade-in${task.completed ? " completed" : ""}`;
    item.id = `task-${task.id}`;
    item.style.animationDelay = `${index * 0.05}s`;

    item.innerHTML = `
      <div class="task-left">
        <a href="#" class="checkbox ${task.completed ? "checked" : ""}" title="Toggle complete" data-id="${task.id}">
          ${task.completed ? "✓" : ""}
        </a>
        <div class="task-content">
          <span class="task-title">${escapeHtml(task.title)}</span>
          ${task.description ? `<span class="task-desc">${escapeHtml(task.description)}</span>` : ""}
          <span class="task-date">${formatDate(task.created_at)}</span>
        </div>
      </div>
      <div class="task-actions">
        <a href="#" class="btn-delete" data-id="${task.id}" id="delete-${task.id}">🗑</a>
      </div>
    `;
    taskList.appendChild(item);
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function loadTasks() {
  const response = await fetch("/api/tasks");
  if (!response.ok) {
    throw new Error("Failed to load tasks from backend");
  }
  const tasks = await response.json();
  renderTasks(tasks);
}

async function checkHealth() {
  try {
    const response = await fetch("/health");
    const data = await response.json();
    if (response.ok && data.status === "healthy") {
      apiStatus.textContent = "Backend connected to database";
    } else {
      apiStatus.textContent = "Backend health check failed";
    }
  } catch (error) {
    apiStatus.textContent = "Unable to reach backend API";
  }
}

addForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = document.getElementById("taskTitle").value.trim();
  const description = document.getElementById("taskDesc").value.trim();
  if (!title) return;

  addBtn.innerHTML = "<span>Adding...</span>";
  try {
    const response = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, description }),
    });
    if (!response.ok) {
      throw new Error("Could not create task");
    }
    addForm.reset();
    await loadTasks();
  } finally {
    addBtn.innerHTML = "<span>+ Add Task</span>";
  }
});

taskList.addEventListener("click", async (event) => {
  const checkbox = event.target.closest("a.checkbox");
  const deleteBtn = event.target.closest("a.btn-delete");

  if (checkbox) {
    event.preventDefault();
    await fetch(`/api/tasks/${checkbox.dataset.id}/toggle`, { method: "PATCH" });
    await loadTasks();
  }

  if (deleteBtn) {
    event.preventDefault();
    if (!confirm("Delete this task?")) return;
    await fetch(`/api/tasks/${deleteBtn.dataset.id}`, { method: "DELETE" });
    await loadTasks();
  }
});

checkHealth();
loadTasks().catch(() => {
  apiStatus.textContent = "Unable to load tasks from backend";
});
