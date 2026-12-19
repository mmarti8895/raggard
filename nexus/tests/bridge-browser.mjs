import assert from "node:assert/strict";
import { once } from "node:events";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { chromium } from "playwright";
import { createWorkspace, lookup } from "../connected.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { digest } from "../agents/keywords.mjs";

const dir = mkdtempSync(join(tmpdir(), "nexus-review-"));
const git = (...args) =>
  execFileSync("git", args, { encoding: "utf8", timeout: 5000 }).trimEnd();
const root = dirname(resolve(git("rev-parse", "--git-common-dir")));
const commit = "cdd3c1a17984dd1655328ba09eb8929b6a2db2c1";
const file = "ARCHITECTURE.md";
const source = execFileSync("git", ["cat-file", "blob", commit + ":" + file], {
  timeout: 5000,
});
const browser = await chromium.launch({ executablePath: process.env.CHROME });
console.log(browser.version(), commit);
try {
  for (const [device, width, height] of [
    ["desktop", 1440, 900],
    ["tablet", 820, 1024],
    ["phone", 390, 844],
  ]) {
    const path = join(dir, device + ".json");
    onboard([
      "--repo",
      root,
      "--commit",
      commit,
      "--include",
      file,
      "--indexed",
      "--output",
      path,
    ]);
    let clock = 0,
      withdraw = false,
      hold = false;
    const started = Promise.withResolvers(),
      stopped = Promise.withResolvers();
    const { server, code } = createWorkspace(path, {
      now: () => clock,
      async run(data, signal) {
        if (hold) {
          started.resolve();
          await once(signal, "abort");
          stopped.resolve();
          throw Error("Cancelled");
        }
        const rows = await lookup(data, signal);
        if (withdraw) writeFileSync(path, "{}");
        return rows;
      },
    });
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    const origin = "http://127.0.0.1:" + server.address().port;
    const p = await browser.newPage({ viewport: { width, height } });
    try {
      const errors = [];
      p.setDefaultTimeout(10000);
      p.on("pageerror", (e) => errors.push(e.message));
      p.on("request", (r) => {
        if (!r.url().startsWith(origin + "/")) errors.push("nonlocal");
      });
      await p.addInitScript({
        path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
      });
      const status = (text) =>
        p.locator("#status", { hasText: text }).waitFor();
      async function inspect(name) {
        assert.deepEqual(
          await p.evaluate(async () =>
            (
              await window.axe.run({
                runOnly: [
                  "wcag2a",
                  "wcag2aa",
                  "wcag21a",
                  "wcag21aa",
                  "wcag22aa",
                ],
              })
            ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
          ),
          [],
        );
        assert.ok(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        assert.equal(await p.inputValue("#code"), "");
        await p.screenshot({
          path: "screenshots/bridge/" + device + "-" + name + ".png",
          fullPage: true,
        });
      }
      await p.goto(origin);
      await inspect("pair");
      await p.fill("#code", code);
      if (device === "tablet") await p.press("#code", "Enter");
      else await p.click("#connect");
      await status("Connected");
      async function ask(query) {
        await p.fill("#query", query);
        await p.press("#query", "Enter");
      }
      await ask("nonexistentword");
      await status("No matches");
      await inspect("empty");
      await ask('"exact"');
      await status("plain keywords");
      await inspect("error");
      hold = true;
      await ask("authoritative");
      await p.locator("#stop").waitFor();
      await started.promise;
      await p.click("#stop");
      await stopped.promise;
      hold = false;
      await status("Stopped");
      await inspect("stopped");
      const times = [];
      for (let i = 0; i < (device === "desktop" ? 5 : 1); i++) {
        await p.fill("#query", "authoritative");
        const start = performance.now();
        await p.press("#query", "Enter");
        await status("Matching");
        const button = p.locator("#results article button").first();
        await p.keyboard.press("Tab");
        assert.equal(
          await p.evaluate(() => document.activeElement.id),
          "search",
        );
        await p.keyboard.press("Tab");
        assert.ok(
          await button.evaluate(
            (b) => b === document.activeElement && b.matches(":focus-visible"),
          ),
        );
        const checked = p.waitForResponse(origin + "/workspace/citation");
        await p.keyboard.press("Enter");
        await status("Citation checked");
        times.push(Math.round(performance.now() - start));
        const row = await (await checked).json();
        assert.equal(row.commit, commit);
        assert.equal(row.path, file);
        assert.equal(row.source_sha256, digest(source));
        assert.equal(
          source.subarray(row.start_byte, row.end_byte).toString(),
          row.text,
        );
        assert.equal(
          source.subarray(0, row.start_byte).toString().split("\n").length,
          row.line,
        );
        assert.equal(await p.textContent("#citation pre"), row.text);
        assert.equal(
          await p.locator("article:has(#citation) pre:visible").count(),
          1,
        );
        assert.ok(
          await p
            .locator("#dismiss")
            .evaluate(
              (b) =>
                b === document.activeElement && b.matches(":focus-visible"),
            ),
        );
        if (i === 0) await inspect("checked");
        await p.keyboard.press("Enter");
        assert.ok(await button.evaluate((b) => b === document.activeElement));
      }
      console.log(device, "to checked citation ms", times);
      await inspect("retry");
      await p.click("#search");
      await status("Matching");
      await p.locator("#results article button").first().click();
      await status("Citation checked");
      await p.click("#dismiss");
      assert.equal(await p.locator("#citation").count(), 0);
      if (device === "desktop") withdraw = true;
      if (device === "tablet") clock = 900000;
      if (device === "phone") {
        await p.click("#close");
        await status("Session closed");
      } else {
        await p.locator("#results article button").first().click();
        await status("Access expired");
      }
      assert.equal(await p.textContent("#results"), "");
      await inspect(device === "phone" ? "closed" : "denied");
      assert.deepEqual(errors, []);
    } finally {
      await p.close();
      server.close();
    }
  }
} finally {
  await browser.close();
  rmSync(dir, { recursive: true, force: true });
}
