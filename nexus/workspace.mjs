export function mount() {
  const byId = (id) => document.getElementById(id);
  const results = byId("results");
  const code = byId("code");
  const query = byId("query");
  const status = byId("status");
  let csrf, expiry, active;

  function clear() {
    clearTimeout(expiry);
    active?.abort();
    active = null;
    busy(false);
    csrf = null;
    code.value = query.value = "";
    results.replaceChildren();
    byId("find").hidden = byId("close").hidden = true;
    byId("pair").hidden = byId("mode").hidden = false;
    code.focus();
  }

  function busy(value) {
    byId("connect").disabled = value;
    byId("search").hidden = value;
    byId("stop").hidden = !value;
    query.readOnly = code.readOnly = value;
    for (const button of results.querySelectorAll("button"))
      button.disabled = value;
  }

  async function post(route, payload, receive) {
    if (active) return;

    const headers = { "Content-Type": "application/json" };
    if (csrf) headers["X-Workspace-CSRF"] = csrf;
    const closing = route === "close";
    if (closing) clear();
    const controller = (active = new AbortController());
    const deadline = setTimeout(() => controller.abort(), 10000);
    busy(true);
    status.textContent = "Working…";
    try {
      const response = await fetch("/workspace/" + route, {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
        signal: controller.signal,
        keepalive: closing,
      });
      const data = await response.json();
      if (active !== controller) return;
      controller.signal.throwIfAborted();
      if (!response.ok) results.replaceChildren();
      if (response.status === 403) {
        status.textContent = csrf
          ? "Access expired or withdrawn. Restart the workspace to reconnect."
          : "Check the one-time code or restart the workspace.";
        clear();
      } else if (response.status === 400)
        status.textContent = "Use plain keywords, up to 500 characters.";
      else if (!response.ok)
        status.textContent =
          "Workspace unavailable. Check the local server and try again.";
      else receive(data);
    } catch {
      if (active !== controller) return;
      results.replaceChildren();
      status.textContent = controller.signal.aborted
        ? "Request timed out. Try again."
        : "Could not reach the workspace. Check the local server.";
    } finally {
      clearTimeout(deadline);
      if (active === controller) {
        active = null;
        busy(false);
      }
    }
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
      expiry = setTimeout(() => {
        clear();
        status.textContent =
          "Session expired. Restart the workspace to reconnect.";
      }, session.expiresIn * 1000);
      byId("find").hidden = byId("close").hidden = false;
      byId("pair").hidden = byId("mode").hidden = true;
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

  function details(article, trigger, row) {
    const panel = document.createElement("section");
    panel.id = "citation";
    const fields = document.createElement("dl");
    for (const [label, value] of [
      ["File", row.path],
      ["Line", row.line],
      ["Bytes", row.start_byte + "–" + row.end_byte + " (end excluded)"],
      ["Commit", row.commit],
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
    status.textContent = "Citation checked against the pinned file.";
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
        element("h2", "Line " + row.line + " · " + row.commit.slice(0, 8)),
        element("pre", row.text),
        button,
      );
      results.append(article);
    }
  }

  byId("find").onsubmit = (event) => {
    event.preventDefault();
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
