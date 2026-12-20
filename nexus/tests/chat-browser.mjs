import assert from "node:assert/strict";
import { once } from "node:events";
import { createRequire } from "node:module";
import { chromium } from "playwright";
import { createWorkspace } from "../connected.mjs";
import { sourceFixture } from "./source-fixture.mjs";
import { isolatedModel } from "./isolated-model.mjs";

const browser = await chromium.launch({ executablePath: process.env.CHROME });
console.log(browser.version());
const before = process.argv.includes("--before");
const question = "When does Orchid ship?";
const lines = [
  "Release notes",
  "Orchid ships on Friday.",
  "Orchid uses the blue train.",
];
const folder = "2. notes / README.md";
const git = "1. checkout / z/README.md";

async function review(device, width, height) {
  const fixture = sourceFixture();
  let runtime, server, page;
  try {
    fixture.put("README.md", lines.join("\n"));
    runtime = await isolatedModel();
    const workspace = createWorkspace(fixture.path, {
      generatorPort: runtime.port,
    });
    server = workspace.server;
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    const origin = "http://127.0.0.1:" + server.address().port;
    const size = { width, height };
    const recording = !before && device === "desktop";
    page = await browser.newPage({
      viewport: size,
      ...(recording ? { recordVideo: { dir: "screenshots/chat", size } } : {}),
    });
    page.setDefaultTimeout(15000);
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (!r.url().startsWith(origin + "/")) errors.push("external request");
    });
    await page.addInitScript({
      path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
    });

    const inspect = async (name) => {
      assert.equal(await page.inputValue("#code"), "");
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.doesNotMatch(
        await page.innerText("body"),
        /private\.md|synthetic-example|hidden\.md/,
      );
      assert.deepEqual(
        await page.evaluate(async () =>
          (
            await window.axe.run({
              runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
            })
          ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
        ),
        [],
      );
      await page.screenshot({
        path: "screenshots/chat/" + device + "-" + name + ".png",
        fullPage: true,
      });
    };
    const wait = (selector, hasText) =>
      page.locator(selector, { hasText }).waitFor();
    let usePointer = false;
    async function press(selector) {
      if (usePointer) return page.locator(selector).click();
      await page.waitForSelector(selector);
      await page.press(selector, "Enter");
    }
    async function submit(selector, route) {
      const pending = page.waitForResponse(origin + "/workspace/chat/" + route);
      await press(selector);
      const response = await pending;
      assert.equal(response.status(), 200, route);
      return response.json();
    }

    async function preview(text, retry = false) {
      const count = runtime?.trace.length;
      if (!retry) await page.fill("#question", text);
      const plan = await submit(retry ? "#retry" : "#preview-turn", "preview");
      assert.equal(plan.status, "ready");
      await wait("#chat-status", "Ready to ask");
      assert.equal(await page.inputValue("#question"), text);
      assert.equal(await page.textContent("#turn-request"), plan.request);
      assert.equal(
        await page.locator("#turn-meter").evaluate((el) => el.value),
        plan.percent,
      );
      for (const row of plan.evidence)
        assert.ok((await page.innerText("#turn-excerpts")).includes(row.text));
      assert.ok(plan.input + plan.reserve <= 2048);
      assert.ok(plan.request.includes(text));
      assert.equal(runtime?.trace.length, count);
      return plan;
    }

    async function verify(plan, line) {
      const index = runtime.trace.length;
      const start = performance.now();
      const result = await submit("#ask", "ask");
      assert.equal(result.status, "answered");
      await wait("#answer", lines[line - 1]);
      assert.equal(result.answer, lines[line - 1]);
      const [id] = result.citations;
      const row = await submit(
        '#chat-evidence button[data-id="' + id + '"]',
        "citation",
      );
      await wait("#chat-citation", row.text);
      const elapsed = Math.round(performance.now() - start);
      assert.equal(runtime.trace.length, index + 1);
      const { body, data } = runtime.trace[index];
      assert.deepEqual(body.messages, JSON.parse(plan.request));
      assert.equal(body.max_tokens, plan.reserve);
      const {
        prompt_tokens: input,
        completion_tokens: output,
        total_tokens: total,
      } = data.usage;
      assert.ok(input <= plan.input && output <= plan.reserve);
      assert.equal(input + output, total);
      assert.deepEqual(result.usage, { input, output, total });
      assert.ok(
        (await page.innerText("#chat-usage")).includes(total + " total"),
      );
      assert.equal(row.text, lines[line - 1]);
      assert.equal(row.line, line);
      assert.equal(row.path, "README.md");
      assert.equal(row.rootLabel, "2. notes");
      assert.equal(
        row.commit,
        await page.textContent("#roots li:nth-child(2) code"),
      );
      assert.equal(plan.evidence.find((item) => item.id === id).text, row.text);
      assert.ok((await page.innerText("#chat-citation")).includes(row.commit));
      console.log(
        device,
        "line",
        line,
        elapsed,
        "ms verified",
        input,
        "input",
        output,
        "output",
        Math.round(data.timings.prompt_ms + data.timings.predicted_ms),
        "ms compute",
      );
    }

    async function interrupt() {
      await preview(question);
      const held = runtime.holdNext();
      await press("#ask");
      await wait("#chat-status", "Generating");
      await Promise.race([
        held,
        once(AbortSignal.timeout(12000), "abort").then(() => {
          throw Error("No reply to interrupt");
        }),
      ]);
    }

    await page.goto(origin);
    await page.evaluate((value) => {
      const code = document.getElementById("code");
      code.value = value;
      code.form.requestSubmit();
      if (code.value) throw Error("pairing failed");
    }, workspace.code);
    await wait("#status", "Connected");
    await press("#preview");
    await press("#confirm");
    await wait("#status", "Index ready");
    await press("#models summary");
    const model = await page.textContent("#model-id");
    const rounds = !before && device === "desktop" ? 5 : 1;
    for (let i = 0; i < rounds; i++) {
      if (i) {
        await press("#disconnect");
        await wait("#model-status", "Disconnected");
      }
      await page.selectOption("#model", model);
      await wait("#model-status", "Ready to test");
      await page.selectOption("#chat-file", { label: folder });
      if (!i && !before) await inspect("empty");
      const plan = await preview(question);
      assert.ok(
        plan.evidence.every(
          (row) => row.path === "README.md" && row.rootLabel === "2. notes",
        ),
      );
      assert.ok(
        !JSON.parse(plan.request).some(
          (message) => message.role === "assistant",
        ),
      );
      if (!i) {
        await press("#disclosure summary");
        assert.ok(
          await page
            .locator("#disclosure summary")
            .evaluate((el) => el.matches(":focus-visible")),
        );
        await inspect(before ? "before" : "focus");
        if (before) return;
        await press("#disclosure summary");
      }
      await verify(plan, 2);
    }
    await inspect("checked");
    usePointer = true;
    const follow = await preview("Which train does Orchid use?");
    assert.ok(
      JSON.parse(follow.request).some(
        (message) =>
          message.role === "assistant" && message.content.includes("Friday"),
      ),
    );
    await verify(follow, 3);
    await inspect("follow-up");

    await interrupt();
    await press("#stop-turn");
    await wait("#chat-status", "Stopped");
    runtime.release();
    assert.equal(await page.inputValue("#question"), question);
    assert.equal(await page.textContent("#answer"), "");
    await inspect("stopped");
    await verify(await preview(question, true), 2);
    await inspect("retry");

    await interrupt();
    await page.click("#files summary");
    await page
      .getByRole("button", { name: "Withdraw " + folder, exact: true })
      .click();
    await wait("#status", "File withdrawn");
    runtime.release();
    await page.click("#files summary");
    assert.equal(await page.locator("#chat-evidence button").count(), 0);
    assert.doesNotMatch(
      await page.textContent("#chat"),
      /Orchid ships|Friday|blue train/,
    );
    await inspect("withdrawn");
    await page.selectOption("#chat-file", { label: git });
    const other = "When did Gitlast ship?";
    const fresh = await preview(other);
    assert.doesNotMatch(fresh.request, /Orchid|Friday|blue train/);
    const answer = await submit("#ask", "ask");
    assert.equal(answer.status, "answered");
    assert.deepEqual(
      runtime.trace.at(-1).body.messages,
      JSON.parse(fresh.request),
    );
    await wait("#answer", "Monday");
    await runtime.close();
    runtime = null;
    await preview(other);
    assert.equal((await submit("#ask", "ask")).status, "offline");
    await wait("#chat-status", "Search only");
    await wait("#chat-evidence", "Monday");
    assert.equal(await page.inputValue("#question"), other);
    await wait("#chat-usage", "Usage unknown");
    await inspect("offline");
    await press("#close");
    await wait("#status", "Session closed");
    assert.deepEqual(errors, []);
    if (recording) {
      const video = page.video();
      await page.close();
      await video.saveAs("screenshots/chat/desktop.webm");
    }
  } catch (error) {
    if (page)
      console.error(
        device,
        await page.textContent("#status"),
        await page.textContent("#chat-status"),
      );
    throw error;
  } finally {
    await page?.close();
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
