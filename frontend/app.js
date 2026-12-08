const i18n = window.AgroI18n;

const authView = document.getElementById("authView");
const appView = document.getElementById("appView");
const authError = document.getElementById("authError");
const showLoginTab = document.getElementById("showLoginTab");
const showRegisterTab = document.getElementById("showRegisterTab");
const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const demoLoginBtn = document.getElementById("demoLoginBtn");
const logoutBtn = document.getElementById("logoutBtn");
const userDisplayName = document.getElementById("userDisplayName");

const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const dropzonePrompt = document.getElementById("dropzonePrompt");
const previewImage = document.getElementById("previewImage");
const predictBtn = document.getElementById("predictBtn");
const clearBtn = document.getElementById("clearBtn");
const cropStageEl = document.getElementById("cropStage");
const humidityEl = document.getElementById("humidityLevel");

const resultEmpty = document.getElementById("resultEmpty");
const resultLoading = document.getElementById("resultLoading");
const resultError = document.getElementById("resultError");
const resultContent = document.getElementById("resultContent");

const agrobotToggle = document.getElementById("agrobotToggle");
const agrobotWindow = document.getElementById("agrobotWindow");
const agrobotCloseBtn = document.getElementById("agrobotCloseBtn");
const agrobotClearBtn = document.getElementById("agrobotClearBtn");
const agrobotMessages = document.getElementById("agrobotMessages");
const agrobotTyping = document.getElementById("agrobotTyping");
const agrobotSuggestions = document.getElementById("agrobotSuggestions");
const agrobotForm = document.getElementById("agrobotForm");
const agrobotInput = document.getElementById("agrobotInput");
const agrobotSendBtn = document.getElementById("agrobotSendBtn");
const sidebar = document.getElementById("sidebar");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");
const mobileMenuBtn = document.getElementById("mobileMenuBtn");
const sidebarAgroBotBtn = document.getElementById("sidebarAgroBotBtn");
const workspacePageTitle = document.getElementById("workspacePageTitle");

let selectedFile = null;
let catalogData = [];
let catalogCrops = [];
let sampleItems = [];
let currentUserData = null;
let lastDiagnosisData = null;
let lastAuthErrorRaw = "";
let lastResultErrorRaw = "";
let portalInitialized = false;
let chatHistory = [];
let activeTabName = "diagnose";

// Language switcher listeners & reactive updates
document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    i18n.setLang(btn.dataset.lang);
  });
});

i18n.subscribe(() => {
  if (currentUserData) {
    const loc = currentUserData.farm_location ? ` • ${currentUserData.farm_location}` : "";
    userDisplayName.textContent = `${currentUserData.full_name}${loc}`;
  }
  if (lastAuthErrorRaw && !authError.classList.contains("hidden")) {
    authError.textContent = i18n.translateValue(lastAuthErrorRaw);
  }
  if (lastResultErrorRaw && !resultError.classList.contains("hidden")) {
    resultError.textContent = i18n.translateValue(lastResultErrorRaw);
  }
  if (sampleItems.length > 0) {
    renderSamples();
  }
  if (lastDiagnosisData && !resultContent.classList.contains("hidden")) {
    renderDiagnosis(lastDiagnosisData);
  }
  if (catalogCrops.length > 0 || catalogData.length > 0) {
    renderCropFilterOptions();
    renderCatalog();
  }
  renderAgroBotMessages();
  renderAgroBotSuggestions();
  updateWorkspaceHeaderTitle();
});

i18n.applyDomTranslations();

function updateWorkspaceHeaderTitle() {
  if (!workspacePageTitle) return;
  const key = activeTabName === "catalog" ? "tab_catalog" : "tab_diagnose";
  workspacePageTitle.dataset.i18n = key;
  workspacePageTitle.textContent = i18n.t(key);
}

function closeMobileSidebar() {
  if (sidebar) sidebar.classList.remove("open");
  if (sidebarBackdrop) sidebarBackdrop.classList.add("hidden");
}

if (mobileMenuBtn) {
  mobileMenuBtn.addEventListener("click", () => {
    const isOpen = sidebar.classList.toggle("open");
    sidebarBackdrop.classList.toggle("hidden", !isOpen);
  });
}

if (sidebarBackdrop) {
  sidebarBackdrop.addEventListener("click", closeMobileSidebar);
}

