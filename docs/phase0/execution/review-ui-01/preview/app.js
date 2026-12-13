"use strict";

const initialResources = [
  { id: "r1", name: "Security playbooks", type: "Git repository", symbol: "⌘", status: "Healthy", records: 248, updated: "2 minutes ago", access: "Indexed", owner: "Security team" },
  { id: "r2", name: "Asset inventory", type: "PostgreSQL", symbol: "▥", status: "Healthy", records: 12480, updated: "8 minutes ago", access: "Live read", owner: "Platform team" },
  { id: "r3", name: "Incident archive", type: "Object storage", symbol: "▧", status: "Healthy", records: 1846, updated: "24 minutes ago", access: "Indexed", owner: "Security team" },
  { id: "r4", name: "Policy handbook", type: "Local files", symbol: "▤", status: "Needs attention", records: 164, updated: "3 hours ago", access: "Indexed", owner: "Governance team" },
  { id: "r5", name: "Service catalog", type: "HTTP API", symbol: "↗", status: "Paused", records: 88, updated: "Yesterday", access: "Live read", owner: "Platform team" }
];
const nodes = [
  { id: "n1", name: "Incident triage", version: "v1.3.0", status: "Published", description: "Bring playbooks and historical incidents into a focused triage review.", owner: "Security team", bindings: ["Security playbooks", "Incident archive"], input: "Incident summary and evidence IDs", output: "Structured triage recommendation", budget: "8,000 tokens · 30 seconds", memory: "Execution only" },
  { id: "n2", name: "Asset context", version: "v2.1.0", status: "Published", description: "Resolve asset ownership and service context for an investigation.", owner: "Platform team", bindings: ["Asset inventory"], input: "Asset identifier", output: "Asset facts with source references", budget: "4,000 tokens · 15 seconds", memory: "Execution only" },
  { id: "n3", name: "Policy review", version: "v0.4.0", status: "Draft", description: "Compare a proposed exception with an explicitly bound policy source.", owner: "Governance team", bindings: ["Policy handbook"], input: "Exception request and policy reference", output: "Review proposal requiring human approval", budget: "6,000 tokens · 30 seconds", memory: "Execution only" }
];
const initialApprovals = [
  { id: "a1", title: "Publish policy review v0.4.0", kind: "Node publication", requestedBy: "Morgan Chen", submitted: "18 minutes ago", description: "Publish a new context node definition with read-only access to the Policy handbook. The proposed definition cannot change global policy.", scope: "Policy review v0.4.0 · Policy handbook", note: "Sample dependency check flags the policy source for review. Inspect that condition before recording a decision.", status: "Pending", reason: "" },
  { id: "a2", title: "Temporary exception for sample asset", kind: "Policy exception", requestedBy: "Alex Rivera", submitted: "42 minutes ago", description: "Review a proposed seven-day exception for the synthetic asset DEMO-042. The proposed compensating control is a daily manual review.", scope: "DEMO-042 only · Expires after 7 days", note: "This is a sample proposal, not an authoritative risk assessment. The demo decision does not change any asset or policy.", status: "Pending", reason: "" }
];
const connectors = [
  { type: "Local files", symbol: "▤", description: "Documents and folders" },
  { type: "Git repository", symbol: "⌘", description: "Versioned knowledge" },
  { type: "PostgreSQL", symbol: "▥", description: "Structured records" },
  { type: "Object storage", symbol: "▧", description: "Files and archives" },
  { type: "HTTP API", symbol: "↗", description: "Read-only resource data" },
  { type: "MCP resource", symbol: "◇", description: "Explicitly scoped resources" }
];
const state = { view: "resources", search: "", filter: "all", layout: "table", wizardStep: 0, wizard: { type: "Local files", name: "", owner: "Security team", access: "Indexed" }, selectedResource: null, selectedApproval: null, resources: structuredClone(initialResources), approvals: structuredClone(initialApprovals) };
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const statusClass = { Healthy: "healthy", "Needs attention": "attention", Paused: "paused", Draft: "draft", Published: "healthy", Pending: "attention", Approved: "healthy", Declined: "paused" };
let previousFocus;
let toastTimer;

