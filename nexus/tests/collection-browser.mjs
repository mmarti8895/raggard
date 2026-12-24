import { createRequire } from "node:module";
const evidence = process.env.COLLECTION_SHOTS;
async function snap(page, name) {
  if (evidence) {
    mkdirSync(evidence, { recursive: true });
    await page.screenshot({
      path: join(evidence, name + ".png"),
      animations: "disabled",
    });
  }
}
import assert from "node:assert/strict";
import { once } from "node:events";
import {
  mkdtempSync,
  mkdirSync,
  writeFileSync,
  rmSync,
  readFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { chromium } from "playwright";
import { createServer } from "../server.mjs";
export async function checkCollection(probe = async () => {}) {
  const tmp = mkdtempSync(join(tmpdir(), "collection proof "));
  const dir = join(tmp, "Orchid lab");
  function write(path, text) {
    const name = join(dir, path);
    mkdirSync(join(name, ".."), { recursive: true });
    writeFileSync(name, text);
  }
  const original = "\ufeffCafé 🍐.\r\n  Orchid opens.\r\n  Orchid opens.";
  const server = createServer();
  let browser;
  try {
    write("south/README.md", original);
    write("north/README.md", "North only.");
    write("south/guide.txt", "Spare note.");
    write("diagram.svg", "<svg/>");
    write("binary.txt", "x\0y");
    write("restricted.md", "password = synthetic-example");
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    const url = "http://127.0.0.1:" + server.address().port;
    browser = await chromium.launch({ executablePath: process.env.CHROME });
    const p = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    p.setDefaultTimeout(3000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    const el = (s) => p.locator(s);
    const click = (s) => el(s).first().click();
    const act = (a) => click('[data-action="' + a + '"]');
    await p.addInitScript({
      path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
    });
    await p.goto(url);
    const transfers = [];
    p.on("request", (r) => transfers.push(r.url()));
    await p.context().setOffline(true);
    async function add(name = "Field notes") {
      await act("add");
      await p.check('[value="folder"]');
      await el("#folderName").fill(name);
      await el("#curated").check();
      const [chooser] = await Promise.all([
        p.waitForEvent("filechooser"),
        el("#directory").press("Enter"),
      ]);
      assert.equal(await chooser.element().getAttribute("id"), "directory");
      await chooser.setFiles(dir);
      await el("#approve").waitFor();
    }
    await act("add");
    await p.check('[value="folder"]');
    const picker = el("#directory");
    async function checkPicker(missing, disabled = true) {
      const message = await el("#sm-reason").textContent();
      assert.match(message, missing);
      assert.equal(await picker.isDisabled(), disabled);
      const described = await picker.evaluate((input) =>
        input.ariaDescribedByElements
          .filter(
            (e) => e.checkVisibility() && input.closest("label").contains(e),
          )
          .map((e) => e.innerText)
          .join(" "),
      );
      assert.ok(described.includes(message));
      assert.match(described, /Choose Files.*folder/);
      assert.ok(await el(".sm-submit").isDisabled());
    }
    await checkPicker(/collection name and check/);
    await el("#folderName").fill("Cancelled");
    await checkPicker(/^Check the folder review box/);
    await el("#folderName").fill("   ");
    await checkPicker(/collection name and check/);
    await el("#curated").press("Space");
    await checkPicker(/^Enter a collection name\.$/);
    await el("#folderName").fill("Cancelled");
    await checkPicker(/^Choose a folder/, false);
    await el("#curated").press("Space");
    await checkPicker(/^Check the folder review box/);
    await el("#curated").press("Space");
    await checkPicker(/^Choose a folder/, false);
    await p.keyboard.press("Tab");
    assert.ok(await picker.evaluate((e) => e === document.activeElement));
    const session = await p.context().newCDPSession(p);
    await session.send("Page.enable");
    await session.send("Page.setInterceptFileChooserDialog", {
      enabled: true,
      cancel: true,
    });
    await click("#directory");
    await el("#scanStatus").getByText("Selection dismissed.").waitFor();
    assert.equal(
      await p.evaluate(() => document.activeElement.id),
      "directory",
    );
    await session.detach();
    await pressEscape();
    async function pressEscape() {
      await p.keyboard.press("Escape");
    }
    await probe("before");
    await add();
    assert.ok(await el("#approve").isDisabled(), "Nothing selected on arrival");
    const all = el("#folderAll");
    const south = p.getByRole("checkbox", {
      name: "Select folder south",
      exact: true,
    });
    await south.press("Space");
    assert.ok(await all.evaluate((e) => e.indeterminate));
    await p
      .getByRole("checkbox", {
        name: "Select file south/README.md",
        exact: true,
      })
      .uncheck();
    assert.ok(await south.evaluate((e) => e.indeterminate));
    await all.check();
    assert.ok(await el("#approve").isEnabled());
    async function audit(stage) {
      const problems = await p.evaluate(async () => {
        const v = (
          await window.axe.run({
            runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          })
        ).violations;
        const failures = v.map((x) => [x.id, x.nodes.map((n) => n.target)]);
        for (const e of document.querySelectorAll(
          "html,#bar,#main,#askForm,dialog[open],#folder,#scope,#review,.nx-answer",
        ))
          if (e.scrollWidth > e.clientWidth + 1)
            failures.push([e.id || e.tagName, e.scrollWidth, e.clientWidth]);
        return failures;
      });
      assert.deepEqual(problems, [], stage + JSON.stringify(problems));
    }
    for (const [w, h] of [
      [1440, 900],
      [820, 1024],
      [390, 844],
      [640, 1400],
      [320, 700],
    ]) {
      for (const zoom of w === 320 ? [1] : [1, 2]) {
        await p.setViewportSize({ width: w / zoom, height: h / zoom });
        for (const dark of [false, true]) {
          await p.evaluate(
            (d) => document.body.classList.toggle("nx-dark", d),
            dark,
          );
          await audit([w, zoom, dark].join("/"));
          if (zoom === 1) await snap(p, "review-" + w + (dark ? "-dark" : ""));
        }
      }
    }
    await p.setViewportSize({ width: 1440, height: 900 });
    await p.evaluate(() => document.body.classList.remove("nx-dark"));
    assert.equal(
      await el("#directory").isVisible(),
      false,
      "Reviewed folder should replace the native empty-file prompt",
    );
    console.log("Review axe and width matrix passed");
    const preview = await el("#modal").textContent();
    for (const literal of [
      "north/README.md",
      "south/README.md",
      "70 bytes",
      "3 skipped",
      "14 document slots",
      "73085735bae8f65d1ead297b98000b080501f70913a14264b6aecee4d12e5d5b",
    ])
      assert.ok(preview.includes(literal), literal);
    assert.doesNotMatch(preview, /restricted|synthetic-example/);
    assert.equal(await el(".nx-docs > *").count(), 3);
    console.log(
      "A: actual directory input, 3 eligible 70 bytes, 3 skipped, no early save",
    );

    async function approve() {
      await click("#approve");
      await el("#modal").waitFor({ state: "hidden" });
    }
    await approve();
    assert.equal(await el(".nx-docs > *").count(), 4);
    console.log("one approved collection");
    const ask = async (q) => {
      await el("#question").fill(q);
      await el("#question").press("Enter");
    };
    const only = async (i) => {
      await act("doc:" + i);
      await act("only:" + i);
    };
    await only(3);
    await ask("Orchid");
    await snap(p, "search");
    const saved = await el(".nx-answer").textContent();
    for (const exit of ["Escape", "Cancel", "Close Add Source"]) {
      await act("add");
      await p.check('[value="paste"]');
      await p.fill("#name", "Draft");
      await p.fill("#body", "Unreviewed text.");
      if (exit === "Escape") await p.keyboard.press("Escape");
      else await p.getByRole("button", { name: exit, exact: true }).click();
      assert.equal(await el(".nx-answer").textContent(), saved);
      assert.match(await el("#scope").textContent(), /Field notes/);
      assert.equal(await el(".nx-docs > *").count(), 4);
    }
    for (const [i, start, end] of [
      [0, 18, 31],
      [1, 35, 48],
    ]) {
      await act("cite:" + i);
      if (i === 1) await snap(p, "citation");
      const text = await el("#modal").textContent();
      assert.ok(
        text.includes(
          "Line " + (i + 2) + " · bytes [" + start + "," + end + ")",
        ),
      );
      assert.ok(
        text.includes(
          "6568e3b857473eff58ff8ba424d43d1a03603214633d68fd7366cc3137712f29",
        ),
      );
      assert.equal(
        await el("#modal pre").textContent(),
        readFileSync(join(dir, "south/README.md"))
          .subarray(start, end)
          .toString(),
      );
      await act("close");
    }
    await ask("MissingQWZT99");
    assert.match(await el(".nx-answer").textContent(), /No matching/);
    await ask("Spare");
    assert.match(await el(".nx-answer").textContent(), /Spare note/);
    console.log(
      "Both original byte slices, miss and browser-only marker verified",
    );
    await probe("during");
    write("south/README.md", original.replaceAll("Orchid", "Violet"));
    rmSync(join(dir, "south/guide.txt"));
    write("south/new.txt", "New note.");
    async function refresh() {
      await act("doc:3");
      await act("refresh:1");
      await el("#curated").check();
      await el("#directory").setInputFiles(dir);
      await el("#approve").waitFor();
      assert.ok(await el("#approve").isDisabled());
      await el("#folderAll").check();
    }
    await refresh();
    await snap(p, "refresh");
    assert.match(
      await el("#review").textContent(),
      /1 added · 1 changed · 1 removed · 1 unchanged/,
    );
    await approve();
    assert.match(await el("#notice").textContent(), /2 indexed · 1 reused/);
    for (const q of ["Orchid", "Spare"]) {
      await ask(q);
      assert.match(await el(".nx-answer").textContent(), /No matching/);
    }
    await ask("Violet");
    assert.match(await el(".nx-answer").textContent(), /Violet opens/);
    console.log("A to B changes verified, 1 reused and 2 indexed");
    await act("cite:0");
    await act("withdraw:1");
    await act("confirm:1");
    assert.doesNotMatch(
      await el("body").innerHTML(),
      /Field notes|Violet opens/,
    );
    await ask("Violet");
    assert.match(await el("#askError").textContent(), /unavailable/);
    console.log("Withdrawal from open citation and refusal verified");

    await probe("after");
    const bad = join(tmp, "Unsupported");
    mkdirSync(bad);
    writeFileSync(join(bad, "diagram.svg"), "<svg/>");
    async function keyButton(action) {
      const b = el('[data-action="' + action + '"]').first();
      await b.focus();
      await p.keyboard.press("Enter");
    }
    const press = (k) => p.keyboard.press(k);
    await act("unScope");
    for (const w of [1440, 820, 390]) {
      await p.setViewportSize({
        width: w,
        height: w === 390 ? 844 : w === 820 ? 1024 : 900,
      });
      await press("Control+k");
      await press("a");
      await el("#query").fill("Add source");
      await press("Enter");
      await press("Tab");
      await press("Tab");
      assert.ok(await p.locator("input[value=files]:focus").count());
      await press("ArrowDown");
      await press("Tab");
      assert.ok(
        await el("#folderName").evaluate((n) => n === document.activeElement),
      );
      await p.keyboard.type("Orchid file set");
      await press("Tab");
      await press("Space");
      await press("Tab");
      assert.equal(
        await p.evaluate(() => document.activeElement.id),
        "directory",
      );
      const chooser = p.waitForEvent("filechooser");
      await press("Enter");
      await (await chooser).setFiles(bad);
      await el("#problem")
        .getByText(/No eligible/)
        .waitFor();
      assert.equal(
        await p.evaluate(() => document.activeElement.id),
        "problem",
      );
      await audit("empty");
      if (w === 390) await snap(p, "empty");
      await el("#directory").setInputFiles(dir);
      await el("#approve").waitFor();
      await press("Tab");
      assert.ok(
        await el("#folderAll").evaluate((e) => document.activeElement === e),
      );
      await press("Space");
      for (
        let i = 0;
        i < 22 &&
        !(await el("#approve").evaluate((b) => document.activeElement === b));
        i++
      )
        await press("Tab");
      assert.ok(
        await el("#approve").evaluate(
          (b) =>
            document.activeElement === b &&
            getComputedStyle(b).outlineStyle !== "none",
        ),
      );
      await press("Enter");
      await el("#modal").waitFor({ state: "hidden" });
      await press("Control+k");
      await el("#query").fill("Orchid file set");
      await press("Enter");
      await keyButton("only:3");
      await ask("Violet");
      await audit("answer");
      await keyButton("cite:1");
      await audit("citation");
      if (w === 390) await snap(p, "mobile-citation");
      await press("Escape");
      assert.ok(
        await el('[data-action="cite:1"]').evaluate(
          (b) => document.activeElement === b,
        ),
      );
      await keyButton("cite:1");
      await el("#modal [data-action^='withdraw:']").press("Enter");
      await press("Tab");
      await press("Enter");
      await el("#modal").waitFor({ state: "hidden" });
      assert.ok(
        await p.evaluate(
          () => document.activeElement.getAttribute("data-action") === "add",
        ),
      );
      await keyButton("unScope");
      console.log("Keyboard, recovery, focus and removal", w);
    }

    await p.setViewportSize({ width: 1440, height: 900 });
    write("large.md", "Line. ".repeat(1001));
    await add("Chosen subset");
    await all.check();
    assert.ok(await el("#approve").isDisabled());
    assert.match(await el("#problem").textContent(), /1,000 passages/);
    await audit("over budget");
    await snap(p, "over-budget");
    await all.uncheck();
    await south.check();
    await p
      .getByRole("checkbox", { name: "Select file south/new.txt" })
      .uncheck();
    assert.match(await el("#folderTotals").textContent(), /^1 selected/);
    await audit("subset");
    await snap(p, "subset");
    await approve();
    assert.match(await el("#notice").textContent(), /1 indexed/);
    await act("doc:3");
    assert.match(await el("#modal").textContent(), /south\/README.md/);
    assert.doesNotMatch(
      await el("#modal").textContent(),
      /north\/|new.txt|large.md/,
    );
    await act("only:3");
    await ask("North");
    assert.match(await el(".nx-answer").textContent(), /No matching/);
    await ask("Violet");
    assert.match(await el(".nx-answer").textContent(), /Violet opens/);
    await act("cite:0");
    assert.match(await el("#modal").textContent(), /south\/README\.md/);
    assert.match(await el("#modal").textContent(), /Line 2 · bytes \[18,31\)/);
    assert.equal(
      await el("#modal pre").textContent(),
      readFileSync(join(dir, "south/README.md")).subarray(18, 31).toString(),
    );
    await act("close");
    rmSync(join(dir, "large.md"));
    console.log("Overage corrected and only the chosen child searchable");
    if (evidence) await measure(browser, url, tmp, dir);
    assert.deepEqual(errors, []);
    assert.deepEqual(transfers, []);
  } finally {
    await browser?.close();
    server.close();
    rmSync(tmp, { recursive: true, force: true });
  }
}
if (import.meta.main) await checkCollection();
async function measure(browser, url, tmp, dir) {
  const large = join(tmp, "Maximum");
  mkdirSync(large);
  for (let i = 0; i < 16; i++) writeFileSync(join(large, i + ".txt"), "Short.");
  const chars =
    100000 -
    1271 +
    (
      "North only." +
      "\uFEFFCafé 🍐.\r\n  Orchid opens.\r\n  Orchid opens." +
      "Spare note."
    ).length;
  const prefix = "Row. ".repeat(964);
  writeFileSync(
    join(large, "last.md"),
    prefix + "a".repeat(chars - 96 - prefix.length),
  );
  const p = await browser.newPage();
  p.setDefaultTimeout(10000);
  await p.goto(url);
  await p.evaluate(() => {
    const read = FileReader.prototype.readAsArrayBuffer;
    let live = 0;
    window.reads = { peak: 0, count: 0 };
    FileReader.prototype.readAsArrayBuffer = function (f) {
      window.reads.count++;
      window.reads.peak = Math.max(++live, window.reads.peak);
      this.addEventListener("loadend", () => live--, {
        once: true,
        capture: true,
      });
      return read.call(this, f);
    };
  });
  const act = (a) =>
    p
      .locator('[data-action="' + a + '"]')
      .first()
      .click();
  for (const [label, path] of [
    ["A", dir],
    ["maximum", large],
  ]) {
    await act("add");
    await p.check('[value="folder"]');
    await p.fill("#folderName", label);
    await p.check("#curated");
    const start = performance.now();
    await p.locator("#directory").setInputFiles(path);
    await p.waitForSelector("#approve, #problem:not(:empty)");
    const scan = performance.now() - start;
    assert.equal(await p.textContent("#problem"), "");
    await p.check("#folderAll");
    if (label === "maximum")
      assert.match(
        await p.textContent("#review"),
        /0 document slots.*1000\/1,000 passages.*100000\/100,000/,
      );
    const ready = performance.now();
    await p.click("#approve");
    await p.locator("#modal").waitFor({ state: "hidden" });
    const index = performance.now() - ready;
    const stats = await p.evaluate(() => window.reads);
    assert.equal(stats.peak, 1);
    assert.equal(await p.locator(".nx-docs > *").count(), 4);
    console.log(
      label,
      "scan and index end-to-end ms",
      Math.round(scan),
      Math.round(index),
      stats,
    );
    await act("doc:3");
    const id = label === "A" ? 1 : 2;
    await act("withdraw:" + id);
    await act("confirm:" + id);
  }
  await act("add");
  await p.check('[value="folder"]');
  await p.fill("#folderName", "Interrupted");
  await p.check("#curated");
  await p.evaluate(() => {
    const read = FileReader.prototype.readAsArrayBuffer;
    FileReader.prototype.readAsArrayBuffer = function (file) {
      FileReader.prototype.readAsArrayBuffer = read;
      window.held = this;
    };
  });
  await p.locator("#directory").setInputFiles(dir);
  await p.waitForFunction(() => window.held !== undefined);
  await snap(p, "pending");
  const start = performance.now();
  await p.keyboard.press("Escape");
  await p.locator("#modal").waitFor({ state: "hidden" });
  assert.equal(await p.locator(".nx-docs > *").count(), 3);
  console.log("cancel to closed ms", Math.round(performance.now() - start));
  await act("add");
  await p.check('[value="folder"]');
  await p.fill("#folderName", "Retry");
  await p.check("#curated");
  await p.evaluate(() => {
    const read = FileReader.prototype.readAsArrayBuffer;
    FileReader.prototype.readAsArrayBuffer = function () {
      FileReader.prototype.readAsArrayBuffer = read;
      this.onerror();
    };
  });
  await p.locator("#directory").setInputFiles(dir);
  await p
    .locator("#problem")
    .getByText(/Cannot verify/)
    .waitFor();
  await snap(p, "denied");
  await p.locator("#directory").setInputFiles(dir);
  await p.check("#folderAll");
  await p.click("#approve");
  await p.locator("#modal").waitFor({ state: "hidden" });
  await p.reload();
  assert.equal(await p.locator(".nx-docs > *").count(), 3);
  await p.close();
}
