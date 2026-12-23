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
  const preview = $("#modal details");
  assert.ok(preview, "Missing stdio help");
  assert.match(preview.textContent, /Hermes/);
  assert.match(preview.textContent, /context_query/);
  assert.match(preview.textContent, /imports.*no agent access/i);
  assert.match(preview.textContent, /pinned.*keyword|keyword.*pinned/i);
  assert.match(preview.textContent, /model destination/i);
  assert.match(preview.textContent, /remove.*registration/i);
  assert.match(preview.textContent, /2025-06-18/);
  assert.match(preview.textContent, /\.keywords/);
  assert.deepEqual(
    [...preview.querySelectorAll("code")].map((path) => path.textContent),
    [
      "C:\\Program Files\\nodejs\\node.exe",
      "C:\\Raggard lab\\nexus\\stdio.mjs",
      "C:\\Orchid lab\\agent catalog.json",
      "/usr/bin/node",
      "/srv/Raggard lab/nexus/stdio.mjs",
      "/srv/Orchid lab/agent catalog.json",
    ],
  );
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

const sample = "  avdmanager create avd Pixel7\n" + "line\n".repeat(599);
function paste(name, text) {
  act("add");
  input("#name", name);
  input("#body", text);
  act("save");
}
test("admission and individual and bulk reselection use enabled passages", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("all");
  paste("archive.md", sample);
  click('[data-doc="3"]');
  paste("readme.md", sample);
  assert.equal($("#modal").open, false);
  click('[data-doc="3"]');
  assert.equal($('[data-doc="3"]').checked, false);
  assert.match($("#notice").textContent, /1,000 passages/);
  act("all");
  assert.equal(document.querySelectorAll("[data-doc]:checked").length, 1);
  assert.ok($('[data-doc="4"]').checked);
  click('[data-doc="4"]');
  click('[data-doc="3"]');
  assert.ok($('[data-doc="3"]').checked);
});
test("save preserves indentation and preview counts only content code points", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("all");
  const original = "\n  A\t🌱\u0085\u00a0 \n";
  paste("code.md", original);
  act("doc:3");
  assert.equal($("#modal pre").textContent, original);
  act("close");
  act("add");
  input("#body", original);
  assert.equal($("#contentCount").textContent, "2 non-space characters");
});
test("finishing a file read cannot replace a newer draft", async () => {
  await setup();
  act("add");
  const file = $("#file");
  Object.defineProperty(file, "files", {
    value: [
      {
        name: "older.md",
        arrayBuffer: async () => new TextEncoder().encode("old"),
      },
    ],
  });
  const pending = file.onchange();
  assert.ok($("#body").readOnly && $("#name").readOnly);
  act("close");
  act("add");
  input("#body", "new");
  await pending;
  assert.equal($("#body").value, "new");
  assert.equal($("#name").value, "");
});
test("overflow retains the draft and names the required recovery", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("all");
  const big = "x\n".repeat(1001);
  paste("big.md", big);
  assert.match($("#feedback").textContent, /1,000 passages.*shorten/i);
  assert.equal($("#body").value, big);
  assert.equal($("#name").value, "big.md");
  input("#body", "x".repeat(100001));
  assert.match($("#feedback").textContent, /100,000/);
  input("#body", "x\n".repeat(1000));
  assert.equal($("#capacity").value, 1000);
  act("save");
  assert.equal($("#modal").open, false);
});
test("disabled files count toward total tab storage", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("all");
  paste("large.md", "x".repeat(60000));
  click('[data-doc="3"]');
  paste("also.md", "x".repeat(40000));
  assert.match($("#feedback").textContent, /100,000.*remove/i);
  act("close");
  for (let i = 0; i < 16; i++) paste(String(i), "a");
  paste("21", "a");
  assert.match($("#feedback").textContent, /20.*remove/i);
});
test("an unedited file retains its CRLF and a manual edit replaces the original", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  for (const edited of [false, true]) {
    act("add");
    const file = $("#file"),
      original = "\uFEFF  line\r\n  next\r\n";
    Object.defineProperty(file, "files", {
      value: [
        {
          name: String(edited) + ".md",
          arrayBuffer: async () => new TextEncoder().encode(original),
        },
      ],
    });
    await file.onchange();
    if (edited) input("#body", "  edited");
    act("save");
    act(edited ? "doc:4" : "doc:3");
    assert.equal($("#modal pre").textContent, edited ? "  edited" : original);
    act("close");
  }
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

test("exclude private paths before reading, redact permitted documents and hide invalid inputs", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("add");
  const f = $("#file");
  let reads = 0;
  async function load(name, text) {
    const file = {
      name,
      arrayBuffer: () => {
        reads++;
        return new TextEncoder().encode(text);
      },
    };
    Object.defineProperty(f, "files", { value: [file], configurable: true });
    await f.onchange();
  }
  await load(".env.local.md", "blocked");
  assert.equal(reads, 0);
  assert.match($("#feedback").textContent, /excluded/i);
  await load("bad.md", "cannot\0inspect");
  assert.match($("#feedback").textContent, /inspect/i);
  await load(
    "report.md",
    "Oriole token=example-mock-credential\nteam@example.test",
  );
  assert.equal($("#body").value, "Oriole [credential]\n[email]");
  act("save");
  input("#question", "Oriole");
  click(".nx-send");
  act("cite:0");
  assert.match($("#modal pre").textContent, /\[credential\]/);
  assert.doesNotMatch(
    document.body.innerHTML,
    /example-mock-credential|team@example/,
  );
  act("close");
  act("add");
  input("#name", "node_modules/test.md");
  input("#body", "private");
  act("save");
  assert.match($("#feedback").textContent, /excluded/i);
});

