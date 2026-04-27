const state = {
    token: localStorage.getItem("flowforge_token") || "",
    user: null,
    projects: [],
    tasks: [],
    users: [],
    summary: null,
    auditEvents: [],
    selectedProjectId: null,
    selectedTaskId: null,
    projectMode: "create",
    taskMode: "create",
};

const API_ORIGIN =
    window.location.port === "8080" && ["localhost", "127.0.0.1"].includes(window.location.hostname)
        ? "http://localhost:8000"
        : "";

const elements = {
    authView: document.getElementById("auth-view"),
    appView: document.getElementById("app-view"),
    banner: document.getElementById("banner"),
    sessionStatus: document.getElementById("session-status"),
    userMeta: document.getElementById("user-meta"),
    logoutButton: document.getElementById("logout-button"),
    loginForm: document.getElementById("login-form"),
    registerForm: document.getElementById("register-form"),
    summaryCards: document.getElementById("summary-cards"),
    projectList: document.getElementById("project-list"),
    projectForm: document.getElementById("project-form"),
    projectFormTitle: document.getElementById("project-form-title"),
    projectName: document.getElementById("project-name"),
    projectDescription: document.getElementById("project-description"),
    projectEditButton: document.getElementById("project-edit-button"),
    projectDeleteButton: document.getElementById("project-delete-button"),
    projectResetButton: document.getElementById("project-reset-button"),
    tasksHeading: document.getElementById("tasks-heading"),
    taskFilterChip: document.getElementById("task-filter-chip"),
    taskForm: document.getElementById("task-form"),
    taskTitle: document.getElementById("task-title"),
    taskDescription: document.getElementById("task-description"),
    taskProject: document.getElementById("task-project"),
    taskPriority: document.getElementById("task-priority"),
    taskStatus: document.getElementById("task-status"),
    taskAssignee: document.getElementById("task-assignee"),
    taskResetButton: document.getElementById("task-reset-button"),
    taskDeleteButton: document.getElementById("task-delete-button"),
    tasksTodo: document.getElementById("tasks-todo"),
    tasksInProgress: document.getElementById("tasks-in-progress"),
    tasksDone: document.getElementById("tasks-done"),
    todoCount: document.getElementById("todo-count"),
    inProgressCount: document.getElementById("in-progress-count"),
    doneCount: document.getElementById("done-count"),
    taskDetail: document.getElementById("task-detail"),
    adminPanel: document.getElementById("admin-panel"),
    adminUsers: document.getElementById("admin-users"),
    auditEvents: document.getElementById("audit-events"),
};

document.addEventListener("DOMContentLoaded", initializeApp);

async function initializeApp() {
    bindEvents();
    if (!state.token) {
        render();
        return;
    }

    try {
        state.user = await api("/api/v1/auth/me");
        await refreshWorkspace();
        showBanner("Session restored.", "success", 1800);
    } catch (error) {
        clearSession();
        showBanner(error.message, "error");
    }

    render();
}

