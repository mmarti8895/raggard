const escape = (value) =>
  String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
const ms = (duration) => duration.toFixed(2) + " ms";
const count = (run) => run.evidence.filter((item) => item.selected).length;
const pageSize = 6;

function summary(run) {
  return `<div class="nx-summary">
    <strong>${escape(run.question)}</strong>
    <span>${ms(run.ms)} · ${count(run)} of ${run.evidence.length} passages selected</span>
    <p>${escape(run.answer || "No matching passages.")}</p>
  </div>`;
}

function trace(run, index, other) {
  const total = run.steps.reduce((sum, item) => sum + item.ms, 0);
  let elapsed = 0;
  const rows = run.steps.map((item, i) => {
    const start = elapsed;
    elapsed += item.ms;
    return `<button data-pick="${i}" aria-pressed="${i === index}">
      <strong>${escape(item.label)}</strong>
      <span class="nx-track"><i style="left:${(100 * start) / (total || 1)}%;width:${(100 * item.ms) / (total || 1)}%"></i></span>
      <span>${ms(item.ms)}</span></button>`;
  });
  return `<section class="nx-scroll">
    <div class="nx-compare">${summary(run)}${other ? summary(other) : ""}</div>
    <h3>Step durations</h3>
    <div class="nx-steps">${rows.join("")}</div>
    <h3>Evidence · ${run.evidence.length}</h3>
    ${run.evidence.map((item) => `<details><summary>${item.selected ? "Selected" : "Excluded"} · ${escape(item.name)}</summary><p>${escape(item.reason)}</p><p>${escape(item.text)}</p></details>`).join("")}
  </section>
  ${stepInfo(run.steps[index], index)}`;
}

function diagram(run, matches, index, page) {
  if (!matches.length)
    return '<p class="nx-empty" role="status">No passages found. Try another filter or run.</p>';
  const start = page * pageSize;
  const entries = matches.slice(start, start + pageSize);
  const groups = new Map();
  entries.forEach((entry, i) => {
    if (!groups.has(entry.name)) groups.set(entry.name, []);
    groups.get(entry.name).push(i);
  });
  const clusters = Array.from(
    groups,
    ([name, ids]) => `
    <details open class="nx-cluster">
      <summary>${escape(name)} · ${ids.length}</summary>
      <div>${ids
        .map((i) => {
          const item = entries[i];
          return `<button data-pick="${i}" aria-pressed="${i === index}">
          <svg viewBox="0 0 60 40" preserveAspectRatio="none" aria-hidden="true">
            <path d="M0 0 V4 Q0 20 18 20 H60" fill="none" stroke="currentColor" vector-effect="non-scaling-stroke"/>
          </svg>
          <small>${item.selected ? "Selected" : "Excluded"} · ${item.score.toFixed(2)}</small>
          <span>${escape(item.text)}</span>
        </button>`;
        })
        .join("")}</div>
    </details>`,
  ).join("");
  return `<section class="nx-scroll nx-map">
    <div class="nx-pages">
      <span role="status">${start + 1} to ${start + entries.length} of ${matches.length} passages</span>
      <button data-pick="prev" ${page === 0 ? "disabled" : ""}>Previous</button>
      <button data-pick="next" ${start + entries.length === matches.length ? "disabled" : ""}>Next</button>
    </div>
    <div class="nx-query">${escape(run.question)}</div>
    ${clusters}
  </section>
  ${focusInfo(entries[index])}`;
}