test("withdrawal purges old answers and hidden source views but ordinary deselection does not", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("add");
  input("#name", "Archive");
  input("#body", "Oriole roadmap.");
  act("save");
  input("#question", "Oriole");
  click(".nx-send");
  click('[data-doc="3"]');
  assert.match($(".nx-answer").textContent, /Oriole/);
  act("doc:3");
  act("remove:3");
  assert.doesNotMatch(document.body.innerHTML, /Oriole|Archive/);
  page("runs");
  assert.match($("#main").textContent, /No runs yet/);
  page("ask");
  act("prompt:0");
  assert.ok($(".nx-answer p"));
});

test("locked defaults and stricter controls invalidate past evidence", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("privacy");
  for (const rule of ["keys", "tokens", "device"]) {
    const control = $("#" + rule);
    assert.ok(control.checked && control.disabled);
    control.checked = false;
  }
  click("#personal");
  click("#generated");
  act("applyPrivacy");
  act("add");
  input("#name", "dist/test.md");
  input("#body", "Oriole team@example.test");
  act("save");
  input("#question", "Oriole");
  click(".nx-send");
  assert.match($(".nx-answer").textContent, /team@example/);
  act("privacy");
  click("#generated");
  click("#personal");
  assert.match($("#impact").textContent, /1 excluded/);
  assert.doesNotMatch(
    $("#impact").textContent,
    /Oriole|team@example|dist\/test/,
  );
  act("applyPrivacy");
  assert.doesNotMatch(
    document.body.innerHTML,
    /Oriole|team@example|dist\/test/,
  );
  act("privacy");
  assert.match($("#modal").textContent, /Revision 3/);
});

test("pending file reads never repopulate a dismissed or replaced dialog", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  for (const replace of [false, true]) {
    act("add");
    const f = $("#file");
    const pending = Promise.withResolvers();
    Object.defineProperty(f, "files", {
      value: [{ name: "late.md", arrayBuffer: () => pending.promise }],
    });
    const read = f.onchange();
    act("close");
    if (replace) act("add");
    pending.resolve(new TextEncoder().encode("Oriole"));
    await read;
    assert.equal($("#body").value, "");
    if (replace) act("close");
  }
});

test("source masking survives workspace relaxation and a new import after exclusion", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("add");
  input("#name", "Oriole");
  input("#body", "desk@example.test");
  act("save");
  act("doc:3");
  assert.equal($("#modal pre").textContent, "desk@example.test");
  small = true;
  act("mask:3");
  assert.equal(document.activeElement, $("#main"));
  small = false;
  act("doc:3");
  assert.equal($("#modal pre").textContent, "[email]");
  assert.ok(!$('[data-action="mask:3"]'));
  act("close");
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("doc:3");
  assert.equal($("#modal pre").textContent, "[email]");
});