function bindEvents() {
    elements.loginForm.addEventListener("submit", handleLogin);
    elements.registerForm.addEventListener("submit", handleRegister);
    elements.logoutButton.addEventListener("click", () => {
        clearSession();
        render();
        showBanner("Signed out.", "success", 1600);
    });
    elements.projectForm.addEventListener("submit", handleProjectSubmit);
    elements.projectResetButton.addEventListener("click", resetProjectForm);
    elements.projectEditButton.addEventListener("click", startProjectEdit);
    elements.projectDeleteButton.addEventListener("click", handleProjectDelete);
    elements.projectList.addEventListener("click", (event) => {
        const card = event.target.closest("[data-project-id]");
        if (!card) {
            return;
        }
        state.selectedProjectId = Number(card.dataset.projectId);
        state.selectedTaskId = null;
        resetTaskForm();
        refreshTasks()
            .then(() => render())
            .catch(handleError);
    });
    elements.taskForm.addEventListener("submit", handleTaskSubmit);
    elements.taskResetButton.addEventListener("click", resetTaskForm);
    elements.taskDeleteButton.addEventListener("click", handleTaskDelete);
    elements.taskProject.addEventListener("change", () => {
        if (state.taskMode === "create") {
            state.selectedProjectId = Number(elements.taskProject.value) || null;
            refreshTasks()
                .then(() => render())
                .catch(handleError);
        }
    });
    document.getElementById("task-board").addEventListener("click", (event) => {
        const card = event.target.closest("[data-task-id]");
        if (!card) {
            return;
        }
        state.selectedTaskId = Number(card.dataset.taskId);
        render();
        startTaskEdit();
    });
    elements.taskDetail.addEventListener("submit", handleCommentSubmit);
    elements.taskDetail.addEventListener("click", (event) => {
        const deleteButton = event.target.closest("[data-comment-delete]");
        if (deleteButton) {
            handleCommentDelete(Number(deleteButton.dataset.commentDelete));
        }
    });
    elements.adminUsers.addEventListener("change", (event) => {
        const select = event.target.closest("[data-role-user-id]");
        if (!select) {
            return;
        }
        handleRoleChange(Number(select.dataset.roleUserId), select.value);
    });
}

async function handleLogin(event) {
    event.preventDefault();
    const payload = {
        email: document.getElementById("login-email").value.trim(),
        password: document.getElementById("login-password").value,
    };

    try {
        const response = await api("/api/v1/auth/login", {
            method: "POST",
            body: JSON.stringify(payload),
        });
        saveSession(response);
        await refreshWorkspace();
        render();
        elements.loginForm.reset();
        showBanner(`Welcome back, ${state.user.full_name}.`, "success");
    } catch (error) {
        handleError(error);
    }
}

async function handleRegister(event) {
    event.preventDefault();
    const payload = {
        full_name: document.getElementById("register-name").value.trim(),
        email: document.getElementById("register-email").value.trim(),
        password: document.getElementById("register-password").value,
    };

    try {
        const response = await api("/api/v1/auth/register", {
            method: "POST",
            body: JSON.stringify(payload),
        });
        saveSession(response);
        await refreshWorkspace();
        render();
        elements.registerForm.reset();
        showBanner("Account created and signed in.", "success");
    } catch (error) {
        handleError(error);
    }
}

async function handleProjectSubmit(event) {
    event.preventDefault();
    const payload = {
        name: elements.projectName.value.trim(),
        description: elements.projectDescription.value.trim(),
    };

    try {
        if (state.projectMode === "edit" && state.selectedProjectId) {
            await api(`/api/v1/projects/${state.selectedProjectId}`, {
                method: "PUT",
                body: JSON.stringify(payload),
            });
            showBanner("Project updated.", "success");
        } else {
            await api("/api/v1/projects", {
                method: "POST",
                body: JSON.stringify(payload),
            });
            showBanner("Project created.", "success");
        }
        resetProjectForm();
        await refreshWorkspace();
        render();
    } catch (error) {
        handleError(error);
    }
}

async function handleProjectDelete() {
    const project = selectedProject();
    if (!project || !canManageProject(project)) {
        return;
    }
    if (!window.confirm(`Delete "${project.name}" and all its tasks?`)) {
        return;
    }

    try {
        await api(`/api/v1/projects/${project.id}`, { method: "DELETE" });
        state.selectedProjectId = null;
        state.selectedTaskId = null;
        resetProjectForm();
        resetTaskForm();
        await refreshWorkspace();
        render();
        showBanner("Project deleted.", "success");
    } catch (error) {
        handleError(error);
    }
}

function startProjectEdit() {
    const project = selectedProject();
    if (!project || !canManageProject(project)) {
        return;
    }
    state.projectMode = "edit";
    elements.projectFormTitle.textContent = "Edit project";
    elements.projectName.value = project.name;
    elements.projectDescription.value = project.description;
    renderProjectControls();
}

