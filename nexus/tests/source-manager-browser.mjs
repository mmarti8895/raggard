import assert from "node:assert/strict";
import { once } from "node:events";
import { mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { chromium } from "playwright";
import { createServer } from "../server.mjs";

const server = createServer(),
  output = process.env.SOURCE_SHOTS;
let browser;
try {
  if (output) mkdirSync(output, { recursive: true });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  browser = await chromium.launch({ executablePath: process.env.CHROME });
  const p = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  p.setDefaultTimeout(5000);
  const errors = [],
    requests = [];
  p.on("pageerror", (e) => errors.push(e.message));
  await p.addInitScript({
    path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
  });
  await p.goto("http://127.0.0.1:" + server.address().port);
  p.on("request", (r) => requests.push(r.url()));
  await p.context().setOffline(true);
  const modal = p.locator("#modal"),
    add = p.locator("#askForm [data-action=add]");
  const submit = modal.getByRole("button", {
    name: "+ Add to context",
    exact: true,
  });
  const radio = (name) => modal.getByRole("radio", { name, exact: true });
  const press = (key) => p.keyboard.press(key);
  const focused = (node) => node.evaluate((e) => e === document.activeElement);
  const count = () => p.locator(".nx-docs > *").count();
  async function audit(name) {
    const failures = await p.evaluate(async () => {
      const { violations } = await window.axe.run({
        runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
      });
      const issues = violations.map((v) => [
        v.id,
        v.nodes.map((n) => n.target),
      ]);
      for (const e of document.querySelectorAll(
        "html,dialog[open],dialog[open] :is(fieldset,section,footer,div)",
      )) {
        if (e.clientWidth && e.scrollWidth > e.clientWidth + 1)
          issues.push([e.id || e.className, e.scrollWidth, e.clientWidth]);
      }
      return issues;
    });
    assert.deepEqual(failures, [], name + JSON.stringify(failures));
    if (output)
      await p.screenshot({
        path: join(output, name + ".png"),
        animations: "disabled",
      });
  }
  const labels = [
    "Files",
    "Folder",
    "Git Repository",
    "Database",
    "Website",
    "Paste Text",
  ];
  await add.click();
  assert.equal(await modal.getByRole("radio").count(), 6);
  for (const [i, name] of labels.entries()) {
    assert.equal(await radio(name).isChecked(), false);
    assert.equal(await radio(name).isDisabled(), [2, 3, 4].includes(i));
  }
  assert.ok(await submit.isDisabled());
  assert.ok(await focused(p.locator("#dialogTitle")));
  const session = await p.context().newCDPSession(p);
  const tree = async () =>
    (await session.send("Accessibility.getFullAXTree")).nodes.filter(
      (node) => !node.ignored,
    );
  assert.deepEqual(
    (await tree())
      .filter((n) => n.role.value === "radio")
      .map((n) => n.name.value),
    labels,
  );
  await audit("empty");
  await press("Tab");
  assert.ok(
    await focused(modal.getByRole("button", { name: "Close Add Source" })),
  );
  await press("Tab");
  assert.ok(await focused(radio("Files")));
  await press("Space");
  assert.ok(await radio("Files").isChecked());
  await press("ArrowDown");
  assert.ok(await radio("Folder").isChecked());
  assert.equal(await p.locator("#file").isVisible(), false);
  await press("ArrowDown");
  assert.ok(await radio("Paste Text").isChecked());
  await press("Tab");
  assert.ok(await focused(p.locator("#name")));
  await p.fill("#name", "Draft");
  await p.fill("#body", "   ");
  assert.ok(await submit.isDisabled());
  assert.equal(
    await p.locator("#sm-reason").textContent(),
    "Enter source text.",
  );
  await audit("invalid");
  await p.fill("#body", "A note.");
  const feedback = (await tree()).find(
    (n) =>
      n.role.value === "status" &&
      n.properties.some(
        (prop) => prop.name === "live" && prop.value.value === "polite",
      ),
  );
  assert.ok(
    feedback.properties.some(
      (prop) => prop.name === "atomic" && prop.value.value,
    ),
  );
  assert.match(await p.locator("#sm-reason").textContent(), /Ready to add/);
  await session.detach();
  await p.evaluate(() => (document.documentElement.style.zoom = "200%"));
  const bottom = await submit.evaluate(
    (button) => button.getBoundingClientRect().bottom,
  );
  assert.ok(
    bottom <= p.viewportSize().height,
    "Zoomed confirmation bottom " + bottom + " exceeds viewport",
  );
  await press("Tab");
  assert.ok(await focused(p.locator(".sm-cancel")));
  await press("Shift+Tab");
  assert.ok(await focused(p.locator("#body")));
  const visibleEditor = await p.locator("#body").evaluate((field) => {
    const box = field.getBoundingClientRect(),
      viewport = field.closest(".sm-scroll").getBoundingClientRect();
    return box.top >= viewport.top && box.bottom <= viewport.bottom;
  });
  assert.ok(visibleEditor);
  await audit("zoom");
  await p.evaluate(() => (document.documentElement.style.zoom = ""));
  await p.locator("#body").press("Enter");
  assert.ok(await modal.isVisible());
  assert.ok(await submit.isEnabled());
  await radio("Files").check();
  await radio("Paste Text").check();
  assert.equal(await p.inputValue("#body"), "");
  await press("Escape");
  assert.ok(await focused(add));
  assert.equal(await count(), 3);
  for (const name of ["Cancel", "Close Add Source"]) {
    await add.click();
    assert.equal(await modal.locator("input:checked").count(), 0);
    await radio("Paste Text").check();
    await p.fill("#name", "Draft");
    await p.fill("#body", "A note.");
    await modal.getByRole("button", { name, exact: true }).click();
    assert.ok(await focused(add));
    assert.equal(await count(), 3);
  }
  await add.click();
  await radio("Paste Text").check();
  await p.fill("#name", "Note");
  await p.fill("#body", "A local note.");
  await submit.click();
  assert.equal(await count(), 4);
  assert.ok(await focused(p.locator('[data-action="doc:3"]').first()));
  await add.click();
  await radio("Files").check();
  const names = ["Guide.md", "Long-document-".repeat(7) + "Notes.txt"];
  const choose = () =>
    p.locator("#file").setInputFiles(
      names.map((name, i) => ({
        name,
        mimeType: "text/plain",
        buffer: Buffer.from("Orchard note " + i + "."),
      })),
    );
  const lock = async () =>
    p.evaluate(() => {
      const original = FileReader.prototype.readAsArrayBuffer;
      FileReader.prototype.readAsArrayBuffer = function (file) {
        FileReader.prototype.readAsArrayBuffer = original;
        window.releaseRead = () => original.call(this, file);
      };
    });
  await lock();
  await p.locator("#file").setInputFiles(
    ["secret.md", "First.md"].map((name) => ({
      name,
      mimeType: "text/plain",
      buffer: Buffer.from("Synthetic text."),
    })),
  );
  await p.waitForFunction(() => Boolean(window.releaseRead));
  assert.equal(await p.locator("#file").evaluate((el) => el.files.length), 0);
  await p.evaluate(() => window.releaseRead());
  await p.locator(".sm-item").first().waitFor();
  assert.ok(await submit.isDisabled());
  assert.ok(await focused(p.locator("#batch")));
  assert.doesNotMatch(await modal.textContent(), /secret.md/);
  await audit("excluded");
  await p.getByRole("button", { name: "Remove pending file 1" }).click();
  assert.match(await p.locator("#batch").textContent(), /^1 file /);
  assert.ok(await submit.isEnabled());
  await choose();
  await p.locator(".sm-submit:enabled").waitFor();
  assert.equal(await count(), 4);
  for (const [width, height] of [
    [1440, 900],
    [820, 1024],
    [390, 844],
    [320, 640],
    [720, 450],
  ]) {
    await p.setViewportSize({ width, height });
    for (const dark of [false, true]) {
      await p.evaluate(
        (d) => document.body.classList.toggle("nx-dark", d),
        dark,
      );
      await audit("files-" + width + "-" + (dark ? "dark" : "light"));
    }
  }
  await p.setViewportSize({ width: 1440, height: 900 });
  await p.evaluate(() => document.body.classList.remove("nx-dark"));
  await p.evaluate(() => {
    const native = window.setTimeout;
    window.setTimeout = (fn, ms, ...args) => {
      if (ms !== 0) return native(fn, ms, ...args);
      window.setTimeout = native;
      window.resumeIndex = () => fn(...args);
    };
  });
  await submit.focus();
  await p.keyboard.down("Enter");
  await p.waitForFunction(() => Boolean(window.resumeIndex));
  const progress = modal.getByRole("status");
  assert.ok(await focused(progress), "Focus left the indexing status");
  await p.keyboard.down("Enter");
  await p.keyboard.up("Enter");
  assert.ok(await focused(progress));
  assert.equal(await count(), 4);
  assert.match(
    await p.locator("#sm-reason").textContent(),
    /Indexing Guide.md.*2 remaining/,
  );
  await audit("progress");
  await press("Tab");
  assert.ok(await focused(modal.getByRole("button", { name: "Cancel" })));
  await press("Shift+Tab");
  assert.ok(await focused(modal.locator("summary").last()));
  await press("Escape");
  await p.evaluate(() => window.resumeIndex());
  assert.equal(await count(), 4);
  assert.ok(await focused(add));
  await audit("stopped");
  await add.click();
  await radio("Files").check();
  await choose();
  await p.locator(".sm-submit:enabled").waitFor();
  await submit.focus();
  await press("Enter");
  await modal.waitFor({ state: "hidden" });
  assert.equal(await count(), 6);
  for (const name of names)
    assert.ok(
      await p
        .getByRole("checkbox", { name: "Include " + name, exact: true })
        .isChecked(),
    );
  await audit("added");
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  console.log("Add Source keyboard, offline and axe passed");
} finally {
  await browser?.close();
  if (server.listening) await new Promise((resolve) => server.close(resolve));
}
