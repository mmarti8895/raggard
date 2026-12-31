import assert from "node:assert/strict";
import { createHash } from "node:crypto";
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
    let batchNumber = 0,
      clock = 0;
    const workspace = createWorkspace(path, {
      now: () => clock,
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
    const focus = async (id) =>
      assert.equal(await p.evaluate(() => document.activeElement.id), id);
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
      const response = p.waitForResponse(origin + "/workspace/preview");
      await click("preview");
      assert.equal((await response).status(), 200);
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
    assert.match(
      await p.innerText("#prune"),
      /Changed or missing files leave search immediately\. Cancel keeps them out\./,
    );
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
    assert.match(
      await p.innerText("#changes"),
      /156 added.*0 changed.*0 unchanged.*0 removed/,
    );
    assert.match(await p.innerText("#revision"), /0 files searchable/);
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
    await p.click("#files > summary");
    const withdraw = p.getByRole("button", { name: /Withdraw .*c\.md$/ });
    await withdraw.focus();
    await capture("files");
    await press("Enter");
    await status("File withdrawn");
    await focus("sources-title");
    assert.equal(await p.textContent("#results"), "");
    await p.click("#files summary");
    await search("withdrawthis", "No matches");
    await capture("denied");
    const active = await p.textContent("#revision code");
    if (device === "desktop") {
      await p.route(
        origin + "/workspace/progress",
        (route) => route.abort("internetdisconnected"),
        { times: 1 },
      );
      await click("preview");
      await status("Workspace offline");
      await focus("preview");
      assert.ok(await p.isHidden("#confirm"));
      assert.equal(await p.textContent("#files ul"), "");
      await capture("offline");
    }
    put("a.md", "Editeditem.");
    unlinkSync(join(folder, "b.md"));
    await preview();
    assert.match(
      await p.innerText("#changes"),
      /0 added.*1 changed.*153 unchanged.*1 removed/,
    );
    assert.match(await p.innerText("#revision"), /153 files searchable/);
    assert.equal(await p.locator("#files li", { hasText: "b.md" }).count(), 0);
    await capture("comparison");
    if (device === "desktop") {
      await p.evaluate(() => {
        document.documentElement.style.zoom = "2";
      });
      await capture("zoom");
      await p.evaluate(() => {
        document.documentElement.style.zoom = "";
      });
    }
    interrupt = true;
    await focus("confirm");
    await press("Enter");
    await p.locator("#progress").waitFor();
    assert.match(await p.textContent("#summary"), /128 indexed/);
    await capture("progress");
    await focus("cancel");
    assert.ok(
      await p.locator("#cancel").evaluate((b) => b.matches(":focus-visible")),
    );
    await press("Enter");
    await status("Indexing cancelled");
    interrupt = false;
    await focus("preview");
    assert.match(await p.innerText("#status"), /153 files searchable/);
    assert.equal(await p.textContent("#revision code"), active);
    await capture("stopped");
    await preview();
    drift = true;
    await click("confirm");
    await status("Index incomplete");
    drift = false;
    await focus("preview");
    assert.ok(await p.isHidden("#confirm"));
    assert.equal(await p.textContent("#files ul"), "");
    assert.equal(await p.textContent("#revision code"), active);
    assert.match(await p.innerText("#revision"), /153 files searchable/);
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
    await press("Enter");

    // A live note can change between a search and the human's citation check.
    // Use the default lexical workflow (no embeddings or generation needed).
    await search("editeditem", "Matching");
    const oldExcerpt = await p.locator("#results article pre").textContent();
    assert.match(oldExcerpt, /Editeditem/);
    const liveNote = "Résumé.\r\nEditeditem revised.";
    assert.notEqual(oldExcerpt, "Editeditem revised.");
    put("a.md", liveNote);
    await press("Tab");
    await press("Tab");
    const rejected = p.waitForResponse(origin + "/workspace/citation");
    await press("Enter");
    const denial = await rejected;
    assert.equal(denial.status(), 409);
    assert.deepEqual(await denial.json(), { error: "Request refused." });
    await status("preview again before indexing");
    assert.equal(await p.textContent("#results"), "");
    assert.equal(await p.locator("#citation").count(), 0);
    assert.ok(await p.isDisabled("#query"));
    await focus("preview");
    await capture("stale-citation");

    await preview();
    await click("confirm");
    await status("Index ready");
    await search("editeditem", "Matching");
    assert.equal(
      await p.locator("#results article pre").textContent(),
      "Editeditem revised.",
    );
    await press("Tab");
    await press("Tab");
    const reopenedNote = p.waitForResponse(origin + "/workspace/citation");
    await press("Enter");
    await status("Citation checked");
    const newNote = await (await reopenedNote).json();
    const raw = Buffer.from(liveNote, "utf8");
    assert.equal(newNote.kind, "folder");
    assert.equal(newNote.path, "a.md");
    assert.equal(newNote.line, 2);
    assert.equal(newNote.start_byte, Buffer.byteLength("Résumé.\r\n"));
    assert.equal(newNote.end_byte, raw.length);
    assert.equal(
      newNote.source_sha256,
      createHash("sha256").update(raw).digest("hex"),
    );
    assert.equal(
      raw.subarray(newNote.start_byte, newNote.end_byte).toString("utf8"),
      newNote.text,
    );
    assert.equal(await p.textContent("#citation pre"), newNote.text);
    await capture("refreshed-citation");
    await press("Enter");
    await check("gitlast", 2, "git");
    await press("Enter");
    if (device === "phone") {
      clock = 900000;
      await click("preview");
      await status("Access expired");
      await focus("code");
      assert.ok(await p.isHidden("#sources"));
      await capture("expired");
    } else {
      await click("close");
      await status("Session closed");
    }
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
