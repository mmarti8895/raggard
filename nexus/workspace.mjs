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
    for (const id of ["revision", "summary", "skipped", "roots", "changes"])
      byId(id).replaceChildren();
  }

  let disposeRecords;
  function records(profile) {
    const get = (id) => byId("pg-" + id);
    const show = (id, visible) => (get(id).hidden = !visible);
    const output = get("output"),
      name = get("name"),
      notice = get("status"),
      error = get("error");
    const heading = document.querySelector("main h1");
    const text = heading.nextElementSibling;
    const original = [heading.textContent, text.textContent];
    let work,
      choice,
      columns,
      review,
      target,
      hits,
      returnTo,
      terminal = false;
    function reset() {
      output.replaceChildren();
      show("page", false);
      show("approve", false);
      show("back", false);
      review = hits = returnTo = null;
      error.textContent = "";
    }
    function erase() {
      work?.controller.abort();
      work = null;
      reset();
      get("work").disabled = false;
      for (const id of [
        "work",
        "cancel",
        "withdraw",
        "decision",
        "setup",
        "selection",
        "source",
        "find",
        "check",
      ])
        show(id, false);
      for (const id of ["name", "query"]) get(id).value = "";
      for (const id of [
        "tested",
        "scope",
        "version",
        "fields",
        "title",
        "schema",
        "table",
        "view",
        "limits",
        "confirm",
      ])
        get(id).replaceChildren();
      target = choice = columns = null;
      notice.textContent = "";
    }
    heading.textContent = "PostgreSQL source";
    text.textContent =
      "Search locally · No model · Browser session only · 15 minutes";
    status.textContent = "";
    byId("find").hidden = true;
    byId("pg").hidden = false;
    get("profile").textContent = profile.label;
    notice.textContent = "Choose a name and review the permitted fields.";
    get("add").focus();
    function expired() {
      erase();
      byId("pg").hidden = true;
      heading.textContent = original[0];
      text.textContent = original[1];
      get("profile").textContent = "";
    }
    function warn(message) {
      notice.textContent = "";
      error.textContent = message;
      error.focus();
    }
    function retired(confirmed) {
      terminal = true;
      erase();
      if (confirmed) {
        notice.textContent = "Access withdrawn. Close the session.";
        notice.focus();
      } else {
        warn("Withdrawal unconfirmed. Check status or close the session.");
        show("check", true);
        show("withdraw", true);
      }
    }
    function retry(op, code) {
      reset();
      if (terminal || op === "withdraw") return retired(false);
      if (op === "approve" && ["OFFLINE", "TIMEOUT"].includes(code)) {
        erase();
        show("check", true);
        show("withdraw", true);
        return warn(
          "Approval unconfirmed. Check status, withdraw and close before restarting.",
        );
      }
      const errors = {
        STALE: "Source changed. Check for changes or preview again.",
        DENIED:
          "Access denied. Review your permissions or start a new session.",
        INVALID: "Check the name and use plain keywords.",
        LIMIT: "Limit reached. Narrow your selection or start a new session.",
        TIMEOUT: "Time limit reached. Check cleanup before retrying.",
        OFFLINE: "Workspace offline. Check the local connection and retry.",
        BUSY: "Workspace busy. Wait for the operation to finish.",
        CANCELLED: "Operation cancelled. Review the source before retrying.",
        CLEANUP_UNCONFIRMED:
          "Cleanup unconfirmed. Close the session and check the reader.",
      };
      const correcting = op === "search" && code === "INVALID";
      if (target && !correcting) show("find", false);
      if (code === "DENIED") clearChoices();
      if (code === "CLEANUP_UNCONFIRMED") show("work", false);
      warn(
        errors[code] ??
          "Source unavailable. Check the local reader and try again.",
      );
      if (correcting) get("query").focus();
    }
    async function send(op, body, done) {
      const operationId = crypto.randomUUID().replaceAll("-", "");
      const controller = new AbortController();
      work?.controller.abort();
      const job = (work = { controller, operationId });
      const control = ["cancel", "withdraw", "status"].includes(op);
      const timeout = setTimeout(() => controller.abort(), 10000);
      show("cancel", !control);
      get("work").disabled = true;
      if (!control) get("cancel").focus();
      notice.textContent =
        {
          approve: "Verifying and indexing…",
          refresh: "Checking for changes…",
          preview: "Checking records…",
          search: "Searching records…",
        }[op] ?? "Checking access…";
      error.textContent = "";
      let data;
      try {
        const response = await fetch("/workspace/postgres/v1", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Workspace-CSRF": csrf,
          },
          body: JSON.stringify({
            op,
            ...(control ? {} : { operationId }),
            ...body,
          }),
          signal: controller.signal,
        });
        data = await response.json();
        controller.signal.throwIfAborted();
        if (!response.ok && !data.code) data = { code: "DENIED" };
      } catch {
        data = { code: controller.signal.aborted ? "TIMEOUT" : "OFFLINE" };
      } finally {
        clearTimeout(timeout);
      }
      if (work !== job) return;
      work = null;
      get("work").disabled = false;
      show("cancel", false);
      if (data.code) return retry(op, data.code);
      done(data);
      if (!get("decision").hidden) get("keep").focus();
    }
    get("add").onclick = () => {
      show("add", false);
      show("work", true);
      show("setup", true);
      show("withdraw", true);
      name.focus();
    };
    get("test").onclick = () => {
      reset();
      clearChoices();
      show("browse", false);
      get("tested").textContent = "";
      if (!name.value.trim()) {
        warn("Enter a source name.");
        name.focus();
        return;
      }
      send("test", {}, (data) => {
        notice.textContent = "Test passed for the synthetic reader.";
        get("tested").textContent = "Checked " + data.checkedAt;
        show("browse", true);
        get("browse").focus();
      });
    };
    name.oninput = () => {
      reset();
      notice.textContent = "Review this source before approval.";
    };
    function clearChoices() {
      show("selection", false);
      for (const key of ["schema", "table", "view", "limits", "fields"])
        get(key).replaceChildren();
      choice = columns = null;
    }
    function select(data) {
      if (!data.choices.length) {
        notice.textContent =
          "No permitted views. Check your profile permissions.";
        return;
      }
      choice = data.choices[0];
      show("selection", true);
      get("schema").textContent = choice.schema;
      get("table").textContent = choice.table + " (via approved view)";
      const view = element("select", "");
      view.setAttribute("aria-label", "Approved view");
      view.append(element("option", choice.label));
      get("view").replaceChildren(view);
      get("limits").textContent =
        "Preview reads up to " +
        data.limits.rows +
        " records and shows " +
        data.limits.pageRows +
        " at a time.";
      const fields = get("fields");
      fields.replaceChildren(element("legend", "Fields to include"));
      for (const { id, label } of choice.columns) {
        const control = element("input", "");
        control.type = "checkbox";
        control.id = "pg-" + id;
        control.disabled = control.checked = choice.projections.every((p) =>
          p.includes(id),
        );
        control.onchange = () => {
          reset();
          notice.textContent = "Fields changed. Preview again.";
        };
        const line = element("label", label);
        line.prepend(control);
        fields.append(line);
      }
      show("preview", data.actions.includes("preview"));
      notice.textContent = "Review the approved view and choose its fields.";
      view.focus();
    }
    get("browse").onclick = () => {
      reset();
      clearChoices();
      send("discover", {}, select);
    };
    function card(title, message) {
      const article = element("article", "");
      article.append(element("h3", title), element("p", message));
      output.append(article);
      return article;
    }
    function sample(data) {
      review = { ...review, ...data };
      const article = card(
        name.value + " · " + choice.label,
        "Observed " + review.observedAt + " · Session only",
      );
      if (data.sample.length) {
        const table = element("table", "");
        table.createCaption().textContent = "Sample records";
        const header = table.createTHead().insertRow();
        const keys = ["record", ...columns];
        for (const key of keys) header.append(element("th", key));
        const rows = table.createTBody();
        for (const row of data.sample) {
          const line = rows.insertRow();
          for (const key of keys) {
            const cell = line.insertCell();
            cell.dataset.label = key;
            cell.textContent = row[key];
          }
        }
        article.append(table);
      } else article.append(element("p", "No visible rows."));
      notice.textContent =
        (review.total === undefined
          ? "Sample reviewed"
          : review.total + " visible records") +
        " · Check the scope before indexing.";
      show("page", !!review.next);
      show("approve", review.actions.includes("approve"));
      get("approve").textContent = "Approve and index for this session";
      output.focus();
    }
    get("preview").onclick = () => {
      reset();
      columns = choice.columns.map((c) => c.id).filter((id) => get(id).checked);
      send(
        "preview",
        { name: name.value.trim(), view: choice.view, columns },
        sample,
      );
    };
    get("page").onclick = () =>
      send("page", { page: review.next, review: review.review }, sample);
    get("approve").onclick = () => {
      const approval = review.review;
      reset();
      send("approve", { review: approval }, (data) => {
        target = { source: data.source, snapshot: data.snapshot };
        show("setup", false);
        show("source", true);
        show("find", true);
        show("count", data.actions.includes("count"));
        get("title").textContent = name.value;
        get("scope").textContent =
          choice.label +
          " · " +
          columns.join(", ") +
          " · Checked " +
          data.observedAt;
        get("version").textContent = data.snapshot;
        notice.textContent =
          "Indexed for this session. Search checks the current view.";
        get("query").focus();
      });
    };
    function matches(data) {
      hits = data.hits;
      notice.textContent = hits.length
        ? "Matching fields · Open a citation to verify the source."
        : "No matching records. Try other keywords.";
      for (const hit of hits) {
        const article = card(hit.record + " · " + hit.field, hit.excerpt);
        const button = element(
          "button",
          "Inspect " + hit.field + " for " + hit.record,
        );
        article.append(button);
        button.onclick = () => {
          returnTo = button;
          send("cite", { ...target, citation: hit.citation }, (data) => {
            for (const item of output.children) item.hidden = true;
            const detail = card(
              name.value +
                " / " +
                data.view +
                " / " +
                data.record +
                " / " +
                data.field,
              data.excerpt,
            );
            detail.append(
              element(
                "p",
                "UTF-8 bytes " +
                  data.range[0] +
                  " to " +
                  data.range[1] +
                  " (end excluded) · Verified " +
                  data.observedAt,
              ),
            );
            show("back", true);
            notice.textContent = "Citation verified.";
            output.focus();
          });
        };
      }
      output.focus();
    }
    get("find").onsubmit = (e) => {
      e.preventDefault();
      reset();
      send("search", { ...target, query: get("query").value }, matches);
    };
    get("back").onclick = () => {
      output.lastElementChild.remove();
      for (const item of output.children) item.hidden = false;
      show("back", false);
      returnTo.focus();
    };
    get("count").onclick = () => {
      reset();
      send("count", target, (data) => {
        card(
          data.value + " visible records",
          "Complete view · " + data.observedAt,
        ).append(
          disclosure(
            "Calculation evidence",
            data.operation + " · " + data.snapshot + " · " + data.proof,
          ),
        );
        notice.textContent = "Count verified.";
        output.focus();
      });
    };
    get("refresh").onclick = () => {
      reset();
      show("find", false);
      send("refresh", target, (data) => {
        review = data;
        const c = data.changes;
        card(
          "Review changes",
          c
            ? c.added +
                " added · " +
                c.changed +
                " changed · " +
                c.missing +
                " no longer visible · " +
                c.unchanged +
                " unchanged"
            : "Totals require additional permission.",
        );
        notice.textContent =
          "Checked " + data.observedAt + ". Confirm to replace this snapshot.";
        get("approve").textContent = "Approve refresh";
        show("approve", true);
        output.focus();
      });
    };
    get("cancel").onclick = () => {
      const operationId = work.operationId;
      reset();
      send("cancel", { operationId }, () => retry("cancel", "CANCELLED"));
    };
    get("withdraw").onclick = () => {
      get("confirm").textContent =
        "Withdraw access to " + (name.value.trim() || profile.label) + "?";
      show("decision", true);
      get("keep").focus();
    };
    get("keep").onclick = () => {
      show("decision", false);
      get("withdraw").focus();
    };
    get("retire").onclick = () => {
      terminal = true;
      erase();
      send("withdraw", {}, () => retired(true));
    };
    get("check").onclick = () =>
      send("status", {}, (data) => retired(data.state === "withdrawn"));
    return expired;
  }
  function clear() {
    disposeRecords?.();
    disposeRecords = undefined;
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
      if (source)
        return incomplete(
          controller.signal.aborted
            ? "Request timed out."
            : "Workspace offline. Check the local server.",
        );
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
      review();
    } else if (!response.ok && source) {
      incomplete(response.status === 503 ? "Workspace busy." : "");
    } else if (response.status === 409) {
      if (!sources.hidden) {
        resetChat();
        return incomplete();
      }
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
      if (session.postgres) {
        disposeRecords = records(session.postgres);
        return;
      }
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

  function disclosure(title, value) {
    const item = document.createElement("details");
    item.append(element("summary", title), element("code", value));
    return item;
  }

  const labels = { added: "Added", changed: "Changed", unchanged: "Unchanged" };
  function showFiles(state, rows) {
    const roots = byId("roots");
    roots.replaceChildren();
    for (const root of state.roots) {
      const item = document.createElement("li");
      item.append(
        element("strong", root.name),
        element(
          "span",
          root.kind === "folder" ? "Folder snapshot" : "Pinned Git commit",
        ),
        disclosure("Revision details", root.version),
      );
      item.lastChild.append(
        element(
          "p",
          root.kind === "folder"
            ? "Refresh to check the folder again. Reselect browser imports after reconnecting."
            : "Start a fresh workspace to use a different commit.",
        ),
      );
      roots.append(item);
    }
    const names = new Map();
    const basename = (file) => file.path.split("/").at(-1);
    for (const file of state.files) {
      const name = basename(file);
      names.set(name, (names.get(name) ?? 0) + 1);
    }
    const items = state.files.map((file, i) => {
      const item = document.createElement("li");
      const label = state.roots[file.root].name + " / " + file.path;
      const button = element("button", "Withdraw");
      button.dataset.id = file.id;
      button.setAttribute("aria-label", "Withdraw " + label);
      button.setAttribute("aria-describedby", "withdraw-help");
      button.onclick = () => interrupt("withdraw", { id: file.id });
      const duplicate = names.get(basename(file)) > 1 ? " · Same name" : "";
      const info = document.createElement("div");
      const badge = element("strong", rows ? labels[rows[i]] : "Searchable");
      if (rows) badge.dataset.change = rows[i];
      info.append(
        badge,
        element(
          "span",
          " · " + label + " · " + file.bytes + " bytes" + duplicate,
        ),
        disclosure("File ID", file.id),
      );
      item.append(info, button);
      return item;
    });
    files.querySelector("ul").replaceChildren(...items);
    files.hidden = !items.length;
    files.querySelector("summary").textContent =
      "Review files (" + items.length + ")";
  }

  function showProgress(state, count) {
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
    if (count !== undefined) {
      const revision = byId("revision");
      revision.replaceChildren(element("strong", coverage(count)));
      if (searchable)
        revision.append(disclosure("Searchable revision", searchable));
    }
    const exclusions = Object.entries(skipped);
    const omitted = Object.values(skipped).reduce((n, v) => n + v, 0);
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

  const coverage = (count) =>
    count + (count === 1 ? " file" : " files") + " searchable now";
  function incomplete(reason = "") {
    resetSources();
    byId("search").disabled = query.disabled = true;
    preview.textContent = reason ? "Retry preview" : "Review again";
    status.textContent = [
      "Index incomplete.",
      reason,
      "Check the sources and preview again before indexing.",
    ]
      .filter(Boolean)
      .join(" ");
    preview.focus();
  }

  function review(expected) {
    post(
      "progress",
      { review: 1 },
      (data) => {
        const state = data?.state;
        const changes = data?.changes;
        const rows = changes?.rows;
        if (
          data?.review !== 1 ||
          !Array.isArray(rows) ||
          !Array.isArray(state?.files) ||
          rows.length !== state.files.length ||
          rows.length > 4096 ||
          Boolean(data.searchable) !== Boolean(state.active) ||
          rows.some(
            (row) => typeof row !== "string" || !Object.hasOwn(labels, row),
          ) ||
          data.searchable !==
            rows.filter((row) => row === "unchanged").length ||
          !Number.isSafeInteger(changes.removed) ||
          changes.removed < 0 ||
          changes.removed > 4096
        )
          return incomplete();

        if (!expected) {
          incomplete();
          showProgress(state, data.searchable);
          return;
        }
        if (
          state.revision !== expected.revision ||
          state.active !== expected.active ||
          state.failed ||
          state.indexed ||
          state.files.length !== expected.files.length ||
          expected.files.some((file, i) => file.id !== state.files[i]?.id)
        )
          return incomplete();
        showProgress(expected, data.searchable);
        showFiles(expected, rows);
        byId("changes").textContent =
          "Proposed · " +
          [
            ...Object.keys(labels).map(
              (key) => rows.filter((row) => row === key).length + " " + key,
            ),
            changes.removed + " removed",
          ].join(" · ");
        const count = rows.length;
        const available = coverage(data.searchable);
        if (!count) {
          cancel.hidden = true;
          status.textContent =
            "No eligible files. " +
            available +
            ". Check the approved sources and preview again.";
          preview.focus();
          return;
        }
        preview.textContent = "Refresh preview";
        confirm.textContent =
          "Index " +
          count +
          (count === 1 ? " reviewed file" : " reviewed files");
        confirm.hidden = false;
        confirm.onclick = () =>
          sourceAction("batch", { revision: state.revision });
        status.textContent =
          "Review these files before indexing. " + available + ".";
        confirm.focus();
      },
      true,
    );
  }

  function sourceAction(route, body = {}) {
    resetChat();
    fileChoice.length = 1;
    results.replaceChildren();
    const batching = route === "batch";
    if (route === "preview") resetSources();
    if (route === "withdraw") query.value = "";
    confirm.hidden = true;
    confirm.onclick = null;
    cancel.hidden = !batching && route !== "preview";
    cancel.textContent = batching ? "Cancel indexing" : "Cancel";
    if (!cancel.hidden) cancel.focus();
    post(
      route,
      body,
      (state) => {
        if (route === "preview") return review(state);
        const { revision, active: searchable, queued, indexed, failed } = state;
        if (failed) {
          incomplete();
          showProgress(state);
          return;
        }
        const meter = byId("progress");
        meter.hidden = !batching || !queued;
        if (!meter.hidden) {
          showProgress(state);
          meter.max = state.files.length;
          meter.value = indexed;
          sourceAction("batch", { revision });
          return;
        }
        cancel.hidden = true;
        preview.textContent = searchable
          ? "Refresh preview"
          : "Preview sources";
        byId("changes").replaceChildren();
        const count = state.files.length;
        showProgress(state, count);
        showFiles(state);
        activeFiles(state);
        if (route === "withdraw") {
          status.textContent =
            "File withdrawn. " +
            coverage(count) +
            ". Preview again to check your selection.";
          byId("sources-title").focus();
        } else if (route === "cancel") {
          status.textContent =
            "Indexing cancelled. " +
            coverage(count) +
            ". Preview again to retry.";
          preview.focus();
        } else {
          status.textContent =
            "Index ready. " + coverage(count) + ". Search the approved files.";
          query.focus();
        }
      },
      true,
    );
  }

  function interrupt(route, body) {
    active?.abort();
    active = null;
    sourceAction(route, body);
  }
  // On a narrow viewport, native focus can scroll a previously focused
  // search field before pointer-up, moving this button out from under the pointer.
  // Defer focus to the existing click handler, which focuses cancel/confirm.
  preview.onmousedown = (event) => {
    if (event.button === 0) event.preventDefault();
  };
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