function element(tag, className, text) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (text !== undefined) item.textContent = text;
  return item;
}
function button(text, className, action, label) {
  const item = element("button", className, text);
  item.type = "button";
  if (label) item.setAttribute("aria-label", label);
  item.addEventListener("click", action);
  return item;
}
function pill(status) { return element("span", "pill " + statusClass[status], status); }
function announce(message, visible = false) {
  $("#announcement").textContent = message;
  if (visible) {
    clearTimeout(toastTimer);
    $("#toast").textContent = message;
    $("#toast").hidden = false;
    toastTimer = setTimeout(() => { $("#toast").hidden = true; }, 5500);
  }
}
function showDialog(dialog) {
  previousFocus = document.activeElement;
  dialog.showModal();
}
function closeDialog(dialog) {
  dialog.close();
}
$$('dialog').forEach(dialog => {
  dialog.addEventListener("close", () => {
    if (previousFocus?.isConnected) previousFocus.focus();
    else {
      const label = previousFocus?.getAttribute("aria-label");
      const replacement = $$("button[aria-label]").find(item => item.getAttribute("aria-label") === label);
      (replacement || $("#main")).focus();
    }
  });
  dialog.querySelector(".close-dialog").addEventListener("click", () => closeDialog(dialog));
});

function sourceIdentity(resource) {
  const identity = element("div", "source-name");
  const symbol = element("span", "source-symbol", resource.symbol);
  symbol.setAttribute("aria-hidden", "true");
  const words = element("div");
  words.append(element("strong", "", resource.name), element("small", "", resource.type));
  identity.append(symbol, words);
  return identity;
}
function metadata(entries, className = "review-list") {
  const list = element("dl", className);
  entries.forEach(([label, value]) => list.append(element("dt", "", label), element("dd", "", value)));
  return list;
}
function cardMetadata(entries) {
  const grid = element("dl", "card-meta");
  entries.forEach(([label, value]) => { const cell = element("div"); cell.append(element("dt", "", label), element("dd", "", value)); grid.append(cell); });
  return grid;
}
function renderResources() {
  const resources = state.resources.filter(r => (state.filter === "all" || r.status === state.filter) && [r.name, r.type, r.owner].some(v => v.toLowerCase().includes(state.search.toLowerCase())));
  $("#total-stat").textContent = state.resources.length;
  $("#healthy-stat").replaceChildren(document.createTextNode(state.resources.filter(r => r.status === "Healthy").length + " "), element("i", "tiny-dot"));
  $("#attention-stat").replaceChildren(document.createTextNode(state.resources.filter(r => r.status === "Needs attention").length + " "), element("i", "tiny-dot amber"));
  $("#records-stat").textContent = state.resources.reduce((sum, r) => sum + r.records, 0).toLocaleString("en-US");
  $("#source-count").textContent = state.resources.length;
  $("#result-count").textContent = `Showing ${resources.length} of ${state.resources.length} sources`;
  $("#layout-note").textContent = state.layout === "table" ? "Table view · Built for scanning" : "Card view · More room for each source";
  const result = $("#resource-results");
  result.replaceChildren();
  if (!resources.length) {
    const empty = element("div", "empty-state");
    empty.append(element("h3", "", "No sources match your search"), element("p", "", "Try a different name or clear the filters to see all sources."), button("Clear search and filters", "secondary", () => { state.search = ""; state.filter = "all"; $("#search").value = ""; $("#status-filter").value = "all"; renderResources(); $("#search").focus(); announce("Search and filters cleared."); }));
    result.append(empty);
    return;
  }
  if (state.layout === "table") {
    const wrap = element("div", "table-wrap");
    wrap.tabIndex = 0;
    wrap.setAttribute("role", "region");
    wrap.setAttribute("aria-label", "Source table. Scroll horizontally on small screens.");
    const table = element("table");
    const caption = element("caption", "sr-only", "Registered sample resources");
    const head = element("thead");
    const header = element("tr");
    ["Source", "Health", "Records", "Last updated", "Owner", "Action"].forEach(label => { const cell = element("th", "", label); cell.scope = "col"; header.append(cell); });
    head.append(header);
    const body = element("tbody");
    resources.forEach(resource => {
      const row = element("tr");
      const identity = element("td"); identity.append(sourceIdentity(resource));
      const health = element("td"); health.append(pill(resource.status));
      const action = element("td"); action.append(button("Details ↗", "row-action", () => openResource(resource.id), "View " + resource.name + " details"));
      row.append(identity, health, element("td", "", resource.records.toLocaleString("en-US")), element("td", "", resource.updated), element("td", "", resource.owner), action);
      body.append(row);
    });
    table.append(caption, head, body); wrap.append(table); result.append(wrap);
  } else {
    const grid = element("div", "card-grid");
    resources.forEach(resource => {
      const card = element("article", "resource-card");
      const top = element("div", "card-top"); top.append(pill(resource.status), element("small", "", resource.access));
      card.append(top, sourceIdentity(resource), cardMetadata([["Records", resource.records.toLocaleString("en-US")], ["Last updated", resource.updated], ["Owner", resource.owner], ["Permission", "Read only"]]), button("View source details ↗", "row-action", () => openResource(resource.id), "View " + resource.name + " details"));
      grid.append(card);
    });
    result.append(grid);
  }
}
function switchView(view, focus = false) {
  state.view = view;
  ["resources", "nodes", "approvals"].forEach(name => {
    $("#" + name + "-view").hidden = name !== view;
    const nav = $('[data-view="' + name + '"]');
    if (name === view) nav.setAttribute("aria-current", "page"); else nav.removeAttribute("aria-current");
  });
  $("#breadcrumb-current").textContent = {resources:"Resources",nodes:"Context nodes",approvals:"Approvals"}[view];
  if (focus) $("#main").focus();
}
$$('[data-view]').forEach(item => item.addEventListener("click", () => switchView(item.dataset.view)));
$(".brand").addEventListener("click", event => { event.preventDefault(); switchView("resources", true); });
$("#search").addEventListener("input", event => { state.search = event.target.value; renderResources(); announce($("#result-count").textContent); });
$("#status-filter").addEventListener("change", event => { state.filter = event.target.value; renderResources(); announce($("#result-count").textContent); });
["table", "card"].forEach(layout => $("#" + layout + "-layout").addEventListener("click", () => { state.layout = layout === "card" ? "cards" : "table"; $("#table-layout").setAttribute("aria-pressed", layout === "table"); $("#card-layout").setAttribute("aria-pressed", layout === "card"); renderResources(); announce(layout === "card" ? "Card view selected." : "Table view selected."); }));

