const statusPill = document.getElementById("modelStatusPill");
const statusText = document.getElementById("modelStatusText");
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

// Tabs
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
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Prediction failed.");
    }
    renderPrediction(data);
  } catch (err) {
    resultError.textContent = err.message;
    resultError.classList.remove("hidden");
  } finally {
    resultLoading.classList.add("hidden");
    predictBtn.disabled = false;
  }
});

function renderPrediction(data) {
  const { prediction, top_k, advisory, model_arch } = data;
  const catBadge = document.getElementById("categoryBadge");
  catBadge.textContent = prediction.category;
  catBadge.className = `badge ${prediction.is_healthy ? "badge-healthy" : "badge-disease"}`;

  document.getElementById("severityBadge").textContent = `Severity: ${prediction.severity}`;
  document.getElementById("usedModelTag").textContent = `Model: ${model_arch}`;
  document.getElementById("predTitle").textContent = `${prediction.crop} — ${prediction.condition}`;
  document.getElementById("predSubtitle").textContent =
    `Class: ${prediction.class_name} (${(prediction.confidence * 100).toFixed(1)}% confidence)`;

  document.getElementById("riskAlertBox").textContent = advisory.contextual_risk_alert;

  const topkEl = document.getElementById("topkBars");
  topkEl.innerHTML = "";
  top_k.forEach((item) => {
    const pct = (item.confidence * 100).toFixed(1);
    const row = document.createElement("div");
    row.className = "bar-row";
    row.innerHTML = `
      <div class="bar-meta">
        <span>${item.crop} — ${item.condition}</span>
        <strong>${pct}%</strong>
      </div>
      <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
    `;
    topkEl.appendChild(row);
  });

  document.getElementById("advSymptoms").textContent = advisory.symptoms;
  fillList("advImmediate", advisory.immediate_actions);
  fillList("advPreventive", advisory.preventive_measures);
  document.getElementById("advSafe").textContent = advisory.safe_input_guidance;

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

async function initHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    if (data.model_loaded) {
      statusPill.classList.add("ready");
      const acc = data.test_metrics?.accuracy
        ? ` • ${(data.test_metrics.accuracy * 100).toFixed(1)}% test acc`
        : "";
      statusText.textContent = `${data.model_arch} (${data.num_classes} classes${acc})`;
    } else {
      statusPill.classList.add("error");
      statusText.textContent = "Model not loaded";
    }
  } catch {
    statusPill.classList.add("error");
    statusText.textContent = "API unreachable";
  }
}

async function initSamples() {
  try {
    const res = await fetch("/api/samples");
    const data = await res.json();
    if (!data.samples || data.samples.length === 0) return;

    const section = document.getElementById("samplesSection");
    const grid = document.getElementById("samplesGrid");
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

async function initMetrics() {
  try {
    const res = await fetch("/api/metrics");
    if (!res.ok) return;
    const data = await res.json();

    const kpis = document.getElementById("metricsKpis");
    const best = data.models[data.selected_model];
    kpis.innerHTML = `
      <div class="kpi-card"><div class="label">Selected Model</div><div class="value">${data.selected_model}</div></div>
      <div class="kpi-card"><div class="label">Held-Out Test Accuracy</div><div class="value">${(best.accuracy * 100).toFixed(1)}%</div></div>
      <div class="kpi-card"><div class="label">Weighted F1 Score</div><div class="value">${(best.weighted_f1 * 100).toFixed(1)}%</div></div>
      <div class="kpi-card"><div class="label">Canonical Classes</div><div class="value">${data.dataset.num_classes}</div></div>
    `;

    const tbody = document.querySelector("#metricsTable tbody");
    tbody.innerHTML = "";
    Object.entries(data.models).forEach(([name, m]) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${name}</strong>${name === data.selected_model ? " (Deployed)" : ""}</td>
        <td>${(m.best_val_acc * 100).toFixed(1)}%</td>
        <td>${(m.accuracy * 100).toFixed(1)}%</td>
        <td>${(m.macro_precision * 100).toFixed(1)}%</td>
        <td>${(m.macro_recall * 100).toFixed(1)}%</td>
        <td>${(m.macro_f1 * 100).toFixed(1)}%</td>
        <td>${(m.weighted_f1 * 100).toFixed(1)}%</td>
      `;
      tbody.appendChild(tr);
    });

    const plotsGrid = document.getElementById("plotsGrid");
    plotsGrid.innerHTML = "";
    const titles = {
      model_comparison: "Model Comparison (Custom CNN vs MobileNetV2)",
      training_curves: "Training & Validation Curves",
      confusion_matrix: "Confusion Matrix (Held-Out Test Set)",
      eda_class_distribution: "Dataset EDA: Class Distribution",
    };
    Object.entries(data.plots || {}).forEach(([k, url]) => {
      const card = document.createElement("div");
      card.className = "card plot-card";
      card.innerHTML = `<h3>${titles[k] || k}</h3><img src="${url}" alt="${titles[k] || k}" />`;
      plotsGrid.appendChild(card);
    });
  } catch {
    // Ignore if metrics not generated yet
  }
}

async function initCatalog() {
  try {
    const res = await fetch("/api/classes");
    const data = await res.json();
    catalogData = data.classes || [];

    const cropFilter = document.getElementById("cropFilter");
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
      item.class_name.toLowerCase().includes(q);
    return matchCrop && matchText;
  });

  filtered.forEach((item) => {
    const card = document.createElement("div");
    card.className = "catalog-item";
    const isHealthy = item.category === "healthy";
    card.innerHTML = `
      <span class="badge ${isHealthy ? "badge-healthy" : "badge-disease"}">${item.category}</span>
      <h4>${item.crop} — ${item.condition}</h4>
      <p class="small muted">${item.symptoms}</p>
      <p class="small"><strong>Action:</strong> ${item.immediate_actions[0]}</p>
    `;
    grid.appendChild(card);
  });
}

initHealth();
initSamples();
initMetrics();
initCatalog();
