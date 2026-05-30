const api = {
  token: localStorage.getItem("codejudge_token") || "",
  currentUser: null,
  currentProblem: null,
  problems: [],
  submissions: [],
  difficultyFilter: "All",
};

const $ = (id) => document.getElementById(id);

function authHeaders() {
  return api.token ? { Authorization: `Bearer ${api.token}` } : {};
}

function setMessage(node, text, type = "") {
  node.textContent = text;
  node.className = `message ${type}`.trim();
}

function setStatus(text, className = "") {
  const node = $("submitStatus");
  node.textContent = text;
  node.className = `status-pill ${className}`.trim();
}

function showAuthView() {
  $("authView").classList.remove("hidden");
  $("appTopbar").classList.add("hidden");
  $("appView").classList.add("hidden");
}

function showAppView() {
  $("authView").classList.add("hidden");
  $("appTopbar").classList.remove("hidden");
  $("appView").classList.remove("hidden");
}

async function request(path, options = {}) {
  const response = await fetch(path, options);
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message = typeof data === "object" && data.detail ? data.detail : "请求失败";
    throw new Error(Array.isArray(message) ? JSON.stringify(message) : message);
  }

  return data;
}

async function login(event) {
  event.preventDefault();
  const formData = new URLSearchParams();
  formData.set("username", $("username").value.trim());
  formData.set("password", $("password").value);

  try {
    const data = await request("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: formData,
    });
    api.token = data.access_token;
    localStorage.setItem("codejudge_token", api.token);
    setMessage($("authMessage"), "登录成功", "success");
    await enterApp();
  } catch (error) {
    setMessage($("authMessage"), error.message, "error");
  }
}