function resetProjectForm() {
    state.projectMode = "create";
    elements.projectForm.reset();
    elements.projectFormTitle.textContent = "Create project";
    renderProjectControls();
}

async function handleTaskSubmit(event) {
    event.preventDefault();
    const currentTask = selectedTask();
    const assigneeValue = elements.taskAssignee.value;
    const payload = {
        title: elements.taskTitle.value.trim(),
        description: elements.taskDescription.value.trim(),
        priority: elements.taskPriority.value,
        assignee_id: assigneeValue ? Number(assigneeValue) : null,
    };

    try {
        if (state.taskMode === "edit" && currentTask) {
            await api(`/api/v1/tasks/${currentTask.id}`, {
                method: "PUT",
                body: JSON.stringify({
                    ...payload,
                    status: elements.taskStatus.value,
                }),
            });
            showBanner("Task updated.", "success");
        } else {
            await api("/api/v1/tasks", {
                method: "POST",
                body: JSON.stringify({
                    ...payload,
                    project_id: Number(elements.taskProject.value),
                }),
            });
            showBanner("Task created.", "success");
        }
        resetTaskForm();
        await refreshWorkspace();
        render();
    } catch (error) {
        handleError(error);
    }
}

function startTaskEdit() {
    const task = selectedTask();
    if (!task) {
        return;
    }
    state.taskMode = "edit";
    elements.taskTitle.value = task.title;
    elements.taskDescription.value = task.description;
    elements.taskProject.value = String(task.project_id);
    elements.taskPriority.value = task.priority;
    elements.taskStatus.value = task.status;
    hydrateAssigneeOptions(task.assignee?.id ?? null);
    renderTaskControls();
}

function resetTaskForm() {
    state.taskMode = "create";
    elements.taskForm.reset();
    if (state.selectedProjectId) {
        elements.taskProject.value = String(state.selectedProjectId);
    }
    elements.taskStatus.value = "todo";
    elements.taskPriority.value = "medium";
    hydrateAssigneeOptions(null);
    renderTaskControls();
}

async function handleTaskDelete() {
    const task = selectedTask();
    if (!task) {
        return;
    }
    if (!window.confirm(`Delete "${task.title}"?`)) {
        return;
    }

    try {
        await api(`/api/v1/tasks/${task.id}`, { method: "DELETE" });
        state.selectedTaskId = null;
        resetTaskForm();
        await refreshWorkspace();
        render();
        showBanner("Task deleted.", "success");
    } catch (error) {
        handleError(error);
    }
}

async function handleCommentSubmit(event) {
    if (event.target.id !== "comment-form") {
        return;
    }
    event.preventDefault();
    const task = selectedTask();
    if (!task) {
        return;
    }
    const bodyInput = document.getElementById("comment-body");
    try {
        await api(`/api/v1/tasks/${task.id}/comments`, {
            method: "POST",
            body: JSON.stringify({ body: bodyInput.value.trim() }),
        });
        bodyInput.value = "";
        await refreshWorkspace();
        render();
        showBanner("Comment added.", "success");
    } catch (error) {
        handleError(error);
    }
}

async function handleCommentDelete(commentId) {
    try {
        await api(`/api/v1/comments/${commentId}`, { method: "DELETE" });
        await refreshWorkspace();
        render();
        showBanner("Comment removed.", "success");
    } catch (error) {
        handleError(error);
    }
}

async function handleRoleChange(userId, role) {
    try {
        await api(`/api/v1/admin/users/${userId}/role`, {
            method: "PATCH",
            body: JSON.stringify({ role }),
        });
        await refreshWorkspace();
        render();
        showBanner("Role updated.", "success");
    } catch (error) {
        handleError(error);
    }
}

