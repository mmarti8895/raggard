import assert from "node:assert/strict";
import { once } from "node:events";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { symlinkSync, chmodSync, unlinkSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright";
import { createWorkspace, lookup } from "../connected.mjs";
import { sourceFixture } from "./source-fixture.mjs";

async function denyRead(file) {
  if (process.platform !== "win32") {
    chmodSync(file, 0);
    return () => chmodSync(file, 0o600);
  }
  const child = spawn(
    "powershell.exe",
    [
      "-NoProfile",
      "-NonInteractive",
      "-Command",
      '$f=[IO.File]::Open($env:RG_TEST_FILE,"Open","Read","None");try{[Console]::WriteLine("locked");[Console]::ReadLine()}finally{$f.Dispose()}',
    ],
    {
      env: { ...process.env, RG_TEST_FILE: file },
      windowsHide: true,
      timeout: 120000,
    },
  );
  const exited = once(child, "exit");
  const [data] = await once(child.stdout, "data", {
    signal: AbortSignal.timeout(5000),
  });
  assert.match(String(data), /locked/);
  return async () => {
    child.stdin.end("\n");
    await exited;
  };
}

const browser = await chromium.launch({ executablePath: process.env.CHROME });
console.log(browser.version());
async function review(device, width, height, iteration) {
  const fixture = sourceFixture();
  const { path, folder, put, dir } = fixture;
  let release, server, p;
  try {
    put("locked.md", "Lockeditem.");
    release = await denyRead(join(folder, "locked.md"));
    symlinkSync(dir, join(folder, "outside"), "junction");
    let interrupt = false,
      drift = false;
    let batchNumber = 0;
    const workspace = createWorkspace(path, {
      async run(data, signal) {
        if (!data.query && !data.build) batchNumber = 0;
        if (data.build && ++batchNumber === 2) {
          if (interrupt) {
            await once(signal, "abort", { signal: AbortSignal.timeout(8500) });
            throw Error("cancelled");
          }
          if (drift) put("a.md", "Editeditem at the last minute.");
        }
        return lookup(data, signal);
      },
    });
    server = workspace.server;
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    const origin = "http://127.0.0.1:" + server.address().port;
    p = await browser.newPage({ viewport: { width, height } });
    p.setDefaultTimeout(12000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("request", (request) => {
      if (!request.url().startsWith(origin + "/"))
        errors.push("outside request");
    });
    await p.addInitScript({
      path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
    });
    const status = (text) => p.locator("#status", { hasText: text }).waitFor();
    const click = (id) => p.click("#" + id);
    const press = (key) => p.keyboard.press(key);
    async function capture(name) {
      assert.equal(await p.inputValue("#code"), "");
      assert.equal(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        true,
      );
      assert.deepEqual(
        await p.evaluate(async () =>
          (
            await window.axe.run({
              runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
            })
          ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
        ),
        [],
      );
      assert.doesNotMatch(
        await p.innerText("body"),
        /hidden.md|private.md|locked.md|synthetic-example/,
      );
      await p.screenshot({
        path: "screenshots/sources/" + device + "-" + name + ".png",
        fullPage: true,
      });
    }
    async function preview() {
      await click("preview");
      await p.waitForSelector("#confirm");
    }
    async function search(query, expected) {
      await p.fill("#query", query);
      await press("Enter");
      await status(expected);
    }
    async function check(term, line, kind) {
      await search(term, "Matching");
      await press("Tab");
      await press("Tab");
      assert.ok(
        await p
          .locator("#results article button")
          .first()
          .evaluate(
            (b) => b === document.activeElement && b.matches(":focus-visible"),
          ),
      );
      const pending = p.waitForResponse(origin + "/workspace/citation");
      await press("Enter");
      await status("Citation checked");
      const row = await (await pending).json();
      assert.equal(row.kind, kind);
      assert.equal(row.line, line);
      assert.equal(row.path, kind === "git" ? "z/README.md" : "z.txt");
      assert.equal(row.rootLabel, kind === "git" ? "1. checkout" : "2. notes");
      assert.equal(
        row.commit,
        kind === "git"
          ? fixture.roots[0].commit
          : await p.textContent("#roots li:nth-child(2) code"),
      );
      assert.match(row.text, new RegExp(term, "i"));
      assert.equal(await p.textContent("#citation pre"), row.text);
      return row;
    }
    await p.goto(origin);
    await p.fill("#code", workspace.code);
    await press("Enter");
    await status("Connected");
    assert.ok(await p.isDisabled("#query"));
    if (!iteration) await capture("empty");
    assert.equal(await p.evaluate(() => document.activeElement.id), "preview");
    await press("Enter");
    await p.waitForSelector("#confirm");
    assert.equal(await p.evaluate(() => document.activeElement.id), "confirm");
    assert.match(
      await p.textContent("#summary"),
      /156 eligible.*156 queued.*6 skipped/,
    );
    assert.match(await p.textContent("#skipped"), /unreadable/);
    assert.equal(
      await p.locator("#files li", { hasText: "Same name" }).count(),
      3,
    );
    if (!iteration) await capture("preview");
    const start = performance.now();
    await press("Enter");
    await status("Index ready");
    const elapsed = Math.round(performance.now() - start);
    const saved = await check("folderlast", 1001, "folder");
    console.log(device, iteration + 1, elapsed, "ms", fixture.roots[0].commit);
    if (iteration) {
      assert.deepEqual(errors, []);
      return;
    }
    await capture("checked");
    await press("Enter");
    const reopened = p.waitForResponse(origin + "/workspace/citation");
    await press("Enter");
    assert.deepEqual(await (await reopened).json(), saved);
    await p.waitForSelector("#dismiss");
    assert.equal(await p.textContent("#citation pre"), saved.text);
    await press("Enter");
    await check("gitlast", 2, "git");
    await capture("focus");
    await press("Enter");
    await search("withdrawthis", "Matching");
    await p.click("#files summary");
    await p.getByRole("button", { name: /Withdraw .*c\.md$/ }).click();
    await status("File withdrawn");
    assert.equal(await p.textContent("#results"), "");
    await p.click("#files summary");
    await search("withdrawthis", "No matches");
    await capture("denied");
    const active = await p.textContent("#revision");
    put("a.md", "Editeditem.");
    unlinkSync(join(folder, "b.md"));
    await preview();
    interrupt = true;
    await click("confirm");
    await p.locator("#progress").waitFor();
    assert.match(await p.textContent("#summary"), /128 indexed/);
    await capture("progress");
    await click("cancel");
    await status("Indexing cancelled");
    interrupt = false;
    assert.equal(await p.textContent("#revision"), active);
    await capture("stopped");
    await preview();
    drift = true;
    await click("confirm");
    await status("Index incomplete");
    drift = false;
    assert.equal(await p.textContent("#revision"), active);
    await capture("failed");
    await preview();
    await click("confirm");
    await status("Index ready");
    assert.match(await p.textContent("#summary"), /154 indexed.*153 reused/);
    await search("deletebefore", "No matches");
    await search("editeditem", "Matching");
    await p.click("#results button");
    await status("Citation checked");
    await capture("retry");
    await press("Enter");
    await check("folderlast", 1001, "folder");
    await capture("rechecked");
    await click("close");
    await status("Session closed");
    assert.equal(await p.textContent("#results"), "");
    assert.deepEqual(errors, []);
  } catch (error) {
    if (p)
      console.log(
        device,
        await p.textContent("#status"),
        await p.textContent("#summary"),
      );
    throw error;
  } finally {
    await p?.close();
    server?.close();
    await release?.();
    fixture.cleanup();
  }
}
try {
  for (const view of [
    ["desktop", 1440, 900],
    ["tablet", 820, 1024],
    ["phone", 390, 844],
  ])
    await review(...view, 0);
  if (process.argv.includes("--timings"))
    for (let i = 1; i < 5; i++) await review("desktop", 1440, 900, i);
} finally {
  await browser.close();
}
