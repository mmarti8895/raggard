import { validate } from "./engine.mjs";

const sessions = new WeakMap();
const filters = (nodes) => nodes.filter((node) => node.type === "filter");

export function editor(graph) {
  if (sessions.has(graph)) return sessions.get(graph);
  let serial = 0;
  const state = {
    undo: [],
    redo: [],
    baseline: [],
    selection: "search",
    mark() {
      state.baseline = structuredClone(graph.nodes);
    },
    diff() {
      const changes = [];
      for (const node of graph.nodes) {
        const before = state.baseline.find((n) => n.id === node.id);
        if (!before) changes.push("Added " + node.label);
        else if (before.label !== node.label || before.limit !== node.limit)
          changes.push("Changed " + node.label);
      }
      for (const node of state.baseline)
        if (!graph.nodes.some((n) => n.id === node.id))
          changes.push("Removed " + node.label);
      return changes;
    },
    save() {
      state.undo.push(structuredClone(graph));
      if (state.undo.length > 50) state.undo.shift();
      state.redo.length = 0;
    },
    travel(direction) {
      state[direction === "undo" ? "redo" : "undo"].push(
        structuredClone(graph),
      );
      Object.assign(graph, state[direction].pop());
    },
    change(edit) {
      state.save();
      edit(graph.nodes);
      layout(graph.nodes);
      graph.edges = graph.nodes
        .slice(1)
        .map((node, i) => ({ from: graph.nodes[i].id, to: node.id }));
    },
    connect(from, to) {
      state.save();
      graph.edges = graph.edges.filter(
        (edge) => edge.from !== from && edge.to !== to,
      );
      graph.edges.push({ from, to });
      if (!validate(graph)) {
        const chain = [graph.nodes[0]];
        for (let i = 1; i < graph.nodes.length; i++) {
          const next = graph.edges.find(
            (edge) => edge.from === chain.at(-1).id,
          );
          chain.push(graph.nodes.find((n) => n.id === next.to));
        }
        graph.nodes = chain;
      }
    },
    insert(chain) {
      state.change((nodes) => {
        const additions = chain.map(({ label, limit }) => ({
          id: "filter" + ++serial,
          type: "filter",
          label,
          limit,
        }));
        nodes.splice(-1, 0, ...additions);
        state.selection = additions[0].id;
      });
    },
    repeat() {
      state.insert(filters(state.baseline));
    },
  };
  sessions.set(graph, state);
  return state;
}

function layout(nodes) {
  nodes.forEach((node, i) => {
    node.x = i * 252;
    node.y = 0;
  });
}

const symbols = {
  source: "M5 3h10l4 4v14H5z M14 3v6h5 M9 13h6 M9 17h5",
  search: "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M15 15l6 6",
  answer: "M4 4h16v13H9l-5 4z M8 9h8 M8 13h5",
  filter: "M3 5h18l-7 8v6l-4 2v-8z",
  undo: "M8 4L3 9l5 5 M3 9h11a6 6 0 0 1 0 12",
  redo: "M16 4l5 5-5 5 M21 9H10a6 6 0 0 0 0 12",
  layout: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  fit: "M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6",
};
const details = {
  source: "Text documents",
  search: "Lexical ranking",
  filter: "Excerpt filter",
  answer: "Extractive answer",
};
function icon(key) {
  return (
    '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="' +
    symbols[key] +
    '"/></svg>'
  );
}
function element(parent, tag, text, className = "") {
  const el = document.createElement(tag);
  el.className = className;
  el.textContent = text;
  parent.append(el);
  return el;
}
function action(parent, text, fn, key = "", title = text) {
  const btn = element(parent, "button", text);
  if (key) btn.insertAdjacentHTML("afterbegin", icon(key));
  btn.title = title;
  btn.setAttribute("aria-label", title);
  btn.onclick = fn;
  return btn;
}