async function register(event) {
  event.preventDefault();
  const payload = {
    username: $("registerUsername").value.trim(),
    email: $("registerEmail").value.trim(),
    password: $("registerPassword").value,
  };

  try {
    await request("/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("username").value = payload.username;
    $("password").value = payload.password;
    showAuthMode("login");
    setMessage($("authMessage"), "注册成功，可以直接登录", "success");
  } catch (error) {
    setMessage($("authMessage"), error.message, "error");
  }
}

function showAuthMode(mode) {
  const isLogin = mode === "login";
  $("loginForm").classList.toggle("hidden", !isLogin);
  $("registerForm").classList.toggle("hidden", isLogin);
  $("showLoginBtn").classList.toggle("active", isLogin);
  $("showRegisterBtn").classList.toggle("active", !isLogin);
  setMessage($("authMessage"), "");
}

async function enterApp() {
  await loadMe();
  showAppView();
  await loadSubmissions();
  await loadProblems();
  await loadLeaderboard();
  updateProgress();
}

async function loadMe() {
  if (!api.token) {
    api.currentUser = null;
    $("userBadge").textContent = "未登录";
    updateRoleView();
    showAuthView();
    return;
  }

  try {
    api.currentUser = await request("/auth/me", { headers: authHeaders() });
    $("userBadge").textContent = `${api.currentUser.username}${api.currentUser.is_admin ? " · 管理员" : ""}`;
    updateRoleView();
  } catch {
    api.token = "";
    api.currentUser = null;
    localStorage.removeItem("codejudge_token");
    $("userBadge").textContent = "未登录";
    updateRoleView();
    showAuthView();
  }
}

function logout() {
  api.token = "";
  api.currentUser = null;
  api.currentProblem = null;
  localStorage.removeItem("codejudge_token");
  $("userBadge").textContent = "未登录";
  $("submissionList").innerHTML = "";
  setMessage($("authMessage"), "已退出");
  updateRoleView();
  showAuthView();
}

function updateRoleView() {
  const isAdmin = Boolean(api.currentUser && api.currentUser.is_admin);
  $("createProblemPanel").classList.toggle("hidden", !isAdmin);
}

function solvedProblemIds() {
  return new Set(
    api.submissions
      .filter((submission) => submission.status === "Accepted")
      .map((submission) => submission.problem_id)
  );
}

function updateProgress() {
  $("totalProblems").textContent = api.problems.length;
  $("solvedProblems").textContent = solvedProblemIds().size;
  $("submissionCount").textContent = api.submissions.length;
}

async function loadProblems() {
  api.problems = await request("/problems");
  renderProblemList();

  if (api.problems.length) {
    const selected = api.currentProblem
      ? api.problems.find((problem) => problem.id === api.currentProblem.id)
      : api.problems[0];
    if (selected) await selectProblem(selected.id);
  }
}

function renderProblemList() {
  const list = $("problemList");
  list.innerHTML = "";

  const keyword = $("problemSearch").value.trim().toLowerCase();
  const filtered = api.problems.filter((problem) => {
    const matchDifficulty =
      api.difficultyFilter === "All" || problem.difficulty === api.difficultyFilter;
    const text = `${problem.title} ${problem.tags}`.toLowerCase();
    return matchDifficulty && (!keyword || text.includes(keyword));
  });

  if (!filtered.length) {
    list.innerHTML = `<div class="compact-item"><span class="meta">暂无题目</span></div>`;
    return;
  }

  const solved = solvedProblemIds();
  filtered.forEach((problem) => {
    const isSolved = solved.has(problem.id);
    const item = document.createElement("div");
    item.className = "problem-item";
    item.dataset.problemId = problem.id;
    item.innerHTML = `
      <div class="problem-row-main">
        <strong><span class="problem-id">#${problem.id}</span>${escapeHtml(problem.title)}</strong>
        <span class="difficulty-mini ${problem.difficulty.toLowerCase()}">${escapeHtml(problem.difficulty)}</span>
      </div>
      <div class="problem-row-meta">
        <span class="meta">${escapeHtml(problem.tags || "no tags")}</span>
        ${isSolved ? `<span class="solved-mark">已通过</span>` : ""}
      </div>
    `;
    item.addEventListener("click", () => selectProblem(problem.id));
    list.appendChild(item);
  });
  updateSelectedProblemRow();
  updateProgress();
}

async function selectProblem(problemId) {
  api.currentProblem = await request(`/problems/${problemId}`);

  document.querySelectorAll(".problem-item").forEach((item) => {
    item.classList.toggle("active", Number(item.dataset.problemId) === Number(problemId));
  });

  $("difficultyBadge").textContent = api.currentProblem.difficulty;
  $("currentProblemTitle").textContent = api.currentProblem.title;
  $("currentProblemDescription").textContent = api.currentProblem.description;
  $("currentProblemMeta").textContent =
    `#${api.currentProblem.id} · ${api.currentProblem.tags || "no tags"} · 时间限制 ${api.currentProblem.time_limit_seconds}s`;
  fillProblemForm(api.currentProblem);

  const sample = api.currentProblem.test_cases?.[0];
  $("testCasePreview").innerHTML = sample
    ? `
      <pre>输入
${escapeHtml(sample.input_data)}</pre>
      <pre>输出
${escapeHtml(sample.expected_output)}</pre>
    `
    : "";
}

function updateSelectedProblemRow() {
  document.querySelectorAll(".problem-item").forEach((item) => {
    item.classList.toggle(
      "active",
      api.currentProblem && Number(item.dataset.problemId) === Number(api.currentProblem.id)
    );
  });
}

function fillProblemForm(problem) {
  $("problemTitle").value = problem.title;
  $("problemDifficulty").value = problem.difficulty;
  $("problemTags").value = problem.tags || "";
  $("problemTimeLimit").value = problem.time_limit_seconds || 3;
  $("problemDescription").value = problem.description;
  const sample = problem.test_cases?.[0];
  if (sample) {
    $("caseInput").value = sample.input_data.trimEnd();
    $("caseOutput").value = sample.expected_output.trimEnd();
  }
}

function problemPayloadFromForm() {
  return {
    title: $("problemTitle").value.trim(),
    description: $("problemDescription").value.trim(),
    difficulty: $("problemDifficulty").value,
    tags: $("problemTags").value.trim(),
    time_limit_seconds: Number($("problemTimeLimit").value || 3),
    test_cases: [
      {
        input_data: ensureNewline($("caseInput").value),
        expected_output: ensureNewline($("caseOutput").value),
        is_sample: true,
      },
    ],
  };
}

async function createProblem(event) {
  event.preventDefault();
  if (!api.currentUser?.is_admin) {
    setMessage($("problemMessage"), "当前账号不是管理员", "error");
    return;
  }

  try {
    const problem = await request("/problems", {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(problemPayloadFromForm()),
    });
    setMessage($("problemMessage"), "题目创建成功", "success");
    await loadProblems();
    await selectProblem(problem.id);
  } catch (error) {
    setMessage($("problemMessage"), error.message, "error");
  }
}

async function updateProblem() {
  if (!api.currentUser?.is_admin) {
    setMessage($("problemMessage"), "当前账号不是管理员", "error");
    return;
  }
  if (!api.currentProblem) {
    setMessage($("problemMessage"), "请先选择题目", "error");
    return;
  }

  try {
    const problem = await request(`/problems/${api.currentProblem.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(problemPayloadFromForm()),
    });
    setMessage($("problemMessage"), "题目更新成功", "success");
    await loadProblems();
    await selectProblem(problem.id);
  } catch (error) {
    setMessage($("problemMessage"), error.message, "error");
  }
}

async function deleteProblem() {
  if (!api.currentUser?.is_admin) {
    setMessage($("problemMessage"), "当前账号不是管理员", "error");
    return;
  }
  if (!api.currentProblem) {
    setMessage($("problemMessage"), "请先选择题目", "error");
    return;
  }
  if (!window.confirm(`确定删除题目「${api.currentProblem.title}」吗？`)) {
    return;
  }

  try {
    await request(`/problems/${api.currentProblem.id}`, {
      method: "DELETE",
      headers: authHeaders(),
    });
    api.currentProblem = null;
    setMessage($("problemMessage"), "题目删除成功", "success");
    await loadProblems();
  } catch (error) {
    setMessage($("problemMessage"), error.message, "error");
  }
}

async function submitCode() {
  if (!api.token) {
    setStatus("请先登录", "status-error");
    $("resultBox").textContent = "请先登录或注册普通用户。";
    return;
  }

  if (!api.currentProblem) {
    setStatus("请选择题目", "status-error");
    $("resultBox").textContent = "请先从左侧题目列表选择一道题。";
    return;
  }

  setStatus("评测中", "status-running");
  $("resultBox").textContent = "代码已提交，正在评测...";

  try {
    const submission = await request("/submissions", {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({
        problem_id: api.currentProblem.id,
        language: "python",
        code: $("codeInput").value,
      }),
    });
    renderResult(submission);
    await pollSubmission(submission.id);
    await loadSubmissions();
    await loadLeaderboard();
    renderProblemList();
    updateProgress();
  } catch (error) {
    setStatus("提交失败", "status-error");
    $("resultBox").textContent = error.message;
  }
}

async function pollSubmission(submissionId) {
  for (let i = 0; i < 8; i += 1) {
    const data = await request(`/submissions/${submissionId}`, { headers: authHeaders() });
    renderResult(data);
    if (!["Pending", "Running"].includes(data.status)) return;
    await new Promise((resolve) => setTimeout(resolve, 1200));
  }
}

function renderResult(submission) {
  const accepted = submission.status === "Accepted";
  const running = ["Pending", "Running"].includes(submission.status);
  setStatus(
    submission.status,
    accepted ? "status-accepted" : running ? "status-running" : "status-error"
  );

  $("resultBox").textContent = [
    `提交 ID: ${submission.id}`,
    `题目 ID: ${submission.problem_id}`,
    `状态: ${submission.status}`,
    `耗时: ${submission.runtime_ms ?? "-"} ms`,
    submission.error_message ? `信息: ${submission.error_message}` : "",
  ]
    .filter(Boolean)
    .join("\n");
}

async function loadSubmissions() {
  if (!api.token) {
    $("submissionList").innerHTML = `<div class="compact-item"><span class="meta">登录后显示提交记录</span></div>`;
    return;
  }

  try {
    const submissions = await request("/submissions", { headers: authHeaders() });
    api.submissions = submissions;
    $("submissionList").innerHTML =
      submissions.slice(0, 8).map((item) => `
        <div class="compact-item submission-${statusClass(item.status)}">
          <strong>#${item.id} · ${escapeHtml(item.status)}</strong>
          <span class="meta">题目 #${item.problem_id} · ${item.runtime_ms ?? "-"} ms</span>
        </div>
      `).join("") || `<div class="compact-item"><span class="meta">暂无提交</span></div>`;
    updateProgress();
  } catch {
    api.submissions = [];
    $("submissionList").innerHTML = `<div class="compact-item"><span class="meta">登录后显示提交记录</span></div>`;
    updateProgress();
  }
}

function statusClass(status) {
  if (status === "Accepted") return "accepted";
  if (["Pending", "Running"].includes(status)) return "running";
  return "failed";
}

async function loadLeaderboard() {
  try {
    const rows = await request("/leaderboard");
    $("leaderboardList").innerHTML =
      rows.map((row, index) => `
        <div class="compact-item">
          <strong>${index + 1}. ${escapeHtml(row.username)}</strong>
          <span class="meta">通过 ${row.accepted_count} · 提交 ${row.submission_count}</span>
        </div>
      `).join("") || `<div class="compact-item"><span class="meta">暂无数据</span></div>`;
  } catch (error) {
    $("leaderboardList").innerHTML = `<div class="compact-item"><span class="meta">${escapeHtml(error.message)}</span></div>`;
  }
}

function resetCode() {
  $("codeInput").value = "# 请在这里编写你的 Python 代码";
  setStatus("等待提交");
  $("resultBox").textContent = "评测结果会显示在这里。";
}

function togglePassword(button) {
  const input = $(button.dataset.target);
  const show = input.type === "password";
  input.type = show ? "text" : "password";
  button.textContent = show ? "隐藏" : "显示";
}

function ensureNewline(value) {
  return value.endsWith("\n") ? value : `${value}\n`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function bindEvents() {
  $("loginForm").addEventListener("submit", login);
  $("registerForm").addEventListener("submit", register);
  $("showLoginBtn").addEventListener("click", () => showAuthMode("login"));
  $("showRegisterBtn").addEventListener("click", () => showAuthMode("register"));
  document.querySelectorAll(".password-toggle").forEach((button) => {
    button.addEventListener("click", () => togglePassword(button));
  });
  $("logoutBtn").addEventListener("click", logout);
  $("refreshProblemsBtn").addEventListener("click", loadProblems);
  $("problemSearch").addEventListener("input", renderProblemList);
  document.querySelectorAll(".filter-button").forEach((button) => {
    button.addEventListener("click", () => {
      api.difficultyFilter = button.dataset.difficulty;
      document.querySelectorAll(".filter-button").forEach((item) => {
        item.classList.toggle("active", item === button);
      });
      renderProblemList();
    });
  });
  $("problemForm").addEventListener("submit", createProblem);
  $("updateProblemBtn").addEventListener("click", updateProblem);
  $("deleteProblemBtn").addEventListener("click", deleteProblem);
  $("submitBtn").addEventListener("click", submitCode);
  $("resetCodeBtn").addEventListener("click", resetCode);
  $("refreshSubmissionsBtn").addEventListener("click", loadSubmissions);
  $("refreshLeaderboardBtn").addEventListener("click", loadLeaderboard);
}

async function init() {
  bindEvents();
  if (api.token) {
    await enterApp();
  } else {
    showAuthView();
  }
}

init().catch((error) => {
  console.error(error);
  showAuthView();
  setMessage($("authMessage"), error.message, "error");
});
