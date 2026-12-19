import test from "node:test";
import assert from "node:assert/strict";
import { JSDOM } from "jsdom";
import { readFileSync } from "node:fs";

const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const $ = (s) => document.querySelector(s);
const click = (s) => $(s).click();
const act = (a) => click('[data-action="' + a + '"]');
function input(selector, value) {
  const field = $(selector);
  field.value = value;
  field.dispatchEvent(new window.Event("input", { bubbles: true }));
}
function key(el, key, extra = {}) {
  el.dispatchEvent(
    new window.KeyboardEvent("keydown", {
      bubbles: true,
      cancelable: true,
      key,
      ...extra,
    }),
  );
}
let small = false,
  client;
async function setup(denied = false) {
  const { window } = new JSDOM(html, { url: "http://127.0.0.1:8766/" });
  Object.assign(globalThis, {
    window,
    document: window.document,
    location: window.location,
    localStorage: window.localStorage,
    matchMedia: () => ({
      get matches() {
        return small;
      },
    }),
    ResizeObserver: class {
      constructor(fn) {
        this.fn = fn;
      }
      observe() {
        this.fn();
      }
      disconnect() {}
    },
  });
  if (denied)
    for (const m of ["getItem", "setItem"])
      window.Storage.prototype[m] = () => {
        throw Error("denied");
      };
  else if (!client) localStorage.setItem("nexus.layout", '{"dark":true}');
  const proto = window.HTMLDialogElement.prototype;
  proto.showModal = function () {
    this.open = true;
  };
  proto.close = function () {
    this.open = false;
  };
  window.HTMLElement.prototype.setPointerCapture = function (id) {
    this.pointer = id;
  };
  window.HTMLElement.prototype.hasPointerCapture = function (id) {
    return this.pointer === id;
  };
  if (client) client.mountWorkspace();
  else client = await import("../app.mjs");
  page("ask");
}
function page(view) {
  window.history.replaceState(null, "", "#" + view);
  window.dispatchEvent(new window.Event("hashchange"));
}
test("local documents, selection, commands, navigation and storage", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  assert.ok(document.body.classList.contains("nx-dark"));
  act("dark");
  act("rail");
  act("rail");
  act("sources");
  act("sources");
  small = true;
  act("rail");
  key(document, "Escape");
  act("sources");
  key(document, "Escape");
  small = false;
  act("bottom");
  assert.match($("#diagnostics").textContent, /disconnected/);
  act("help");
  assert.match($("#modal").textContent, /backtick/i);
  act("close");
  const grip = $("#resize");
  grip.onpointerdown({ pointerId: 3 });
  globalThis.innerWidth = 1200;
  grip.onpointermove({ pointerId: 3, clientX: 900 });
  key(grip, "ArrowLeft");
  key(grip, "ArrowRight");
  assert.equal(grip.getAttribute("aria-valuenow"), "300");
  act("add");
  act("save");
  assert.match($("#feedback").textContent, /name/);
  const file = $("#file");
  const load = async (f) => {
    Object.defineProperty(file, "files", { value: [f], configurable: true });
    await file.onchange();
  };
  await load(null);
  await load({ name: "file.pdf" });
  assert.match($("#feedback").textContent, /Cannot read/);
  await load({
    name: "a.txt",
    arrayBuffer() {
      throw new DOMException("denied", "NotAllowedError");
    },
  });
  assert.match($("#feedback").textContent, /Permission/);
  await load({
    name: "a.txt",
    arrayBuffer: () => new TextEncoder().encode("Blue harbor."),
  });
  input("#name", "Getting started.md");
  act("save");
  assert.match($("#feedback").textContent, /unique/);
  input("#name", "a.txt");
  input("#body", "a. ".repeat(1001));
  act("save");
  assert.match($("#feedback").textContent, /1,000/);
  input("#body", "Blue harbor.");
  act("save");
  act("doc:3");
  assert.match($("#modal").textContent, /Blue harbor/);
  act("close");
  click('[data-doc="2"]');
  click('[data-doc="2"]');
  assert.equal($("[data-action=all]").textContent, "Deselect all");
  act("all");
  click(".nx-send");
  assert.match($("#askError").textContent, /Select/);
  click('[data-doc="3"]');
  input("#question", "harbor");
  key($("#question"), "Enter");
  assert.equal($(".nx-answer p").textContent, "Blue harbor.");
  act("cite:0");
  act("close");
  act("pipeline");
  act("close");
  act("new");
  act("prompt:0");
  assert.match($(".nx-answer").textContent, /No matching/);
  act("recent:1");
  act("knowledge");
  page("knowledge");
  assert.equal($("[name=run]").value, "1");
  click(".skip");
  assert.equal(document.activeElement, $("#main"));
  page("ask");
  act("runs");
  page("runs");
  click('[href="#ask"]');
  page("ask");
  act("all");
  act("new");
  act("prompt:0");
  act("palette");
  input("#query", "abcdzz");
  assert.match($("#results").textContent, /No matches/);
  input("#query", "a.txt");
  key($("#query"), "Enter");
  act("remove:3");
  assert.equal(document.querySelectorAll("[data-doc]").length, 3);
  for (let i = 0; i < 3; i++) {
    act("doc:0");
    act("remove:0");
  }
  assert.match($(".nx-docs").textContent, /Add a document/);
  assert.ok($('[data-action="all"]').hidden);
  key(document, "k", { ctrlKey: true });
  assert.ok($("#modal").open);
  act("close");
  t.mock.timers.tick(5000);
  assert.equal($("#notice").textContent, "");
  await setup(true);
  act("dark");
  assert.match($("#notice").textContent, /denied/);
});
test("compose by keyboard and pointer, review a real run and validate before reuse", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  page("studio");
  assert.match($(".st-config").textContent, /Run this workflow/);
  page("ask");
  act("prompt:0");
  page("studio");
  assert.match($(".st-config").textContent, /Out ·/);
  const title = (name) => click('[title="' + name + '"]');
  const control = (text) =>
    Array.from(document.querySelectorAll(".studio button"))
      .find((b) => b.textContent === text)
      .click();
  const canvas = $(".st-canvas");
  click(".st-source");
  assert.match($(".st-config").textContent, /Document limit/);
  const card = $(".st-search");
  card.matches = () => true;
  card.focus();
  card.click();
  key(card, "ArrowRight");
  key(card, "ArrowDown");
  key(card, "Enter");
  assert.equal(card.getAttribute("aria-pressed"), "true");
  canvas.onpointerdown({ button: 2 });
  canvas.onpointermove({ pointerId: 3 });
  canvas.onlostpointercapture({ pointerId: 3 });
  for (const target of [card, canvas]) {
    const start = { target, button: 0, pointerId: 1, clientX: 40, clientY: 60 };
    canvas.onpointerdown(start);
    canvas.onpointermove(start);
    canvas.onpointermove({ ...start, clientX: 80 });
    canvas.onlostpointercapture(start);
  }
  canvas.onwheel({ preventDefault() {}, deltaY: 2, clientX: 250, clientY: 30 });
  canvas.onwheel({
    preventDefault() {},
    deltaY: -2,
    clientX: 250,
    clientY: 30,
  });
  title("Zoom in");
  title("Zoom out");
  title("Fit workflow");
  input(".st-tools input", "search");
  input(".st-tools input", "");
  input(".st-config input", "  ");
  assert.equal($(".st-config input").checkValidity(), false);
  input(".st-config input", "Lookup");
  control("Apply changes");
  assert.equal($(".st-search strong").textContent, "Lookup");
  control("Layout");
  control("+ Filter");
  control("Save snapshot");
  control("Reuse 1 saved filter");
  const select = $(".st-config select");
  select.value = "filter1";
  select.onchange();
  assert.ok($(".st-tools .primary").disabled);
  click(".st-search");
  assert.equal($(".st-config select").value, "");
  title("Undo (Ctrl Z)");
  title("Redo (Ctrl Shift Z)");
  key(canvas, "z", { ctrlKey: true });
  key(canvas, "z", { ctrlKey: true, shiftKey: true });
  key(canvas, "z", { metaKey: true });
  assert.ok(!$(".st-tools .primary").disabled);
  control("Save snapshot");
  assert.match($(".st-config").textContent, /Reuse 2 saved filters/);
  click(".st-filter");
  control("Remove filter");
  const transfer = new Map();
  const drag = {
    dataTransfer: {
      setData: (k, v) => transfer.set(k, v),
      getData: (k) => transfer.get(k),
    },
    preventDefault() {},
  };
  canvas.ondrop(drag);
  assert.equal(document.querySelectorAll(".st-filter").length, 1);
  $(".st-tools [draggable]").ondragstart(drag);
  canvas.ondragover(drag);
  canvas.ondrop(drag);
  assert.equal(document.querySelectorAll(".st-filter").length, 2);
  control("Run");
  page("ask");
  assert.ok($("#question"));
});

test("the workspace explains exact matches and misses", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  input("#question", '"Context Studio"');
  click(".nx-send");
  assert.match($(".nx-answer small").textContent, /exact phrase/i);
  assert.match($(".nx-answer p").textContent, /Context Studio/);
  input("#question", "context_studio");
  click(".nx-send");
  assert.match($(".nx-answer small").textContent, /exact identifier/i);
  assert.match($(".nx-answer p").textContent, /No matching/);
});
