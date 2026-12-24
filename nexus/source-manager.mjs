import { slots, checkLabel, storedUnits } from "./collection.mjs";
import { limits, selectionSize } from "./engine.mjs";
import {
  InspectionError,
  inspectName,
  inspectSource,
  redact,
} from "./policy.mjs";
const kinds = [
  ["files", "Files", "One or more Markdown or text files", "file"],
  ["folder", "Folder", "Nested files under one name", "folder"],
  [
    "git",
    "Git Repository",
    "Review approved repositories in a paired workspace.",
    "branch",
    "Paired only",
  ],
  [
    "database",
    "Database",
    "Live database connections aren’t enabled.",
    "database",
    "Unavailable",
  ],
  [
    "website",
    "Website",
    "No web import yet. Paste text you may use.",
    "globe",
    "Unavailable",
  ],
  ["paste", "Paste Text", "Type or paste a note", "new"],
];

export function chooser(modal, icon, mount, dismiss) {
  const folder = "webkitdirectory" in document.createElement("input");
  modal.classList.add("sm");
  modal.innerHTML = `<header><div><h2 id="dialogTitle" tabindex="-1">Add Source</h2>
 <p id="sm-warning">Switching clears your draft. Reloading clears tab imports.</p></div>
 <button class="nx-btn sm-close" aria-label="Close Add Source">${icon("close")}</button></header>
 <div class="sm-scroll"><fieldset aria-describedby="sm-warning"><legend>Choose one source type</legend>
 ${kinds
   .map(([id, title, description, symbol, reason]) => {
     if (id === "folder" && !folder) {
       description = "Folder selection unavailable. Use Files or Paste Text.";
       reason = "Unavailable";
     }
     return `<div class="sm-choice"><label>
 <input type="radio" name="source-type" value="${id}" aria-labelledby="sm-${id}" aria-describedby="about-${id} state-${id}" ${reason ? "disabled" : ""}>
 <span class="sm-icon">${icon(symbol)}</span><span><strong id="sm-${id}">${title}</strong><span id="about-${id}">${description}</span></span>
 <small id="state-${id}">${reason ?? "Available"}</small></label></div>`;
   })
   .join("")}</fieldset></div>
 <footer><div id="sm-reason" role="status" tabindex="-1">Choose a source type to continue.</div>
 <button class="nx-btn sm-cancel">Cancel</button>
 <button class="nx-btn primary sm-submit" aria-describedby="sm-reason" disabled>+ Add to context</button></footer>`;
  const submit = modal.querySelector(".sm-submit"),
    reason = modal.querySelector("#sm-reason");
  const radios = [...modal.querySelectorAll("input")];
  const panel = document.createElement("section");
  panel.className = "sm-panel";
  let dispose;
  function unlock(busy) {
    for (const radio of radios)
      radio.disabled = busy || radio.hasAttribute("data-locked");
  }
  for (const radio of radios) {
    if (radio.disabled) {
      radio.dataset.locked = "";
      continue;
    }
    const id = radio.value;
    const selected = () =>
      radio.checked &&
      radio.value === id &&
      radio.isConnected &&
      modal.open &&
      radios.filter((r) => r.checked).length === 1;
    radio.onchange = () => {
      if (!selected() || radio.disabled) return;
      const switching = panel.isConnected;
      dispose?.();
      panel.replaceChildren();
      submit.disabled = true;
      submit.onclick = null;
      for (const other of radios)
        if (!other.disabled)
          other.closest("label").querySelector("small").textContent =
            other.checked ? "Selected" : "Available";
      panel.setAttribute("aria-labelledby", "sm-" + id);
      radio.closest(".sm-choice").append(panel);
      dispose = mount(id, panel, submit, reason, unlock, selected);
      if (switching)
        reason.textContent = "Previous draft cleared. " + reason.textContent;
    };
  }
  modal.querySelector(".sm-close").onclick = modal.querySelector(
    ".sm-cancel",
  ).onclick = dismiss;
  const previous = modal.oncancel;
  modal.oncancel = dismiss;
  modal.showModal();
  modal.querySelector("h2").focus();
  return () => {
    dispose?.();
    modal.oncancel = previous;
    for (const radio of radios) radio.onchange = null;
    modal.querySelector(".sm-close").onclick =
      modal.querySelector(".sm-cancel").onclick =
      submit.onclick =
        null;
    modal.classList.remove("sm");
    modal.replaceChildren();
  };
}

