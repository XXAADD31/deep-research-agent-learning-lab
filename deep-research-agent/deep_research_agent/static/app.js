const form = document.querySelector("#research-form");
const submitButton = document.querySelector("#submit-button");
const emptyState = document.querySelector("#empty-state");
const progressView = document.querySelector("#progress-view");
const reportView = document.querySelector("#report-view");
const errorView = document.querySelector("#error-view");
const actions = document.querySelector("#report-actions");
const stageLabel = document.querySelector("#stage");
const progressLabel = document.querySelector("#progress");
const progressBar = document.querySelector("#progress-bar");
const timeline = document.querySelector("#timeline");
let reportMarkdown = "";

const stageNames = {
  planning: "分析问题与制定计划",
  searching: "并行检索证据",
  reflecting: "检查证据缺口",
  writing: "撰写带引用报告",
  completed: "研究完成",
};

function resetView() {
  emptyState.classList.add("hidden");
  progressView.classList.remove("hidden");
  reportView.classList.add("hidden");
  errorView.classList.add("hidden");
  actions.classList.add("hidden");
  timeline.innerHTML = "";
  updateProgress("queued", 0);
}

function updateProgress(stage, progress) {
  stageLabel.textContent = stageNames[stage] || stage;
  progressLabel.textContent = `${progress}%`;
  progressBar.style.width = `${progress}%`;
  if (stage !== "queued") {
    const item = document.createElement("li");
    item.textContent = `${stageNames[stage] || stage} · ${progress}%`;
    timeline.append(item);
  }
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  })[character]);
}

function renderMarkdown(markdown) {
  const escaped = escapeHtml(markdown);
  return escaped
    .replace(/^# (.+)$/gm, "<h1>$1</h1>")
    .replace(/^## (.+)$/gm, "<h2>$1</h2>")
    .replace(/^&gt; (.+)$/gm, "<blockquote>$1</blockquote>")
    .replace(/^- (.+)$/gm, "<li>$1</li>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
    .replace(/\n\n/g, "<br><br>");
}

function showFailure(message) {
  errorView.textContent = message;
  errorView.classList.remove("hidden");
  submitButton.disabled = false;
}

function openEvents(researchId) {
  const source = new EventSource(`/api/research/${researchId}/events`);
  source.addEventListener("progress", event => {
    const data = JSON.parse(event.data);
    updateProgress(data.stage, data.progress);
  });
  source.addEventListener("completed", event => {
    const data = JSON.parse(event.data);
    source.close();
    reportMarkdown = data.report.markdown;
    reportView.innerHTML = renderMarkdown(reportMarkdown);
    reportView.classList.remove("hidden");
    actions.classList.remove("hidden");
    submitButton.disabled = false;
  });
  source.addEventListener("failed", event => {
    const data = JSON.parse(event.data);
    source.close();
    showFailure(data.error || "研究失败，请稍后重试。");
  });
  source.onerror = () => {
    source.close();
    showFailure("进度连接中断。任务可能仍在运行，请稍后刷新状态。");
  };
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  resetView();
  submitButton.disabled = true;
  const data = new FormData(form);
  try {
    const response = await fetch("/api/research", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: data.get("question"), depth: data.get("depth")}),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "无法提交研究任务");
    openEvents(payload.research_id);
  } catch (error) {
    showFailure(error.message);
  }
});

document.querySelector("#copy-report").addEventListener("click", () => {
  navigator.clipboard.writeText(reportMarkdown);
});

document.querySelector("#download-report").addEventListener("click", () => {
  const blob = new Blob([reportMarkdown], {type: "text/markdown;charset=utf-8"});
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "research-report.md";
  link.click();
  URL.revokeObjectURL(link.href);
});