test("offline turn coverage stays current without promising model capacity", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  assert.match($("#turn summary").textContent, /3 of 3/);
  assert.match($("#turn").textContent, /Unknown.*No model/i);
  act("all");
  assert.match($("#turn").textContent, /0 of 3.*0 passages/);
  paste("manual.md", "A harbour.\nBlue moon.");
  assert.match($("#turn").textContent, /1 of 4.*2 passages/);
  input("#question", "harbour");
  assert.match($("#turn").textContent, /7 characters/);
  click(".nx-send");
  assert.match($(".nx-answer").textContent, /harbour/);
  assert.match($("#turn").textContent, /0 characters/);
  for (let i = 0; i < 4; i++) {
    act("doc:0");
    act("remove:0");
  }
  assert.match($("#turn").textContent, /0 of 0.*0 passages/);
});
test("a smaller pipeline limit distinguishes selected sources from searched ones", async () => {
  await setup();
  page("studio");
  click(".st-source");
  input(".st-config input[type=number]", "1");
  click(".st-config form button");
  page("ask");
  assert.match($("#turn summary").textContent, /3 of 3 selected.*searching 1/i);
});
test("paste preview masks recognized data before saving", async () => {
  await setup();
  act("add");
  const body = $("#body");
  body.value = "DEMO_API_KEY=synthetic-fixture\nadmin@example.test";
  body.dispatchEvent(
    new window.InputEvent("input", { inputType: "insertFromPaste" }),
  );
  assert.equal(body.value, "[credential]\n[email]");
  input("#name", ".env.md");
  input("#body", "DEMO_API_KEY=synthetic-fixture");
  input("#name", "manual.md");
  assert.equal(body.value, "[credential]");
  input("#body", "password=synthetic");
  body.dispatchEvent(new window.Event("change"));
  assert.equal(body.value, "[credential]");
});
test("tightening fails closed when a masked projection would exceed limits", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("add");
  input("#name", "Large source");
  input("#body", "a@b.co ".repeat(13000));
  act("save");
  act("privacy");
  click("#personal");
  assert.match($("#impact").textContent, /1 failed/);
  act("applyPrivacy");
  assert.match($("#notice").textContent, /Inspection failed/);
  assert.equal(document.querySelectorAll("[data-doc]").length, 3);
});

