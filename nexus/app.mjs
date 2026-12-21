import {
  initialGraph,
  limits,
  run,
  selectionSize,
  validate,
} from "./engine.mjs";
import {
  InspectionError,
  defaults,
  inspectName,
  inspectSource,
  project,
  redact,
} from "./policy.mjs";
import { mountStudio } from "./studio.mjs";
import { planTurn } from "./budget.mjs";
import { mountExplore } from "./explore.mjs";

export function mountWorkspace() {
  const $ = (id) => document.getElementById(id);
  const escape = (value) =>
    String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll('"', "&quot;");
  const paths = {
    ask: "M12 2Q13 11 22 12Q13 13 12 22Q11 13 2 12Q11 11 12 2Z M20 2v5m-2.5-2.5h5",
    studio: "M3 4h6v6H3z M15 14h6v6h-6z M9 7h7q2 0 2 2v5M6 10v5q0 2 2 2h7",
    knowledge:
      "M12 7a3 3 0 1 0-.01 0 M5 20a3 3 0 1 0-.01 0 M19 20a3 3 0 1 0-.01 0 M10 7l-4 7m8-7 4 7M8 17h8",
    runs: "M2 12h5l4-9 3 18 3-9h5",
    find: "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6",
    file: "M5 2h9l5 5v15H5zM14 2v6h5M9 12h6m-6 4h5",
    add: "M12 5v14M5 12h14",
    send: "M12 20V4M5 11l7-7 7 7",
    left: "M3 4h18v16H3zM9 4v16",
    right: "M3 4h18v16H3zM15 4v16",
    bottom: "M3 4h18v16H3zM3 14h18",
    close: "M6 6l12 12M6 18 18 6",
    moon: "M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z",

    help: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M9 9a3 3 0 1 1 5 2l-2 2m0 3v.4",
    arrow: "M6 18 18 6M7 6h11v11",
    next: "M9 6l6 6-6 6",
    chat: "M4 4h16v13H9l-5 4Z",
    lock: "M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3",
    layers: "M2 7l10-5 10 5-10 5z M2 12l10 5 10-5M2 17l10 5 10-5",
    new: "M14 4H4v16h16V10M10 14l1-4 8-8 3 3-8 8z",
  };
  const icon = (k) =>
    `<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]}"/></svg>`;
  const logo = `<svg aria-hidden="true" viewBox="0 0 54 54" class="nx-logo"><path fill="#9878ff" d="M3 15 27 2l24 13-24 13z"/><path fill="#7147eb" d="m3 15 19 10v26L3 40z"/><path fill="#5329ca" d="m27 28 24-13-9 19-15 8z"/><path fill="#8964ff" d="m27 42 15-8 9 5-24 13z"/></svg>`;
  const btn = (a, k, text = "", title = text, cl = "") =>
    `<button class="nx-btn ${cl}" data-action="${a}" title="${escape(title)}" aria-label="${escape(title)}">${icon(k)}${escape(text)}</button>`;
  const pages = {
    ask: "Ask Raggard",
    studio: "Context Studio",
    knowledge: "Knowledge",
    runs: "Executions",
  };
  const guide = [
    {
      name: "Getting started.md",
      text: "Raggard Nexus lets you ask questions about local text and inspect the passages behind an answer. Add a source by pasting text or choosing a UTF-8 Markdown or plain text file. Select the sources you want to search in the Sources panel. Ask a question using words from those documents. The local engine ranks matching passages and returns extracts with source names. It cannot generate new facts or consult the web.",
    },
    {
      name: "Context workflows.md",
      text: "Context Studio connects typed steps into a pipeline. The source node chooses documents in their listed order. The search node ranks passages against your question. Add a filter between search and answer to narrow the number of passages. The answer node limits the final excerpts. Open Executions to inspect step inputs, outputs and timing. Knowledge links your question to evidence and its sources.",
    },
    {
      name: "Data privacy.md",
      text: "Your documents and questions stay in this browser tab. The local workspace sends no documents to a remote model or service. Reloading the page clears source changes, questions and execution history. Layout and theme preferences are saved in browser storage when available. Deselect a source to exclude it from future searches. Removing a source or saving privacy settings clears earlier results.",
    },
  ];
  let policy = defaults,
    revision = 1,
    changed = "Session defaults";
  let docs = guide.map((d) => ({ ...d, enabled: true })),
    graph = initialGraph(),
    runs = [],
    selected = null,
    view = "ask",
    draft = "",
    cleanup;
  const modal = $("modal"),
    main = $("main"),
    mobile = matchMedia("(max-width: 900px)");
  let timer;
  function notify(text) {
    $("notice").textContent = text;
    clearTimeout(timer);
    timer = setTimeout(() => ($("notice").textContent = ""), 4200);
  }
  const prefs = {
    dark: false,
    collapsed: false,
    hidden: false,
    bottom: false,
    width: 294,
  };
  try {
    const saved = JSON.parse(localStorage.getItem("nexus.layout") || "{}");
    for (const k of Object.keys(prefs))
      if (typeof saved[k] === typeof prefs[k]) prefs[k] = saved[k];
  } catch {
    notify("Preferences unavailable. Changes last for this tab.");
  }
  function layout(save = true) {
    const b = document.body.classList;
    for (const k of ["dark", "collapsed", "hidden", "bottom"])
      b.toggle("nx-" + k, prefs[k]);
    document.body.style.setProperty(
      "--side",
      Math.min(460, Math.max(248, prefs.width)) + "px",
    );
    $("diagnostics").hidden = !prefs.bottom;
    if (save)
      try {
        localStorage.setItem("nexus.layout", JSON.stringify(prefs));
      } catch {
        notify("Storage denied. Preferences last for this tab.");
      }
  }
  layout(false);
  function dialog(title, html) {
    modal.innerHTML = `<div class="nx-row"><h2 id="dialogTitle">${escape(title)}</h2>${btn("close", "close", "", "Close dialog")}</div>${html}`;
    if (!modal.open) modal.showModal();
    modal.querySelector("input:not([type=file]),textarea")?.focus();
  }
  function navigate(page) {
    if (location.hash === "#" + page) render();
    else location.hash = page;
  }
  function rail() {
    $("brand").innerHTML =
      logo +
      "<strong>Raggard</strong>" +
      btn("rail", "left", "", "Toggle navigation");
    $("search").innerHTML =
      `<button class="nx-btn" data-action="palette" title="Search commands and sources">${icon("find")}<span>Search</span><kbd>Ctrl K</kbd></button>`;
    $("links").innerHTML = Object.entries(pages)
      .map(
        ([id, label]) =>
          `<a href="#${id}" title="${label}" ${view === id ? 'aria-current="page"' : ""}>${icon(id)}<span>${label}</span></a>`,
      )
      .join("");
    $("recent").innerHTML = runs.length
      ? "<h3>Recent questions</h3>" +
        runs
          .map(
            (r, i) =>
              `<button class="nx-btn" data-action="recent:${i}">${icon("chat")}<span>${escape(r.question)}</span></button>`,
          )
          .join("")
      : "";
    $("utilities").innerHTML =
      btn("privacy", "lock", "Settings", "Settings · Context privacy") +
      btn("dark", "moon", prefs.dark ? "Light theme" : "Dark theme") +
      btn("help", "help", "Help & shortcuts") +
      `<div class="nx-local"><b>R</b><span>Local workspace<small>Private session</small></span></div>`;
    $("bar").innerHTML =
      btn("rail", "left", "", "Toggle navigation", "nx-open") +
      `<span class="nx-crumb">Workspace ${icon("next")}</span><strong>${pages[view]}</strong><div class="nx-spacer"></div><span class="nx-status"><i></i>Local</span>` +
      btn("bottom", "bottom", "", "Toggle diagnostics") +
      (view === "ask"
        ? btn("sources", "right", "", "Toggle sources") +
          btn("new", "new", "New question", "New question", "nx-new")
        : "");
  }
  function sourcePanel() {
    const panel = $("sources");
    panel.hidden = view !== "ask";
    if (panel.hidden) return;
    panel.innerHTML = `<div id="resize" role="separator" tabindex="0" aria-label="Resize sources" aria-orientation="vertical" aria-valuemin="248" aria-valuemax="460" aria-valuenow="${prefs.width}"></div>
 <div class="nx-row"><h2>${icon("layers")} Sources <small>${docs.length}</small></h2>${btn("sources", "close", "", "Close sources")}</div>
 ${btn("add", "add", "Add source", "Add source", "nx-add")}
 <div class="nx-row"><h3>In context</h3><button data-action="all" class="nx-link" ${docs.length ? "" : "hidden"}>${docs.every((d) => d.enabled) ? "Deselect all" : "Select all"}</button></div>
 <div class="nx-docs">${docs.map((d, i) => `<div class="nx-source"><button data-action="doc:${i}" title="Inspect ${escape(d.name)}"><span class="nx-paper">${icon("file")}</span><span>${escape(d.name)}<small>${[...d.text.replace(/\p{White_Space}/gu, "")].length.toLocaleString()} non-space characters</small></span></button><input type="checkbox" data-doc="${i}" aria-label="Include ${escape(d.name)}" ${d.enabled ? "checked" : ""}></div>`).join("") || "<p>Add a document to get started.</p>"}</div>
 <div class="nx-foot">${icon("lock")}<span>Sources stay in this tab.<br>Reload to clear your session.</span></div>`;
    const grip = $("resize");
    function width(n) {
      prefs.width = Math.max(248, Math.min(460, n));
      grip.setAttribute("aria-valuenow", prefs.width);
      layout();
    }
    grip.onpointerdown = (e) => grip.setPointerCapture(e.pointerId);
    grip.onpointermove = (e) => {
      if (grip.hasPointerCapture(e.pointerId)) width(innerWidth - e.clientX);
    };
    grip.onkeydown = (e) => {
      if (["ArrowLeft", "ArrowRight"].includes(e.key))
        width(prefs.width + (e.key === "ArrowLeft" ? 16 : -16));
    };
  }
  const prompts = [
    "How do I add a source?",
    "How does a context pipeline work?",
    "Where do my documents stay?",
  ];
  function wave() {
    return (
      '<svg class="nx-wave" aria-hidden="true" viewBox="0 0 740 160" preserveAspectRatio="none">' +
      Array.from(
        { length: 34 },
        (_, i) =>
          `<path d="M0 ${90 + i} C140 ${170 - i * 3} 180 ${-22 + i * 4} 320 ${85 + i} S535 ${20 - i} 595 ${61 + i * 1.8} S680 ${140 - i * 3} 740 ${71 + i}" />`,
      ).join("") +
      "</svg>"
    );
  }
  function composer() {
    const count = docs.filter((d) => d.enabled).length;
    return `<form id="askForm"><textarea id="question" maxlength="500" rows="2" aria-label="Ask a question" placeholder="Ask a question about your sources…">${escape(draft)}</textarea><div class="nx-compose">${btn("add", "add", "", "Add source")}${btn("sources", "layers", count + (count === 1 ? " source" : " sources"), "Choose sources", "nx-count")}<div class="nx-spacer"></div>${btn("pipeline", "studio", "Pipeline", "Inspect pipeline", "nx-pipe")}<button type="submit" class="nx-send" title="Ask (Enter)" aria-label="Ask">${icon("send")}</button></div></form><p role="alert" id="askError"></p>`;
  }
  function turnPanel() {
    const selected = docs.filter((d) => d.enabled);
    const source = graph.nodes.find((node) => node.type === "source");
    const active = selected.slice(0, source?.limit);
    const size = active.length ? selectionSize(active) : 0;
    const plan = planTurn(null);
    return `<details id="turn">
      <summary><strong>This turn</strong> <span>${selected.length} of ${docs.length} selected${active.length < selected.length ? " · searching " + active.length : ""} · ${size.toLocaleString("en-US")} passages</span></summary>
      <div class="nx-turn-info"><div role="status"><strong>${plan.summary}</strong> · ${plan.detail}</div>
      <div><span id="length"></span> characters in question · No persistent index</div></div>
    </details>`;
  }
  function answer(r) {
    const strategy =
      r.strategy === "bm25" ? "Keyword search" : "Exact " + r.strategy;
    return `<article class="nx-answer"><h1>${escape(r.question)}</h1><h2>${logo} Raggard <small>${escape(strategy)}</small></h2>${
      r.evidence
        .filter((e) => e.selected)
        .map(
          (e, i) =>
            `<p>${escape(e.text)}</p>${btn("cite:" + i, "file", e.name)}`,
        )
        .join("") ||
      "<p>No matching passages. Try words from a selected source.</p>"
    }<div class="nx-actions">${btn("knowledge", "knowledge", "Explore evidence")}${btn("runs", "runs", "View executions")}</div></article>`;
  }
  function ask() {
    main.innerHTML = `<div class="nx-ask ${selected ? "answered" : ""}"><div class="nx-inner">${selected ? answer(selected) : `<div class="nx-hero">${wave()}${logo}<h1>Ask Raggard</h1><p>Find answers grounded in your sources.</p></div>`}${composer()}${selected ? "" : `<div class="nx-prompts"><h3>Try asking</h3>${prompts.map((p, i) => `<button type="button" data-action="prompt:${i}">${icon(["file", "studio", "lock"][i])}${p}${icon("arrow")}</button>`).join("")}</div>`}</div></div>`;
    $("askForm").insertAdjacentHTML("afterend", turnPanel());
    const q = $("question");
    q.oninput = () => {
      draft = q.value;
      $("length").textContent = [...draft].length;
    };
    q.oninput();
    q.onkeydown = (e) => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        submit();
      }
    };
    $("askForm").onsubmit = (e) => {
      e.preventDefault();
      submit();
    };
    for (const b of $("askForm").querySelectorAll("[data-action]"))
      b.type = "button";
  }
  function submit() {
    try {
      if (!docs.some((d) => d.enabled))
        throw Error("Select a source or add a document before asking.");
      const result = run(
        graph,
        docs.filter((d) => d.enabled).map((d) => inspectSource(d, policy)),
        redact($("question").value.trim(), policy.personal),
      );
      result.graph = JSON.stringify(graph);
      runs = [result, ...runs].slice(0, 20);
      selected = result;
      draft = "";
      render();
      $("question").focus();
      notify(result.answer ? "Answer ready" : "No matching passages");
    } catch (error) {
      $("askError").textContent = error.message;
      $("question").focus();
    }
  }
  function diagnostics() {
    const r = selected || runs[0];
    $("diagnostics").innerHTML =
      `<div class="nx-row"><h2>Diagnostics</h2>${btn("bottom", "close", "", "Close diagnostics")}</div><p>Local extraction · Model disconnected · ${escape(validate(graph) || "Pipeline valid")}</p>${r ? r.steps.map((s) => `<span>${escape(s.label)} · ${s.ms.toFixed(2)} ms</span>`).join("") : "No execution recorded."}`;
  }
  function render() {
    cleanup?.();
    cleanup = null;
    document.body.classList.remove("show-nav", "show-docs");
    view = Object.hasOwn(pages, location.hash.slice(1))
      ? location.hash.slice(1)
      : "ask";
    document.title = pages[view] + " | Raggard Nexus";
    rail();
    sourcePanel();
    diagnostics();
    main.replaceChildren();
    if (view === "ask") ask();
    else if (view === "studio")
      cleanup = mountStudio(
        main,
        graph,
        runs.find((r) => r.graph === JSON.stringify(graph)) || null,
        (g) => {
          graph = g;
          diagnostics();
        },
        () => action("new"),
      );
    else mountExplore(main, view, runs, Math.max(0, runs.indexOf(selected)));
  }
  function invalidate() {
    runs = [];
    selected = null;
    draft = "";
    modal.close();
    modal.replaceChildren();
    $("sources").replaceChildren();
    render();
  }

  function updatePolicy(next) {
    policy = next;
    revision++;
    changed = "Local operator · " + new Date().toLocaleString();
    const result = project(docs, policy);
    docs = result.accepted;
    invalidate();
    notify(
      result.failed
        ? "Inspection failed. Re-add plain text to retry."
        : "Privacy updated. Cleared earlier results.",
    );
    if (mobile.matches) main.focus();
    else $("utilities").querySelector("[data-action=privacy]").focus();
  }

  function privacy() {
    const option = (id, title, enabled = true, locked = false) =>
      `<label class="nx-rule"><input id="${id}" type="checkbox" ${enabled ? "checked" : ""} ${locked ? "disabled" : ""}>${title}${locked ? "<small>Locked</small>" : ""}</label>`;
    dialog(
      "Context privacy",
      `
      <p>Workspace rules apply to every source in this tab. Local mode locks the required protections.</p>
      <div class="nx-privacy">
        ${option("generated", "Ignore generated files and dependencies", policy.generated)}
        ${option("keys", "Ignore private configuration and keys", true, true)}
        ${option("tokens", "Mask credentials and tokens", true, true)}
        ${option("personal", "Mask email addresses", policy.personal)}
        ${option("device", "Keep context on this device", true, true)}
      </div>
      <section class="nx-impact" aria-label="Preview changes">
        <strong>Preview changes</strong>
        <div role="status" id="impact"></div>
        <small>Saving clears past results. To restore excluded or masked text, change the rule and import again.</small>
      </section>
      <p class="nx-revision">Revision ${revision} · ${escape(changed)}</p>
      ${btn("applyPrivacy", "lock", "Save settings", "Save settings", "primary")}
    `,
    );
    const choices = () => ({
      generated: $("generated").checked,
      personal: $("personal").checked,
    });
    function preview() {
      const { accepted, excluded, failed } = project(docs, choices());
      const masked = accepted.filter((d) =>
        /\[(?:email|credential)\]/.test(d.text),
      ).length;
      $("impact").textContent =
        `${accepted.length} kept · ${excluded} excluded · ${masked} with mask markers · ${failed} failed. Masks use [credential] and [email].`;
    }
    $("generated").onchange = $("personal").onchange = preview;
    preview();
    modal.querySelector('[data-action="applyPrivacy"]').onclick = () =>
      updatePolicy(choices());
  }
  function addSource() {
    dialog(
      "Add source",
      `<p>Choose a Markdown or text file, or paste text. It stays in this tab.</p>
 <label>Choose file<input type="file" id="file" accept=".md,.txt,text/plain,text/markdown"></label>
 <label>Source name<input id="name" maxlength="120" placeholder="Project notes"></label>
 <label>Source preview<textarea id="body" rows="7" spellcheck="false" aria-describedby="contentCount feedback"></textarea></label>
 <section id="meter" aria-label="Import preview" role="status" aria-atomic="true">
 <div><strong>Selected after adding</strong><strong id="used"></strong></div>
 <progress id="capacity" aria-label="Selected passages" max="${limits.sentences}"></progress>
 <div><span id="contentCount"></span><span id="remaining"></span></div>
 <div class="nx-model"><strong>Model tokens</strong><span>Unavailable · No model connected</span></div>
 </section>
 <p id="feedback" role="alert"></p>${btn("save", "add", "Add to context", "Add to context", "primary")}`,
    );
    const file = $("file"),
      feedback = $("feedback"),
      name = $("name"),
      body = $("body"),
      save = modal.querySelector("[data-action=save]");
    let original;
    function draftSource() {
      return {
        generated: name.dataset.generated === "true",
        name: name.value.trim(),
        text: original ?? body.value,
        enabled: true,
      };
    }
    function preview(mask = false) {
      const draft = draftSource();
      feedback.textContent = "";
      $("capacity").hidden = true;
      $("used").textContent = "";
      $("remaining").textContent = "";
      if (draft.text.length > limits.characters) {
        $("contentCount").textContent = "Source too large";
        feedback.textContent =
          "Shorten the draft to 100,000 UTF-16 units or fewer.";
        return;
      }
      $("contentCount").textContent = "";
      try {
        const candidate = inspectSource(draft, policy);
        if (mask) body.value = candidate.text;
        const count = [...candidate.text.replace(/\p{White_Space}/gu, "")]
          .length;
        $("contentCount").textContent =
          count.toLocaleString("en-US") + " non-space characters";
        if (!candidate.name || !candidate.text.trim()) return;
        const used = selectionSize([...docs, candidate]);
        $("capacity").hidden = false;
        $("capacity").value = used;
        $("used").textContent =
          used.toLocaleString("en-US") + " / 1,000 passages";
        $("remaining").textContent = limits.sentences - used + " passages left";
        return candidate;
      } catch (e) {
        feedback.textContent = e.message;
      }
    }
    name.oninput = () => preview(true);
    body.onchange = () => preview(true);
    body.oninput = (event) => {
      original = undefined;
      preview(event.inputType === "insertFromPaste");
    };
    preview();
    save.onclick = (event) => {
      event.stopPropagation();
      const candidate = preview();
      if (!candidate) {
        if (!feedback.textContent)
          feedback.textContent = "Enter a name and source text.";
        return;
      }
      docs.push(candidate);
      modal.close();
      modal.replaceChildren();
      render();
      notify("Source added to context");
    };
    file.onchange = async () => {
      const f = file.files[0];
      if (!f) return;
      file.value = "";
      save.disabled = true;
      file.disabled = true;
      body.readOnly = name.readOnly = true;
      feedback.textContent = "Reading file…";
      try {
        if (f.size > 400000 || !/[.](txt|md)$/i.test(f.name))
          throw Error("Choose a .txt or .md file under 400 KB.");
        const generated = inspectName(f.name, policy);
        const text = new TextDecoder("utf-8", {
          fatal: true,
          ignoreBOM: true,
        }).decode(await f.arrayBuffer());
        if (!modal.open || !file.isConnected) return;
        const safe = redact(text, policy.personal);
        name.value = f.name.slice(0, 120);
        original = safe;
        body.value = safe;
        name.dataset.generated = String(generated);
        preview();
      } catch (e) {
        feedback.textContent =
          e instanceof InspectionError
            ? e.message
            : e.name === "NotAllowedError"
              ? "Permission denied. Paste the text instead."
              : "Cannot read this file. Choose UTF-8 .txt or .md under 400 KB.";
      } finally {
        save.disabled = false;
        file.disabled = false;
        body.readOnly = name.readOnly = false;
      }
    };
  }
  function selectSources(enabled, index) {
    const next = docs.map((d, i) =>
      index === undefined || i === index ? { ...d, enabled } : d,
    );
    try {
      selectionSize(next);
      docs = next;
      return true;
    } catch (e) {
      notify(e.message);
      return false;
    }
  }
  function palette() {
    dialog(
      "Search workspace",
      '<input id="query" aria-label="Search workspace" placeholder="Find a page, source or question"><div id="results"></div>',
    );
    const items = [
      ...Object.entries(pages).map(([id, name]) => [id, id, name]),
      ["add", "add", "Add source"],
      ["dark", "moon", "Toggle theme"],
      ["privacy", "lock", "Settings · Context privacy"],
      ...docs.map((d, i) => ["doc:" + i, "file", d.name]),
      ...runs.map((r, i) => ["recent:" + i, "chat", r.question]),
    ];
    const q = $("query");
    q.oninput = () => {
      $("results").innerHTML =
        items
          .filter((x) => x[2].toLowerCase().includes(q.value.toLowerCase()))
          .map((x) => btn(...x))
          .join("") || "<p>No matches</p>";
    };
    q.onkeydown = (e) => {
      if (e.key === "Enter") $("results").querySelector("button")?.click();
    };
    q.oninput();
    q.focus();
  }
  function action(command) {
    const [a, index] = command.split(":");
    modal.close();
    if (Object.hasOwn(pages, a)) return navigate(a);
    if (a === "rail" || a === "sources") {
      if (mobile.matches) {
        const opened = document.body.classList.toggle(
          a === "rail" ? "show-nav" : "show-docs",
        );
        document.body.classList.remove(a === "rail" ? "show-docs" : "show-nav");
        if (opened) $(a).querySelector("button").focus();
        else
          $("bar")
            .querySelector("[data-action=" + a + "]")
            .focus();
      } else {
        const key = a === "rail" ? "collapsed" : "hidden";
        prefs[key] = !prefs[key];
        layout();
      }
    } else if (a === "dark" || a === "bottom") {
      prefs[a] = !prefs[a];
      layout();
      rail();
    } else if (a === "new" || a === "recent") {
      selected = a === "new" ? null : runs[index];
      draft = "";
      navigate("ask");
    } else if (a === "palette") palette();
    else if (a === "privacy") privacy();
    else if (a === "help")
      dialog(
        "Workspace guide",
        "<p>Use Ctrl or ⌘ + K to search. Enter runs a question. Shift + Enter adds a line. Escape dismisses a panel.</p><p>Search by keyword or enter a phrase in double quotes. Use backticks for a whole symbol. Standalone names like source_ids also match exactly. Exact searches are case-sensitive.</p><p>Answers come from your selected documents. No model is connected. The three included guides are searchable text.</p><p>Keep up to 20 sources, 100,000 UTF-16 units per tab and 1,000 passages selected. Only the latest 20 executions are retained in memory. Reload to clear.</p>" +
          String.raw`<details>
            <summary>Connect Hermes or another MCP client</summary>
            <p>Stdio preview only. No connection has been tested. Browser imports give no agent access.</p>
            <p><strong>context_query</strong> reads keywords from a pinned Git selection. Use a separate, approved agent catalog and a disposable profile. Stop before sharing results unless the model destination is approved.</p>
            <p>Use absolute paths. Pass each argument separately, including spaces. These are examples.</p>
            <p><strong>Windows</strong><br>
              Node: <code>C:\Program Files\nodejs\node.exe</code><br>
              Arg 1: <code>C:\Raggard lab\nexus\stdio.mjs</code><br>
              Arg 2: <code>C:\Orchid lab\agent catalog.json</code></p>
            <p><strong>Linux</strong><br>
              Node: <code>/usr/bin/node</code><br>
              Arg 1: <code>/srv/Raggard lab/nexus/stdio.mjs</code><br>
              Arg 2: <code>/srv/Orchid lab/agent catalog.json</code></p>
            <p><strong>Troubleshooting</strong><br>
              Missing client? Check the executable path.<br>
              Handshake failed? Check MCP 2025-06-18 support.<br>
              Catalog unavailable? Check the grant. Request a new review if withdrawn.<br>
              No repository scope? Check the .keywords index and commit.</p>
            <p>To undo, stop the session and remove only its test registration. See nexus/README.md for the walkthrough.</p>
          </details>`,
      );
    else if (a === "add") addSource();
    else if (a === "doc") {
      const d = docs[index];
      dialog(
        d.name,
        "<pre></pre>" +
          btn("remove:" + index, "close", "Remove from sources") +
          "<p>Removing this source clears all earlier results in this tab.</p>" +
          (policy.personal || d.personal
            ? "<p>Inherited protection · Email masking on</p>"
            : btn("mask:" + index, "lock", "Mask emails in this source")),
      );
      modal.querySelector("pre").textContent = d.text;
    } else if (a === "mask") {
      docs[index].personal = true;
      updatePolicy(policy);
    } else if (a === "remove") {
      docs.splice(Number(index), 1);
      invalidate();
      notify("Source removed. Cleared earlier results.");
    } else if (a === "cite") {
      const e = selected.evidence.filter((e) => e.selected)[index];
      dialog(
        e.name,
        "<pre>" + escape(e.text) + "</pre><p>" + escape(e.reason) + "</p>",
      );
    } else if (a === "all") {
      const enabled = !docs.every((d) => d.enabled);
      if (!selectSources(enabled)) return;
      sourcePanel();
      ask();
    } else if (a === "pipeline")
      dialog(
        "Active pipeline",
        "<p>" +
          escape(
            validate(graph) || graph.nodes.map((n) => n.label).join(" · "),
          ) +
          "</p>" +
          btn("studio", "studio", "Open Context Studio"),
      );
    else if (a === "prompt") {
      $("question").value = prompts[index];
      submit();
    }
  }
  document.addEventListener("click", (e) => {
    const button = e.target.closest("[data-action]");
    if (button) action(button.dataset.action);
    if (e.target.closest("#links a"))
      document.body.classList.remove("show-nav");
  });
  $("sources").onchange = (e) => {
    if (!selectSources(e.target.checked, Number(e.target.dataset.doc))) {
      e.target.checked = false;
      return;
    }
    ask();
    $("sources").querySelector("[data-action=all]").textContent = docs.every(
      (d) => d.enabled,
    )
      ? "Deselect all"
      : "Select all";
  };
  window.addEventListener("hashchange", render);
  document.querySelector(".skip").onclick = (e) => {
    e.preventDefault();
    main.focus();
  };
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      palette();
    }
    if (e.key === "Escape" && !modal.open) {
      if (document.body.classList.contains("show-nav")) action("rail");
      if (document.body.classList.contains("show-docs")) action("sources");
    }
  });
  render();
}
mountWorkspace();