async function refreshWorkspace() {
    const [summary, projects, users] = await Promise.all([
        api("/api/v1/dashboard/summary"),
        api("/api/v1/projects"),
        api("/api/v1/users"),
    ]);
    state.summary = summary;
    state.projects = projects;
    state.users = users;

    if (!state.selectedProjectId || !state.projects.some((project) => project.id === state.selectedProjectId)) {
        state.selectedProjectId = state.projects[0]?.id ?? null;
    }

    await refreshTasks();

    if (state.user?.role === "admin") {
        const [adminUsers, auditEvents] = await Promise.all([
            api("/api/v1/admin/users"),
            api("/api/v1/admin/audit-events"),
        ]);
        state.users = adminUsers;
        state.auditEvents = auditEvents;
    } else {
        state.auditEvents = [];
    }

    hydrateProjectOptions();
    hydrateAssigneeOptions(selectedTask()?.assignee?.id ?? null);
}

async function refreshTasks() {
    const query = state.selectedProjectId ? `?project_id=${state.selectedProjectId}` : "";
    state.tasks = await api(`/api/v1/tasks${query}`);
    if (!state.selectedTaskId || !state.tasks.some((task) => task.id === state.selectedTaskId)) {
        state.selectedTaskId = state.tasks[0]?.id ?? null;
    }
}

function saveSession(response) {
    state.token = response.access_token;
    state.user = response.user;
    localStorage.setItem("flowforge_token", state.token);
}

function clearSession() {
    state.token = "";
    state.user = null;
    state.projects = [];
    state.tasks = [];
    state.users = [];
    state.summary = null;
    state.auditEvents = [];
    state.selectedProjectId = null;
    state.selectedTaskId = null;
    resetProjectForm();
    resetTaskForm();
    localStorage.removeItem("flowforge_token");
}

function selectedProject() {
    return state.projects.find((project) => project.id === state.selectedProjectId) || null;
}

function selectedTask() {
    return state.tasks.find((task) => task.id === state.selectedTaskId) || null;
}

function canManageProject(project) {
    return Boolean(state.user && (state.user.role === "admin" || project.owner.id === state.user.id));
}

function render() {
    const authenticated = Boolean(state.user);
    elements.authView.classList.toggle("hidden", authenticated);
    elements.appView.classList.toggle("hidden", !authenticated);
    elements.logoutButton.classList.toggle("hidden", !authenticated);
    elements.sessionStatus.textContent = authenticated ? `Signed in as ${state.user.role}` : "Signed out";
    elements.userMeta.innerHTML = authenticated
        ? `<strong>${state.user.full_name}</strong><span>${state.user.email}</span>`
        : "";

    renderSummary();
    renderProjects();
    renderTaskBoard();
    renderTaskDetail();
    renderAdminPanel();
    renderProjectControls();
    renderTaskControls();
}

function renderSummary() {
    if (!state.summary) {
        elements.summaryCards.innerHTML = "";
        return;
    }
    const cards = [
        ["Projects", state.summary.project_total],
        ["Tasks", state.summary.task_total],
        ["Needs attention", state.summary.tasks_due_attention],
        ["Cache window", `${state.summary.cache_ttl_seconds}s`],
    ];
    elements.summaryCards.innerHTML = cards
        .map(
            ([label, value]) => `
                <article class="summary-card">
                    <p class="eyebrow">${label}</p>
                    <strong>${value}</strong>
                </article>
            `
        )
        .join("");
}

function renderProjects() {
    if (!state.projects.length) {
        elements.projectList.innerHTML = '<div class="empty-state">Create the first project to start organizing work.</div>';
        elements.tasksHeading.textContent = "Board";
        elements.taskFilterChip.textContent = "No project selected";
        return;
    }

    const project = selectedProject();
    elements.tasksHeading.textContent = project ? `${project.name} board` : "Board";
    elements.taskFilterChip.textContent = project ? `${project.open_task_total} active tasks` : "All active work";
    elements.projectList.innerHTML = state.projects
        .map(
            (item) => `
                <article class="project-card ${item.id === state.selectedProjectId ? "active" : ""}" data-project-id="${item.id}">
                    <strong>${item.name}</strong>
                    <p>${item.description}</p>
                    <div class="project-meta">
                        <span>Owner: ${item.owner.full_name}</span>
                        <span>${item.open_task_total}/${item.task_total} open</span>
                    </div>
                </article>
            `
        )
        .join("");
}