export function mountExplore(root, view, runs, selected = 0) {
  if (!runs.length) {
    root.innerHTML = `<section class="nx-empty"><h2>No runs yet</h2>
      <p>Ask a question about a source to explore its evidence and execution.</p>
      <a href="#ask">Ask a question</a></section>`;
    return;
  }
  const graph = view === "knowledge";
  const options = runs.map(
    (r, i) =>
      `<option value="${i}">#${runs.length - i} · ${escape(r.question)}</option>`,
  );
  root.innerHTML = `<div class="nx-explore">
    <div class="nx-tools">
      <select name="run" aria-label="Execution">${options.join("")}</select>
      <div class="nx-filters"></div>
    </div>
    <div class="nx-body"></div>
  </div>`;

  const picker = root.querySelector("[name=run]");
  const filters = root.querySelector(".nx-filters");
  const body = root.querySelector(".nx-body");
  function open(i) {
    const run = runs[i];
    let page = 0;
    let index = 0;
    let matches = run.evidence;
    let other;
    function draw() {
      body.innerHTML = graph
        ? diagram(run, matches, index, page)
        : trace(run, index, other);
    }

    body.onclick = (event) => {
      const button = event.target.closest("button[data-pick]");
      if (!button) return;
      const pick = button.dataset.pick;
      if (pick === "prev" || pick === "next") {
        page += pick === "prev" ? -1 : 1;
        index = 0;
        draw();
        body.querySelector("[data-pick='0']").focus();
        return;
      }
      index = Number(pick);
      body.querySelector(".nx-info").outerHTML = graph
        ? focusInfo(matches[page * pageSize + index])
        : stepInfo(run.steps[index], index);
      body
        .querySelector("[aria-pressed=true]")
        .setAttribute("aria-pressed", "false");
      button.setAttribute("aria-pressed", "true");
    };

    if (graph) {
      const names = [...new Set(run.evidence.map((item) => item.name))];
      filters.innerHTML = `<input type="search" aria-label="Find sources or passages" name="find" placeholder="Find sources or passages">
        <select name="source" aria-label="Source"><option value="">All sources</option>
        ${names.map((name, n) => `<option value="${n}">${escape(name)}</option>`).join("")}</select>
        <select name="relationship" aria-label="Relationship"><option value="">All passages</option><option value="selected">Selected</option><option value="excluded">Excluded</option></select>`;
      const find = root.querySelector("[name=find]");
      const source = root.querySelector("[name=source]");
      const relation = root.querySelector("[name=relationship]");
      find.oninput =
        source.onchange =
        relation.onchange =
          () => {
            const query = (find.value || "").toLowerCase().trim();
            matches = run.evidence.filter(
              (item) =>
                (!source.value || names[source.value] === item.name) &&
                (!relation.value ||
                  (relation.value === "selected") === item.selected) &&
                (item.name + " " + item.text).toLowerCase().includes(query),
            );
            page = index = 0;
            draw();
          };
    } else if (runs.length > 1) {
      filters.innerHTML = `<select name="compare" aria-label="Compare with"><option value="">Compare with…</option>
        ${options.filter((_, n) => n !== i).join("")}</select>`;
      const compare = root.querySelector("[name=compare]");
      compare.onchange = () => {
        other = runs[compare.value];
        draw();
      };
    }
    draw();
  }
  picker.onchange = () => open(Number(picker.value));
  picker.value = String(selected);
  open(selected);
}

function stepInfo(step, index) {
  return `<section class="nx-info" aria-label="Step details">
    <h3>Step ${index + 1}</h3><h2>${escape(step.label)}</h2>
    <p>${ms(step.ms)}</p>
    <h3>Input</h3><p>${escape(step.input)}</p>
    <h3>Output</h3><p>${escape(step.output)}</p>
    <h3>Telemetry</h3><p>Local retrieval. Provider tokens and quality benchmarks are unavailable.</p>
  </section>`;
}

function focusInfo(focus) {
  return `<section class="nx-info" aria-label="Passage details">
    <h3>Source</h3><h2>${escape(focus.name)}</h2>
    <h3>${focus.selected ? "Selected" : "Excluded"} · Score ${focus.score.toFixed(2)}</h3>
    <p>${escape(focus.reason)}</p>
    <h3>Passage</h3><p>${escape(focus.text)}</p>
    <h3>Relationship</h3><p>Source links show recorded passage origins. Scores reflect lexical relevance to the question.</p>
  </section>`;
}
