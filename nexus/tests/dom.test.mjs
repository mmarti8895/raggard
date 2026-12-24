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
function closeDialog() {
  if ($(".sm-close")) click(".sm-close");
  else act("close");
}
let small = false,
  client;
async function setup(denied = false, dark = false) {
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
  else if (dark) localStorage.setItem("nexus.layout", '{"dark":true}');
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
test("Add Source starts empty, exposes one choice and restores its opener", async () => {
  await setup();
  for (const caller of [
    "#sources [data-action=add]",
    "#askForm [data-action=add]",
  ]) {
    const button = $(caller);
    button.focus();
    button.click();
    const choices = [...document.querySelectorAll("#modal input[type=radio]")];
    assert.equal(choices.length, 6);
    assert.deepEqual(
      choices.map((r) => r.disabled),
      [false, true, true, true, true, false],
    );
    assert.equal(document.activeElement, $("#dialogTitle"));
    assert.equal($("#modal input:checked"), null);
    assert.ok($(".sm-submit").disabled);
    assert.equal($(".sm-submit").textContent, "+ Add to context");
    choices[0].click();
    assert.ok($("#file").multiple);
    choices[5].click();
    assert.equal($("#file"), null);
    assert.ok($("#body"));
    key(document, "k", { ctrlKey: true });
    assert.equal($("#query"), null);
    click(".sm-cancel");
    assert.equal(document.activeElement, button);
    assert.equal($("#modal").childElementCount, 0);
  }
});
test("detached buttons cannot close a new chooser and Escape restores its invoker", async () => {
  await setup();
  const opener = $("#askForm [data-action=add]");
  opener.focus();
  opener.click();
  const cancel = $(".sm-close");
  cancel.click();
  opener.click();
  cancel.click();
  assert.ok($("#modal").open);
  const event = new window.Event("cancel", { cancelable: true });
  $("#modal").dispatchEvent(event);
  assert.ok(event.defaultPrevented);
  assert.equal(document.activeElement, opener);
  assert.equal($("#modal").open, false);
});
test("paste confirmation rechecks the exact review, preserves scope of edits and commits once", async () => {
  await setup();
  act("add");
  click('[value="paste"]');
  const button = $(".sm-submit");
  assert.ok(button.disabled);
  input("#name", "Orchard");
  input("#body", "  ");
  assert.ok(button.disabled);
  input("#body", "  Golden apples.");
  assert.equal(button.disabled, false);
  $("#body").value = "changed";
  button.click();
  assert.equal($("[data-doc='3']"), null);
  assert.ok(button.disabled);
  input("#body", "  Golden apples.");
  button.click();
  button.click();
  assert.equal(document.querySelectorAll("[data-doc]").length, 4);
  assert.equal(document.activeElement.dataset.action, "doc:3");
  assert.ok($("[data-doc='3']").checked);
  act("add");
  click('[value="paste"]');
  input("#body", "unsaved");
  click('[value="files"]');
  click('[value="paste"]');
  assert.equal($("#body").value, "");
  click(".sm-cancel");
  assert.equal(document.querySelectorAll("[data-doc]").length, 4);
});
test("a substituted or disabled radio cannot open an unauthorized draft", async () => {
  await setup();
  act("add");
  const website = $("[value=website]");
  website.disabled = false;
  website.click();
  assert.equal($("#body"), null);
  const files = $("[value=files]");
  files.value = "website";
  files.click();
  assert.equal($("#body"), null);
});
function pick(files) {
  const picker = $("#file");
  Object.defineProperty(picker, "files", { value: files, configurable: true });
  return picker.onchange();
}
function note(name = "Guide.md", text = "Golden Orchard.") {
  return new window.File([text], name);
}
function openFiles() {
  act("add");
  click('[value="files"]');
}
test("a file count follows the remaining review rows", async () => {
  await setup();
  openFiles();
  await pick([note(), note("Second.txt")]);
  assert.match($("#batch").textContent, /^2 files /);
  click(".sm-remove");
  assert.match($("#batch").textContent, /^1 file /);
});
test("blank drafts identify only the missing fields", async () => {
  await setup();
  act("add");
  click("[value=paste]");
  function blocked(message) {
    assert.ok($(".sm-submit").disabled);
    assert.equal($("#feedback").textContent, message);
    assert.equal($("#sm-reason").textContent, message);
  }
  blocked("Enter a name and source text.");
  input("#name", "Notes");
  input("#body", "   ");
  blocked("Enter source text.");
  input("#body", "Orchid.");
  assert.ok(!$(".sm-submit").disabled);
  input("#name", "  ");
  blocked("Enter a source name.");
  click("[value=files]");
  await pick([note()]);
  input("#body", " ");
  blocked("Enter source text.");
});
test("multiple files review a complete batch and publish two independent documents once", async () => {
  await setup();
  openFiles();
  assert.equal(
    typeof $("#file").onchange,
    "function",
    "Files needs a review handler",
  );
  await pick([
    note(),
    note("Guide.md", "Second document."),
    note("secret.txt", "unsafe"),
  ]);
  assert.equal(document.querySelectorAll(".sm-item").length, 3);
  assert.ok($(".sm-submit").disabled);
  assert.ok($("#file").closest("label").hidden);
  click(".sm-replace");
  assert.doesNotMatch($("#modal").textContent, /secret.txt|unsafe/);
  click(".sm-item:last-child .sm-remove");
  assert.match($("#feedback").textContent, /unique/);
  input("#name-2", "Other.txt");
  const confirm = $(".sm-submit");
  assert.equal(confirm.disabled, false);
  const pending = confirm.onclick();
  confirm.click();
  assert.equal($(".nx-docs").children.length, 3);
  assert.match($("#sm-reason").textContent, /2 remaining/);
  await pending;
  assert.equal($(".nx-docs").children.length, 5);
  click('[data-doc="3"]');
  assert.equal($('[data-doc="4"]').checked, true);
  act("doc:4");
  assert.equal($("#modal pre").textContent, "Second document.");
});
test("multi-file cancellation and changed review cannot publish partial documents", async () => {
  await setup();
  for (const step of ["cancel", "edit", "scope"]) {
    openFiles();
    await pick([note(), note("Beta.txt", "Second.")]);
    $(".sm-submit").focus();
    const pending = $(".sm-submit").onclick();
    assert.equal(document.activeElement.id, "sm-reason");
    if (step === "cancel") click(".sm-cancel");
    if (step === "edit") $("#body-2").value = "changed";
    if (step === "scope") click('[data-doc="0"]');
    await pending;
    assert.equal($(".nx-docs").children.length, 3);
    if (step !== "cancel") {
      assert.match($("#sm-reason").textContent, /changed/);
      click(".sm-close");
    }
  }
});
test("loose reads have a measured start and abort on timeout, switch and late completion", async (t) => {
  await setup();
  openFiles();
  const readers = [];
  t.mock.method(window.FileReader.prototype, "readAsArrayBuffer", function () {
    readers.push(this);
  });
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const held = pick([note()]);
  assert.equal(readers.length, 1);
  t.mock.timers.tick(8000);
  await held;
  assert.match($("#feedback").textContent, /timed out/);
  const second = pick([note()]);
  assert.equal(readers.length, 2);
  click('[value="paste"]');
  input("#name", "replacement");
  readers[1].onloadend();
  t.mock.timers.tick(1);
  await second;
  assert.equal($("#name").value, "replacement");
});
test("old editors and forged confirmation cannot replace an active review", async () => {
  await setup();
  act("add");
  click('[value="paste"]');
  const old = $("#body");
  click('[value="files"]');
  click('[value="paste"]');
  input("#name", "A".repeat(121));
  input("#body", "Text.");
  const save = $(".sm-submit");
  assert.ok(save.disabled);
  save.disabled = false;
  save.onclick();
  assert.ok(save.disabled);
  input("#name", "Current");
  old.dispatchEvent(new window.Event("input"));
  assert.equal(save.disabled, false);
});
test("batch rejects more than 20 loose files before reading content", async () => {
  await setup();
  openFiles();
  const f = $("#file");
  Object.defineProperty(f, "files", {
    value: Array.from({ length: 21 }, () => note()),
  });
  f.dispatchEvent(new window.Event("change"));
  assert.match($("#sm-reason").textContent, /20 files/);
});
test("paste inspects content even with an invalid name", async () => {
  await setup();
  act("add");
  click('[value="paste"]');
  input("#name", ".env.md");
  input("#body", "password=synthetic");
  $("#body").dispatchEvent(new window.Event("change"));
  assert.equal($("#body").value, "[credential]");
  input("#body", "-----BEGIN PRIVATE KEY-----");
  $("#body").dispatchEvent(new window.Event("change"));
  assert.equal($("#body").value, "");
  assert.ok($(".sm-submit").disabled);
});
test("a rejected edit stays erased during multi-file removal and invalid siblings cannot prevent masking", async () => {
  await setup();
  openFiles();
  await pick([note(), note("Second.md")]);
  input("#body", "-----BEGIN PRIVATE KEY-----");
  $("#body").dispatchEvent(new window.Event("change"));
  click(".sm-item:last-child .sm-remove");
  assert.equal($("#body").value, "");
  await pick([note(), note("Second.md")]);
  input("#name", ".env.md");
  const text = $("#body-2");
  text.value = "token=synthetic";
  text.dispatchEvent(
    new window.InputEvent("input", { inputType: "insertFromPaste" }),
  );
  assert.equal(text.value, "[credential]");
});
test("pending row removal keeps honest source text and no leftover work", async () => {
  await setup();
  openFiles();
  await pick([note("X".repeat(120) + ".md", "token=demo")]);
  assert.match($("#feedback").textContent, /shorter/);
  input("#name", "getting started.md");
  assert.match($("#sm-reason").textContent, /Similar/);
  $("#file").dispatchEvent(new window.Event("cancel", { bubbles: true }));
  assert.equal($("#body").value, "[credential]");
  click(".sm-remove");
  assert.equal(document.activeElement, $("#file"));
  assert.ok($(".sm-submit").disabled);
  await pick([note("a.md", "x".repeat(100000))]);
  assert.match($("#feedback").textContent, /100,000/);
});
test("staged files resist a second activation and time out before installation", async (t) => {
  await setup();
  openFiles();
  await pick([note(), note("other.md")]);
  let clock = 0;
  t.mock.method(performance, "now", () => clock);
  const submit = $(".sm-submit"),
    pending = submit.onclick();
  input("#body", "Other");
  assert.ok(submit.disabled);
  await submit.onclick();
  clock = 9000;
  await pending;
  assert.match($("#sm-reason").textContent, /timed out/);
  assert.equal($(".nx-docs").children.length, 3);
});
test("late file inspection never becomes ready", async (t) => {
  await setup();
  openFiles();
  let now = 0;
  t.mock.method(performance, "now", () => now);
  const pending = pick([note()]);
  now = 8000;
  await pending;
  assert.match($("#feedback").textContent, /timed out/);
  assert.ok($(".sm-submit").disabled);
});
test("folder selection expands in place, one primary adds the named collection", async () => {
  await setup();
  Object.defineProperty(window.HTMLInputElement.prototype, "webkitdirectory", {
    value: false,
    configurable: true,
  });
  act("add");
  click('[value="folder"]');
  assert.ok($("#curated"), "folder review attestation in the chooser");
  assert.equal(document.querySelectorAll("dialog[open]").length, 1);
  assert.equal(document.querySelectorAll("#modal button.primary").length, 1);
  assert.ok($(".sm-submit").disabled);
  input("#folderName", "Field notes");
  click("#curated");
  await choose();
  click("#folderAll");
  assert.equal($("#approve"), $(".sm-submit"));
  assert.equal($("#approve").textContent, "+ Add to context");
  assert.ok($("#review .sm-directory"));
  const stale = $("#approve").onclick;
  click("[value=paste]");
  await stale();
  assert.equal($("#directory"), null);
  assert.equal($(".nx-docs").children.length, 3);
  closeDialog();
  await publish();
  only();
  paste("Also included", "Violet");
  assert.match($("#scope").textContent, /Field notes/);
  assert.match($("#notice").textContent, /Only/);
});
test("duplicate file labels have individual corrections, review focus and a persistent warning", async () => {
  await setup();
  openFiles();
  await pick([note(), note()]);
  assert.equal(document.activeElement.id, "batch");
  assert.ok($("header #sm-warning"));
  for (const field of [$("#name"), $("#name-2")])
    assert.equal(field.getAttribute("aria-invalid"), "true");
  input("#name-2", "Renamed");
  assert.equal($("#name").getAttribute("aria-invalid"), "false");
  assert.match($("#sm-reason").textContent, /2 sources/);
  const label = $(".sm-item:last-child summary");
  assert.match(label.textContent, /Guide.md.*Renamed/);
  input("#name-2", ".env.md");
  assert.doesNotMatch(label.textContent, /Renamed|env.md/);
  input("#name-2", "Renamed");
  await $(".sm-submit").onclick();
  assert.ok($("[aria-label='Include Renamed']").checked);
});
test("mobile focus reaches Sources and refresh outside Ask uses main", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  small = true;
  page("ask");
  paste("Phone", "Note.");
  assert.equal(document.activeElement.dataset.action, "sources");
  small = false;
  t.mock.timers.reset();
  await setup();
  await publish();
  page("knowledge");
  replaceFolder();
  await choose();
  click("#folderAll");
  await $("#approve").onclick();
  assert.equal(document.activeElement.id, "main");
});
test("file and confirmation limits include final projection", async (t) => {
  await setup();
  openFiles();
  const now = t.mock.method(performance, "now", () =>
    $("#drafts .sm-item") ? 8000 : 0,
  );
  await pick([note()]);
  assert.match($("#sm-reason").textContent, /timed out/);
  assert.ok($(".sm-submit").disabled);
  now.mock.restore();
  await pick([note(), note("B.md")]);
  let calls = 0;
  t.mock.method(performance, "now", () => (++calls > 3 ? 9000 : 0));
  const pending = $(".sm-submit").onclick();
  $(".sm-remove").onclick();
  await pending;
  assert.match($("#sm-reason").textContent, /timed out/);
  assert.equal($(".nx-docs").children.length, 3);
});
test("cancel a file picker before review and refuse an unannounced text change", async () => {
  await setup();
  openFiles();
  $("#file").dispatchEvent(new window.Event("cancel", { bubbles: true }));
  assert.equal(document.activeElement, $("#file"));
  await pick([note()]);
  $("#body").value = "changed";
  click(".sm-submit");
  assert.match($("#sm-reason").textContent, /changed/);
});
test("twenty separate files fit an empty tab while a last read failure publishes none", async () => {
  await setup();
  for (let i = 0; i < 3; i++) {
    act("doc:0");
    act("remove:0");
  }
  openFiles();
  const batch = Array.from({ length: 20 }, (_, i) =>
    note("Note-" + i + ".md", "Citrus " + i),
  );
  await pick([...batch.slice(0, 19), note("broken.md", "\0")]);
  assert.equal(document.querySelectorAll(".sm-item").length, 20);
  assert.ok($(".sm-submit").disabled);
  assert.equal(document.querySelectorAll("[data-doc]").length, 0);
  await pick(batch);
  assert.match($("#storage").textContent, /0 document slots left/);
  await $(".sm-submit").onclick();
  assert.deepEqual(
    [...document.querySelectorAll("[data-doc]:checked")].map((c) =>
      c.getAttribute("aria-label"),
    ),
    batch.map((file) => "Include " + file.name),
  );
});
test("local documents, selection, commands, navigation and storage", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup(false, true);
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
  assert.match($("#modal").textContent, /20 document slots.*folder child/i);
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
  closeDialog();
  const grip = $("#resize");
  grip.onpointerdown({ pointerId: 3 });
  globalThis.innerWidth = 1200;
  grip.onpointermove({ pointerId: 3, clientX: 900 });
  key(grip, "ArrowLeft");
  key(grip, "ArrowRight");
  assert.equal(grip.getAttribute("aria-valuenow"), "300");
  act("add");
  click("[value=paste]");
  assert.ok($(".sm-submit").disabled);
  assert.match($("#feedback").textContent, /name/);
  click("[value=files]");
  await pick([]);
  await pick([note("file.pdf")]);
  assert.match($("#feedback").textContent, /Cannot read/);
  const reader = t.mock.method(
    window.FileReader.prototype,
    "readAsArrayBuffer",
    () => {
      throw new DOMException("denied", "NotAllowedError");
    },
  );
  await pick([note("a.txt")]);
  assert.match($("#feedback").textContent, /Permission/);
  reader.mock.restore();
  t.mock.timers.reset();
  await pick([note("a.txt", "Blue harbor.")]);
  t.mock.timers.enable({ apis: ["setTimeout"] });
  input("#name", "Getting started.md");
  click(".sm-submit");
  assert.match($("#feedback").textContent, /unique/);
  input("#name", "a.txt");
  input("#body", "a. ".repeat(1001));
  click(".sm-submit");
  assert.match($("#feedback").textContent, /1,000/);
  input("#body", "Blue harbor.");
  click(".sm-submit");
  act("doc:3");
  assert.match($("#modal").textContent, /Blue harbor/);
  closeDialog();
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
  closeDialog();
  act("pipeline");
  closeDialog();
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
  closeDialog();
  t.mock.timers.tick(5000);
  assert.equal($("#notice").textContent, "");
  await setup(true);
  act("dark");
  assert.match($("#notice").textContent, /denied/);
});