function openResource(id) {
  state.selectedResource = id;
  renderResourceDetail();
  showDialog($("#detail-dialog"));
}
function renderResourceDetail() {
  const resource = state.resources.find(r => r.id === state.selectedResource);
  $("#detail-eyebrow").textContent = "SAMPLE RESOURCE";
  $("#detail-title").textContent = resource.name;
  const body = $("#detail-body");
  body.replaceChildren(pill(resource.status), metadata([["Connector", resource.type], ["Owner", resource.owner], ["Access mode", resource.access], ["Permissions", "Read only"], ["Record count", resource.records.toLocaleString("en-US")], ["Last updated", resource.updated]]));
  if (resource.status === "Needs attention") body.append(element("div", "info-box", "Sample health finding: the source schema changed. Review the mapping before the next sync. This preview does not validate or sync data."));
  body.append(element("h3", "", "Sample record preview"));
  if (resource.status === "Draft") body.append(element("p", "", "This draft has no records. A production setup would validate connection and access before activation."));
  else {
    const records = element("div", "records");
    ["Example record 001", "Example record 002", "Example record 003"].forEach((title, index) => { const row = element("div"); const left = element("div"); left.append(element("span", "record-title", title), element("small", "", "Synthetic content · " + resource.type)); row.append(left, element("small", "", "DEMO-" + (index + 1).toString().padStart(3, "0"))); records.append(row); });
    body.append(records);
  }
  body.append(element("div", "info-box", "Sample data only. No credentials, live reads, or background syncs are used. New sources have no node access by default."));
  const footer = $("#detail-footer");
  footer.replaceChildren(button("Close", "secondary", () => closeDialog($("#detail-dialog"))));
  if (resource.status === "Healthy" || resource.status === "Paused") footer.append(button(resource.status === "Paused" ? "Resume in demo" : "Pause in demo", "primary", () => {
    resource.status = resource.status === "Paused" ? "Healthy" : "Paused";
    renderResources(); renderResourceDetail();
    $("#detail-footer .primary").focus();
    announce(resource.name + " is " + resource.status.toLowerCase() + " in this demo.", true);
  }));
}