export function showTree(container, children) {
  const dirs = new Map();
  function detail(parent, label) {
    const node = document.createElement("details");
    const title = document.createElement("summary");
    title.textContent = label;
    node.append(title);
    parent.append(node);
    return node;
  }
  for (const child of children) {
    let parent = container,
      path = "";
    for (const component of child.path.split("/").slice(0, -1)) {
      path += "/" + component;
      if (!dirs.has(path)) {
        const node = detail(parent, component);
        node.className = "sm-directory";
        dirs.set(path, node);
      }
      parent = dirs.get(path);
    }
    const row = detail(parent, child.path + " · " + child.size + " bytes");
    const hash = document.createElement("code");
    hash.textContent = child.digest;
    row.append(hash);
  }
}

export function fileNoun(count) {
  return count === 1 ? "file" : "files";
}

export function fileList(files, policy) {
  if (files.length > limits.documents)
    throw Error("Choose up to 20 files at a time.");
  const encoder = new TextEncoder();
  return Array.from(files, (file) => {
    const { name, size } = file;
    if (!Number.isSafeInteger(size) || size < 0 || size > 400000)
      throw Error("Choose files of at most 400,000 bytes each.");
    if (name.length > 1024 || encoder.encode(name).length > 1024)
      throw Error("Filenames must fit 1,024 UTF-8 bytes.");
    try {
      const generated = inspectName(name, policy);
      if (
        file.webkitRelativePath ||
        !name.isWellFormed() ||
        /[\p{Cc}\p{Bidi_Control}\\/]/u.test(name.normalize("NFKC")) ||
        !/[.](txt|md)$/i.test(name)
      )
        throw Error();
      return { file, generated, size };
    } catch (e) {
      return {
        size,
        error:
          e instanceof InspectionError
            ? e.message
            : "Cannot read this file. Choose a safe .md or .txt file.",
      };
    }
  });
}

export async function readNote({ file, generated, size }, policy, read) {
  try {
    const data = await read(file);
    if (data.byteLength !== size) throw Error();
    const raw = new TextDecoder("utf-8", {
      fatal: true,
      ignoreBOM: true,
    }).decode(data);
    const text = redact(raw, policy.personal);
    if (!text.trim())
      return { size, error: "File is empty. Remove or replace it." };
    return { label: file.name, generated, size, text, masked: text !== raw };
  } catch (e) {
    return {
      size,
      error:
        e instanceof InspectionError
          ? e.message
          : e.name === "NotAllowedError"
            ? "Permission denied. Paste the text instead."
            : "Cannot read this file. Choose UTF-8 .txt or .md.",
    };
  }
}

