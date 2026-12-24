import {
  compare,
  citation,
  build,
  sources,
  tree,
  inspectFolder,
  projectFolder,
  folderRevision,
  scan,
  capacity,
  storedUnits,
  FolderError,
} from "./collection.mjs";
import {
  initialGraph,
  limits,
  run,
  selectionSize,
  validate,
} from "./engine.mjs";
import { defaults, inspectSource, project, redact } from "./policy.mjs";
import { chooser, fileNoun, notes, showTree } from "./source-manager.mjs";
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
    folder:
      "M2 6a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2Z",
    branch:
      "M6 3v13m0 0a3 3 0 1 0 0 6 3 3 0 0 0 0-6ZM18 2a3 3 0 1 0 0 6 3 3 0 0 0 0-6Zm0 6q0 8-10 9",
    database:
      "M3 6a9 4 0 1 0 18 0 9 4 0 1 0-18 0v12a9 4 0 0 0 18 0V6M3 12a9 4 0 0 0 18 0",
    globe:
      "M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0h20M12 2q-9 10 0 20 9-10 0-20Z",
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
  const suspended = new Map();
  function reservations(except) {
    return Array.from(suspended.values())
      .filter((g) => g !== except)
      .map((g) => ({ name: g.label }));
  }
  function sourcePanel() {
    const panel = $("sources");
    panel.hidden = view !== "ask";
    if (panel.hidden) return;
    panel.innerHTML = `<div id="resize" role="separator" tabindex="0" aria-label="Resize sources" aria-orientation="vertical" aria-valuemin="248" aria-valuemax="460" aria-valuenow="${prefs.width}"></div>
 <div class="nx-row"><h2>${icon("layers")} Sources <small>${sources(docs).length + suspended.size}</small></h2>${btn("sources", "close", "", "Close sources")}</div>
 ${btn("add", "add", "Add source", "Add source", "nx-add")}
 <div class="nx-row"><h3>In context</h3><button data-action="all" class="nx-link" ${docs.length ? "" : "hidden"}>${docs.every((d) => d.enabled) ? "Deselect all" : "Select all"}</button></div>
 <div class="nx-docs">${
   sources(docs)
     .map(
       (d) =>
         `<div class="nx-source"><button data-action="doc:${d.i}" title="Inspect ${escape(d.name)}"><span class="nx-paper">${icon("file")}</span><span>${escape(d.name)}<small>${d.group ? d.group.count + " " + fileNoun(d.group.count) + " · Ready" : [...d.text.replace(/\p{White_Space}/gu, "")].length.toLocaleString() + " non-space characters"}</small></span></button><input type="checkbox" data-doc="${d.i}" aria-label="Include ${escape(d.name)}" ${d.enabled ? "checked" : ""}></div>`,
     )
     .join("") +
     Array.from(
       suspended.values(),
       (g) =>
         `<section class="nx-retry"><strong>${escape(g.label)}</strong> · Unavailable${btn("retry:" + g.id, "add", "Select folder again")}${removal(g.id)}</section>`,
     ).join("") || "<p>Add a document to get started.</p>"
 }</div>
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
  let scope = null;
  function authorized() {
    return docs.filter((d) => d.enabled && (!scope || d.group?.id === scope));
  }
  function composer() {
    const count = sources(authorized()).length;
    return `${scope ? `<div id="scope">Only · ${escape(authorized()[0]?.group.label ?? "Folder unavailable")} ${btn("unScope", "layers", "All selected sources")}</div>` : ""}<form id="askForm"><textarea id="question" maxlength="500" rows="2" aria-label="Ask a question" placeholder="Ask a question about your sources…">${escape(draft)}</textarea><div class="nx-compose">${btn("add", "add", "", "Add source")}${btn("sources", "layers", count + (count === 1 ? " source" : " sources"), "Choose sources", "nx-count")}<div class="nx-spacer"></div>${btn("pipeline", "studio", "Pipeline", "Inspect pipeline", "nx-pipe")}<button type="submit" class="nx-send" title="Ask (Enter)" aria-label="Ask">${icon("send")}</button></div></form><p role="alert" id="askError"></p>`;
  }
  function turnPanel() {
    const selected = authorized();
    const source = graph.nodes.find((node) => node.type === "source");
    const blocked =
      selected.some((d) => d.group) && source?.limit < selected.length;
    const active = blocked ? [] : selected.slice(0, source?.limit);
    const size = active.length ? selectionSize(active) : 0;
    const plan = planTurn(null);
    return `<details id="turn">
      <summary><strong>This turn</strong> <span>${sources(selected).length} of ${sources(docs).length + suspended.size} selected${blocked ? " · raise Studio Document limit" : active.length < selected.length ? " · searching " + active.length : ""} · ${size.toLocaleString("en-US")} passages</span></summary>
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
      const chosen = authorized();
      if (scope && !chosen.length)
        throw Error(
          "Folder unavailable. Include it or choose All selected sources.",
        );
      if (
        chosen.some((d) => d.group) &&
        graph.nodes.find((n) => n.type === "source")?.limit < chosen.length
      )
        throw Error(
          "Increase the Studio Document limit to " +
            chosen.length +
            " to search complete folders.",
        );
      if (!chosen.length)
        throw Error("Select a source or add a document before asking.");
      const result = run(
        graph,
        chosen.map((d) => inspectSource(d, policy)),
        redact($("question").value.trim(), policy.personal),
        (row) => chosen.find((d) => d.name === row.name).counts?.get(row.start),
      );
      for (const hit of result.evidence) {
        const child = chosen.find((d) => d.name === hit.name);
        if (child.group) hit.origin = { group: child.group, path: child.path };
      }
      result.retrieved = new Date().toISOString();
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
  function invalidate(keepReview = false) {
    runs = [];
    selected = null;
    draft = "";
    if (!keepReview) {
      modal.close();
      modal.replaceChildren();
    }
    $("sources").replaceChildren();
    render();
  }

  function updatePolicy(next) {
    policy = next;
    revision++;
    changed = "Local operator · " + new Date().toLocaleString();
    suspended.clear();
    const result = project(
      docs.filter((d) => !d.group),
      policy,
    );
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
        <small>Saving withdraws all folder snapshots and clears past results. To restore excluded or masked text, change the rule and import again.</small>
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
      const { accepted, excluded, failed } = project(
        docs.filter((d) => !d.group),
        choices(),
      );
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
  let sequence = 0,
    cancelReview,
    serial = Promise.resolve();
  function closeReview() {
    cancelReview?.();
    cancelReview = undefined;
  }
  function fileRead(file, signal) {
    return new Promise((resolve, reject) => {
      const reader = new window.FileReader();
      const abort = () => {
        reader.abort();
        reject(Error());
      };
      signal.addEventListener("abort", abort, { once: true });
      reader.onloadend = () => {
        signal.removeEventListener("abort", abort);
        setTimeout(() => resolve(reader.result), 0);
      };
      reader.onerror = () => reject(Error());

      reader.readAsArrayBuffer(file);
    });
  }
  function folderChoices(container, children, update) {
    const chosen = new Set(),
      controls = new Map();
    showTree(container, children);
    const leaves = container.querySelectorAll("details:not(.sm-directory)");
    function control(node, label) {
      const row = document.createElement("div");
      row.className = "folder-choice";
      const box = document.createElement("input");
      box.type = "checkbox";
      box.setAttribute("aria-label", label);
      node.before(row);
      row.append(box, node);
      return box;
    }
    const branches = new Map();
    for (const [i, child] of children.entries()) {
      const leaf = leaves[i];
      controls.set(control(leaf, "Select file " + child.path), [child]);
      let path = child.path;
      for (
        let dir = leaf.closest(".sm-directory");
        dir;
        dir = dir.parentElement.closest(".sm-directory")
      ) {
        path = path.slice(0, path.lastIndexOf("/"));
        if (!branches.has(dir)) {
          const members = [];
          branches.set(dir, members);
          controls.set(control(dir, "Select folder " + path), members);
          dir.open = children.length <= 20;
        }
        branches.get(dir).push(child);
      }
    }
    controls.set($("folderAll"), children);
    for (const [box, items] of controls) {
      box.onchange = () => {
        for (const item of items) {
          if (box.checked) chosen.add(item.path);
          else chosen.delete(item.path);
        }
        for (const [input, members] of controls) {
          const count = members.filter((c) => chosen.has(c.path)).length;
          input.indeterminate = count > 0 && count < members.length;
          input.checked = count === members.length;
        }
        update(children.filter((child) => chosen.has(child.path)));
      };
    }
    update([]);
  }
  function queueFolder(work) {
    const pending = serial.then(work);
    serial = pending.then(
      () => {},
      () => {},
    );
    return pending;
  }
  function folderDialog(target, add) {
    const enabled = target?.enabled ?? true;
    const previous = new Map();
    function suspend() {
      if (!target || suspended.has(target.id)) return;
      for (const d of docs)
        if (d.group?.id === target.id)
          previous.set(d.path, { counts: d.counts, digest: d.digest });
      docs = docs.filter((d) => d.group?.id !== target.id);
      suspended.set(target.id, target);
      invalidate(true);
    }
    const form = `<section id="folder">
 ${target ? "<p>Choosing a replacement stops search in this folder immediately. Cancelling later keeps it unavailable.</p>" : ""}<p id="scopeInfo">One-time copy in this tab. Reload clears it. Changes on disk require selecting the folder again. No model or agent access.</p>
 <label>Collection name<input id="folderName" autocomplete="off" placeholder="Field notes"></label>
 <label class="nx-rule"><input type="checkbox" id="curated">I checked this folder. It has no links, repositories or files excluded by rules in parent folders.</label>
 <label><span id="folderLabel">Choose folder</span>
 <strong id="folderStep"></strong>
 <span id="folderHint">In folder mode, Choose Files selects a folder.</span>
 <input type="file" webkitdirectory multiple id="directory" aria-labelledby="folderLabel" aria-describedby="folderStep folderHint" disabled></label>
 <div role="status" id="scanStatus"></div><div role="alert" tabindex="-1" id="problem"></div>
 <div id="review"></div><button type="button" id="again" class="nx-btn" hidden>Choose again</button>${target ? removal(target.id) + btn("close", "close", "Cancel") : ""}</section>`;
    if (add) add.panel.innerHTML = form;
    else dialog("Refresh " + target.label, form);
    const name = $("folderName"),
      picker = $("directory"),
      step = $("folderStep"),
      consent = $("curated"),
      review = $("review"),
      problem = $("problem"),
      status = $("scanStatus");
    if (target) {
      name.value = target.label;
      name.readOnly = true;
    }
    modal.setAttribute("aria-describedby", "scopeInfo");
    const again = $("again");
    again.onclick = () => {
      edit();
      picker.focus();
    };
    let operation;
    function reset() {
      previous.clear();
      if (add) {
        add.save.disabled = true;
        add.save.removeAttribute("id");
        add.save.onclick = null;
        add.busy(false);
      }
      name.readOnly = Boolean(target);
      consent.disabled = false;
      operation?.abort();
      operation = null;
      again.hidden = true;
      picker.closest("label").hidden = false;
      consent.closest("label").hidden = false;
      review.replaceChildren();
      status.textContent = problem.textContent = "";
      picker.disabled = true;
      step.hidden = true;
    }
    function dispose() {
      modal.removeAttribute("aria-describedby");
      reset();
      picker.value = name.value = "";
      name.oninput = consent.onchange = again.onclick = picker.oncancel = null;
    }
    if (target)
      cancelReview = () => {
        dispose();
        modal.replaceChildren();
      };
    function fail(error) {
      resetPicker();
      problem.textContent =
        error instanceof FolderError
          ? error.message
          : "Cannot verify this selection. Check permission and select folder again.";
      if (add)
        add.reason.textContent = "Correct the selection and review again.";
      problem.focus();
    }
    function resetPicker() {
      reset();
      const missing = !name.value.trim()
        ? consent.checked
          ? "Enter a collection name."
          : "Enter a collection name and check the folder review box above."
        : consent.checked
          ? ""
          : "Check the folder review box above.";
      picker.disabled = Boolean(missing);
      step.hidden = false;
      step.textContent = missing || "Choose a folder to review.";
    }
    function edit() {
      resetPicker();
      if (add && add.reason.textContent !== step.textContent)
        add.reason.textContent = step.textContent;
    }
    edit();
    name.oninput = consent.onchange = edit;
    picker.oncancel = (event) => {
      event.stopPropagation();
      picker.focus();
      status.textContent = "Selection dismissed.";
    };
    picker.onchange = async () => {
      if (!picker.isConnected || !modal.open) return;
      const files = picker.files;
      if (!files.length) {
        status.textContent = "No files selected.";
        return;
      }
      reset();
      suspend();
      const reserved = reservations(target);
      const token = (operation = new AbortController());
      const end = performance.now() + 8000;
      const timeout = () =>
        fail(new FolderError("Review timed out. Select folder again."));
      const timer = setTimeout(timeout, 8000);
      token.signal.addEventListener("abort", () => clearTimeout(timer), {
        once: true,
      });
      const check = () => {
        if (!modal.open || !picker.isConnected) token.abort();
        token.signal.throwIfAborted();
        if (performance.now() >= end)
          throw new FolderError("Review timed out. Select folder again.");
      };
      function progress(done) {
        check();
        status.innerHTML = `Inspecting ${done} of ${total} ${fileNoun(total)} <progress aria-label="Inspecting files" max="${total}" value="${done}"></progress>`;
      }
      const total = files.length;
      if (add) add.reason.textContent = "Checking folder…";
      try {
        if (!consent.checked) throw new FolderError("Review the export first.");
        const captured = new Date().toISOString();
        const selection = tree(files, target?.label ?? name.value, [
          ...docs,
          ...reserved,
        ]);
        picker.value = "";
        progress(0);
        function reader(guard, report) {
          return {
            progress: report,
            read: (file) => {
              guard();
              return fileRead(file, token.signal);
            },
            hash: (bytes) => {
              guard();
              return crypto.subtle.digest("SHA-256", bytes);
            },
          };
        }
        const { label, root } = selection;
        const result = await queueFolder(async () => {
          check();
          const io = reader(check, progress);
          const preview = await inspectFolder(selection, io);
          return {
            ...preview,
            revision: await folderRevision(preview.children, io),
          };
        });
        check();
        const { children: eligible, skips, bytes } = result;
        const reasons = Object.entries(skips)
          .map(([reason, n]) => n + " " + reason)
          .join(" · ");
        if (!eligible.length)
          throw new FolderError(
            "No eligible files. " + reasons + ". Select folder again.",
          );
        const version = docs;
        const baseline = previous.size;
        const missing = [...previous.keys()].filter(
          (path) => !eligible.some((c) => c.path === path),
        ).length;
        status.textContent = `${eligible.length} eligible ${fileNoun(eligible.length)} · ${bytes} bytes · ${total - eligible.length} skipped · ${selection.entries.reduce((n, e) => n + e.file.size, 0)} bytes total`;
        review.innerHTML = `<h3 tabindex="-1">Review ${escape(label)}</h3><strong>Folder · ${escape(root)}</strong>
 <p>${reasons}</p>
 <div id="folderTotals" role="status"></div>
 <fieldset id="folderSelection"><legend>Choose files to include</legend>
 <label class="nx-rule"><input type="checkbox" id="folderAll">Select all eligible files</label>
 <div class="sm-tree"></div></fieldset>
 <p id="folderChanges"></p>
 <details id="folderSnapshot"><summary>Snapshot details</summary><code>${result.revision}</code></details>
 ${target ? '<button type="button" class="nx-btn primary" id="approve"></button>' : ""}`;
        if (add) add.save.id = "approve";
        const approval = $("approve"),
          choices = $("folderSelection");
        function projectSelection(chosen) {
          if (token.signal.aborted || choices.disabled) return;
          const n = chosen.length;
          const summary = projectFolder(chosen, docs, enabled, reserved.length);
          const excess = [];
          if (summary.slots < 0)
            excess.push(
              `${-summary.slots} document slot${summary.slots === -1 ? "" : "s"} over 20`,
            );
          if (summary.units > limits.characters)
            excess.push(
              `${summary.units - limits.characters} UTF-16 unit${summary.units === limits.characters + 1 ? "" : "s"} over 100,000`,
            );
          const over =
            Math.max(summary.group, summary.passages) - limits.sentences;
          if (over > 0) excess.push(over + " over 1,000 passages");
          problem.textContent = excess.length
            ? excess.join(" · ") + ". Select fewer files."
            : "";
          $("folderTotals").textContent =
            `${n} selected · ${summary.bytes} bytes · ${summary.units - storedUnits(docs)} UTF-16 units · ${summary.group} folder ${summary.group === 1 ? "passage" : "passages"}. Tab after import · ${Math.max(0, summary.slots)} document slots left · ${summary.active} active ${fileNoun(summary.active)} · ${summary.passages}/1,000 passages · ${summary.units}/100,000 UTF-16 units`;
          $("folderSnapshot").hidden = n !== eligible.length;
          if (target) {
            if (baseline) {
              const diff = compare(chosen, new Map(previous));
              const omitted =
                baseline -
                missing -
                chosen.filter((c) => previous.has(c.path)).length;
              $("folderChanges").textContent =
                diff.summary +
                ` · ${omitted} deselected · ${missing} missing or excluded`;
            } else
              $("folderChanges").textContent =
                "Previous file list unavailable. Review a full rebuild without reuse.";
            approval.textContent = `Replace ${label} with ${n} reviewed ${fileNoun(n)}`;
          }
          approval.disabled = !n || excess.length > 0;
          if (add)
            add.reason.textContent = !n
              ? "Select files or a folder to include."
              : excess.length
                ? "Select fewer files to fit the limits."
                : `Add one collection with ${n} ${fileNoun(n)}.`;
          approval.onclick = async function approve() {
            if (
              token.signal.aborted ||
              approval.onclick !== approve ||
              approval.disabled ||
              choices.disabled ||
              !n ||
              excess.length
            )
              return;
            choices.disabled = true;
            approval.disabled = true;
            add?.busy(true);
            again.hidden = true;
            name.readOnly = consent.disabled = true;
            status.tabIndex = -1;
            status.focus();
            const deadline = performance.now() + 9000;
            const expired = () =>
              new FolderError("Index timed out. Select folder again.");
            const alarm = setTimeout(() => fail(expired()), 9000);
            token.signal.addEventListener("abort", () => clearTimeout(alarm), {
              once: true,
            });
            function current() {
              if (!modal.open || !approval.isConnected) token.abort();
              token.signal.throwIfAborted();
              if (performance.now() >= deadline) throw expired();
              if (
                (add && !add.selected()) ||
                docs !== version ||
                name.value.trim() !== label ||
                !consent.checked
              )
                throw new FolderError("Review changed. Select folder again.");
            }
            try {
              const verified = await queueFolder(async () => {
                current();
                const frozen = tree(
                  chosen.map((c) => c.file),
                  label,
                  [...docs, ...reserved],
                );
                const io = reader(current, current);
                return scan(
                  frozen,
                  io,
                  docs.length + reserved.length,
                  storedUnits(docs),
                );
              });
              current();
              const { children, revision } = verified;
              if (
                verified.root !== root ||
                children.length !== n ||
                children.some(
                  (c, i) =>
                    c.path !== chosen[i].path ||
                    c.size !== chosen[i].size ||
                    c.digest !== chosen[i].digest,
                )
              )
                throw new FolderError("Folder changed. Select folder again.");
              const { kept } = compare(children, previous);
              const group = {
                id: target?.id ?? ++sequence,
                label,
                revision,
                root,
                time: captured,
                count: n,
              };
              const step = async (n) => {
                current();
                status.innerHTML = `Indexing ${n} of ${children.length} · ${n} complete · ${children.length - n} queued · ${children.slice(0, n).filter((c) => kept.has(c.path)).length} reused · ${total - eligible.length} skipped · ${eligible.length - children.length} not selected · 0 failed <progress aria-label="Indexing" value="${n}" max="${children.length}"></progress>`;
                if (add)
                  add.reason.textContent =
                    "Indexing " +
                    label +
                    " · " +
                    n +
                    " processed · " +
                    (children.length - n) +
                    " remaining";
                await new Promise((resolve) => setTimeout(resolve, 0));
                current();
              };
              await step(0);
              const indexed = await build(children, group, step, kept, enabled);
              current();
              capacity(children, docs, enabled, reserved.length);
              current();
              const reused = kept.size;
              suspended.delete(group.id);
              docs = [...docs, ...indexed];
              closeReview();
              invalidate();
              const message = `Ready · ${children.length - reused} indexed · ${reused} reused`;
              if (add) focusAdded(docs.length - indexed.length, message);
              else {
                notify(message);
                ($("question") ?? main).focus();
              }
            } catch (error) {
              if (!token.signal.aborted) fail(error);
            } finally {
              clearTimeout(alarm);
            }
          };
        }
        folderChoices(
          review.querySelector(".sm-tree"),
          eligible,
          projectSelection,
        );
        check();
        picker.closest("label").hidden = consent.closest("label").hidden = true;
        again.hidden = false;
        review.querySelector("h3").focus();
      } catch (error) {
        if (!token.signal.aborted) {
          picker.value = "";
          fail(error);
        }
      } finally {
        clearTimeout(timer);
      }
    };
    if (add) return dispose;
    name.focus();
  }
  function focusAdded(index, summary) {
    const first = $("sources").querySelector(
      '[data-action="doc:' + index + '"]',
    );
    const target =
      mobile.matches || prefs.hidden
        ? $("bar").querySelector("[data-action=sources]")
        : first;
    (target ?? main).focus();
    notify(
      summary +
        (scope
          ? " · Still searching Only. Choose All selected sources to include the new addition."
          : ""),
    );
  }
  function addSource() {
    const opener = document.activeElement;
    function dismiss(e) {
      e?.preventDefault();
      closeReview();
      modal.close();
      if (opener.isConnected && opener !== document.body) opener.focus();
      else returnFocus();
    }
    cancelReview = chooser(
      modal,
      icon,
      (kind, panel, save, reason, busy, selected) => {
        if (kind === "folder")
          return folderDialog(undefined, {
            panel,
            save,
            reason,
            busy,
            selected,
          });
        const version = docs;
        return notes({
          panel,
          files: kind === "files",
          save,
          reason,
          selected,
          busy,
          read: fileRead,
          policy,
          docs,
          reserved: reservations(),
          current: () => docs === version,
          publish(items) {
            const start = docs.length;
            docs = [...docs, ...items];
            closeReview();
            modal.close();
            render();
            focusAdded(
              start,
              items.length === 1
                ? "Source added to context"
                : items.length + " sources added to context",
            );
          },
        });
      },
      dismiss,
    );
  }
  function selectSources(enabled, index) {
    const next = docs.map((d, i) =>
      index === undefined ||
      i === index ||
      (d.group && d.group === docs[index].group)
        ? { ...d, enabled }
        : d,
    );
    try {
      selectionSize(next);
      if (
        !enabled &&
        docs.some((d, i) => d.group && d.enabled && !next[i].enabled)
      ) {
        runs = [];
        selected = null;
        draft = "";
        closeReview();
        modal.close();
        modal.replaceChildren();
        rail();
        diagnostics();
      }
      docs = next;
      return true;
    } catch (e) {
      notify(e.message);
      return false;
    }
  }
  function removal(id) {
    return btn("withdraw:" + id, "close", "Remove folder");
  }
  function removeFolder(id) {
    const children = docs.filter((d) => d.group?.id === id);
    const target = suspended.get(id) ?? children[0].group;
    dialog(
      "Remove " + target.label + "?",
      `<p>${children.length} ${fileNoun(children.length)} available. Removal clears old answers and stops pending work. Your disk files stay unchanged.</p>` +
        btn("keep:" + id, "left", "Keep folder") +
        btn("confirm:" + id, "close", "Confirm removal"),
    );
    modal.querySelector("[data-action^='keep:']").focus();
  }
  function returnFocus() {
    const add = main.querySelector("[data-action=add]");
    (add ?? main).focus();
  }
  function details(group) {
    dialog(
      group.label,
      btn(
        "only:" + docs.findIndex((d) => d.group === group),
        "find",
        "Search only this folder",
      ) +
        btn("refresh:" + group.id, "add", "Refresh by selecting again") +
        removal(group.id) +
        `<p>${group.count} ${fileNoun(group.count)} · Ready · This tab only</p><details><summary>Snapshot</summary>${group.time} · ${group.revision}</details>` +
        docs
          .filter((d) => d.group === group)
          .map(
            (d) =>
              `<details><summary>${escape(d.path)} · ${d.size} bytes</summary>${d.digest}</details>`,
          )
          .join(""),
    );
  }
  function palette() {
    closeReview();
    dialog(
      "Search workspace",
      '<input id="query" aria-label="Search workspace" placeholder="Find a page, source or question"><div id="results"></div>',
    );
    const items = [
      ...Object.entries(pages).map(([id, name]) => [id, id, name]),
      ["add", "add", "Add source"],
      ["dark", "moon", "Toggle theme"],
      ["privacy", "lock", "Settings · Context privacy"],
      ...Array.from(suspended.values(), (g) => [
        "retry:" + g.id,
        "file",
        g.label + " · Unavailable",
      ]),
      ...sources(docs).map((d) => ["doc:" + d.i, "file", d.name]),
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
      if (e.key === "Enter") {
        e.preventDefault();
        $("results").querySelector("button")?.click();
      }
    };
    q.oninput();
    q.focus();
  }
  function action(command) {
    const [a, index] = command.split(":");
    closeReview();
    modal.close();
    if (a === "only" || a === "unScope") {
      scope = a === "only" ? docs[index].group.id : null;
      invalidate();
      if (view !== "ask") navigate("ask");
      else $("question").focus();
      return;
    }
    if (a === "withdraw") return removeFolder(Number(index));
    if (a === "confirm") {
      docs = docs.filter((d) => d.group?.id !== Number(index));
      suspended.delete(Number(index));
      invalidate();
      returnFocus();
      notify("Folder removed. Past answers cleared.");
      return;
    }
    if (a === "keep") {
      modal.replaceChildren();
      returnFocus();
      return;
    }
    if (a === "refresh") {
      const d = docs.find((d) => d.group?.id === Number(index));
      return folderDialog({
        id: d.group.id,
        label: d.group.label,
        enabled: d.enabled,
      });
    }
    if (a === "retry") return folderDialog(suspended.get(Number(index)));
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
        "<p>Use Ctrl or ⌘ + K to search. Enter runs a question. Shift + Enter adds a line. Escape dismisses a panel.</p><p>Search by keyword or enter a phrase in double quotes. Use backticks for a whole symbol. Standalone names like source_ids also match exactly. Exact searches are case-sensitive.</p><p>Answers come from your selected documents. No model is connected. The three included guides are searchable text.</p><p>Use Add Source to choose Files, Folder or Paste Text. Folder starts with nothing selected. Expand a branch to see files. Check files or entire branches and review the projected tab limits. Choose + Add to context. Only and Studio limits can narrow search even when a source is included.</p><p>The tab has 20 document slots. Each folder child uses one, even when disabled. Keep within 100,000 UTF-16 units per tab and 1,000 passages selected. Only the latest 20 executions are retained in memory. Reload to clear.</p>" +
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
      if (d.group) return details(d.group);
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

      let info = "";
      if (e.origin) {
        const child = authorized().find(
          (d) => d.group === e.origin.group && d.path === e.origin.path,
        );
        const { line, start, end } = citation(child, e);
        info = `<p>Line ${line} · bytes [${start},${end})</p><details><summary>Original UTF-8 · ${escape(selected.strategy)}</summary>Snapshot ${child.group.time}<br>Retrieved ${selected.retrieved}<br>Revision ${child.group.revision}<br>Child SHA-256 ${child.digest}</details>`;
      }
      dialog(
        e.name,
        "<pre>" +
          escape(e.text) +
          "</pre><p>" +
          escape(e.reason) +
          "</p>" +
          info +
          (e.origin ? removal(e.origin.group.id) : ""),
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
  window.addEventListener("pagehide", () => {
    closeReview();
    docs = docs.filter((d) => !d.group);
    suspended.clear();
    invalidate();
    $("notice").textContent = "";
  });
  modal.oncancel = closeReview;
  window.addEventListener("hashchange", () => {
    if (cancelReview) {
      closeReview();
      modal.close();
    }
    render();
  });
  document.querySelector(".skip").onclick = (e) => {
    e.preventDefault();
    main.focus();
  };
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (!modal.classList.contains("sm")) palette();
    }
    if (e.key === "Escape" && !modal.open) {
      if (document.body.classList.contains("show-nav")) action("rail");
      if (document.body.classList.contains("show-docs")) action("sources");
    }
  });
  render();
}
mountWorkspace();