function renderTaskBoard() {
    const grouped = {
        todo: state.tasks.filter((task) => task.status === "todo"),
        in_progress: state.tasks.filter((task) => task.status === "in_progress"),
        done: state.tasks.filter((task) => task.status === "done"),
    };

    elements.todoCount.textContent = grouped.todo.length;
    elements.inProgressCount.textContent = grouped.in_progress.length;
    elements.doneCount.textContent = grouped.done.length;
    elements.tasksTodo.innerHTML = renderTaskCards(grouped.todo);
    elements.tasksInProgress.innerHTML = renderTaskCards(grouped.in_progress);
    elements.tasksDone.innerHTML = renderTaskCards(grouped.done);
}

function renderTaskCards(tasks) {
    if (!tasks.length) {
        return '<div class="empty-state">Nothing here yet.</div>';
    }
    return tasks
        .map(
            (task) => `
                <article class="task-card ${task.id === state.selectedTaskId ? "active" : ""}" data-task-id="${task.id}">
                    <strong>${task.title}</strong>
                    <p>${task.description}</p>
                    <div class="task-meta">
                        <span class="tag ${statusClassName(task.status)}">${humanizeStatus(task.status)}</span>
                        <span>Priority: ${task.priority}</span>
                        <span>${task.assignee ? `Assignee: ${task.assignee.full_name}` : "Unassigned"}</span>
                    </div>
                </article>
            `
        )
        .join("");
}

function renderTaskDetail() {
    const task = selectedTask();
    if (!task) {
        elements.taskDetail.className = "detail-stack empty-state";
        elements.taskDetail.innerHTML = "Select a task to inspect comments, ownership, and change history.";
        return;
    }

    elements.taskDetail.className = "detail-stack";
    elements.taskDetail.innerHTML = `
        <article>
            <p class="eyebrow">Selected task</p>
            <h3>${task.title}</h3>
            <p>${task.description}</p>
            <div class="task-meta">
                <span class="tag ${statusClassName(task.status)}">${humanizeStatus(task.status)}</span>
                <span>Priority: ${task.priority}</span>
                <span>Created by: ${task.creator.full_name}</span>
                <span>${task.assignee ? `Assigned to: ${task.assignee.full_name}` : "Unassigned"}</span>
            </div>
        </article>
        <div class="divider"></div>
        <article>
            <p class="eyebrow">Comments</p>
            <div class="detail-stack">
                ${
                    task.comments.length
                        ? task.comments
                              .map(
                                  (comment) => `
                                      <div class="comment-card">
                                          <div class="comment-meta">
                                              <strong>${comment.author.full_name}</strong>
                                              <span>${new Date(comment.created_at).toLocaleString()}</span>
                                          </div>
                                          <p>${comment.body}</p>
                                          ${
                                              state.user.role === "admin" || comment.author.id === state.user.id
                                                  ? `<button class="ghost-button" data-comment-delete="${comment.id}">Delete comment</button>`
                                                  : ""
                                          }
                                      </div>
                                  `
                              )
                              .join("")
                        : '<div class="empty-state">No comments yet.</div>'
                }
            </div>
        </article>
        <form id="comment-form" class="stack-form compact-form">
            <label>
                <span>Add comment</span>
                <textarea id="comment-body" required placeholder="Capture a decision, blocker, or handoff note."></textarea>
            </label>
            <button type="submit" class="secondary-button">Post comment</button>
        </form>
    `;
}

