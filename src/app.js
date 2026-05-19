const state = {
  queue: [],
  documentation: [],
  quality: [],
  reports: [],
  summary: {},
};

const paths = {
  queue: "analysis/outputs/governance_readiness_queue.csv",
  documentation: "analysis/outputs/documentation_gaps.csv",
  quality: "analysis/outputs/data_quality_queue.csv",
  reports: "analysis/outputs/reporting_logic_controls.csv",
  summary: "analysis/outputs/summary.json",
};

function parseCsv(text) {
  const [headerLine, ...lines] = text.trim().split(/\r?\n/);
  const headers = headerLine.split(",");
  return lines.map((line) => {
    const values = [];
    let current = "";
    let quoted = false;
    for (const char of line) {
      if (char === '"') {
        quoted = !quoted;
      } else if (char === "," && !quoted) {
        values.push(current);
        current = "";
      } else {
        current += char;
      }
    }
    values.push(current);
    return Object.fromEntries(headers.map((header, index) => [header, values[index] || ""]));
  });
}

async function loadData() {
  const [queue, documentation, quality, reports, summary] = await Promise.all([
    fetch(paths.queue).then((response) => response.text()).then(parseCsv),
    fetch(paths.documentation).then((response) => response.text()).then(parseCsv),
    fetch(paths.quality).then((response) => response.text()).then(parseCsv),
    fetch(paths.reports).then((response) => response.text()).then(parseCsv),
    fetch(paths.summary).then((response) => response.json()),
  ]);
  state.queue = queue;
  state.documentation = documentation;
  state.quality = quality;
  state.reports = reports;
  state.summary = summary;
  hydrateFilters();
  render();
}

function shortTableName(fullName) {
  return fullName.split(".").slice(-2).join(".");
}

function baseTableName(fullName) {
  return fullName.split(".").pop();
}

function badge(text) {
  const normalized = text.toLowerCase().replaceAll(" ", "-");
  return `<span class="badge ${normalized}">${text}</span>`;
}

function numberFormat(value) {
  return Number(value).toLocaleString();
}

function hydrateFilters() {
  const domainFilter = document.querySelector("#domainFilter");
  const domains = [...new Set(state.queue.map((row) => row.domain))].sort();
  domainFilter.insertAdjacentHTML(
    "beforeend",
    domains.map((domain) => `<option value="${domain}">${domain}</option>`).join("")
  );
}

function filteredQueue() {
  const domain = document.querySelector("#domainFilter").value;
  const lane = document.querySelector("#laneFilter").value;
  return state.queue.filter((row) => {
    const domainMatch = domain === "All" || row.domain === domain;
    const laneMatch = lane === "All" || row.certification_lane === lane;
    return domainMatch && laneMatch;
  });
}

function renderSummary() {
  const summary = state.summary;
  document.querySelector("#avgReadiness").textContent = `${summary.avg_readiness_score}%`;
  document.querySelector("#laneSummary").textContent =
    `${summary.ready_to_certify} ready, ${summary.validate_with_owners} validate, ${summary.remediate_before_bi} remediate`;
  document.querySelector("#assetCount").textContent = summary.asset_count;
  document.querySelector("#columnCount").textContent = numberFormat(summary.column_count);
  document.querySelector("#reportCount").textContent = summary.report_count;
  document.querySelector("#exceptionCount").textContent = summary.open_quality_exceptions;
}

function renderQueue() {
  const rows = filteredQueue().slice(0, 12);
  const queueRows = document.querySelector("#queueRows");
  queueRows.innerHTML = rows
    .map(
      (row) => `
        <tr data-asset="${row.asset_id}">
          <td><strong>${shortTableName(row.full_table_name)}</strong><small>${row.asset_id}</small></td>
          <td>${row.domain}</td>
          <td>${badge(row.certification_lane)}</td>
          <td>${row.readiness_score}%</td>
          <td>${row.priority_score}</td>
        </tr>`
    )
    .join("");
  renderQueueDetail(rows[0] || state.queue[0]);
}

function renderQueueDetail(row) {
  if (!row) return;
  document.querySelector("#queueDetail").innerHTML = `
    <p class="eyebrow">Selected table</p>
    <h3>${shortTableName(row.full_table_name)}</h3>
    <dl>
      <div><dt>Rows</dt><dd>${numberFormat(row.row_count)}</dd></div>
      <div><dt>Monthly queries</dt><dd>${numberFormat(row.monthly_query_count)}</dd></div>
      <div><dt>BI dependencies</dt><dd>${row.bi_dependency_count}</dd></div>
      <div><dt>Quality failures</dt><dd>${row.quality_failures}</dd></div>
      <div><dt>Missing definitions</dt><dd>${row.missing_definitions}</dd></div>
      <div><dt>Access reviews overdue</dt><dd>${row.overdue_access_reviews}</dd></div>
    </dl>
    <p class="detail-note">Recommended lane: ${row.certification_lane}. The score combines documentation coverage, quality checks, lineage confidence, access review status, and BI reporting dependency.</p>
  `;
}

function renderDocumentation() {
  document.querySelector("#documentationRows").innerHTML = state.documentation
    .slice(0, 10)
    .map(
      (row) => `
        <tr>
          <td><strong>${baseTableName(row.full_table_name)}</strong><small>${row.source_systems}</small></td>
          <td>${row.missing_definitions}</td>
          <td>${row.definitions_needing_revision}</td>
          <td>${row.recommended_owner}</td>
          <td>${badge(row.documentation_priority)}</td>
        </tr>`
    )
    .join("");

  document.querySelector("#qualityRows").innerHTML = state.quality
    .slice(0, 12)
    .map(
      (row) => `
        <tr>
          <td><strong>${row.check_type}</strong><small>${row.asset_id}</small></td>
          <td>${badge(row.status)}</td>
          <td>${row.severity}</td>
          <td>${row.remediation_owner}</td>
        </tr>`
    )
    .join("");
}

function renderReports() {
  document.querySelector("#reportRows").innerHTML = state.reports
    .slice(0, 16)
    .map(
      (row) => `
        <tr>
          <td><strong>${row.report_name}</strong><small>${row.audience}</small></td>
          <td>${row.bi_tool}</td>
          <td>${row.metric_name}</td>
          <td>${badge(row.definition_status)}</td>
          <td>${badge(row.validation_status)}</td>
          <td>${row.control_action}</td>
        </tr>`
    )
    .join("");
}

function render() {
  renderSummary();
  renderQueue();
  renderDocumentation();
  renderReports();
}

document.querySelectorAll(".surface-tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    activateSurface(button.dataset.surface);
  });
});

function activateSurface(surfaceId) {
  const target = document.querySelector(`button[data-surface="${surfaceId}"]`);
  if (!target) return;
  document.querySelectorAll(".surface-tabs button").forEach((item) => item.classList.remove("active"));
  document.querySelectorAll(".surface").forEach((surface) => surface.classList.remove("active"));
  target.classList.add("active");
  document.querySelector(`#${surfaceId}`).classList.add("active");
}

document.querySelector("#domainFilter").addEventListener("change", renderQueue);
document.querySelector("#laneFilter").addEventListener("change", renderQueue);
document.querySelector("#queueRows").addEventListener("click", (event) => {
  const row = event.target.closest("tr");
  if (!row) return;
  const selected = state.queue.find((item) => item.asset_id === row.dataset.asset);
  renderQueueDetail(selected);
});

loadData();

const initialSurface = new URLSearchParams(window.location.search).get("surface");
if (initialSurface) {
  activateSurface(initialSurface);
}