export function mountStudio(root, graph, lastRun, onChange, onRun) {
  root.innerHTML = `<div class="studio">
    <div class="st-tools"><input type="search" placeholder="Find node" aria-label="Find node"></div>
    <div class="st-canvas" tabindex="0" aria-label="Workflow canvas. Drag background to pan. Use arrows on a node to move it.">
      <div class="st-world"><svg aria-hidden="true" width="1" height="1"></svg></div>
      <div class="st-zoom"></div>
      <svg class="st-map" aria-hidden="true"></svg>
    </div>
    <section class="st-config" aria-label="Node inspector"></section>
    <div class="st-status" role="status"></div>
  </div>`;
  const find = (selector) => root.querySelector(".studio " + selector);
  const tools = find(".st-tools"),
    search = find("input"),
    canvas = find(".st-canvas");
  const world = find(".st-world"),
    wires = find("svg"),
    map = find(".st-map");
  const config = find(".st-config"),
    status = find(".st-status"),
    zoom = find(".st-zoom");
  const state = editor(graph);
  const selected = () => graph.nodes.find((n) => n.id === state.selection);
  let x = 0,
    y = 0,
    k = 1,
    drag,
    markedEdges = state.edges;
  const cards = new Map();
  const history = (direction) => {
    if (state[direction].length) {
      state.travel(direction);
      refresh();
    }
  };
  const undo = action(
    tools,
    "",
    () => history("undo"),
    "undo",
    "Undo (Ctrl Z)",
  );
  const redo = action(
    tools,
    "",
    () => history("redo"),
    "redo",
    "Redo (Ctrl Shift Z)",
  );
  action(
    tools,
    "Layout",
    () => {
      state.save();
      layout(graph.nodes);
      refresh();
    },
    "layout",
  );
  const add = action(tools, "+ Filter", () => {
    state.insert([{ label: "Limit results", limit: 2 }]);
    refresh();
  });
  add.draggable = true;
  add.title = "Click or drag onto canvas to insert before Answer";
  const transferType = "application/x-nexus-step";
  add.ondragstart = (e) => e.dataTransfer.setData(transferType, "filter");
  canvas.ondragover = (e) => e.preventDefault();
  canvas.ondrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.getData(transferType) === "filter") add.click();
  };
  const start = action(tools, "Run", onRun);
  start.className = "primary";
  action(zoom, "−", () => scale(k / 1.2), "", "Zoom out");
  const percent = element(zoom, "span", "");
  action(zoom, "+", () => scale(k * 1.2), "", "Zoom in");
  action(zoom, "", () => fit(true), "fit", "Fit workflow");
  function bounds() {
    const xs = graph.nodes.map((n) => n.x),
      ys = graph.nodes.map((n) => n.y);
    const left = Math.min(...xs),
      top = Math.min(...ys);
    return {
      left,
      top,
      w: Math.max(...xs) - left + 192,
      h: Math.max(...ys) - top + 104,
    };
  }
  function fit(all = false) {
    const { left, top, w, h } = bounds();
    k = Math.max(
      0.08,
      Math.min(
        1.12,
        (canvas.clientWidth - 54) / w,
        (canvas.clientHeight - 80) / h,
      ),
    );
    if (!all && k < 0.76) {
      k = 0.9;
      center(selected());
      return;
    }
    x = (canvas.clientWidth - w * k) / 2 - left * k;
    y = (canvas.clientHeight - h * k) / 2 - top * k;
    paint();
  }
  function center(node) {
    x = canvas.clientWidth / 2 - (node.x + 96) * k;
    y = canvas.clientHeight / 2 - (node.y + 52) * k;
    paint();
  }
  function scale(
    next,
    cx = canvas.clientWidth / 2,
    cy = canvas.clientHeight / 2,
  ) {
    const factor = Math.min(2, Math.max(0.18, next)) / k;
    x = cx - (cx - x) * factor;
    y = cy - (cy - y) * factor;
    k *= factor;
    paint();
  }
  function paint() {
    world.style.transform = `translate(${x}px,${y}px) scale(${k})`;
    canvas.style.backgroundPosition = x + "px " + y + "px";
    percent.textContent = Math.round(k * 100) + "%";
    const { left, top, w, h } = bounds();
    map.setAttribute(
      "viewBox",
      [left - 30, top - 30, w + 60, h + 60].join(" "),
    );
    let blocks = "";
    for (const node of graph.nodes) {
      const card = cards.get(node.id);
      card.style.transform = `translate(${node.x}px,${node.y}px)`;
      card.setAttribute("aria-pressed", node === selected());
      blocks += `<rect x="${node.x}" y="${node.y}" width="192" height="104" rx="14" fill="${node === selected() ? "var(--accent)" : "var(--muted)"}"/>`;
    }
    map.innerHTML =
      blocks +
      `<rect x="${-x / k}" y="${-y / k}" width="${canvas.clientWidth / k}" height="${canvas.clientHeight / k}" stroke="var(--accent)" stroke-width="5" fill="none"/>`;
    wires.innerHTML = graph.edges
      .map(({ from, to }) => {
        const a = graph.nodes.find((n) => n.id === from),
          b = graph.nodes.find((n) => n.id === to);
        return `<path d="M${a.x + 192} ${a.y + 52} C${a.x + 234} ${a.y + 52},${b.x - 42} ${b.y + 52},${b.x} ${b.y + 52}" />`;
      })
      .join("");
  }
  function choose(node) {
    state.selection = node.id;
    paint();
    inspect();
  }
  function inspect() {
    const node = selected();
    config.replaceChildren();
    element(config, "h3", "Inspector");
    const form = element(config, "form", "");
    const field = (caption, value, type) => {
      const label = element(form, "label", caption);
      const input = element(label, "input", "");
      input.type = type;
      input.value = value;
      input.required = true;
      return input;
    };
    const name = field("Node name", node.label, "text");
    name.maxLength = 48;
    const limit = field(
      node.type === "source" ? "Document limit" : "Excerpt limit",
      node.limit,
      "number",
    );
    limit.min = 1;
    limit.max = 20;
    const apply = element(form, "button", "Apply changes");
    apply.type = "submit";
    name.oninput = () =>
      name.setCustomValidity(name.value.trim() ? "" : "Enter a node name");
    form.onsubmit = (e) => {
      e.preventDefault();
      state.save();
      node.label = name.value.trim();
      node.limit = Number(limit.value);
      refresh();
    };
    if (node.type !== "answer") {
      const label = element(config, "label", "Connect output to");
      const select = element(label, "select", "");
      const targets = graph.nodes.filter(
        (n) =>
          n !== node &&
          (node.type === "source"
            ? n.type === "search"
            : ["filter", "answer"].includes(n.type)),
      );
      for (const target of targets)
        element(select, "option", target.label).value = target.id;
      select.value =
        graph.edges.find((edge) => edge.from === node.id)?.to || "";
      select.onchange = () => {
        state.connect(node.id, select.value);
        refresh();
      };
    }
    if (node.type === "filter")
      action(config, "Remove filter", () => {
        state.change((nodes) => nodes.splice(nodes.indexOf(node), 1));
        refresh();
      });
    const step = lastRun?.steps.find((s) => s.id === node.id);
    element(config, "h3", "Last execution");
    if (step) {
      element(config, "p", step.label + " · " + step.ms.toFixed(2) + " ms");
      element(config, "p", "In · " + step.input);
      element(config, "p", "Out · " + step.output);
    } else
      element(config, "p", "Run this workflow to inspect inputs and outputs.");
    element(config, "h3", "Versions");
    action(config, "Save snapshot", () => {
      state.mark();
      state.edges = markedEdges = structuredClone(graph.edges);
      inspect();
    });
    if (state.baseline.length) {
      const delta = state.diff();
      if (JSON.stringify(markedEdges) !== JSON.stringify(graph.edges))
        delta.push("Connections changed");
      element(config, "p", delta.join(" · ") || "Matches snapshot");
      const count = filters(state.baseline).length;
      if (count)
        action(
          config,
          "Reuse " + count + " saved filter" + (count > 1 ? "s" : ""),
          () => {
            state.repeat();
            refresh();
          },
        ).disabled = graph.nodes.length + count > 12;
    }
  }
  function update() {
    undo.disabled = !state.undo.length;
    redo.disabled = !state.redo.length;
    const error = validate(graph);
    add.disabled = graph.nodes.length >= 12 || !!error;
    start.disabled = !!error;
    status.textContent =
      error ||
      "✓ Valid workflow  ·  " +
        graph.nodes.length +
        " nodes  ·  " +
        graph.edges.length +
        " connections";
    status.classList.toggle("st-error", !!error);
  }
  function refresh(changed = true) {
    if (changed) {
      lastRun = null;
      onChange(graph);
    }
    if (!selected()) state.selection = "search";
    search.value = "";
    cards.forEach((card) => card.remove());
    cards.clear();
    graph.nodes.forEach((node) => {
      const card = action(
        world,
        "",
        () => choose(node),
        "",
        node.label + " · " + details[node.type],
      );
      cards.set(node.id, card);
      card.onfocus = () => {
        if (card.matches(":focus-visible")) {
          choose(node);
          center(node);
        }
      };
      card.className = "st-card st-" + node.type;
      card.insertAdjacentHTML("beforeend", icon(node.type));
      element(card, "strong", node.label);
      element(card, "small", details[node.type]);
      const step = lastRun?.steps.find((s) => s.id === node.id);
      element(
        card,
        "span",
        step ? "✓ " + step.ms.toFixed(2) + " ms" : "Limit " + node.limit,
      );
      card.onkeydown = (e) => {
        if (!e.key.startsWith("Arrow")) return;
        e.preventDefault();
        state.save();
        node.x += { ArrowRight: 12, ArrowLeft: -12 }[e.key] || 0;
        node.y += { ArrowDown: 12, ArrowUp: -12 }[e.key] || 0;
        choose(node);
        update();
        onChange(graph);
      };
    });
    update();
    fit();
    inspect();
  }
  search.oninput = () => {
    const term = search.value.toLowerCase().trim();
    const matches = graph.nodes.filter((n) =>
      (n.label + " " + n.type).toLowerCase().includes(term),
    );
    for (const node of graph.nodes)
      cards.get(node.id).classList.toggle("st-faded", !matches.includes(node));
    if (!term) {
      update();
      fit();
      return;
    }
    status.textContent = matches.length + " matching nodes";
    if (matches.length) {
      const first = matches[0];
      choose(first);
      k = 1;
      center(first);
    }
  };
  canvas.onwheel = (e) => {
    e.preventDefault();
    const box = canvas.getBoundingClientRect();
    scale(
      k * (e.deltaY > 0 ? 0.9 : 1.1),
      e.clientX - box.left,
      e.clientY - box.top,
    );
  };
  canvas.onpointerdown = (e) => {
    if (e.button !== 0 || e.target.closest(".st-zoom") || drag) return;
    const node = graph.nodes.find((n) => cards.get(n.id).contains(e.target));
    const handle = cards.get(node?.id) || canvas;
    handle.setPointerCapture(e.pointerId);
    drag = {
      id: e.pointerId,
      node,
      x: node?.x ?? x,
      y: node?.y ?? y,
      cx: e.clientX,
      cy: e.clientY,
    };
  };
  canvas.onpointermove = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const dx = e.clientX - drag.cx,
      dy = e.clientY - drag.cy;
    if (!drag.moving && Math.hypot(dx, dy) < 4) return;
    if (drag.node) {
      if (!drag.moving) state.save();
      drag.node.x = Math.round(drag.x + dx / k);
      drag.node.y = Math.round(drag.y + dy / k);
    } else {
      x = drag.x + dx;
      y = drag.y + dy;
    }
    drag.moving = true;
    paint();
  };
  canvas.onlostpointercapture = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    if (drag.moving && drag.node) {
      choose(drag.node);
      update();
      onChange(graph);
    }
    drag = null;
  };
  find(".st-tools").parentElement.onkeydown = (e) => {
    if (e.target.matches("input,select")) return;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
      e.preventDefault();
      history(e.shiftKey ? "redo" : "undo");
    }
  };
  refresh(false);
  const observer = new ResizeObserver(() => fit());
  observer.observe(canvas);
  return () => observer.disconnect();
}
