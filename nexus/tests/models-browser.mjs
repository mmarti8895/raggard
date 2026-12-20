import assert from "node:assert/strict";
import { once } from "node:events";
import { createRequire } from "node:module";
import { join } from "node:path";
import { chromium } from "playwright";
import { createWorkspace } from "../connected.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { sourceFixture } from "./source-fixture.mjs";
import { isolatedModel } from "./isolated-model.mjs";

const browser = await chromium.launch({ executablePath: process.env.CHROME });
console.log(browser.version());
const before = process.argv.includes("--before");
async function review(device, width, height) {
  const fixture = sourceFixture();
  const path = join(fixture.dir, "pinned.json");
  const { root, commit } = fixture.roots[0];
  let runtime, server, p;
  try {
    onboard([
      "--repo",
      root,
      "--commit",
      commit,
      "--include",
      "z/README.md",
      "--indexed",
      "--output",
      path,
    ]);
    runtime = await isolatedModel();
    const { server: workspace, code } = createWorkspace(path, {
      generatorPort: runtime.port,
    });
    server = workspace;
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    const origin = "http://127.0.0.1:" + server.address().port;
    const size = { width, height };
    const recording = !before && device === "desktop";
    p = await browser.newPage({
      viewport: size,
      ...(recording
        ? { recordVideo: { dir: "screenshots/models", size } }
        : {}),
    });
    p.setDefaultTimeout(15000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("request", (r) => {
      if (!r.url().startsWith(origin + "/")) errors.push("outside request");
    });
    await p.addInitScript({
      path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
    });
    const status = (text) =>
      p.locator("#model-status", { hasText: text }).waitFor();
    const press = (key) => p.keyboard.press(key);
    async function inspect(name) {
      assert.equal(await p.inputValue("#code"), "");
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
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
      await p.screenshot({
        path: "screenshots/models/" + device + "-" + name + ".png",
        fullPage: true,
      });
    }
    await p.goto(origin);
    await p.evaluate((value) => {
      const input = document.getElementById("code");
      input.value = value;
      input.form.requestSubmit();
      if (input.value) throw Error("pairing failed");
    }, code);
    await p.locator("#status", { hasText: "Connected" }).waitFor();
    await press("Shift+Tab");
    await press("Enter");
    await p.waitForSelector("#model");
    assert.equal(await p.inputValue("#model"), "");
    if (!before) await inspect("empty");
    await press("Tab");
    await press("ArrowDown");
    await status("Ready to test");
    const id = await p.inputValue("#model");
    assert.equal(
      await p.textContent("#model-endpoint"),
      "http://127.0.0.1:" + runtime.port,
    );
    assert.equal(await p.textContent("#model-id"), id);
    await press("Tab");
    assert.ok(
      await p
        .locator("#test-model")
        .evaluate(
          (b) => b === document.activeElement && b.matches(":focus-visible"),
        ),
    );
    if (!before) await inspect("focus");
    const prompt = await p.textContent("#model-prompt");
    async function attempt() {
      const count = runtime.trace.length;
      const start = performance.now();
      await p.press("#test-model", "Enter");
      await status("Connected. Model reply");
      const elapsed = Math.round(performance.now() - start);
      assert.equal(runtime.trace.length, count + 1);
      const { body, data } = runtime.trace.at(-1);
      assert.deepEqual(body.messages, [{ role: "user", content: prompt }]);
      assert.equal(body.max_tokens, 32);
      assert.ok(body.model.startsWith(id + "-"));
      assert.equal(data.usage.prompt_tokens_details.cached_tokens, 0);
      assert.equal(
        data.choices[0].message.content,
        await p.innerText("#model-reply"),
      );
      assert.match(data.choices[0].message.content, /^blue\.?$/i);
      console.log(
        device,
        elapsed,
        "ms",
        data.usage.total_tokens,
        "tokens",
        Math.round(data.timings.prompt_ms + data.timings.predicted_ms),
        "ms compute",
      );
    }
    await attempt();
    if (before) {
      await inspect("before");
      return;
    }
    await inspect("connected");
    if (device === "desktop") for (let i = 1; i < 5; i++) await attempt();
    const received = runtime.holdNext();
    await p.click("#test-model");
    await received;
    await p.click("#disconnect");
    await status("Disconnected");
    runtime.release();
    assert.equal(await p.textContent("#model-reply"), "");
    await inspect("stopped");
    await p.selectOption("#model", id);
    await status("Ready to test");
    const delayed = runtime.holdNext();
    await p.click("#test-model");
    await delayed;
    await status("Test timed out");
    runtime.release();
    await inspect("timeout");
    await attempt();
    await inspect("retry");
    await runtime.close();
    runtime = null;
    await p.click("#test-model");
    await status("Model unavailable");
    await p.fill("#query", "gitlast");
    await p.press("#query", "Enter");
    await p.click("#results button");
    await p.locator("#status", { hasText: "Citation checked" }).waitFor();
    assert.ok((await p.innerText("#citation")).includes(commit));
    await inspect("offline");
    await p.click("#close");
    await p.locator("#status", { hasText: "Session closed" }).waitFor();
    assert.deepEqual(errors, []);
    if (recording) {
      const video = p.video();
      await p.close();
      await video.saveAs("screenshots/models/desktop.webm");
    }
  } finally {
    await p?.close();
    server?.close();
    await runtime?.close();
    fixture.cleanup();
  }
}
try {
  for (const viewport of [
    ["desktop", 1440, 900],
    ["tablet", 820, 1024],
    ["phone", 390, 844],
  ])
    await review(...viewport);
} finally {
  await browser.close();
}
