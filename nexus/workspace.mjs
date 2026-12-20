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
    modelRequest,
    selectedModel;

  const chat = byId("chat");
  const fileChoice = byId("chat-file");
  const second = byId("chat-second");
  const question = byId("question");
  const prepare = byId("preview-turn");
  const ask = byId("ask");
  const stop = byId("stop-turn");
  const retry = byId("retry");
  const notice = byId("chat-status");
  const evidence = byId("chat-evidence");
  const usage = byId("chat-usage");
  let plan, chatRequest;

  function resetTurn() {
    chatRequest?.abort();
    chatRequest = null;
    plan = null;
    byId("turn").hidden = ask.hidden = stop.hidden = retry.hidden = true;
    byId("disclosure").open = false;
    prepare.hidden = prepare.disabled = false;
    question.readOnly = fileChoice.disabled = second.disabled = false;
    for (const item of [
      byId("turn-budget"),
      byId("turn-excerpts"),
      byId("turn-request"),
      byId("answer"),
      evidence,
      notice,
    ])
      item.replaceChildren();
  }

  function clearSecond() {
    second.length = 1;
    byId("other-source").hidden = true;
  }

  function resetChat() {
    clearSecond();
    resetTurn();
    chat.hidden = true;
    usage.replaceChildren();
    question.value = fileChoice.value = byId("chat-model").textContent = "";
  }

  function showChat() {
    if (!selectedModel || fileChoice.options.length === 1) return;
    chat.hidden = false;
    byId("chat-model").textContent =
      "Local · " + selectedModel + " · " + byId("model-endpoint").textContent;
  }

  function activeFiles(state) {
    if (models.hidden || !state.active) return;
    for (const file of state.files) {
      const option = element(
        "option",
        state.roots[file.root].name + " / " + file.path,
      );
      option.value = file.id;
      option.dataset.kind = state.roots[file.root].kind;
      fileChoice.append(option);
    }
    showChat();
  }

  function editTurn() {
    resetTurn();
    notice.textContent = "Preview again before asking.";
  }
  question.oninput = () => {
    if (plan || chatRequest) editTurn();
  };
  function changeFiles() {
    usage.replaceChildren();
    resetTurn();
  }
  second.onchange = changeFiles;
  fileChoice.onchange = () => {
    changeFiles();
    clearSecond();
    if (!fileChoice.value) return;
    const fromGit = fileChoice.selectedOptions[0].dataset.kind === "git";
    const otherKind = fromGit ? "folder" : "git";
    for (const option of Array.from(fileChoice.options)) {
      if (option.dataset.kind === otherKind)
        second.append(option.cloneNode(true));
    }
    byId("other-source").hidden = second.options.length === 1;
    byId("second-label").textContent = fromGit
      ? "Add a folder file (optional)"
      : "Add a Git file (optional)";
  };

  async function sendChat(route, body, receive) {
    const controller = (chatRequest = new AbortController());
    const deadline = setTimeout(() => controller.abort(), 22000);
    let response, data;
    try {
      response = await fetch("/workspace/chat/" + route, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Workspace-CSRF": csrf,
        },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      data = await response.json();
      controller.signal.throwIfAborted();
    } catch {
      response = null;
    } finally {
      clearTimeout(deadline);
    }
    if (chatRequest !== controller) return;
    chatRequest = null;
    if (response?.status === 403) {
      clear();
      status.textContent =
        "Access expired or withdrawn. Restart the workspace to reconnect.";
    } else if (!response?.ok) {
      resetTurn();
      if (response?.status === 400)
        notice.textContent = "Use a plain question without sensitive text.";
      else if (response?.status === 409) {
        active?.abort();
        active = null;
        busy(false);
        results.replaceChildren();
        status.textContent = notice.textContent =
          "Source or session changed. Check the file and preview again.";
      } else {
        notice.textContent =
          "Workspace unavailable. Check the server and retry.";
        retry.hidden = false;
      }
    } else receive(data);
  }

  function displayPlan(data) {
    plan = data;
    prepare.disabled = false;
    if (data.status !== "ready") {
      if (data.status === "empty")
        notice.textContent = second.value
          ? "Both files need matching evidence. Try terms from both or choose one file."
          : "No matching evidence. Try a different question or file.";
      else
        notice.textContent =
          "Over budget. Shorten your question or choose another file.";
      return;
    }
    byId("turn").hidden = ask.hidden = false;
    prepare.hidden = true;
    byId("turn-request").textContent = data.request;
    const { input, reserve, available, percent, omitted = [] } = data;
    byId("turn-heading").textContent =
      "This turn · " + (second.value ? "2 files" : "1 file");
    byId("turn-meter").value = percent;
    for (const row of data.evidence) {
      byId("turn-excerpts").append(
        element(
          "strong",
          kind(row) +
            " · " +
            row.rootLabel +
            " / " +
            row.path +
            " · Line " +
            row.line,
        ),
        element("p", row.text),
      );
    }
    const budget = byId("turn-budget");
    budget.append(element("strong", "Tokens · " + percent + "% allocated"));
    for (const [label, value] of [
      ["Input estimate", input],
      ["Reply reserve", reserve],
      ["Available", available],
    ]) {
      const metric = element("span", label);
      metric.prepend(element("b", value));
      budget.append(metric);
    }
    budget.append(
      element(
        "small",
        "Upper bound from bytes and message framing. Excerpts omitted · " +
          omitted.length +
          ".",
      ),
    );
    notice.textContent = "Ready to ask. Check the request before sending.";
    ask.focus();
  }
  chat.onsubmit = (event) => {
    event.preventDefault();
    resetTurn();
    prepare.disabled = true;
    notice.textContent = "Retrieving evidence and checking the budget…";
    sendChat(
      "preview",
      {
        version,
        question: question.value,
        files: [fileChoice.value, second.value].filter(Boolean),
      },
      displayPlan,
    );
  };
  retry.onclick = () => chat.requestSubmit();

  function inspectChat(button, id) {
    byId("chat-citation")?.remove();
    chatRequest?.abort();
    notice.textContent = "Checking citation…";
    sendChat("citation", { turn: plan.turn, id }, (row) => {
      details(evidence, button, row, true);
      notice.textContent = "Citation checked against the source.";
    });
  }

  function finishTurn(message) {
    question.readOnly = fileChoice.disabled = second.disabled = false;
    stop.hidden = true;
    prepare.hidden = false;
    notice.textContent = message;
  }

  function recordAttempt(text) {
    usage.append(
      element(
        "span",
        "Attempt " + (usage.childElementCount + 1) + " · " + text,
      ),
    );
  }

  function displayAnswer(data) {
    const { input, output, total } = data.usage;
    recordAttempt(
      total === null
        ? "Usage unknown"
        : input + " input · " + output + " output · " + total + " total",
    );
    const supported = data.status === "answered";
    if (supported) {
      byId("answer").textContent = data.answer;
      finishTurn("Answered. Check the cited evidence.");
    } else {
      finishTurn(
        data.status === "offline"
          ? "Search only. Local model unavailable. Retry to review a fresh request."
          : "No supported answer. Search only results follow.",
      );
      retry.hidden = false;
    }
    for (const row of plan.evidence) {
      if (supported && !data.citations.includes(row.id)) continue;
      if (!supported) evidence.append(element("pre", row.text));
      const button = element(
        "button",
        row.rootLabel + " / " + row.path + " · Line " + row.line,
      );
      button.type = "button";
      button.dataset.id = row.id;
      button.onclick = () => inspectChat(button, row.id);
      evidence.append(button);
    }
    question.focus();
  }
  ask.onclick = () => {
    ask.hidden = true;
    question.readOnly = fileChoice.disabled = second.disabled = true;
    stop.hidden = false;
    stop.focus();
    notice.textContent = "Generating a local answer…";
    sendChat("ask", { turn: plan.turn }, displayAnswer);
  };
  stop.onclick = () => {
    const { turn } = plan;
    resetTurn();
    recordAttempt("Stopped · Usage unknown");
    notice.textContent = "Stopping…";
    prepare.disabled = true;
    sendChat("stop", { turn }, () => {
      prepare.disabled = retry.hidden = false;
      notice.textContent = "Stopped. Retry to review a fresh request.";
      retry.focus();
    });
  };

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
    selectedModel = null;
    resetChat();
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
      selectedModel = model.value;
      showChat();
      modelStatus.textContent = model.value
        ? "Ready to test."
        : "Disconnected. Search only.";
    }
  }
  model.onchange = () => {
    if (model.value) {
      selectedModel = null;
      resetChat();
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
    fileChoice.length = 1;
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
      resetTurn();
      status.textContent = "Check your sources, then preview again and retry.";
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
    resetChat();
    fileChoice.length = 1;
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
        if (route !== "preview") activeFiles(state);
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

  function details(article, trigger, row, inChat = false) {
    const panel = document.createElement("section");
    panel.id = inChat ? "chat-citation" : "citation";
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
    dismiss.type = "button";
    dismiss.id = inChat ? "dismiss-chat" : "dismiss";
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
    if (!inChat)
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
      : "No matches. Try a different search.";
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