export function notes({
  panel,
  files,
  save,
  reason,
  selected,
  policy,
  docs,
  reserved,
  current,
  publish,
  busy,
  read,
}) {
  const get = (id) => panel.querySelector("#" + id);
  panel.innerHTML =
    (files
      ? `<label><span>Choose files</span><input type="file" multiple id="file" accept=".md,.txt,text/plain,text/markdown"></label><button class="sm-replace nx-btn" hidden>Replace pending files (clears edits)</button>`
      : "") +
    `<p id="batch" tabindex="-1"></p><div id="drafts"></div>
 <section id="meter" aria-label="Import preview">
 <div><strong>Selected after adding</strong><strong id="used"></strong></div>
 <progress id="capacity" aria-label="Selected passages" max="${limits.sentences}" hidden></progress>
 <div><span id="contentCount"></span><span id="remaining"></span></div>
 <div id="storage"></div>
 <div class="nx-model"><strong>Model tokens</strong><span>Unavailable · No model connected</span></div>
 </section><p id="feedback"></p>`;
  const feedback = get("feedback"),
    meter = get("meter");
  let rows = [],
    review,
    operation;
  const replace = panel.querySelector(".sm-replace"),
    picker = get("file"),
    drafts = get("drafts");
  function clear() {
    for (const row of rows) {
      if (row.name) {
        row.name.oninput = row.body.oninput = row.body.onchange = null;
        row.name.value = row.body.value = "";
      }
      row.remove && (row.remove.onclick = null);
    }
    drafts.replaceChildren();
    rows = [];
    review = undefined;
  }
  function list(entries) {
    clear();
    for (const [i, entry] of entries.entries()) {
      const item = document.createElement("div");
      item.className = "sm-item";
      const pos = i + 1;
      item.innerHTML =
        '<div class="nx-row"><strong></strong><button type="button" class="sm-remove nx-btn">Remove</button></div>';
      drafts.append(item);
      const remove = item.querySelector("button");
      remove.setAttribute("aria-label", "Remove pending file " + pos);
      const title =
        "File " + pos + " · " + entry.size.toLocaleString("en-US") + " bytes";
      item.querySelector("strong").textContent = title;
      if (!entry.error) {
        const details = document.createElement("details");
        details.open = entries.length === 1;
        details.innerHTML = "<summary></summary><div></div>";
        item.append(details);
        const summary = details.querySelector("summary");
        summary.textContent =
          entry.label +
          " · " +
          (/\.md$/i.test(entry.label) ? "Markdown" : "Text") +
          " · Supported format";
        const alias = document.createElement("strong");
        summary.append(alias);
        const fields = editor(details.querySelector("div"), entry, pos);
        const issue = document.createElement("span");
        issue.id = "sm-error-" + pos;
        issue.className = "sm-issue";
        item.append(issue);
        fields.name.setAttribute("aria-describedby", issue.id + " feedback");
        rows.push({ ...fields, remove, entry, issue, alias });
      } else {
        item.querySelector("strong").textContent +=
          " · Excluded · " + entry.error;
        rows.push({ remove, entry });
      }
      remove.onclick = () => {
        if (operation) return;
        entries.splice(i, 1);
        list(entries);
        (rows[Math.min(i, rows.length - 1)]?.remove ?? picker).focus();
      };
    }
    get("batch").textContent = entries.length
      ? `${entries.length} ${fileNoun(entries.length)} · ` +
        entries.reduce((n, e) => n + e.size, 0).toLocaleString("en-US") +
        " bytes total · Each file becomes a separate source."
      : "";
    picker.closest("label").hidden = !!entries.length;
    replace.hidden = !entries.length;
    meter.hidden = !entries.length;
    preview();
  }
  function editor(container, entry, pos) {
    container.innerHTML = `<label>Source name<input id="name" maxlength="120" autocomplete="off" placeholder="Project notes" aria-describedby="feedback"></label>
 <label>Text<textarea id="body" rows="5" spellcheck="false" autocomplete="off" aria-describedby="contentCount feedback"></textarea></label>`;
    const name = container.querySelector("input"),
      body = container.querySelector("textarea");
    if (entry) {
      if (pos > 1) {
        name.id += "-" + pos;
        body.id += "-" + pos;
      }
      name.setAttribute("aria-label", "Source name for file " + pos);
      body.setAttribute("aria-label", "Text for file " + pos);
      name.value =
        entry.editName ?? (entry.label.length <= 120 ? entry.label : "");
      body.value = entry.text;
      container.insertAdjacentHTML("beforeend", "<small></small>");
      container.querySelector("small").textContent = entry.edited
        ? "Edited text will be cited."
        : entry.masked
          ? "Masked text will be cited."
          : "Citations use this reviewed text.";
    }
    name.oninput = body.onchange = () => {
      if (!operation) preview(true);
    };
    body.oninput = (e) => {
      if (operation) return;
      if (entry) {
        entry.edited = true;
        container.querySelector("small").textContent =
          "Edited text will be cited.";
      }
      preview(e.inputType === "insertFromPaste");
    };
    return { name, body };
  }
  function project(mask) {
    if (!rows.length) throw Error("Choose Markdown or text files.");
    for (const { body, name, entry } of rows) {
      if (!body) continue;
      if (entry) entry.editName = name.value;
      if (mask && body.value.length <= limits.characters) {
        try {
          const safe = redact(body.value, policy.personal);
          if (body.value !== safe) body.value = safe;
        } catch (e) {
          body.value = "";
          if (entry) entry.text = "";
          throw e;
        }
      }
      if (entry?.edited) entry.text = body.value;
    }
    const labels = [
      ...docs.map((doc) => doc.name.trim()),
      ...rows.filter((row) => row.name).map((row) => row.name.value.trim()),
    ];
    for (const { issue, name } of rows) {
      if (!issue) continue;
      const label = name.value.trim();
      const message = !label
        ? "Enter a source name up to 120 characters."
        : labels.indexOf(label) !== labels.lastIndexOf(label)
          ? "Name in use. Rename or remove this file."
          : "";
      issue.textContent = message;
      name.setAttribute("aria-invalid", String(Boolean(message)));
    }
    const blocked = rows.find((row) => row.entry?.error);
    if (blocked)
      throw Error(
        blocked.entry.error + " Remove the excluded file to continue.",
      );
    const docsToAdd = rows.map(({ name, body, entry }) => {
      const label = name.value.trim();
      if (label.length > 120)
        throw Error("Use a source name up to 120 characters.");
      if (entry) {
        if (!entry.edited && body.value !== entry.text.replace(/\r\n?/g, "\n"))
          throw Error("Review changed. Choose files again.");
      }
      if (entry && !label && entry.label.length > 120)
        throw Error("Enter a shorter source name (120 characters maximum).");
      const source = inspectSource(
        {
          name: label,
          text: entry ? entry.text : body.value,
          generated: entry?.generated,
          enabled: true,
        },
        policy,
      );
      checkLabel(label, [...docs.filter((d) => d.group), ...reserved]);
      return source;
    });
    const all = [...docs, ...docsToAdd];
    const left = slots(all.length + reserved.length);
    const text = docsToAdd.map((d) => d.text).join("");
    get("contentCount").textContent =
      [...text.replace(/\p{White_Space}/gu, "")].length.toLocaleString(
        "en-US",
      ) + " non-space characters";
    const missingName = docsToAdd.some((d) => !d.name);
    const missingText = docsToAdd.some((d) => !d.text.trim());
    if (missingName && missingText)
      throw Error("Enter a name and source text.");
    if (missingName) throw Error("Enter a source name.");
    if (missingText) throw Error("Enter source text.");
    const count = selectionSize(all);
    get("capacity").value = count;
    get("used").textContent =
      count.toLocaleString("en-US") + " / 1,000 passages";
    get("remaining").textContent = limits.sentences - count + " passages left";
    get("storage").textContent =
      left +
      " document slots left · " +
      storedUnits(all).toLocaleString("en-US") +
      " / 100,000 UTF-16 units";
    get("capacity").hidden = false;
    return docsToAdd;
  }
  function reset() {
    save.disabled = true;
    review = undefined;
    for (const row of rows) if (row.alias) row.alias.textContent = "";
    feedback.textContent = "";
    get("capacity").hidden = true;
    for (const id of ["used", "remaining", "storage", "contentCount"])
      get(id).textContent = "";
  }
  function preview(mask = false) {
    reset();
    let message;
    try {
      review = project(mask);
      for (const [i, doc] of review.entries()) {
        const { entry, alias } = rows[i];
        if (entry && entry.label !== doc.name)
          alias.textContent = " · Add as " + doc.name;
      }
      save.disabled = false;
      const labels = [...docs, ...review].map((d) =>
        d.name.trim().normalize("NFKC").toLowerCase(),
      );
      message =
        new Set(labels).size < labels.length
          ? "Similar names. Check before adding."
          : review.length > 1
            ? "Ready to add " + review.length + " sources."
            : "Ready to add.";
    } catch (e) {
      message = feedback.textContent = e.message;
    }
    if (reason.textContent !== message) reason.textContent = message;
  }
  function stop() {
    operation?.abort();
    operation = undefined;
  }
  function fail(message) {
    stop();
    busy(false);
    if (picker) {
      picker.value = "";
      picker.disabled = replace.disabled = false;
    }
    for (const el of drafts.querySelectorAll("input,textarea,button"))
      el.disabled = false;
    reset();
    reason.textContent = feedback.textContent = message;
    feedback.tabIndex = -1;
    feedback.focus();
  }
  save.onclick = async () => {
    if (operation || save.disabled || !selected()) return;
    const previous = review;
    preview();
    const changed = () =>
      !previous ||
      !current() ||
      !selected() ||
      JSON.stringify(previous) !== JSON.stringify(review);
    if (changed()) return fail("Review changed. Check your inputs again.");
    save.disabled = true;
    if (previous.length > 1) {
      const token = (operation = new AbortController());
      const deadline = performance.now() + 9000;
      const timeout = () => fail("Index timed out. Review your files again.");
      const timer = setTimeout(timeout, 9000);
      token.signal.addEventListener("abort", () => clearTimeout(timer));
      busy(true);
      picker.disabled = replace.disabled = true;
      for (const el of drafts.querySelectorAll("input,textarea,button"))
        el.disabled = true;
      for (const [i, doc] of previous.entries()) {
        reason.textContent =
          "Indexing " +
          doc.name +
          " · " +
          i +
          " processed · " +
          (previous.length - i) +
          " remaining";
        if (i === 0) reason.focus();
        await new Promise((resolve) => setTimeout(resolve, 0));
        if (token.signal.aborted) return;
        if (performance.now() >= deadline) return timeout();
        const row = rows[i];
        if (
          row.name.value.trim() !== doc.name ||
          row.body.value !== doc.text.replace(/\r\n?/g, "\n")
        )
          return fail("Review changed. Check your inputs again.");
      }
      preview();
      save.disabled = true;
      if (changed()) return fail("Review changed. Check your inputs again.");
      if (performance.now() >= deadline) return timeout();
    }
    publish(previous);
  };
  if (files) {
    meter.hidden = true;
    reason.textContent = "Choose Markdown or text files.";
    replace.onclick = () => picker.click();
    picker.oncancel = (e) => {
      e.stopPropagation();
      (replace.hidden ? picker : replace).focus();
    };
    picker.onchange = async () => {
      if (operation || !picker.files.length || picker.disabled) return;
      clear();
      reset();
      meter.hidden = true;
      get("batch").textContent = "";
      picker.disabled = true;
      picker.closest("label").hidden = false;
      replace.hidden = true;
      const token = (operation = new AbortController());
      const deadline = performance.now() + 8000;
      const timeout = () => fail("Review timed out. Select files again.");
      const timer = setTimeout(timeout, 8000);
      token.signal.addEventListener("abort", () => clearTimeout(timer));
      try {
        const batch = fileList(picker.files, policy);
        picker.value = "";
        const entries = [];
        let units = storedUnits(docs);
        for (const item of batch) {
          reason.textContent =
            "Checking file " + (entries.length + 1) + " of " + batch.length;
          const entry = item.error
            ? item
            : await readNote(item, policy, (file) => read(file, token.signal));
          if (token.signal.aborted) return;
          if (performance.now() >= deadline) return timeout();
          if (!entry.error) {
            units += entry.text.length;
            if (units > limits.characters)
              throw Error(
                "Remove a source or choose fewer files to fit 100,000 UTF-16 units.",
              );
          }
          entries.push(entry);
        }
        list(entries);
        if (performance.now() >= deadline) {
          clear();
          meter.hidden = true;
          get("batch").textContent = "";
          replace.hidden = true;
          picker.closest("label").hidden = false;
          return timeout();
        }
        get("batch").focus();
      } catch (e) {
        fail(e.message);
      } finally {
        clearTimeout(timer);
        if (!token.signal.aborted) {
          operation = undefined;
          picker.value = "";
          picker.disabled = false;
        }
      }
    };
  } else {
    rows.push(editor(drafts));
    preview();
  }
  return () => {
    stop();
    clear();
    if (picker) {
      picker.onchange = picker.oncancel = replace.onclick = null;
      picker.value = "";
    }
  };
}
