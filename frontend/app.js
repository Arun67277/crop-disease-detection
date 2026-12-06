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

let selectedFile = null;
let catalogData = [];
let portalInitialized = false;

// Auth tab toggle
function setAuthMode(mode) {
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

function showAuthError(message) {
  authError.textContent = message;
  authError.classList.remove("hidden");
}

async function performLogin(email, password) {
  authError.classList.add("hidden");
  const res = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Unable to sign in.");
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
      throw new Error(data.detail || "Registration failed.");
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
  appView.classList.add("hidden");
  authView.classList.remove("hidden");
});

function enterPortal(user) {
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
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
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
  resultError.classList.add("hidden");
}

clearBtn.addEventListener("click", () => {
  selectedFile = null;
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
      showAuthError("Your session expired. Please sign in again.");
      return;
    }
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Unable to analyze this leaf photo.");
    }
    renderDiagnosis(data);
  } catch (err) {
    resultError.textContent = err.message;
    resultError.classList.remove("hidden");
  } finally {
    resultLoading.classList.add("hidden");
    predictBtn.disabled = false;
  }
});

function renderDiagnosis(data) {
  const { diagnosis, possible_conditions, advisory, context } = data;
  const catBadge = document.getElementById("categoryBadge");
  catBadge.textContent = diagnosis.is_healthy ? "Healthy Crop" : `${diagnosis.category} Issue`;
  catBadge.className = `badge ${diagnosis.is_healthy ? "badge-healthy" : "badge-disease"}`;

  document.getElementById("severityBadge").textContent =
    diagnosis.severity === "None" ? "No Disease Risk" : `Severity: ${diagnosis.severity}`;
  document.getElementById("contextSummaryTag").textContent =
    `Stage: ${context.crop_stage} • Humidity: ${context.humidity_level}`;

  document.getElementById("predTitle").textContent = `${diagnosis.crop} — ${diagnosis.condition}`;
  document.getElementById("predSymptoms").textContent = `Leaf Symptoms: ${advisory.symptoms}`;
  document.getElementById("riskAlertBox").textContent = advisory.contextual_risk_alert;

  fillList("advImmediate", advisory.immediate_actions);
  fillList("advPreventive", advisory.preventive_measures);
  document.getElementById("advSafe").textContent = advisory.safe_input_guidance;

  const listEl = document.getElementById("possibleConditionsList");
  listEl.innerHTML = "";
  const row = document.createElement("div");
  row.className = "cond-chip-row";
  (possible_conditions || []).forEach((item) => {
    const chip = document.createElement("span");
    chip.className = "cond-chip";
    chip.textContent = `${item.crop}: ${item.condition}`;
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

async function initSamples() {
  try {
    const res = await fetch("/api/samples");
    if (!res.ok) return;
    const data = await res.json();
    if (!data.samples || data.samples.length === 0) return;

    const section = document.getElementById("samplesSection");
    const grid = document.getElementById("samplesGrid");
    grid.innerHTML = "";
    section.classList.remove("hidden");

    data.samples.forEach((s) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sample-card";
      btn.innerHTML = `<img src="${s.url}" alt="${s.name}" /><span>${s.name}</span>`;
      btn.addEventListener("click", async () => {
        const imgRes = await fetch(s.url);
        const blob = await imgRes.blob();
        const file = new File([blob], s.filename, { type: blob.type || "image/jpeg" });
        setSelectedFile(file);
        predictBtn.click();
      });
      grid.appendChild(btn);
    });
  } catch {
    // Ignore optional samples error
  }
}

async function initCatalog() {
  try {
    const res = await fetch("/api/classes");
    if (!res.ok) return;
    const data = await res.json();
    catalogData = data.guides || [];

    const cropFilter = document.getElementById("cropFilter");
    cropFilter.innerHTML = '<option value="all">All Crops</option>';
    (data.crops || []).forEach((crop) => {
      const opt = document.createElement("option");
      opt.value = crop;
      opt.textContent = crop;
      cropFilter.appendChild(opt);
    });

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
    const matchText =
      !q ||
      item.crop.toLowerCase().includes(q) ||
      item.condition.toLowerCase().includes(q) ||
      item.symptoms.toLowerCase().includes(q) ||
      item.immediate_actions.join(" ").toLowerCase().includes(q);
    return matchCrop && matchText;
  });

  filtered.forEach((item) => {
    const card = document.createElement("div");
    card.className = "catalog-item";
    const isHealthy = item.category === "healthy";
    const actionsHtml = item.immediate_actions.map((a) => `<li>${a}</li>`).join("");
    const prevHtml = item.preventive_measures.map((p) => `<li>${p}</li>`).join("");
    card.innerHTML = `
      <span class="badge ${isHealthy ? "badge-healthy" : "badge-disease"}">${isHealthy ? "Healthy" : item.category}</span>
      <h4>${item.crop} — ${item.condition}</h4>
      <p class="small muted">${item.symptoms}</p>
      <strong class="small">Immediate Measures:</strong>
      <ul>${actionsHtml}</ul>
      <strong class="small">Preventive Care:</strong>
      <ul>${prevHtml}</ul>
    `;
    grid.appendChild(card);
  });
}

checkSession();