const sample = "  avdmanager create avd Pixel7\n" + "line\n".repeat(599);
function paste(name, text) {
  act("add");
  click('[value="paste"]');
  input("#name", name);
  input("#body", text);
  click(".sm-submit");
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
  closeDialog();
  act("add");
  click('[value="paste"]');
  input("#body", original);
  assert.equal($("#contentCount").textContent, "2 non-space characters");
});
test("finishing a file read cannot replace a newer draft", async (t) => {
  await setup();
  openFiles();
  const read = t.mock.method(
    window.FileReader.prototype,
    "readAsArrayBuffer",
    function () {},
  );
  const pending = pick([note("older.md", "old")]);
  assert.equal(read.mock.callCount(), 1);
  assert.ok($("#file").disabled && $(".sm-submit").disabled);
  closeDialog();
  act("add");
  click('[value="paste"]');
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
  click(".sm-submit");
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
  closeDialog();
  for (let i = 0; i < 16; i++) paste(String(i), "a");
  paste("21", "a");
  assert.match($("#feedback").textContent, /20.*remove/i);
});
test("an unedited file retains its CRLF and a manual edit replaces the original", async (t) => {
  await setup();
  for (const edited of [false, true]) {
    openFiles();
    const original = "\uFEFF  line\r\n  next\r\n";
    await pick([note(String(edited) + ".md", original)]);
    if (edited) input("#body", "  edited");
    click(".sm-submit");
    act(edited ? "doc:4" : "doc:3");
    assert.equal($("#modal pre").textContent, edited ? "  edited" : original);
    closeDialog();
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
  await setup();
  openFiles();
  const read = t.mock.method(window.FileReader.prototype, "readAsArrayBuffer");
  const load = (name, text) => pick([note(name, text)]);
  await load(".env.local.md", "blocked");
  assert.equal(read.mock.callCount(), 0);
  assert.match($("#feedback").textContent, /excluded/i);
  await load("bad.md", "cannot\0inspect");
  assert.match($("#feedback").textContent, /inspect/i);
  await load(
    "report.md",
    "Oriole token=example-mock-credential\nteam@example.test",
  );
  assert.equal($("#body").value, "Oriole [credential]\n[email]");
  click(".sm-submit");
  input("#question", "Oriole");
  click(".nx-send");
  act("cite:0");
  assert.match($("#modal pre").textContent, /\[credential\]/);
  assert.doesNotMatch(
    document.body.innerHTML,
    /example-mock-credential|team@example/,
  );
  closeDialog();
  act("add");
  click('[value="paste"]');
  input("#name", "node_modules/test.md");
  input("#body", "private");
  click(".sm-submit");
  assert.match($("#feedback").textContent, /excluded/i);
});

test("withdrawal purges old answers and hidden source views but ordinary deselection does not", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("add");
  click('[value="paste"]');
  input("#name", "Archive");
  input("#body", "Oriole roadmap.");
  click(".sm-submit");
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
  click('[value="paste"]');
  input("#name", "dist/test.md");
  input("#body", "Oriole team@example.test");
  click(".sm-submit");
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
  await setup();
  const readers = [];
  t.mock.method(window.FileReader.prototype, "readAsArrayBuffer", function () {
    readers.push(this);
  });
  for (const replace of [false, true]) {
    openFiles();
    const read = pick([note("late.md", "Oriole")]);
    const pending = readers.pop();
    assert.ok(pending);
    closeDialog();
    if (replace) openFiles();
    pending.onloadend();
    await read;
    assert.equal($("#body"), null);
    assert.doesNotMatch($("#modal").textContent, /Oriole/);
    if (replace) closeDialog();
  }
});

