const DEFAULT_AWS_URL = "https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws";
const LOCAL_API_URL = "http://127.0.0.1:8000";
const DECISION_THRESHOLD = 0.1792;
const HIGH_SIGNAL_FEATURES = new Set(["V10", "V12", "V14", "V17"]);
const PCA_KEYS = Array.from({ length: 28 }, (_, i) => `V${i + 1}`);
const ALL_KEYS = ["Time", ...PCA_KEYS, "Amount"];

const SAMPLE_LEGITIMATE = Object.fromEntries(ALL_KEYS.map((k) => [k, 0.0]));

const SAMPLE_FRAUDULENT = {
  Time: 6986.0,
  V1: -4.39797444171999,
  V2: 1.35836702839758,
  V3: -2.5928442182573,
  V4: 2.67978696694832,
  V5: -1.12813094208956,
  V6: -1.70653638774951,
  V7: -3.49619729302467,
  V8: -0.248777743025673,
  V9: -0.24776789948008,
  V10: -4.80163740602813,
  V11: 4.89584422347523,
  V12: -10.9128193194019,
  V13: 0.184371685834387,
  V14: -6.77109672468083,
  V15: -0.0073261825777121,
  V16: -7.35808322132346,
  V17: -12.5984185405511,
  V18: -5.13154862842983,
  V19: 0.308333945758691,
  V20: -0.17160787864796,
  V21: 0.573574068424352,
  V22: 0.176967718048195,
  V23: -0.436206883597401,
  V24: -0.0535018648884285,
  V25: 0.252405261951833,
  V26: -0.657487754764504,
  V27: -0.827135714578603,
  V28: 0.849573379985768,
  Amount: 59.0,
};

const els = {
  pcaGrid: document.getElementById("pcaGrid"),
  predictForm: document.getElementById("predictForm"),
  formValidationError: document.getElementById("formValidationError"),
  submitBtn: document.getElementById("submitBtn"),
  submitSpinner: document.getElementById("submitSpinner"),
  submitLabel: document.getElementById("submitLabel"),
  apiStatusPill: document.getElementById("apiStatusPill"),
  apiStatusText: document.getElementById("apiStatusText"),
  refreshStatusBtn: document.getElementById("refreshStatusBtn"),
  docsLink: document.getElementById("docsLink"),
  apiBaseInput: document.getElementById("apiBaseInput"),
  useAwsBtn: document.getElementById("useAwsBtn"),
  useLocalBtn: document.getElementById("useLocalBtn"),
  presetLegitBtn: document.getElementById("presetLegitBtn"),
  presetFraudBtn: document.getElementById("presetFraudBtn"),
  resetFormBtn: document.getElementById("resetFormBtn"),
  toggleJsonBtn: document.getElementById("toggleJsonBtn"),
  jsonDrawer: document.getElementById("jsonDrawer"),
  jsonInput: document.getElementById("jsonInput"),
  applyJsonBtn: document.getElementById("applyJsonBtn"),
  jsonError: document.getElementById("jsonError"),
  resultIdle: document.getElementById("resultIdle"),
  resultLoading: document.getElementById("resultLoading"),
  resultError: document.getElementById("resultError"),
  resultSuccess: document.getElementById("resultSuccess"),
  errorTitle: document.getElementById("errorTitle"),
  errorMessage: document.getElementById("errorMessage"),
  verdictBanner: document.getElementById("verdictBanner"),
  verdictLabel: document.getElementById("verdictLabel"),
  verdictCode: document.getElementById("verdictCode"),
  metricPrediction: document.getElementById("metricPrediction"),
  metricIsFraud: document.getElementById("metricIsFraud"),
  metricScore: document.getElementById("metricScore"),
  metricLatency: document.getElementById("metricLatency"),
  thresholdDelta: document.getElementById("thresholdDelta"),
  gaugeMarker: document.getElementById("gaugeMarker"),
  rawJsonOutput: document.getElementById("rawJsonOutput"),
};

function buildPcaInputs() {
  const fragment = document.createDocumentFragment();
  for (const key of PCA_KEYS) {
    const field = document.createElement("div");
    field.className = "field";

    const label = document.createElement("label");
    label.className = "field-label";
    label.htmlFor = `field-${key}`;
    label.appendChild(document.createTextNode(key));

    if (HIGH_SIGNAL_FEATURES.has(key)) {
      const badge = document.createElement("span");
      badge.className = "signal-tag";
      badge.textContent = "signal";
      label.appendChild(badge);
    }

    const input = document.createElement("input");
    input.id = `field-${key}`;
    input.name = key;
    input.type = "number";
    input.step = "any";
    input.value = "0";
    input.required = true;

    field.appendChild(label);
    field.appendChild(input);
    fragment.appendChild(field);
  }
  els.pcaGrid.appendChild(fragment);
}