// Auth tab toggle
function setAuthMode(mode) {
  lastAuthErrorRaw = "";
  authError.classList.add("hidden");
  if (mode === "login") {
    showLoginTab.classList.add("active");
    showRegisterTab.classList.remove("active");
    loginForm.classList.remove("hidden");
    registerForm.classList.add("hidden");
  } else {
    showRegisterTab.classList.add("active");
    showLoginTab.classList.remove("active");
    registerForm.classList.remove("hidden");
    loginForm.classList.add("hidden");
  }
}

showLoginTab.addEventListener("click", () => setAuthMode("login"));
showRegisterTab.addEventListener("click", () => setAuthMode("register"));

function showAuthError(rawMessage) {
  lastAuthErrorRaw = rawMessage;
  authError.textContent = i18n.translateValue(rawMessage);
  authError.classList.remove("hidden");
}

async function performLogin(email, password) {
  lastAuthErrorRaw = "";
  authError.classList.add("hidden");
  const res = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || i18n.t("err_signin_default"));
  }
  enterPortal(data.user);
}

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = document.getElementById("loginSubmitBtn");
  btn.disabled = true;
  try {
    await performLogin(
      document.getElementById("loginEmail").value,
      document.getElementById("loginPassword").value
    );
  } catch (err) {
    showAuthError(err.message);
  } finally {
    btn.disabled = false;
  }
});

demoLoginBtn.addEventListener("click", async () => {
  demoLoginBtn.disabled = true;
  try {
    await performLogin("farmer@agrosense.in", "agrosense123");
  } catch (err) {
    showAuthError(err.message);
  } finally {
    demoLoginBtn.disabled = false;
  }
});

registerForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  lastAuthErrorRaw = "";
  authError.classList.add("hidden");
  const btn = document.getElementById("registerSubmitBtn");
  btn.disabled = true;
  try {
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        full_name: document.getElementById("regName").value,
        email: document.getElementById("regEmail").value,
        farm_location: document.getElementById("regLocation").value,
        password: document.getElementById("regPassword").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || i18n.t("err_register_default"));
    }
    enterPortal(data.user);
  } catch (err) {
    showAuthError(err.message);
  } finally {
    btn.disabled = false;
  }
});

logoutBtn.addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" });
  currentUserData = null;
  chatHistory = [];
  closeMobileSidebar();
  agrobotWindow.classList.add("hidden");
  if (sidebarAgroBotBtn) sidebarAgroBotBtn.classList.remove("agrobot-active");
  appView.classList.add("hidden");
  authView.classList.remove("hidden");
});

function enterPortal(user) {
  currentUserData = user;
  const loc = user.farm_location ? ` • ${user.farm_location}` : "";
  userDisplayName.textContent = `${user.full_name}${loc}`;
  authView.classList.add("hidden");
  appView.classList.remove("hidden");
  if (!portalInitialized) {
    portalInitialized = true;
    initSamples();
    initCatalog();
  }
}

async function checkSession() {
  try {
    const res = await fetch("/api/auth/me");
    if (res.ok) {
      const data = await res.json();
      enterPortal(data.user);
      return;
    }
  } catch {
    // Show login screen
  }
  authView.classList.remove("hidden");
  appView.classList.add("hidden");
}

// Portal tabs
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    activeTabName = btn.dataset.tab;
    document.getElementById(`tab-${activeTabName}`).classList.add("active");
    updateWorkspaceHeaderTitle();
    closeMobileSidebar();
  });
});

// Upload & Drag-Drop
dropzone.addEventListener("click", () => fileInput.click());
dropzone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    fileInput.click();
  }
});

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    setSelectedFile(e.dataTransfer.files[0]);
  }
});

fileInput.addEventListener("change", () => {
  if (fileInput.files && fileInput.files[0]) {
    setSelectedFile(fileInput.files[0]);
  }
});

function setSelectedFile(file) {
  selectedFile = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    previewImage.src = e.target.result;
    previewImage.classList.remove("hidden");
    dropzonePrompt.classList.add("hidden");
  };
  reader.readAsDataURL(file);
  predictBtn.disabled = false;
  clearBtn.classList.remove("hidden");
  lastResultErrorRaw = "";
  resultError.classList.add("hidden");
}