function renderAdminPanel() {
    const isAdmin = state.user?.role === "admin";
    elements.adminPanel.classList.toggle("hidden", !isAdmin);
    if (!isAdmin) {
        return;
    }

    elements.adminUsers.innerHTML = state.users
        .map(
            (user) => `
                <div class="user-row">
                    <div>
                        <strong>${user.full_name}</strong>
                        <p>${user.email}</p>
                    </div>
                    <select data-role-user-id="${user.id}">
                        <option value="member" ${user.role === "member" ? "selected" : ""}>member</option>
                        <option value="admin" ${user.role === "admin" ? "selected" : ""}>admin</option>
                    </select>
                </div>
            `
        )
        .join("");

    elements.auditEvents.innerHTML = state.auditEvents
        .map(
            (event) => `
                <article class="audit-item">
                    <strong>${event.event_type}</strong>
                    <p>${event.actor ? event.actor.full_name : "System"} · ${new Date(event.created_at).toLocaleString()}</p>
                    <code>${JSON.stringify(event.details)}</code>
                </article>
            `
        )
        .join("");
}

function renderProjectControls() {
    const project = selectedProject();
    const canEdit = Boolean(project && canManageProject(project));
    elements.projectEditButton.disabled = !canEdit;
    elements.projectDeleteButton.disabled = !canEdit;
}

function renderTaskControls() {
    elements.taskDeleteButton.disabled = state.taskMode !== "edit" || !selectedTask();
    elements.taskStatus.disabled = state.taskMode === "create";
}

function hydrateProjectOptions() {
    elements.taskProject.innerHTML = state.projects
        .map((project) => `<option value="${project.id}">${project.name}</option>`)
        .join("");
    if (state.selectedProjectId) {
        elements.taskProject.value = String(state.selectedProjectId);
    }
}

function hydrateAssigneeOptions(selectedAssigneeId) {
    const currentTask = selectedTask();
    const entries = [
        { id: "", label: "Unassigned" },
        ...state.users.map((user) => ({ id: user.id, label: `${user.full_name} (${user.role})` })),
    ];

    if (currentTask?.assignee && !entries.some((entry) => Number(entry.id) === currentTask.assignee.id)) {
        entries.push({
            id: currentTask.assignee.id,
            label: `${currentTask.assignee.full_name} (${currentTask.assignee.role})`,
        });
    }

    elements.taskAssignee.innerHTML = entries
        .map((entry) => `<option value="${entry.id}">${entry.label}</option>`)
        .join("");

    if (selectedAssigneeId) {
        elements.taskAssignee.value = String(selectedAssigneeId);
    } else {
        elements.taskAssignee.value = "";
    }
}

function statusClassName(status) {
    if (status === "in_progress") {
        return "in-progress";
    }
    return status;
}

function humanizeStatus(status) {
    return status.replace("_", " ");
}

async function api(path, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {}),
    };

    if (state.token) {
        headers.Authorization = `Bearer ${state.token}`;
    }

    let response;
    const requestUrl = `${API_ORIGIN}${path}`;

    try {
        response = await fetch(requestUrl, {
            ...options,
            headers,
        });
    } catch {
        throw new Error("The application could not reach the API. If the backend is down, restart it and try again.");
    }

    const isJson = response.headers.get("content-type")?.includes("application/json");
    const payload = isJson ? await response.json() : null;

    if (!response.ok) {
        if (response.status === 401) {
            clearSession();
            render();
        }
        const message = payload?.error?.message || "The request failed.";
        throw new Error(message);
    }

    return payload;
}

function handleError(error) {
    showBanner(error.message || "Something went wrong.", "error");
}

function showBanner(message, tone = "success", timeoutMs = 2600) {
    elements.banner.textContent = message;
    elements.banner.dataset.tone = tone;
    elements.banner.classList.remove("hidden");
    window.clearTimeout(showBanner.timeoutId);
    showBanner.timeoutId = window.setTimeout(() => {
        elements.banner.classList.add("hidden");
    }, timeoutMs);
}