function getApiBaseUrl() {
  const raw = (els.apiBaseInput.value || DEFAULT_AWS_URL).trim().replace(/\/+$/, "");
  try {
    const parsed = new URL(raw);
    if (parsed.protocol === "http:" || parsed.protocol === "https:") {
      return parsed.origin + parsed.pathname.replace(/\/+$/, "");
    }
  } catch {
    // Fall back to default live Lambda URL if input is invalid
  }
  return DEFAULT_AWS_URL;
}

function populateForm(transaction) {
  clearFieldErrors();
  for (const key of ALL_KEYS) {
    const input = document.getElementById(`field-${key}`);
    if (input && key in transaction) {
      input.value = String(transaction[key]);
    }
  }
}

function clearFieldErrors() {
  els.formValidationError.classList.add("hidden");
  els.formValidationError.textContent = "";
  for (const key of ALL_KEYS) {
    const input = document.getElementById(`field-${key}`);
    if (input) {
      input.classList.remove("input-invalid");
    }
  }
}

function collectAndValidatePayload() {
  clearFieldErrors();
  const payload = {};
  const invalidFields = [];

  for (const key of ALL_KEYS) {
    const input = document.getElementById(`field-${key}`);
    const raw = input.value.trim();
    const num = Number(raw);

    const invalidNumber = raw === "" || !Number.isFinite(num);
    const invalidRange = (key === "Time" || key === "Amount") && num < 0;

    if (invalidNumber || invalidRange) {
      input.classList.add("input-invalid");
      invalidFields.push(invalidRange ? `${key} (must be ≥ 0)` : key);
    } else {
      payload[key] = num;
    }
  }

  if (invalidFields.length > 0) {
    els.formValidationError.textContent = `Please provide valid finite numbers for: ${invalidFields.join(", ")}.`;
    els.formValidationError.classList.remove("hidden");
    return null;
  }

  return payload;
}

function setResultView(mode) {
  els.resultIdle.classList.toggle("hidden", mode !== "idle");
  els.resultLoading.classList.toggle("hidden", mode !== "loading");
  els.resultError.classList.toggle("hidden", mode !== "error");
  els.resultSuccess.classList.toggle("hidden", mode !== "success");
}

function setSubmitting(isSubmitting) {
  els.submitBtn.disabled = isSubmitting;
  els.submitSpinner.classList.toggle("hidden", !isSubmitting);
  els.submitLabel.textContent = isSubmitting ? "Analysing…" : "Run Fraud Prediction";
}

function showError(title, message) {
  els.errorTitle.textContent = title;
  els.errorMessage.textContent = message;
  setResultView("error");
}

function formatApiErrorDetail(status, data) {
  if (status === 429) {
    return {
      title: "Monthly API Quota Reached (HTTP 429)",
      message: "The 5,000 requests/month free-tier limit has been reached. Quota resets automatically next UTC month.",
    };
  }
  if (status === 422 && Array.isArray(data?.detail)) {
    const msgs = data.detail.map((err) => {
      const loc = Array.isArray(err.loc) ? err.loc.slice(1).join(".") : "input";
      return `${loc}: ${err.msg}`;
    });
    return {
      title: "Input Validation Error (HTTP 422)",
      message: msgs.join(" · "),
    };
  }
  if (status === 503) {
    return {
      title: "Service Unavailable (HTTP 503)",
      message: typeof data?.detail === "string" ? data.detail : "Model or quota check is temporarily unavailable.",
    };
  }
  return {
    title: `Request Failed (HTTP ${status})`,
    message: typeof data?.detail === "string" ? data.detail : "Unexpected error returned by the prediction API.",
  };
}