function renderNodes() {
  const grid = $("#node-grid"); grid.replaceChildren();
  nodes.forEach(node => {
    const card = element("article", "node-card");
    const top = element("div", "card-top"); top.append(element("span", "source-symbol", "◇"), pill(node.status));
    const heading = element("div"); heading.append(element("span", "version", node.version), element("h3", "", node.name));
    const bindings = element("div", "binding-list"); node.bindings.forEach(binding => bindings.append(element("span", "", binding)));
    card.append(top, heading, element("p", "", node.description), bindings, cardMetadata([["Owner", node.owner], ["Memory", node.memory]]), button("Inspect definition ↗", "secondary", () => openNode(node), "Inspect " + node.name + " definition")); grid.append(card);
  });
}
function openNode(node) {
  $("#detail-eyebrow").textContent = "SAMPLE CONTEXT NODE";
  $("#detail-title").textContent = node.name;
  const body = $("#detail-body"); body.replaceChildren(pill(node.status), element("p", "", node.description), metadata([["Version", node.version], ["Owner", node.owner], ["Input", node.input], ["Output", node.output], ["Execution limit", node.budget], ["Memory scope", node.memory]]), element("h3", "", "Explicit resource bindings"));
  const bindings = element("div", "binding-list"); node.bindings.forEach(binding => bindings.append(element("span", "", binding))); body.append(bindings, element("div", "info-box", "These are illustrative definitions. This preview does not execute, validate, publish, or change node permissions."));
  $("#detail-footer").replaceChildren(button("Close definition", "secondary", () => closeDialog($("#detail-dialog"))));
  showDialog($("#detail-dialog"));
}