test("source masking survives workspace relaxation and a new import after exclusion", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  await setup();
  act("privacy");
  click("#personal");
  act("applyPrivacy");
  act("add");
  click('[value="paste"]');
  input("#name", "Oriole");
  input("#body", "desk@example.test");
  click(".sm-submit");
  act("doc:3");
  assert.equal($("#modal pre").textContent, "desk@example.test");
  small = true;
  act("mask:3");
  assert.equal(document.activeElement, $("#main"));
  small = false;
  act("doc:3");
  assert.equal($("#modal pre").textContent, "[email]");
  assert.ok(!$('[data-action="mask:3"]'));
  closeDialog();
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
  click('[value="paste"]');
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
  click('[value="paste"]');
  input("#name", "Large source");
  input("#body", "a@b.co ".repeat(13000));
  click(".sm-submit");
  act("privacy");
  click("#personal");
  assert.match($("#impact").textContent, /1 failed/);
  act("applyPrivacy");
  assert.match($("#notice").textContent, /Inspection failed/);
  assert.equal(document.querySelectorAll("[data-doc]").length, 3);
});

test("initially empty folder tree selects nested branches and exact safe paths", async () => {
  await setup();
  openFolder();
  await choose([
    ...original,
    ["south/deep/leaf.md", "Leaf."],
    ["hidden.md", "password = synthetic-example"],
  ]);
  assert.equal(
    $("#approve").disabled,
    true,
    "approval waits for explicit file selection",
  );
  assert.doesNotMatch(
    $("#review").textContent,
    /hidden.md|secret.md|synthetic-example/,
  );
  const all = $("#folderAll"),
    south = $('[aria-label="Select folder south"]'),
    leaf = $('[aria-label="Select file south/deep/leaf.md"]');
  assert.equal(all.checked, false);
  south.click();
  assert.ok(leaf.checked && all.indeterminate && !south.indeterminate);
  assert.match($("#folderTotals").textContent, /3 selected/);
  leaf.click();
  assert.ok(south.indeterminate);
  const directory = south.nextElementSibling;
  directory.open = false;
  assert.ok(south.indeterminate && !leaf.checked);
  directory.open = true;
  assert.ok(south.indeterminate && !leaf.checked);
  all.click();
  assert.ok(leaf.checked && south.checked && !all.indeterminate);
  all.click();
  assert.ok($("#approve").disabled && !leaf.checked);
  assert.equal($(".nx-docs").children.length, 3);
});
test("folder projection counts the starter guides and recovers from excess", async () => {
  await setup();
  openFolder();
  await choose([
    ["one.md", "A. ".repeat(700)],
    ["two.md", "B. ".repeat(294)],
    ["extra.txt", "C. ".repeat(46)],
  ]);
  click("#folderAll");
  assert.match($("#folderTotals").textContent, /1040 folder passages/);
  assert.match($("#problem").textContent, /59/);
  click('[aria-label="Select file extra.txt"]');
  assert.match($("#folderTotals").textContent, /1013\/1,000 passages/);
  assert.ok($("#approve").disabled);
  click('[aria-label="Select file two.md"]');
  assert.match($("#folderTotals").textContent, /719\/1,000 passages/);
  assert.equal($("#problem").textContent, "");
  assert.ok(!$("#approve").disabled);
});
test("without active guides only 1040 exceeds the passage cap", async () => {
  await setup();
  act("all");
  openFolder();
  await choose([
    ["one.md", "A. ".repeat(700)],
    ["two.md", "B. ".repeat(294)],
    ["extra.txt", "C. ".repeat(46)],
  ]);
  click("#folderAll");
  for (const total of [1040, 994, 700]) {
    if (total === 994) click('[aria-label="Select file extra.txt"]');
    if (total === 700) click('[aria-label="Select file two.md"]');
    assert.ok(
      $("#folderTotals").textContent.includes(total + "/1,000 passages"),
    );
    assert.equal($("#approve").disabled, total > 1000);
  }
});
test("each folder limit independently admits the maximum and blocks one more", async () => {
  await setup();
  openFolder();
  for (const [entries, expected, reason] of [
    [
      Array.from({ length: 17 }, (_, i) => [i + ".md", "A."]),
      "0 document slots left",
      "1 document slot over",
    ],
    [
      [["text.md", "a".repeat(98794)]],
      "100000/100,000 UTF-16 units",
      "1 UTF-16 unit over",
    ],
    [
      [["lines.md", "A. ".repeat(981)]],
      "1000/1,000 passages",
      "1 over 1,000 passages",
    ],
  ]) {
    await choose([...entries, ["extra.txt", "X"]]);
    click("#folderAll");
    assert.ok($("#approve").disabled);
    assert.ok(
      $("#problem").textContent.includes(reason),
      $("#problem").textContent,
    );
    click('[aria-label="Select file extra.txt"]');
    assert.ok(
      $("#folderTotals").textContent.includes(expected),
      $("#folderTotals").textContent,
    );
    assert.ok(!$("#approve").disabled);
    click("#again");
  }
});
test("native close during inspection stops before a second file", async (t) => {
  await setup();
  openFolder();
  const proto = window.FileReader.prototype,
    read = proto.readAsArrayBuffer;
  const started = Promise.withResolvers();
  const spy = t.mock.method(proto, "readAsArrayBuffer", function (file) {
    if (spy.mock.callCount()) return read.call(this, file);
    started.resolve(() => read.call(this, file));
  });
  const pending = choose();
  const release = await started.promise;
  $("#modal").close();
  release();
  await pending;
  assert.equal(spy.mock.callCount(), 1);
  assert.equal($("#folderAll"), null);
});
test("large safe folder remains editable despite slot and storage excess", async () => {
  await setup();
  openFolder();
  await choose(
    Array.from({ length: 21 }, (_, i) => [i + ".txt", "x".repeat(5100)]),
  );
  click("#folderAll");
  assert.match($("#problem").textContent, /4 .*slot/);
  assert.match($("#problem").textContent, /8306/);
  assert.ok($("#approve").disabled);
  for (let i = 0; i < 4; i++) click('[aria-label="Select file ' + i + '.txt"]');
  assert.ok(!$("#approve").disabled);
  assert.match($("#folderTotals").textContent, /0 document slots/);
});
test("approval rechecks only the chosen files and binds the exact sorted revision", async (t) => {
  await setup();
  openFolder();
  await choose();
  const north = $('[aria-label="Select file north/README.md"]');
  north.click();
  const stale = $("#approve").onclick;
  click('[aria-label="Select file south/README.md"]');
  await stale();
  assert.equal($(".nx-docs").children.length, 3);
  const read = t.mock.method(window.FileReader.prototype, "readAsArrayBuffer");
  await $("#approve").onclick();
  assert.deepEqual(
    read.mock.calls.map((c) => c.arguments[0].webkitRelativePath),
    ["Lab/north/README.md", "Lab/south/README.md"],
  );
  assert.equal($(".nx-docs").children.length, 4);
  only();
  question("Spare");
  assert.match($(".nx-answer").textContent, /No matching/);
  question("Orchid");
  act("cite:0");
  assert.match($("#modal").textContent, /south\/README.md/);
  assert.match(
    $("#modal").textContent,
    /a66e63cbdc7e4610f1f89941bccc7d994a9db5cf50147a07b4eafc531ce136a1/,
  );
});
test("a changed last file, newly private content or incomplete read blocks the entire subset", async (t) => {
  await setup();
  const proto = window.FileReader.prototype,
    read = proto.readAsArrayBuffer;
  for (const replacement of ["Changed.", "        ", "bad"]) {
    openFolder();
    await choose([
      ["a.md", "First."],
      ["b.md", "Initial."],
    ]);
    click("#folderAll");
    const spy = t.mock.method(proto, "readAsArrayBuffer", function (file) {
      read.call(
        this,
        file.name === "b.md" ? new window.File([replacement], file.name) : file,
      );
    });
    await $("#approve").onclick();
    spy.mock.restore();
    assert.equal($(".nx-docs").children.length, 3);
    assert.match($("#problem").textContent, /changed|again/i);
    assert.equal($("#approve"), null);
    closeDialog();
  }
});
test("a cancelled approval reread cannot publish or displace the retry", async (t) => {
  await setup();
  openFolder();
  await choose();
  click("#folderAll");
  const started = Promise.withResolvers();
  const held = t.mock.method(
    window.FileReader.prototype,
    "readAsArrayBuffer",
    function () {
      started.resolve(this);
    },
  );
  const pending = $("#approve").onclick();
  const reader = await started.promise;
  closeDialog();
  held.mock.restore();
  openFolder();
  const next = choose();
  reader.onloadend();
  await Promise.all([pending, next]);
  assert.ok($("#approve").disabled);
  assert.equal($(".nx-docs").children.length, 3);
});
function openFolder() {
  Object.defineProperty(window.HTMLInputElement.prototype, "webkitdirectory", {
    value: false,
    configurable: true,
  });
  act("add");
  assert.ok($('[value="folder"]'), "Folder choice");
  $('[value="folder"]').focus();
  click('[value="folder"]');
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
test("folder picker describes the missing prerequisite in either order", async () => {
  await setup();
  openFolder();
  const picker = $("#directory");
  function guidance(message, disabled = true) {
    assert.equal(picker.disabled, disabled);
    assert.equal($("#sm-reason").textContent, message);
    const ids = picker.getAttribute("aria-describedby").split(" ");
    const description = ids.map(
      (id) => document.getElementById(id).textContent,
    );
    assert.ok(description.includes(message));
    assert.match(description.join(" "), /Choose Files.*folder/);
    assert.ok($(".sm-submit").disabled);
  }
  const name = "Enter a collection name.";
  const confirm = "Check the folder review box above.";
  const ready = "Choose a folder to review.";
  click("#curated");
  guidance(confirm);
  input("#folderName", "  ");
  guidance("Enter a collection name and check the folder review box above.");
  click("#curated");
  guidance(name);
  input("#folderName", "Field notes");
  guidance(ready, false);
  input("#folderName", "");
  guidance(name);
  input("#folderName", "Field notes");
  click("#curated");
  guidance(confirm);
  click("#curated");
  guidance(ready, false);
  await choose();
  click("#again");
  guidance(ready, false);
  assert.equal(document.activeElement, picker);
});
test("failed scans never announce a ready picker before the correction", async () => {
  await setup();
  openFolder();
  const notices = [];
  const observer = new window.MutationObserver((changes) => {
    for (const change of changes)
      for (const node of change.addedNodes) notices.push(node.textContent);
  });
  observer.observe($("#sm-reason"), { childList: true });
  await choose([[".git/x", "bad"]]);
  observer.disconnect();
  assert.deepEqual(notices, [
    "Checking folder…",
    "Correct the selection and review again.",
  ]);
  assert.equal(document.activeElement, $("#problem"));
  assert.ok(!$("#directory").disabled);
});
test("one child stays singular through folder approval and inspection", async () => {
  await setup();
  act("all");
  openFolder();
  await choose([["leaf.md", "Orchid."]]);
  click("#folderAll");
  assert.match($("#scanStatus").textContent, /^1 eligible file /);
  assert.match($("#review").textContent, /1 active file /);
  assert.match($("#sm-reason").textContent, /1 file\./);
  await $("#approve").onclick();
  assert.match($('[data-action="doc:3"]').textContent, /1 file /);
  act("doc:3");
  assert.match($("#modal").textContent, /1 file /);
});
test("folder review requires acknowledgement, valid naming and full hierarchy before confirmation", async () => {
  await setup();
  act("add");
  assert.match($("#modal").textContent, /folder selection unavailable/i);
  openFolder();
  assert.equal(document.activeElement, $("[value=folder]"));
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
  closeDialog();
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
  click("#folderAll");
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
  click("#folderAll");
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
  click('[value="paste"]');
  input("#name", "field NOTES");
  input("#body", "safe");
  click(".sm-submit");
  assert.match($("#feedback").textContent, /in use/);
});
test("folder approval and completion are bound to the current operation", async (t) => {
  await setup();
  openFolder();
  await choose();
  click("#folderAll");
  const approve = $("#approve");
  $("#folderName").value = "Different";
  await approve.onclick();
  assert.match($("#problem").textContent, /changed/);
  await choose();
  click("#folderAll");
  let time = 0;
  t.mock.method(performance, "now", () => time);
  const pending = $("#approve").onclick();
  time = 10000;
  await pending;
  assert.match($("#problem").textContent, /timed out/);
  await choose();
  click("#folderAll");
  const cancelled = $("#approve").onclick();
  closeDialog();
  await cancelled;
  assert.equal($(".nx-docs").children.length, 3);
});
test("folder final indexing wait blocked by watchdog cannot publish twice", async (t) => {
  await setup();
  openFolder();
  await choose();
  click("#folderAll");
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
  closeDialog();
  act("cite:1");
  assert.match($("#modal").textContent, /Line 3 · bytes \[35,48\)/);
  closeDialog();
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
test("folder projection separates UTF-16 storage from bytes and ignores obsolete controls", async () => {
  await setup();
  openFolder();
  await choose([["leaf.md", "🍐."]]);
  const old = $("#folderAll");
  old.click();
  assert.match($("#folderTotals").textContent, /5 bytes · 3 UTF-16 units/);
  assert.match($("#folderTotals").textContent, /1209\/100,000/);
  click("#again");
  await choose();
  old.onchange();
  assert.ok($("#approve").disabled);
  assert.match($("#folderTotals").textContent, /0 selected/);
});
test("a native close during refresh reread keeps the old snapshot suspended", async (t) => {
  await setup();
  await publish();
  replaceFolder();
  await choose(revised);
  click("#folderAll");
  const proto = window.FileReader.prototype,
    read = proto.readAsArrayBuffer;
  const started = Promise.withResolvers();
  const spy = t.mock.method(proto, "readAsArrayBuffer", function (file) {
    started.resolve(() => read.call(this, file));
  });
  const pending = $("#approve").onclick();
  const release = await started.promise;
  $("#modal").close();
  spy.mock.restore();
  release();
  await pending;
  assert.equal(document.querySelectorAll(".nx-docs .nx-source").length, 3);
  assert.ok($(".nx-retry"));
});
test("refresh selection distinguishes omitted and missing children without losing reuse", async () => {
  await setup();
  await publish();
  replaceFolder();
  await choose(revised);
  assert.equal($("#approve").disabled, true);
  click('[aria-label="Select file north/README.md"]');
  assert.match(
    $("#folderChanges").textContent,
    /1 deselected · 1 missing or excluded/,
  );
  click('[aria-label="Select file south/README.md"]');
  assert.match(
    $("#folderChanges").textContent,
    /0 deselected · 1 missing or excluded/,
  );
  assert.match($("#folderChanges").textContent, /1 unchanged/);
  await $("#approve").onclick();
  assert.match($("#notice").textContent, /1 indexed · 1 reused/);
  act("doc:3");
  assert.match($("#modal").textContent, /2 files/);
  assert.doesNotMatch($("#modal").textContent, /new.txt|guide.txt/);
});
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
  click("#folderAll");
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
  closeDialog();
  question("source");
  assert.match($("#askError").textContent, /unavailable/);
  openFolder();
  await choose();
  assert.match($("#problem").textContent, /in use/);
  closeDialog();
  act("palette");
  act("retry:1");
  click("#curated");
  await choose(revised);
  closeDialog();
  act("retry:1");
  click("#curated");
  await choose(revised);
  click("#folderAll");
  assert.match($("#folderChanges").textContent, /full rebuild/);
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
  click("#folderAll");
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
  click("#folderAll");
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
  closeDialog();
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
    closeDialog();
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
  click('[value="paste"]');
  input("#name", "Extra");
  input("#body", "Orchid decoy.");
  click(".sm-submit");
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
  click("#folderAll");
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