function openFolder() {
  Object.defineProperty(window.HTMLInputElement.prototype, "webkitdirectory", {
    value: false,
    configurable: true,
  });
  act("add");
  assert.ok($('[data-action="folder"]'), "Folder choice");
  act("folder");
  input("#folderName", "Field notes");
  click("#curated");
}
const original = [
  ["south/README.md", "\ufeffCafé 🍐.\r\n  Orchid opens.\r\n  Orchid opens."],
  ["north/README.md", "North only."],
  ["south/guide.txt", "Spare note."],
  ["secret.md", "blocked"],
];
function choose(list = original) {
  const picker = $("#directory");
  const files = list.map(([path, text]) =>
    Object.assign(new window.File([text], path.split("/").at(-1)), {
      webkitRelativePath: "Lab/" + path,
    }),
  );
  Object.defineProperty(picker, "files", { value: files, configurable: true });
  return picker.onchange();
}
test("folder review requires acknowledgement, valid naming and full hierarchy before confirmation", async () => {
  await setup();
  act("add");
  assert.match($("#modal").textContent, /folder selection unavailable/i);
  openFolder();
  assert.equal(document.activeElement.id, "folderName");
  click("#curated");
  assert.ok($("#directory").disabled);
  click("#curated");
  await choose([]);
  assert.match($("#modal").textContent, /No files/);
  await choose([[".git/x", "bad"]]);
  assert.match($("#modal").textContent, /repository controls/);
  await choose([["a.txt", " "]]);
  assert.match($("#modal").textContent, /No eligible/);
  await choose();
  assert.match($("#modal").textContent, /70 bytes/);
  assert.match($("#modal").textContent, /north\/README.md/);
  assert.doesNotMatch($("#modal").textContent, /secret.md/);
  assert.equal($(".nx-docs").children.length, 3);
  click("#again");
  assert.equal(document.activeElement.id, "directory");
  await choose();
  input("#folderName", "");
  assert.equal($("#approve"), null);
  assert.ok($("#directory").disabled);
});
test("late reads and denied reads never disclose a draft", async (t) => {
  await setup();
  openFolder();
  const reader = window.FileReader.prototype;
  const m = t.mock.method(reader, "readAsArrayBuffer", function () {
    this.onerror();
  });
  await choose();
  assert.match($("#modal").textContent, /Cannot verify/);
  m.mock.mockImplementation(function () {});
  const pending = choose();
  act("close");
  await pending;
  assert.equal($("#approve"), null);
});
test("folder inspection aborts on timeout, supersession and navigation", async (t) => {
  await setup();
  openFolder();
  $("#directory").dispatchEvent(new window.Event("cancel", { bubbles: true }));
  assert.match($("#scanStatus").textContent, /dismissed/);
  click("#curated");
  await choose();
  assert.match($("#problem").textContent, /export/);
  click("#curated");
  const held = Promise.withResolvers();
  const read = t.mock.method(
    window.FileReader.prototype,
    "readAsArrayBuffer",
    function () {
      held.resolve();
    },
  );
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const pending = choose();
  await held.promise;
  t.mock.timers.tick(8000);
  await pending;
  assert.match($("#problem").textContent, /timed out/);
  assert.equal($("#directory").disabled, false);
  page("ask");
  assert.ok(!$("#modal").open);
  openFolder();
  let time = 0;
  t.mock.method(performance, "now", () => time++ * 9000);
  await choose();
  assert.match($("#problem").textContent, /timed out/);
  read.mock.restore();
});
test("folder size rejection identifies the limiting capacity", async () => {
  await setup();
  openFolder();
  await choose([["x.md", "One. ".repeat(1001)]]);
  assert.match($("#problem").textContent, /1,000 passages/);
});
test("folder dismiss clears consent and metadata", async () => {
  await setup();
  openFolder();
  $("#modal").oncancel();
  assert.equal($("#folderName"), null);
});
async function publish(list = original) {
  openFolder();
  await choose(list);
  assert.equal($("#approve").disabled, false);
  await $("#approve").onclick();
}
test("folder publishes once as one toggle and palette entry", async () => {
  await setup();
  await publish();
  assert.equal($(".nx-docs").children.length, 4);
  assert.match($("#notice").textContent, /Ready/);
  click("[data-doc='3']");
  assert.match($(".nx-count").textContent, /3 sources/);
  act("all");
  assert.match($(".nx-count").textContent, /4 sources/);
  act("palette");
  input("#query", "Field notes");
  assert.equal($("#results").children.length, 1);
  $("#results button").click();
  assert.match($("#modal").textContent, /3 files/);
  act("add");
  input("#name", "field NOTES");
  input("#body", "safe");
  act("save");
  assert.match($("#feedback").textContent, /in use/);
});
test("folder approval and completion are bound to the current operation", async (t) => {
  await setup();
  openFolder();
  await choose();
  const approve = $("#approve");
  $("#folderName").value = "Different";
  await approve.onclick();
  assert.match($("#problem").textContent, /changed/);
  await choose();
  let time = 0;
  t.mock.method(performance, "now", () => time);
  const pending = $("#approve").onclick();
  time = 10000;
  await pending;
  assert.match($("#problem").textContent, /timed out/);
  await choose();
  const cancelled = $("#approve").onclick();
  act("close");
  await cancelled;
  assert.equal($(".nx-docs").children.length, 3);
});
test("folder final indexing wait blocked by watchdog cannot publish twice", async (t) => {
  await setup();
  openFolder();
  await choose();
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const button = $("#approve");
  const pending = button.onclick();
  await button.onclick();
  t.mock.timers.tick(9000);
  await pending;
  assert.match($("#problem").textContent, /timed out/);
  assert.equal($(".nx-docs").children.length, 3);
});
test("folder from a different page returns focus to main", async () => {
  await setup();
  page("knowledge");
  await publish();
  assert.equal(document.activeElement.id, "main");
});
function only(i = 3) {
  act("doc:" + i);
  assert.ok($("[data-action^='only:']"), "exclusive search");
  act("only:" + i);
  page("ask");
}
function question(text) {
  input("#question", text);
  key($("#question"), "Enter");
}
test("folder scope prevents fallback and preserves both repeated byte slices", async () => {
  await setup();
  await publish();
  only();
  question("Orchid");
  act("cite:0");
  assert.match($("#modal").textContent, /Line 2 · bytes \[18,31\)/);
  act("close");
  act("cite:1");
  assert.match($("#modal").textContent, /Line 3 · bytes \[35,48\)/);
  act("close");
  question("MissingQWZT99");
  assert.match($(".nx-answer").textContent, /No matching/);
  click("[data-doc='3']");
  question("source");
  assert.match($("#askError").textContent, /unavailable/);
  click("[data-doc='3']");
  page("studio");
  click(".st-source");
  input(".st-config input[type=number]", "1");
  click(".st-config form button");
  page("ask");
  question("Orchid");
  assert.match($("#askError").textContent, /Document limit/);
  act("unScope");
  question("source");
  assert.match($("#askError").textContent, /Document limit/);
});
test("folder with unrelated selected files uses both ordinary and indexed ranking", async () => {
  await setup();
  await publish();
  question("Spare");
  assert.match($(".nx-answer").textContent, /Spare note/);
  only();
  question('"Orchid opens."');
  assert.ok($("[data-action='cite:1']"));
});
test("folder deselection clears answers before any attempt to reopen", async () => {
  await setup();
  await publish();
  only();
  question("Orchid");
  click("[data-doc='3']");
  assert.equal($(".nx-answer"), null);
});
test("folder exclusive search from Knowledge navigates to Ask", async () => {
  await setup();
  await publish();
  page("knowledge");
  act("palette");
  act("doc:3");
  act("only:3");
  assert.equal(location.hash, "#ask");
});
const revised = [
  original[1],
  ["south/README.md", original[0][1].replaceAll("Orchid", "Violet")],
  ["south/new.txt", "New note."],
];
function replaceFolder() {
  act("doc:3");
  assert.ok($("[data-action='refresh:1']"), "refresh by selecting again");
  act("refresh:1");
  click("#curated");
}
test("folder replacement revokes immediately and rebuilds only changes", async () => {
  await setup();
  await publish();
  only();
  question("Orchid");
  replaceFolder();
  await choose([]);
  assert.ok($(".nx-answer"));
  const pending = choose(revised);
  assert.equal($(".nx-answer"), null);
  await pending;
  assert.match(
    $("#review").textContent,
    /1 added · 1 changed · 1 removed · 1 unchanged/,
  );
  await $("#approve").onclick();
  assert.match($("#notice").textContent, /2 indexed · 1 reused/);
  question("Orchid");
  assert.match($(".nx-answer").textContent, /No matching/);
  question("Violet");
  assert.match($(".nx-answer").textContent, /Violet/);
});
test("folder failed refresh reserves the name, retry starts clean", async () => {
  await setup();
  await publish();
  only();
  replaceFolder();
  await choose([[".git/x", "x"]]);
  act("close");
  question("source");
  assert.match($("#askError").textContent, /unavailable/);
  openFolder();
  await choose();
  assert.match($("#problem").textContent, /in use/);
  act("close");
  act("palette");
  act("retry:1");
  click("#curated");
  await choose(revised);
  act("close");
  act("retry:1");
  click("#curated");
  await choose(revised);
  await $("#approve").onclick();
  assert.match($("#notice").textContent, /3 indexed · 0 reused/);
});
function withdraw(id = 1) {
  assert.ok($("[data-action='withdraw:" + id + "']"), "withdraw folder");
  act("withdraw:" + id);
  act("confirm:" + id);
}
test("withdraw a folder from an open citation and leave identical siblings searchable", async () => {
  await setup();
  await publish();
  openFolder();
  input("#folderName", "Other");
  await choose();
  await $("#approve").onclick();
  only();
  question("Orchid");
  act("cite:0");
  withdraw();
  assert.doesNotMatch(document.body.innerHTML, /Field notes|Orchid opens/);
  question("Orchid");
  assert.match($("#askError").textContent, /unavailable/);
  only();
  question("Orchid");
  assert.match($(".nx-answer").textContent, /Other/);
  page("knowledge");
  act("palette");
  act("doc:3");
  withdraw(2);
  for (const v of ["runs", "studio", "ask"]) {
    page(v);
    assert.doesNotMatch(
      document.body.innerHTML,
      /Orchid opens|Field notes|Other\/south/,
    );
  }
});
test("folder removal during refresh, decline and policy or page exit invalidate derived views", async () => {
  await setup();
  await publish();
  replaceFolder();
  await choose(revised);
  assert.ok($("#modal [data-action='withdraw:1']"), "withdraw from review");
  act("withdraw:1");
  act("keep:1");
  assert.ok($(".nx-retry"));
  act("retry:1");
  click("#curated");
  await choose();
  const wait = $("#approve").onclick();
  withdraw();
  await wait;
  assert.doesNotMatch(document.body.innerHTML, /Field notes/);
  await publish();
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  assert.doesNotMatch(document.body.innerHTML, /Field notes/);
  await publish();
  only();
  question("Orchid");
  window.dispatchEvent(new window.Event("pagehide"));
  assert.doesNotMatch(document.body.innerHTML, /Orchid|Field notes/);
});
test("folder removal confirmation can be declined before refresh", async () => {
  await setup();
  await publish();
  act("doc:3");
  act("withdraw:1");
  act("keep:1");
  assert.equal($(".nx-docs").children.length, 4);
});
test("folder picker delivering after withdrawal cannot recreate authority", async (t) => {
  await setup();
  await publish();
  replaceFolder();
  const picker = $("#directory");
  Object.defineProperty(picker, "files", {
    value: [
      Object.assign(new window.File(["text"], "a.md"), {
        webkitRelativePath: "Lab/a.md",
      }),
    ],
  });
  withdraw();
  const read = t.mock.method(window.FileReader.prototype, "readAsArrayBuffer");
  await picker.onchange();
  assert.equal(read.mock.callCount(), 0);
  assert.equal($(".nx-retry"), null);
});
test("closed folder dialog ignores a queued selection", async () => {
  await setup();
  openFolder();
  $("#modal").close();
  await choose();
  assert.equal($("#approve"), null);
});
test("folder preview replaces empty picker, explains review and supports keyboard correction", async () => {
  await setup();
  openFolder();
  await choose();
  assert.equal($("#directory").closest("label").hidden, true);
  assert.equal($("#modal").getAttribute("aria-describedby"), "scopeInfo");
  assert.equal(document.activeElement.tagName, "H3");
  click("#again");
  assert.equal(document.activeElement.id, "directory");
  await choose();
  act("close");
  assert.equal($("#modal").hasAttribute("aria-describedby"), false);
});
test("folder chooser cancellation keeps the dialog usable and labelled", async () => {
  await setup();
  openFolder();
  $("#directory").dispatchEvent(new window.Event("cancel", { bubbles: true }));
  assert.ok($("#directory"), "picker still connected");
  assert.match($("#scanStatus").textContent, /dismissed/);
});
test("folder waits for read termination before starting the next child", async (t) => {
  await setup();
  openFolder();
  const methods = [];
  const proto = window.FileReader.prototype;
  const read = proto.readAsArrayBuffer;
  t.mock.method(proto, "readAsArrayBuffer", function (f) {
    methods.push("start");
    this.addEventListener("loadend", () => methods.push("end"), {
      capture: true,
    });
    read.call(this, f);
  });
  await choose();
  assert.deepEqual(methods, ["start", "end", "start", "end", "start", "end"]);
});
test("a cancelled folder digest never overlaps the identical retry or reopens the old review", async (t) => {
  await setup();
  openFolder();
  const subtle = crypto.subtle;
  const real = subtle.digest.bind(subtle);
  for (const reject of [true, false]) {
    const started = Promise.withResolvers(),
      release = Promise.withResolvers();
    let count = 0;
    const dig = t.mock.method(subtle, "digest", function (...args) {
      if (++count === 1) {
        started.resolve();
        return release.promise;
      }
      return real(...args);
    });
    const old = choose();
    await started.promise;
    act("close");
    openFolder();
    const retry = choose();
    assert.equal(count, 1);
    if (reject) release.reject(Error("private sentinel"));
    else release.resolve(new ArrayBuffer(32));
    await Promise.all([old, retry]);
    assert.equal(count, 5);
    assert.ok($("#approve"));
    assert.doesNotMatch($("#modal").textContent, /private sentinel/);
    dig.mock.restore();
    click("#again");
  }
});
test("folder authorization does not inherit a decoy note, policy or disabled state from another review", async () => {
  await setup();
  act("add");
  input("#name", "Extra");
  input("#body", "Orchid decoy.");
  act("save");
  await publish();
  only(4);
  question("decoy");
  assert.match($(".nx-answer").textContent, /No matching/);
  question("Orchid");
  assert.doesNotMatch($(".nx-answer").textContent, /decoy/);
  click("[data-doc='4']");
  act("doc:4");
  act("refresh:1");
  click("#curated");
  await choose(revised);
  await $("#approve").onclick();
  assert.ok(!$("[data-doc='4']").checked);
  question("Violet");
  assert.match($("#askError").textContent, /unavailable/);
  act("unScope");
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  assert.equal($(".nx-docs").children.length, 4);
});