function renderApprovals() {
  $("#approval-count").textContent = state.approvals.filter(a => a.status === "Pending").length;
  const list = $("#approval-list"); list.replaceChildren();
  state.approvals.forEach(approval => {
    const card = element("article", "approval-card");
    const content = element("div"); content.append(pill(approval.status), element("h3", "", approval.title), element("p", "", approval.description), element("div", "approval-meta", `${approval.kind} · Requested by ${approval.requestedBy} · ${approval.submitted}`));
    if (approval.reason) content.append(element("p", "decision-reason", "Demo decision by Jamie Lee. " + approval.reason));
    card.append(content, button(approval.status === "Pending" ? "Review request" : "View decision", approval.status === "Pending" ? "primary" : "secondary", () => openApproval(approval.id), (approval.status === "Pending" ? "Review " : "View decision for ") + approval.title));
    list.append(card);
  });
}
function errorSummary(body, fieldId, message) {
  body.querySelector(".error-summary")?.remove();
  const summary = element("div", "error-summary"); summary.tabIndex = -1; summary.setAttribute("role", "alert");
  summary.append(element("strong", "", "There is a problem"));
  const link = element("a", "", message); link.href = "#" + fieldId; link.addEventListener("click", event => { event.preventDefault(); $("#" + fieldId).focus(); }); summary.append(link); body.prepend(summary);
  const field = $("#" + fieldId); field.setAttribute("aria-invalid", "true");
  const oldDescription = field.getAttribute("aria-describedby") || "";
  field.setAttribute("aria-describedby", (oldDescription.replace(fieldId + "-error", "").trim() + " " + fieldId + "-error").trim());
  $("#" + fieldId + "-error")?.remove();
  const error = element("p", "field-error", message); error.id = fieldId + "-error"; field.after(error); summary.focus();
}
function openApproval(id) {
  state.selectedApproval = id;
  const approval = state.approvals.find(a => a.id === id);
  $("#decision-title").textContent = approval.title;
  const body = $("#decision-body");
  body.replaceChildren(pill(approval.status), element("p", "", approval.description), metadata([["Requested by", approval.requestedBy], ["Affected scope", approval.scope]]), element("div", "info-box", approval.note));
  const submit = $('#decision-form button[type="submit"]');
  submit.hidden = approval.status !== "Pending";
  $("#decision-cancel").textContent = approval.status === "Pending" ? "Cancel" : "Close";
  if (approval.status === "Pending") {
    const options = element("fieldset", "field"); options.append(element("legend", "", "Demo decision"));
    ["Approve", "Decline"].forEach((choice, index) => { const label = element("label", "radio-line"); const input = element("input"); input.type = "radio"; input.name = "decision"; input.value = choice; input.checked = index === 1; label.append(input, document.createTextNode(choice)); options.append(label); });
    const field = element("div", "field"); const label = element("label", "", "Reason for decision"); label.htmlFor = "decision-reason"; const help = element("small", "", "Required. Use a sample reason only. Do not enter sensitive information."); help.id = "reason-help"; const input = element("textarea"); input.id = "decision-reason"; input.maxLength = 500; input.setAttribute("aria-describedby", "reason-help"); input.required = true; field.append(label, help, input); body.append(element("h3", "", "Record your review"), options, field);
  } else body.append(element("h3", "", "Recorded demo decision"), element("p", "decision-reason", "Jamie Lee · " + approval.status + ". " + approval.reason));
  showDialog($("#approval-dialog"));
}
$("#decision-cancel").addEventListener("click", () => closeDialog($("#approval-dialog")));
$("#decision-form").addEventListener("submit", event => {
  event.preventDefault(); const approval = state.approvals.find(a => a.id === state.selectedApproval);
  if (approval.status !== "Pending") return;
  const reason = $("#decision-reason").value.trim();
  if (reason.length < 8) { errorSummary($("#decision-body"), "decision-reason", "Enter a reason with at least 8 characters."); return; }
  approval.status = $('input[name="decision"]:checked').value === "Approve" ? "Approved" : "Declined";
  approval.reason = reason;
  renderApprovals();
  const index = state.approvals.findIndex(a => a.id === approval.id);
  previousFocus = $$(".approval-card button")[index];
  closeDialog($("#approval-dialog"));
  announce("Demo decision recorded: " + approval.status.toLowerCase() + ". No external changes were made.", true);
});