clearBtn.addEventListener("click", () => {
  selectedFile = null;
  lastDiagnosisData = null;
  lastResultErrorRaw = "";
  fileInput.value = "";
  previewImage.src = "";
  previewImage.classList.add("hidden");
  dropzonePrompt.classList.remove("hidden");
  predictBtn.disabled = true;
  clearBtn.classList.add("hidden");
  resultContent.classList.add("hidden");
  resultError.classList.add("hidden");
  resultEmpty.classList.remove("hidden");
});

predictBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  resultEmpty.classList.add("hidden");
  resultContent.classList.add("hidden");
  lastResultErrorRaw = "";
  resultError.classList.add("hidden");
  resultLoading.classList.remove("hidden");
  predictBtn.disabled = true;

  try {
    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("crop_stage", cropStageEl.value);
    formData.append("humidity_level", humidityEl.value);

    const res = await fetch("/api/predict", { method: "POST", body: formData });
    if (res.status === 401) {
      appView.classList.add("hidden");
      authView.classList.remove("hidden");
      showAuthError(i18n.t("err_session_expired"));
      return;
    }
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || i18n.t("err_analyze_default"));
    }
    lastDiagnosisData = data;
    renderDiagnosis(data);
  } catch (err) {
    lastResultErrorRaw = err.message;
    resultError.textContent = i18n.translateValue(err.message);
    resultError.classList.remove("hidden");
  } finally {
    resultLoading.classList.add("hidden");
    predictBtn.disabled = false;
  }
});

function renderDiagnosis(data) {
  const { diagnosis, possible_conditions, advisory, context } = data;
  const catBadge = document.getElementById("categoryBadge");
  const catLabel = i18n.t(`cat_${diagnosis.category}`) || diagnosis.category;
  catBadge.textContent = diagnosis.is_healthy
    ? i18n.t("badge_healthy_crop")
    : `${catLabel} ${i18n.t("badge_issue_suffix")}`;
  catBadge.className = `badge ${diagnosis.is_healthy ? "badge-healthy" : "badge-disease"}`;

  const sevLabel = i18n.t(`sev_${diagnosis.severity}`) || diagnosis.severity;
  document.getElementById("severityBadge").textContent =
    diagnosis.severity === "None"
      ? i18n.t("severity_none")
      : `${i18n.t("severity_prefix")}: ${sevLabel}`;

  const stageLabel = i18n.translateValue(context.crop_stage);
  const humidityLabel = i18n.translateValue(context.humidity_level);
  document.getElementById("contextSummaryTag").textContent =
    `${i18n.t("context_stage_label")}: ${stageLabel} • ${i18n.t("context_humidity_label")}: ${humidityLabel}`;

  const cropName = i18n.translateValue(diagnosis.crop);
  const condName = i18n.translateValue(diagnosis.condition);
  document.getElementById("predTitle").textContent = `${cropName} — ${condName}`;
  document.getElementById("predSymptoms").textContent =
    `${i18n.t("leaf_symptoms_prefix")}: ${i18n.translateValue(advisory.symptoms)}`;
  document.getElementById("riskAlertBox").textContent =
    i18n.translateRiskAlert(advisory.contextual_risk_alert);

  fillList("advImmediate", advisory.immediate_actions.map(i18n.translateValue));
  fillList("advPreventive", advisory.preventive_measures.map(i18n.translateValue));
  document.getElementById("advSafe").textContent = i18n.translateValue(advisory.safe_input_guidance);

  const listEl = document.getElementById("possibleConditionsList");
  listEl.innerHTML = "";
  const row = document.createElement("div");
  row.className = "cond-chip-row";
  (possible_conditions || []).forEach((item) => {
    const chip = document.createElement("span");
    chip.className = "cond-chip";
    chip.textContent = `${i18n.translateValue(item.crop)}: ${i18n.translateValue(item.condition)}`;
    row.appendChild(chip);
  });
  listEl.appendChild(row);

  resultContent.classList.remove("hidden");
}

function fillList(id, items) {
  const ul = document.getElementById(id);
  ul.innerHTML = "";
  items.forEach((txt) => {
    const li = document.createElement("li");
    li.textContent = txt;
    ul.appendChild(li);
  });
}