function renderPrediction(data, elapsedMs) {
  const isFraud = Boolean(data.is_fraud);
  const score = Number(data.decision_score);

  els.verdictBanner.className = `verdict-banner ${isFraud ? "verdict-fraud" : "verdict-legit"}`;
  els.verdictLabel.textContent = isFraud ? "Fraudulent Transaction" : "Legitimate Transaction";
  els.verdictCode.textContent = String(data.prediction);

  els.metricPrediction.textContent = String(data.prediction);
  els.metricIsFraud.textContent = String(isFraud);
  els.metricScore.textContent = Number.isFinite(score) ? score.toFixed(4) : "—";
  els.metricLatency.textContent = `${Math.round(elapsedMs)} ms`;

  const delta = score - DECISION_THRESHOLD;
  const sign = delta >= 0 ? "+" : "";
  els.thresholdDelta.textContent = `${sign}${delta.toFixed(4)} vs threshold`;

  // Map score roughly into [0%, 100%] centred around threshold 0.1792 at 52%
  const clampedDelta = Math.max(-5, Math.min(5, delta));
  const pct = 52 + (clampedDelta / 5) * 44;
  els.gaugeMarker.style.left = `${pct}%`;

  els.rawJsonOutput.textContent = JSON.stringify(data, null, 2);
  setResultView("success");
}

async function checkApiStatus() {
  const base = getApiBaseUrl();
  els.docsLink.href = `${base}/docs`;
  els.apiStatusPill.className = "status-pill status-checking";
  els.apiStatusText.textContent = "Checking API…";

  try {
    const [healthRes, readyRes] = await Promise.all([
      fetch(`${base}/health`, { method: "GET" }),
      fetch(`${base}/ready`, { method: "GET" }),
    ]);

    if (healthRes.ok && readyRes.ok) {
      els.apiStatusPill.className = "status-pill status-ready";
      els.apiStatusText.textContent = "API Online · Model Ready";
      return;
    }

    if (healthRes.status === 429 || readyRes.status === 429) {
      els.apiStatusPill.className = "status-pill status-error";
      els.apiStatusText.textContent = "Monthly Quota Reached (429)";
      return;
    }

    els.apiStatusPill.className = "status-pill status-error";
    els.apiStatusText.textContent = `Degraded (${readyRes.status})`;
  } catch {
    els.apiStatusPill.className = "status-pill status-error";
    els.apiStatusText.textContent = "API Unreachable";
  }
}

async function handleSubmit(event) {
  event.preventDefault();
  const payload = collectAndValidatePayload();
  if (!payload) {
    return;
  }

  const base = getApiBaseUrl();
  setSubmitting(true);
  setResultView("loading");
  const start = performance.now();

  try {
    const response = await fetch(`${base}/predict/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const elapsedMs = performance.now() - start;

    let data = null;
    try {
      data = await response.json();
    } catch {
      data = null;
    }

    if (!response.ok) {
      const formatted = formatApiErrorDetail(response.status, data);
      showError(formatted.title, formatted.message);
      return;
    }

    renderPrediction(data, elapsedMs);
  } catch (err) {
    showError(
      "Network or CORS Error",
      `Could not reach ${base}/predict/. Check that the endpoint is running and reachable (${err.message}).`
    );
  } finally {
    setSubmitting(false);
  }
}

function handleApplyJson() {
  els.jsonError.textContent = "";
  try {
    const parsed = JSON.parse(els.jsonInput.value);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      els.jsonError.textContent = "JSON must be an object with transaction fields.";
      return;
    }
    const missing = ALL_KEYS.filter((k) => !(k in parsed));
    if (missing.length > 0) {
      els.jsonError.textContent = `Missing keys: ${missing.slice(0, 6).join(", ")}${missing.length > 6 ? "…" : ""}`;
      return;
    }
    populateForm(parsed);
    els.jsonDrawer.classList.add("hidden");
  } catch (err) {
    els.jsonError.textContent = `Invalid JSON: ${err.message}`;
  }
}

function init() {
  buildPcaInputs();
  populateForm(SAMPLE_LEGITIMATE);

  els.predictForm.addEventListener("submit", handleSubmit);
  els.refreshStatusBtn.addEventListener("click", checkApiStatus);
  els.presetLegitBtn.addEventListener("click", () => populateForm(SAMPLE_LEGITIMATE));
  els.presetFraudBtn.addEventListener("click", () => populateForm(SAMPLE_FRAUDULENT));
  els.resetFormBtn.addEventListener("click", () => {
    populateForm(SAMPLE_LEGITIMATE);
    setResultView("idle");
  });
  els.toggleJsonBtn.addEventListener("click", () => {
    els.jsonDrawer.classList.toggle("hidden");
    els.jsonError.textContent = "";
  });
  els.applyJsonBtn.addEventListener("click", handleApplyJson);

  els.useAwsBtn.addEventListener("click", () => {
    els.apiBaseInput.value = DEFAULT_AWS_URL;
    checkApiStatus();
  });
  els.useLocalBtn.addEventListener("click", () => {
    els.apiBaseInput.value = LOCAL_API_URL;
    checkApiStatus();
  });

  checkApiStatus();
}

init();