function startWizard() {
  state.wizardStep = 0; state.wizard = { type: "Local files", name: "", owner: "Security team", access: "Indexed" }; renderWizard(); showDialog($("#wizard"));
}
function renderWizard() {
  const body = $("#wizard-body"); body.replaceChildren();
  $$(".steps li").forEach((item, index) => { if (index === state.wizardStep) item.setAttribute("aria-current", "step"); else item.removeAttribute("aria-current"); });
  $("#wizard-back").hidden = state.wizardStep === 0;
  $("#wizard-next").textContent = state.wizardStep === 2 ? "Create demo draft" : "Continue";
  if (state.wizardStep === 0) {
    body.append(element("p", "", "Choose a connector to explore the setup flow. These are illustrative options; this preview makes no connections."));
    const fieldset = element("fieldset", "field"); fieldset.append(element("legend", "", "Connector type"));
    const grid = element("div", "connector-grid");
    connectors.forEach(connector => {
      const label = element("label", "connector-choice"); const input = element("input"); input.type = "radio"; input.name = "connector"; input.value = connector.type; input.checked = state.wizard.type === connector.type; input.addEventListener("change", () => { state.wizard.type = connector.type; }); const text = element("div"); text.append(element("strong", "", connector.type), element("small", "", connector.description)); label.append(input, text); grid.append(label);
    });
    fieldset.append(grid); body.append(fieldset);
  } else if (state.wizardStep === 1) {
    body.append(element("p", "", "Give your sample source a recognizable name. No credentials or network details are needed."));
    const nameField = element("div", "field"); const nameLabel = element("label", "", "Source name"); nameLabel.htmlFor = "source-name"; const nameHelp = element("small", "", "Required. 2–60 characters. Use a sample name only."); nameHelp.id = "source-name-help"; const name = element("input"); name.id = "source-name"; name.value = state.wizard.name; name.required = true; name.maxLength = 60; name.autocomplete = "off"; name.placeholder = "e.g. Engineering handbook"; name.setAttribute("aria-describedby", "source-name-help"); name.addEventListener("input", () => { state.wizard.name = name.value; }); nameField.append(nameLabel, nameHelp, name);
    const ownerField = element("div", "field"); const ownerLabel = element("label", "", "Owner"); ownerLabel.htmlFor = "source-owner"; const owner = element("select"); owner.id = "source-owner"; ["Security team", "Platform team", "Governance team"].forEach(value => { const option = element("option", "", value); option.value = value; option.selected = value === state.wizard.owner; owner.append(option); }); owner.addEventListener("change", () => { state.wizard.owner = owner.value; }); ownerField.append(ownerLabel, owner);
    const accessField = element("div", "field"); const accessLabel = element("label", "", "Preferred access mode"); accessLabel.htmlFor = "source-access"; const access = element("select"); access.id = "source-access"; ["Indexed", "Live read"].forEach(value => { const option = element("option", "", value); option.value = value; option.selected = value === state.wizard.access; access.append(option); }); access.addEventListener("change", () => { state.wizard.access = access.value; }); accessField.append(accessLabel, access, element("small", "", "This preference is illustrative. Actual capabilities require connector validation."));
    body.append(nameField, ownerField, accessField);
  } else {
    body.append(element("p", "", "Review the sample configuration. Your source will appear as a draft with no records or context node access."), metadata([["Source name", state.wizard.name.trim()], ["Connector", state.wizard.type], ["Owner", state.wizard.owner], ["Preferred access", state.wizard.access], ["Permissions", "Read only"], ["Node access", "None. Explicit binding required."], ["Initial state", "Draft · Not connected"]]), element("div", "info-box", "Creating this draft only changes the sample list in your browser. Nothing is saved after refresh or sent to a server."));
  }
}
$("#add-source").addEventListener("click", startWizard);
$("#wizard-cancel").addEventListener("click", () => closeDialog($("#wizard")));
$("#wizard-back").addEventListener("click", () => { state.wizardStep--; renderWizard(); $("#wizard-body input, #wizard-body select")?.focus(); });
$("#wizard-form").addEventListener("submit", event => {
  event.preventDefault();
  if (state.wizardStep === 1) {
    const name = state.wizard.name.trim();
    if (name.length < 2) { errorSummary($("#wizard-body"), "source-name", "Enter a source name with at least 2 characters."); return; }
    if (state.resources.some(r => r.name.toLowerCase() === name.toLowerCase())) { errorSummary($("#wizard-body"), "source-name", "A source already has this name. Choose a different name."); return; }
  }
  if (state.wizardStep < 2) { state.wizardStep++; renderWizard(); if (state.wizardStep === 1) $("#source-name").focus(); else $("#wizard-next").focus(); return; }
  const connector = connectors.find(c => c.type === state.wizard.type);
  state.resources.push({ id: "demo-" + Date.now(), name: state.wizard.name.trim(), type: state.wizard.type, symbol: connector.symbol, status: "Draft", records: 0, updated: "Not connected", owner: state.wizard.owner, access: state.wizard.access });
  state.search = ""; state.filter = "all"; $("#search").value = ""; $("#status-filter").value = "all";
  renderResources(); closeDialog($("#wizard")); announce("Sample source created as a draft. No connection was made.", true);
});
$("#reset").addEventListener("click", () => {
  state.resources = structuredClone(initialResources); state.approvals = structuredClone(initialApprovals); state.search = ""; state.filter = "all"; state.layout = "table";
  $("#search").value = ""; $("#status-filter").value = "all"; $("#table-layout").setAttribute("aria-pressed", "true"); $("#card-layout").setAttribute("aria-pressed", "false");
  renderResources(); renderApprovals(); switchView("resources"); announce("Demo reset. Original sample sources and approvals restored.", true);
});
$("#mobile-reset").addEventListener("click", () => $("#reset").click());
renderResources(); renderNodes(); renderApprovals();