function renderSamples() {
  const section = document.getElementById("samplesSection");
  const grid = document.getElementById("samplesGrid");
  grid.innerHTML = "";
  if (!sampleItems.length) return;
  section.classList.remove("hidden");

  sampleItems.forEach((s) => {
    const displayName = i18n.translateValue(s.name);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sample-card";
    btn.innerHTML = `<img src="${s.url}" alt="${displayName}" /><span>${displayName}</span>`;
    btn.addEventListener("click", async () => {
      const imgRes = await fetch(s.url);
      const blob = await imgRes.blob();
      const file = new File([blob], s.filename, { type: blob.type || "image/jpeg" });
      setSelectedFile(file);
      predictBtn.click();
    });
    grid.appendChild(btn);
  });
}

async function initSamples() {
  try {
    const res = await fetch("/api/samples");
    if (!res.ok) return;
    const data = await res.json();
    sampleItems = data.samples || [];
    renderSamples();
  } catch {
    // Ignore optional samples error
  }
}

function renderCropFilterOptions() {
  const cropFilter = document.getElementById("cropFilter");
  const previousValue = cropFilter.value || "all";
  cropFilter.innerHTML = `<option value="all">${i18n.t("filter_all_crops")}</option>`;
  catalogCrops.forEach((crop) => {
    const opt = document.createElement("option");
    opt.value = crop;
    opt.textContent = i18n.translateValue(crop);
    cropFilter.appendChild(opt);
  });
  cropFilter.value = previousValue;
}

async function initCatalog() {
  try {
    const res = await fetch("/api/classes");
    if (!res.ok) return;
    const data = await res.json();
    catalogData = data.guides || [];
    catalogCrops = data.crops || [];

    renderCropFilterOptions();
    const cropFilter = document.getElementById("cropFilter");
    const searchInput = document.getElementById("catalogSearch");
    searchInput.addEventListener("input", renderCatalog);
    cropFilter.addEventListener("change", renderCatalog);
    renderCatalog();
  } catch {
    // Ignore
  }
}

function renderCatalog() {
  const q = document.getElementById("catalogSearch").value.trim().toLowerCase();
  const crop = document.getElementById("cropFilter").value;
  const grid = document.getElementById("catalogGrid");
  grid.innerHTML = "";

  const filtered = catalogData.filter((item) => {
    const matchCrop = crop === "all" || item.crop === crop;
    const trCrop = i18n.translateValue(item.crop);
    const trCond = i18n.translateValue(item.condition);
    const trSymp = i18n.translateValue(item.symptoms);
    const trActions = item.immediate_actions.map(i18n.translateValue).join(" ");
    const matchText =
      !q ||
      item.crop.toLowerCase().includes(q) ||
      item.condition.toLowerCase().includes(q) ||
      item.symptoms.toLowerCase().includes(q) ||
      item.immediate_actions.join(" ").toLowerCase().includes(q) ||
      trCrop.toLowerCase().includes(q) ||
      trCond.toLowerCase().includes(q) ||
      trSymp.toLowerCase().includes(q) ||
      trActions.toLowerCase().includes(q);
    return matchCrop && matchText;
  });

  filtered.forEach((item) => {
    const card = document.createElement("div");
    card.className = "catalog-item";
    const isHealthy = item.category === "healthy";
    const badgeLabel = isHealthy
      ? i18n.t("card_healthy")
      : i18n.t(`cat_${item.category}`) || item.category;
    const actionsHtml = item.immediate_actions
      .map((a) => `<li>${i18n.translateValue(a)}</li>`)
      .join("");
    const prevHtml = item.preventive_measures
      .map((p) => `<li>${i18n.translateValue(p)}</li>`)
      .join("");
    card.innerHTML = `
      <span class="badge ${isHealthy ? "badge-healthy" : "badge-disease"}">${badgeLabel}</span>
      <h4>${i18n.translateValue(item.crop)} — ${i18n.translateValue(item.condition)}</h4>
      <p class="small muted">${i18n.translateValue(item.symptoms)}</p>
      <strong class="small">${i18n.t("card_immediate_label")}</strong>
      <ul>${actionsHtml}</ul>
      <strong class="small">${i18n.t("card_preventive_label")}</strong>
      <ul>${prevHtml}</ul>
    `;
    grid.appendChild(card);
  });
}

checkSession();

// AGROBOT AI CROP ASSISTANT
const SUGGESTION_KEYS = ["agrobot_q1", "agrobot_q2", "agrobot_q3", "agrobot_q4"];

function formatBotHtml(rawText) {
  const escaped = rawText
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
  return escaped
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/\n/g, "<br>");
}

