/* ──────────────────────────────────────────────────────────────
   ImageInsight — Frontend Application Logic
   ────────────────────────────────────────────────────────────── */

(() => {
  "use strict";

  // ── DOM References ──────────────────────────────────────────
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => document.querySelectorAll(s);

  const fileInput      = $("#file-input");
  const uploadZone     = $("#upload-zone");
  const fileInfo       = $("#file-info");
  const previewImg     = $("#preview-img");
  const previewHolder  = $("#preview-placeholder");
  const modeBtns       = $$(".mode-btn");
  const runBtn         = $("#run-btn");
  const clearBtn       = $("#clear-btn");
  const copyBtn        = $("#copy-btn");
  const downloadBtn    = $("#download-btn");
  const outputBox      = $("#output-box");
  const statusPill     = $("#status-pill");
  const statusDot      = $("#status-dot");
  const keywordInput   = $("#keyword-input");
  const highlightBtn   = $("#highlight-btn");
  const freqList       = $("#freq-list");
  const navWorkspace   = $("#nav-workspace");
  const navHistory     = $("#nav-history");
  const workspacePage  = $("#page-workspace");
  const historyPage    = $("#page-history");
  const historyList    = $("#history-list");
  const historyClear   = $("#history-clear");
  const historyEmpty   = $("#history-empty");
  const menuToggle     = $("#menu-toggle");
  const sidebar        = $("#sidebar");
  const mockToggle     = $("#mock-toggle");

  let currentMode = "ocr";
  let lastRawText = "";

  // ── Navigation ──────────────────────────────────────────────
  function showPage(page) {
    workspacePage.style.display = page === "workspace" ? "block" : "none";
    historyPage.style.display   = page === "history"   ? "block" : "none";
    navWorkspace.classList.toggle("active", page === "workspace");
    navHistory.classList.toggle("active",   page === "history");
    if (page === "history") loadHistory();
  }

  navWorkspace.addEventListener("click", (e) => { e.preventDefault(); showPage("workspace"); });
  navHistory.addEventListener("click",   (e) => { e.preventDefault(); showPage("history"); loadHistory(); });
  menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));

  // ── Mode Switching ──────────────────────────────────────────
  modeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      modeBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      currentMode = btn.dataset.mode;
    });
  });

  // ── File Upload ─────────────────────────────────────────────
  uploadZone.addEventListener("click", () => fileInput.click());
  uploadZone.addEventListener("dragover", (e) => { e.preventDefault(); uploadZone.classList.add("drag-over"); });
  uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("drag-over"));
  uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadZone.classList.remove("drag-over");
    if (e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      handleFile(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener("change", () => {
    if (fileInput.files[0]) handleFile(fileInput.files[0]);
  });

  function handleFile(file) {
    fileInfo.textContent = `${file.name}  (${(file.size / 1024).toFixed(1)} KB)`;
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      previewImg.style.display = "block";
      previewHolder.style.display = "none";
    };
    reader.readAsDataURL(file);
  }

  // ── Status helpers ──────────────────────────────────────────
  function setStatus(text, type = "idle") {
    statusPill.querySelector("span:last-child").textContent = text;
    statusDot.style.background =
      type === "error" ? "var(--red)" :
      type === "running" ? "var(--amber)" : "var(--green)";
  }

  function setOutput(text, isError = false) {
    lastRawText = text;
    outputBox.textContent = text;
    outputBox.classList.toggle("error", isError);
  }

  function setLoading(on) {
    runBtn.disabled = on;
    runBtn.innerHTML = on
      ? '<span class="spinner"></span> Running…'
      : '▶ Run';
  }

  // ── Run Pipeline ────────────────────────────────────────────
  runBtn.addEventListener("click", async () => {
    const file = fileInput.files[0];
    if (!file) {
      setStatus("No image selected", "error");
      setOutput("Please upload an image first.", true);
      return;
    }

    setLoading(true);
    setStatus("Processing…", "running");
    freqList.innerHTML = "";

    const form = new FormData();
    form.append("file", file);

    try {
      let endpoint, key;
      if (currentMode === "ocr")       { endpoint = "/api/ocr";       key = "text"; }
      else if (currentMode === "describe") { endpoint = "/api/describe";  key = "description"; }
      else if (currentMode === "structure") { endpoint = "/api/structure"; key = "result"; }
      else if (currentMode === "analyze") { endpoint = "/api/analyze";  key = "text"; }

      const resp = await fetch(endpoint, { method: "POST", body: form });
      if (!resp.ok) {
        const err = await resp.json().catch(() => ({}));
        throw new Error(err.detail || `Request failed (${resp.status})`);
      }

      const data = await resp.json();
      const output = data[key] || "(No output)";
      setOutput(output);
      setStatus("Done", "idle");

      // Show frequency bars if /analyze
      if (currentMode === "analyze" && data.frequency) {
        renderFrequency(data.frequency);
      }

    } catch (err) {
      setStatus(err.message, "error");
      setOutput(err.message, true);
    } finally {
      setLoading(false);
    }
  });

  // ── Clear ───────────────────────────────────────────────────
  clearBtn.addEventListener("click", () => {
    fileInput.value = "";
    fileInfo.textContent = "No file selected";
    previewImg.style.display = "none";
    previewHolder.style.display = "block";
    setOutput("Results will appear here.");
    setStatus("Idle");
    freqList.innerHTML = "";
    keywordInput.value = "";
    lastRawText = "";
  });

  // ── Copy ────────────────────────────────────────────────────
  copyBtn.addEventListener("click", async () => {
    if (!lastRawText) return;
    try {
      await navigator.clipboard.writeText(lastRawText);
      copyBtn.textContent = "✓ Copied";
      setTimeout(() => { copyBtn.textContent = "📋 Copy"; }, 1500);
    } catch { /* clipboard write may fail in http */ }
  });

  // ── Download as .txt ────────────────────────────────────────
  downloadBtn.addEventListener("click", () => {
    if (!lastRawText) return;
    const blob = new Blob([lastRawText], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "imageinsight-output.txt";
    a.click();
    URL.revokeObjectURL(url);
  });

  // ── Keyword Highlighting ────────────────────────────────────
  highlightBtn.addEventListener("click", applyHighlight);
  keywordInput.addEventListener("keydown", (e) => { if (e.key === "Enter") applyHighlight(); });

  function applyHighlight() {
    if (!lastRawText) return;
    const raw = keywordInput.value.trim();
    if (!raw) { outputBox.textContent = lastRawText; return; }

    const keywords = raw.split(",").map(k => k.trim()).filter(Boolean);
    let html = escapeHtml(lastRawText);

    keywords.forEach(kw => {
      const escaped = escapeHtml(kw);
      const regex = new RegExp(`(${escapeRegex(escaped)})`, "gi");
      html = html.replace(regex, '<span class="highlight">$1</span>');
    });

    outputBox.innerHTML = html;
  }

  function escapeHtml(str) {
    return str.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  }
  function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  // ── Word Frequency Bars ─────────────────────────────────────
  function renderFrequency(items) {
    if (!items || !items.length) { freqList.innerHTML = ""; return; }
    const max = items[0].count;
    freqList.innerHTML = items.map(({ word, count }) => `
      <li class="freq-item">
        <span class="freq-word">${escapeHtml(word)}</span>
        <div class="freq-bar-track">
          <div class="freq-bar" style="width:${(count / max * 100).toFixed(1)}%"></div>
        </div>
        <span class="freq-count">${count}</span>
      </li>
    `).join("");
  }

  // ── History ─────────────────────────────────────────────────
  async function loadHistory() {
    try {
      const resp = await fetch("/api/history");
      const { history } = await resp.json();
      if (!history.length) {
        historyEmpty.style.display = "block";
        historyList.innerHTML = "";
        return;
      }
      historyEmpty.style.display = "none";
      historyList.innerHTML = history.map(h => `
        <div class="history-entry">
          <div>
            <span class="history-mode">${escapeHtml(h.mode)}</span>
            <span class="history-file">${escapeHtml(h.filename)}</span>
          </div>
          <span class="history-time">${h.timestamp}</span>
        </div>
      `).join("");
    } catch { /* silent */ }
  }

  historyClear.addEventListener("click", async () => {
    await fetch("/api/history", { method: "DELETE" });
    historyList.innerHTML = "";
    historyEmpty.style.display = "block";
  });

  // ── Mock Toggle ─────────────────────────────────────────────
  mockToggle.addEventListener("change", () => {
    const on = mockToggle.checked;
    setStatus(on ? "Mock Mode ON" : "Idle");
  });

  // ── Init ────────────────────────────────────────────────────
  showPage("workspace");
})();
