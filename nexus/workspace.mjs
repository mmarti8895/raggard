export function mount() {
  const byId = (id) => document.getElementById(id);
  const results = byId("results");
  const code = byId("code");
  const query = byId("query");
  const status = byId("status");
  const sources = byId("sources");
  const preview = byId("preview");
  const confirm = byId("confirm");
  const cancel = byId("cancel");
  const files = byId("files");
  let csrf, expiry, active;
  const models = byId("models");
  const model = byId("model");
  const testModel = byId("test-model");
  const modelStatus = byId("model-status");
  const reply = byId("model-reply");
  let version = 0,
    modelRequest;

  function showModel(generator) {
    models.hidden = false;
    byId("local-model").value = byId("model-id").textContent = generator.id;
    byId("model-endpoint").textContent = generator.endpoint;
    byId("model-prompt").textContent = generator.prompt;
    byId("model-limits").textContent =
      generator.contextTokens +
      " context · " +
      generator.outputTokens +
      " output";
  }

  function searchOnly() {
    model.value = "";
    byId("model-mode").textContent = "Search only";
    byId("model-info").hidden = true;
    reply.textContent = "";
  }

  async function sendModel(testing) {
    modelRequest?.abort();
    const controller = (modelRequest = new AbortController());
    const deadline = setTimeout(() => controller.abort(), 12000);
    const payload = testing
      ? { version }
      : { model: model.value || null, version: ++version };
    reply.textContent = "";
    testModel.disabled = true;
    modelStatus.textContent = testing
      ? "Testing connection…"
      : "Updating selection…";
    let response, data;
    try {
      response = await fetch(
        testing ? "/workspace/model/test" : "/workspace/model",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Workspace-CSRF": csrf,
          },
          body: JSON.stringify(payload),
          signal: controller.signal,
        },
      );
      data = await response.json();
      controller.signal.throwIfAborted();
    } catch {
      response = null;
    } finally {
      clearTimeout(deadline);
    }
    if (controller !== modelRequest) return;
    modelRequest = null;
    testModel.disabled = false;
    if (response?.status === 403) {
      clear();
      status.textContent =
        "Access expired or withdrawn. Restart the workspace to reconnect.";
    } else if (!response?.ok) {
      if (!testing || response?.status === 409) {
        searchOnly();
        modelStatus.textContent =
          "Selection unconfirmed. Select the model again or close the session.";
      } else {
        modelStatus.textContent =
          controller.signal.aborted || response?.status === 504
            ? "Test timed out. Check the local server and retry."
            : "Model unavailable. Start llama.cpp with the approved model and retry.";
      }
    } else if (testing) {
      modelStatus.textContent = "Connected. Model reply received";
      reply.textContent = data.text;
    } else {
      modelStatus.textContent = model.value
        ? "Ready to test."
        : "Disconnected. Search only.";
    }
  }
  model.onchange = () => {
    if (model.value) {
      byId("model-mode").textContent = "Local";
      byId("model-info").hidden = false;
    } else searchOnly();
    sendModel(false);
  };
  byId("disconnect").onclick = () => {
    searchOnly();
    model.focus();
    sendModel(false);
  };
  testModel.onclick = () => sendModel(true);

  function resetSources() {
    preview.textContent = "Preview sources";
    confirm.onclick = null;
    byId("progress").removeAttribute("value");
    byId("progress").removeAttribute("max");
    for (const control of [confirm, files, cancel, byId("progress")])
      control.hidden = true;
    files.open = false;
    files.querySelector("ul").replaceChildren();
    files.querySelector("summary").textContent = "Review files";
    for (const id of ["revision", "summary", "skipped", "roots"])
      byId(id).replaceChildren();
  }

  function clear() {
    clearTimeout(expiry);
    active?.abort();
    active = null;
    busy(false);
    csrf = null;
    resetSources();
    modelRequest?.abort();
    modelRequest = null;
    version = 0;
    searchOnly();
    models.open = false;
    models.hidden = true;
    modelStatus.textContent = byId("local-model").value = "";
    for (const id of [
      "model-id",
      "model-endpoint",
      "model-limits",
      "model-prompt",
    ])
      byId(id).textContent = "";
    sources.hidden = true;
    code.value = query.value = "";
    results.replaceChildren();
    byId("find").hidden = byId("close").hidden = true;
    byId("pair").hidden = byId("mode").hidden = false;
    code.focus();
  }

  function busy(value, source = false) {
    preview.disabled = confirm.disabled = value;
    byId("connect").disabled = value;
    byId("search").hidden = value && !source;
    byId("search").disabled = source || query.disabled;
    byId("stop").hidden = !byId("search").hidden;
    query.readOnly = code.readOnly = value;
    for (const button of results.querySelectorAll("button"))
      button.disabled = value;
  }

  async function post(route, payload, receive, source = false) {
    if (active) return;

    const headers = { "Content-Type": "application/json" };
    if (csrf) headers["X-Workspace-CSRF"] = csrf;
    const closing = route === "close";
    if (closing) clear();
    const controller = (active = new AbortController());
    const deadline = setTimeout(() => controller.abort(), 10000);
    busy(true, source);
    status.textContent = "Working…";
    let data, response;
    try {
      response = await fetch("/workspace/" + route, {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
        signal: controller.signal,
        keepalive: closing,
      });
      data = await response.json();
      if (active !== controller) return;
      controller.signal.throwIfAborted();
    } catch {
      if (active !== controller) return;
      results.replaceChildren();
      active = null;
      busy(false);
      if (source) return incomplete();
      status.textContent = controller.signal.aborted
        ? "Request timed out. Try again."
        : "Could not reach the workspace. Check the local server.";
      return;
    } finally {
      clearTimeout(deadline);
    }
    active = null;
    busy(false);
    if (!response.ok) results.replaceChildren();
    if (response.status === 403) {
      status.textContent = csrf
        ? "Access expired or withdrawn. Restart the workspace to reconnect."
        : "Check the one-time code or restart the workspace.";
      clear();
    } else if (response.status === 409 && route === "batch") {
      sourceAction("progress");
    } else if (!response.ok && source) {
      incomplete();
    } else if (response.status === 409) {
      status.textContent =
        "This source changed. Preview sources again and retry.";
    } else if (response.status === 400)
      status.textContent = "Use plain keywords, up to 500 characters.";
    else if (!response.ok)
      status.textContent =
        "Workspace unavailable. Check the local server and try again.";
    else receive(data);
  }

  function end() {
    if (csrf) {
      active?.abort();
      active = null;
      post(
        "close",
        {},
        () =>
          (status.textContent =
            "Session closed. Restart the workspace to connect again."),
      );
    } else clear();
  }
  window.addEventListener("pagehide", end);
  byId("close").onclick = end;

  byId("pair").onsubmit = (event) => {
    event.preventDefault();
    const value = code.value.trim();
    code.value = "";
    post("session", { code: value }, (session) => {
      csrf = session.csrf;
      if (session.generator) showModel(session.generator);
      expiry = setTimeout(() => {
        clear();
        status.textContent =
          "Session expired. Restart the workspace to reconnect.";
      }, session.expiresIn * 1000);
      byId("find").hidden = byId("close").hidden = false;
      byId("pair").hidden = byId("mode").hidden = true;
      sources.hidden = !session.sources;
      byId("search").disabled = query.disabled = !sources.hidden;
      if (session.sources) {
        status.textContent = "Connected. Preview your sources before indexing.";
        byId("revision").textContent =
          "Review the files approved on this device. Only this session can search the index.";
        preview.focus();
        return;
      }
      status.textContent =
        "Connected. Search returns up to three matching excerpts.";
      query.focus();
    });
  };

  function element(name, text) {
    const el = document.createElement(name);
    el.textContent = text;
    return el;
  }

  const kind = (source) => (source.kind === "folder" ? "Folder" : "Git");

  function showFiles(state) {
    const roots = byId("roots");
    roots.replaceChildren();
    for (const root of state.roots) {
      const item = document.createElement("li");
      item.append(
        element("strong", root.name),
        element(
          "span",
          kind(root) +
            (root.kind === "folder" ? " · Refreshable" : " · Pinned"),
        ),
        element("code", root.version),
      );
      roots.append(item);
    }
    const names = new Map();
    const basename = (file) => file.path.split("/").at(-1);
    for (const file of state.files) {
      const name = basename(file);
      names.set(name, (names.get(name) ?? 0) + 1);
    }
    const items = state.files.map((file) => {
      const item = document.createElement("li");
      const label = state.roots[file.root].name + " / " + file.path;
      const button = element("button", "Withdraw");
      button.dataset.id = file.id;
      button.setAttribute("aria-label", "Withdraw " + label);
      button.onclick = () => interrupt("withdraw", { id: file.id });
      const duplicate = names.get(basename(file)) > 1 ? " · Same name" : "";
      item.append(
        element("span", label + " · " + file.bytes + " bytes" + duplicate),
        button,
      );
      return item;
    });
    files.querySelector("ul").replaceChildren(...items);
    files.hidden = !items.length;
    files.querySelector("summary").textContent =
      "Review files (" + items.length + ")";
  }

  function showProgress(state) {
    const {
      active: searchable,
      indexed,
      queued,
      failed,
      reused,
      bytes,
      skipped,
    } = state;
    byId("search").disabled = query.disabled = !searchable;
    const exclusions = Object.entries(skipped);
    const omitted = Object.values(skipped).reduce((n, v) => n + v, 0);
    byId("revision").textContent = searchable
      ? "Searchable revision · " + searchable
      : "No searchable revision yet.";
    const counts = [
      state.files.length + " eligible",
      bytes + " bytes",
      queued + " queued",
      indexed + " indexed",
      reused + " reused",
      omitted + " skipped",
      failed + " failed",
    ];
    byId("summary").replaceChildren(
      ...counts.map((count) => element("span", count)),
    );
    byId("skipped").textContent = exclusions
      .map(([reason, n]) => reason + " (" + n + ")")
      .join(" · ");
  }

  function incomplete() {
    confirm.hidden = cancel.hidden = byId("progress").hidden = true;
    preview.textContent = "Retry preview";
    status.textContent =
      "Index incomplete. Review the sources and retry the preview.";
    preview.focus();
  }

  function sourceAction(route, body = {}) {
    results.replaceChildren();
    const batching = route === "batch";
    if (route === "withdraw") query.value = "";
    confirm.hidden = true;
    confirm.onclick = null;
    cancel.hidden = !batching;
    if (batching) cancel.focus();
    post(
      route,
      body,
      (state) => {
        const { revision, active: searchable, queued, indexed, failed } = state;
        showProgress(state);
        if (!batching) showFiles(state);
        if (failed || route === "progress") return incomplete();
        const meter = byId("progress");
        meter.hidden = !batching || !queued;
        if (!meter.hidden) {
          meter.max = state.files.length;
          meter.value = indexed;
          sourceAction("batch", { revision });
          return;
        }
        cancel.hidden = true;
        preview.textContent = searchable
          ? "Refresh preview"
          : "Preview sources";
        if (route === "preview") {
          confirm.hidden = !state.files.length;
          confirm.onclick = () => sourceAction("batch", { revision });
          status.textContent = confirm.hidden
            ? "No eligible files. Check the approved sources and try again."
            : "Review these files, then index them for this session.";
        } else if (route === "withdraw") {
          status.textContent =
            "File withdrawn. Preview again to check your selection.";
        } else if (route === "cancel") {
          status.textContent = "Indexing cancelled. Preview again to retry.";
        } else {
          status.textContent = "Index ready. Search the approved files.";
          query.focus();
          return;
        }
        (confirm.hidden ? preview : confirm).focus();
      },
      true,
    );
  }

  function interrupt(route, body) {
    active?.abort();
    active = null;
    sourceAction(route, body);
  }
  preview.onclick = () => sourceAction("preview");
  cancel.onclick = () => interrupt("cancel");

  function details(article, trigger, row) {
    const panel = document.createElement("section");
    panel.id = "citation";
    const fields = document.createElement("dl");
    for (const [label, value] of [
      ["File", row.rootLabel ? row.rootLabel + " / " + row.path : row.path],
      ["Line", row.line],
      ["Bytes", row.start_byte + "–" + row.end_byte + " (end excluded)"],
      [row.kind === "folder" ? "Folder version" : "Commit", row.commit],
      ["SHA-256", row.source_sha256],
    ])
      fields.append(element("dt", label), element("dd", value));
    const dismiss = element("button", "Hide citation");
    dismiss.id = "dismiss";
    dismiss.onclick = () => {
      panel.remove();
      trigger.focus();
    };
    panel.append(
      element("h3", "Checked citation"),
      element("pre", row.text),
      fields,
      dismiss,
    );
    article.append(panel);
    status.textContent =
      row.kind === "folder"
        ? "Citation checked against the local file."
        : "Citation checked against the pinned file.";
    dismiss.focus();
  }

  function matches({ evidence }) {
    query.focus();
    status.textContent = evidence.length
      ? "Matching excerpts · Check the source before relying on a match."
      : "No matches. Try another keyword.";
    for (const row of evidence) {
      const article = document.createElement("article");
      const button = element("button", "Check citation");
      button.setAttribute("aria-label", "Check citation for line " + row.line);
      button.onclick = () => {
        byId("citation")?.remove();
        post("citation", { id: row.id }, (data) =>
          details(article, button, data),
        );
      };
      article.append(
        element(
          "h2",
          (row.kind ? row.rootLabel + " / " + kind(row) + " · " : "") +
            "Line " +
            row.line +
            " · " +
            row.commit.slice(0, 8),
        ),
        element("pre", row.text),
        button,
      );
      results.append(article);
    }
  }

  byId("find").onsubmit = (event) => {
    event.preventDefault();
    if (query.disabled) return;
    results.replaceChildren();
    post("search", { query: query.value }, matches);
  };
  byId("stop").onclick = () => {
    active.abort();
    active = null;
    busy(false);
    results.replaceChildren();
    status.textContent = "Stopped. Edit your search and try again.";
    query.focus();
  };
}
mount();
