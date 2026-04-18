const form = document.getElementById("uploadForm");
const statusBox = document.getElementById("status");
const previewFrame = document.getElementById("previewFrame");
const scoreValue = document.getElementById("scoreValue");
const verdict = document.getElementById("verdict");
const summary = document.getElementById("summary");
const reasonsList = document.getElementById("reasonsList");
const moduleBreakdown = document.getElementById("moduleBreakdown");
const regionList = document.getElementById("regionList");
const scoreCard = document.getElementById("scoreCard");

let latestResult = null;
let activeMode = "highlighted";

function setStatus(message, kind = "idle") {
    statusBox.textContent = message;
    statusBox.className = `status ${kind}`;
}

function scoreClass(score) {
    if (score >= 60) return "high";
    if (score >= 35) return "mid";
    return "low";
}

function renderPreview() {
    if (!latestResult || !latestResult.page_artifacts?.length) {
        previewFrame.className = "preview-frame empty";
        previewFrame.textContent = "No analysis yet.";
        return;
    }
    previewFrame.className = "preview-frame";
    const modeMap = {
        original: "original_image",
        highlighted: "highlighted_image",
        ela: "ela_image",
        heatmap: "heatmap_image",
    };
    const key = modeMap[activeMode];
    const images = latestResult.page_artifacts.map((artifact, index) => `
        <figure>
            <img src="${artifact[key]}" alt="Page ${index + 1} ${activeMode}">
            <figcaption>Page ${index + 1} - ${activeMode}</figcaption>
        </figure>
    `).join("");
    previewFrame.innerHTML = `<div class="preview-stack">${images}</div>`;
}

function renderModules(modules) {
    moduleBreakdown.innerHTML = Object.entries(modules).map(([name, data]) => `
        <div class="module-card">
            <strong>${name.replaceAll("_", " ")}</strong>
            <div class="module-meta">Raw score: ${(data.raw_score * 100).toFixed(1)}% | Weighted: ${(data.weighted_score * 100).toFixed(1)}%</div>
            <div>${(data.reasons || []).slice(0, 2).join(" ")}</div>
        </div>
    `).join("");
}

function renderRegions(regions) {
    if (!regions?.length) {
        regionList.innerHTML = `<div class="region-card">No suspicious regions were highlighted.</div>`;
        return;
    }
    regionList.innerHTML = regions.slice(0, 12).map((region) => `
        <div class="region-card" title="${region.reason}">
            <strong>${region.label}</strong>
            <div>${region.reason}</div>
            <div class="region-meta">Module: ${region.module} | Page: ${region.page + 1} | Score: ${(region.score * 100).toFixed(1)}%</div>
            <span class="chip ${region.severity}">${region.severity}</span>
        </div>
    `).join("");
}

function renderResult(result) {
    latestResult = result;
    scoreValue.textContent = `${result.confidence_score.toFixed(1)}%`;
    verdict.textContent = result.verdict;
    scoreCard.className = `score-card ${scoreClass(result.confidence_score)}`;
    summary.textContent = result.explanation_summary;

    reasonsList.innerHTML = (result.reasons || []).map((reason) => `<li>${reason}</li>`).join("");
    renderModules(result.module_scores || {});
    renderRegions(result.suspicious_regions || []);
    renderPreview();
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const fileInput = document.getElementById("document");
    const languages = document.getElementById("languages").value;
    if (!fileInput.files.length) {
        setStatus("Choose a file before analyzing.", "error");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    formData.append("languages", languages);

    setStatus("Analyzing document and generating explainability artifacts...", "loading");

    try {
        const response = await fetch("/api/analyze", { method: "POST", body: formData });
        const payload = await response.json();
        if (!response.ok) {
            throw new Error(payload.error || "Analysis failed.");
        }
        renderResult(payload);
        setStatus(`Analysis complete for ${payload.document_name}.`, "success");
    } catch (error) {
        setStatus(error.message, "error");
    }
});

document.querySelectorAll(".toggle-btn").forEach((button) => {
    button.addEventListener("click", () => {
        document.querySelectorAll(".toggle-btn").forEach((item) => item.classList.remove("active"));
        button.classList.add("active");
        activeMode = button.dataset.mode;
        renderPreview();
    });
});
