const questionEl = document.getElementById("question");
const depthEl = document.getElementById("depth");
const researchBtn = document.getElementById("researchBtn");
const welcome = document.getElementById("welcome");
const resultsSection = document.getElementById("resultsSection");
const loading = document.getElementById("loading");
const errorBox = document.getElementById("errorBox");
const answerEl = document.getElementById("answer");
const sourcesSection = document.getElementById("sourcesSection");
const sourcesList = document.getElementById("sourcesList");
let currentReport = "";

document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    questionEl.value = button.dataset.prompt;
    questionEl.focus();
  });
});

document.getElementById("newBtn").addEventListener("click", resetView);
document.getElementById("copyBtn").addEventListener("click", async () => {
  if (!currentReport) return;
  try {
    await navigator.clipboard.writeText(currentReport);
    document.getElementById("copyBtn").textContent = "Copied!";
    setTimeout(() => document.getElementById("copyBtn").textContent = "Copy report", 1600);
  } catch {
    showError("Copy was blocked by your browser. You can select and copy the report text.");
  }
});
document.getElementById("downloadBtn").addEventListener("click", () => {
  if (!currentReport) return;
  const blob = new Blob([currentReport], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "atlas-research-report.md";
  link.click();
  URL.revokeObjectURL(url);
});
researchBtn.addEventListener("click", runResearch);
questionEl.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") runResearch();
});

function resetView() {
  welcome.classList.remove("hidden");
  resultsSection.classList.add("hidden");
  questionEl.focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
}
function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}
function renderMarkdown(text) {
  const html = window.marked ? marked.parse(text) : text.replace(/\n/g, "<br>");
  return window.DOMPurify ? DOMPurify.sanitize(html) : html;
}
async function runResearch() {
  const question = questionEl.value.trim();
  if (question.length < 8) {
    questionEl.focus();
    questionEl.setCustomValidity("Please enter a little more detail (at least 8 characters).");
    questionEl.reportValidity();
    questionEl.setCustomValidity("");
    return;
  }
  welcome.classList.add("hidden");
  resultsSection.classList.remove("hidden");
  loading.classList.remove("hidden");
  errorBox.classList.add("hidden");
  answerEl.innerHTML = "";
  sourcesSection.classList.add("hidden");
  researchBtn.disabled = true;
  researchBtn.querySelector("span").textContent = "Researching…";
  document.getElementById("resultTitle").textContent = question.length > 62 ? question.slice(0, 59) + "…" : question;
  document.getElementById("resultMeta").textContent = "Atlas is preparing an AI-generated report";
  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
  try {
    const response = await fetch("/api/research", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, depth: depthEl.value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Something went wrong. Please try again.");
    currentReport = data.answer || "";
    answerEl.innerHTML = renderMarkdown(currentReport);
    document.getElementById("resultMeta").textContent = "Research report · " + new Date().toLocaleString();
    if (data.sources && data.sources.length) {
      sourcesList.innerHTML = "";
      data.sources.forEach((source) => {
        const link = document.createElement("a");
        link.className = "source-link";
        link.href = source.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = source.title + " ↗";
        sourcesList.appendChild(link);
      });
      sourcesSection.classList.remove("hidden");
    }
  } catch (error) {
    showError(error.message || "Research failed. Please try again.");
  } finally {
    loading.classList.add("hidden");
    researchBtn.disabled = false;
    researchBtn.querySelector("span").textContent = "Start research";
  }
}