function renderAgroBotMessages() {
  if (!agrobotMessages) return;
  agrobotMessages.innerHTML = "";

  const welcome = document.createElement("div");
  welcome.className = "agrobot-msg bot";
  welcome.textContent = i18n.t("agrobot_welcome");
  agrobotMessages.appendChild(welcome);

  chatHistory.forEach((msg) => {
    const bubble = document.createElement("div");
    bubble.className = `agrobot-msg ${msg.role === "user" ? "user" : "bot"}`;
    if (msg.role === "user") {
      bubble.textContent = msg.content;
    } else {
      bubble.innerHTML = formatBotHtml(msg.content);
    }
    agrobotMessages.appendChild(bubble);
  });

  agrobotMessages.scrollTop = agrobotMessages.scrollHeight;
}

function renderAgroBotSuggestions() {
  if (!agrobotSuggestions) return;
  agrobotSuggestions.innerHTML = "";
  if (chatHistory.length > 0) {
    agrobotSuggestions.classList.add("hidden");
    return;
  }
  agrobotSuggestions.classList.remove("hidden");
  SUGGESTION_KEYS.forEach((key) => {
    const text = i18n.t(key);
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "agrobot-chip";
    chip.textContent = text;
    chip.addEventListener("click", () => sendAgroBotMessage(text));
    agrobotSuggestions.appendChild(chip);
  });
}

async function sendAgroBotMessage(text) {
  const clean = text.trim();
  if (!clean) return;

  const historySnapshot = chatHistory.slice(-6);
  chatHistory.push({ role: "user", content: clean });
  agrobotInput.value = "";
  renderAgroBotMessages();
  renderAgroBotSuggestions();

  agrobotTyping.classList.remove("hidden");
  agrobotSendBtn.disabled = true;

  const cropContext = lastDiagnosisData
    ? {
        crop: lastDiagnosisData.diagnosis?.crop || "",
        condition: lastDiagnosisData.diagnosis?.condition || "",
        crop_stage: lastDiagnosisData.context?.crop_stage || "",
        humidity_level: lastDiagnosisData.context?.humidity_level || "",
      }
    : null;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: clean,
        language: i18n.getLang(),
        history: historySnapshot,
        crop_context: cropContext,
      }),
    });

    if (res.status === 401) {
      agrobotWindow.classList.add("hidden");
      appView.classList.add("hidden");
      authView.classList.remove("hidden");
      showAuthError(i18n.t("err_session_expired"));
      return;
    }

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || i18n.t("agrobot_error"));
    }
    chatHistory.push({ role: "assistant", content: data.reply });
  } catch (err) {
    const msg = err.message ? i18n.translateValue(err.message) : i18n.t("agrobot_error");
    chatHistory.push({ role: "assistant", content: msg });
  } finally {
    agrobotTyping.classList.add("hidden");
    agrobotSendBtn.disabled = false;
    renderAgroBotMessages();
    agrobotInput.focus();
  }
}

function openAgroBotWindow() {
  agrobotWindow.classList.remove("hidden");
  if (sidebarAgroBotBtn) sidebarAgroBotBtn.classList.add("agrobot-active");
  renderAgroBotMessages();
  renderAgroBotSuggestions();
  agrobotInput.focus();
}

function closeAgroBotWindow() {
  agrobotWindow.classList.add("hidden");
  if (sidebarAgroBotBtn) sidebarAgroBotBtn.classList.remove("agrobot-active");
}

if (agrobotToggle) {
  agrobotToggle.addEventListener("click", () => {
    if (agrobotWindow.classList.contains("hidden")) {
      openAgroBotWindow();
    } else {
      closeAgroBotWindow();
    }
  });
}

if (sidebarAgroBotBtn) {
  sidebarAgroBotBtn.addEventListener("click", () => {
    openAgroBotWindow();
    closeMobileSidebar();
  });
}

if (agrobotCloseBtn) {
  agrobotCloseBtn.addEventListener("click", closeAgroBotWindow);
}

if (agrobotClearBtn) {
  agrobotClearBtn.addEventListener("click", () => {
    chatHistory = [];
    renderAgroBotMessages();
    renderAgroBotSuggestions();
  });
}

if (agrobotForm) {
  agrobotForm.addEventListener("submit", (e) => {
    e.preventDefault();
    sendAgroBotMessage(agrobotInput.value);
  });
}

renderAgroBotMessages();
renderAgroBotSuggestions();
