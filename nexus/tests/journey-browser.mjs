import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { once } from "node:events";
import { createInterface } from "node:readline/promises";
import { chromium } from "playwright";
import { withJourney } from "./journey-fixture.mjs";

const git = "1. checkout / z/README.md";
const folder = "2. notes / README.md";
const lines = ["Gitlast shipped on Monday.", "Orchid ships on Friday."];
const mode = process.env.RAGGARD_RETRIEVAL ?? "lexical";
const initialQuestion =
  mode === "vector"
    ? "Which day Gitlast shipped and Orchid ships?"
    : "When did Gitlast and Orchid ship?";
const before = process.argv.includes("--before");

async function manual({ origin, code, offline }) {
  const terminal = createInterface({
    input: process.stdin,
    output: process.stdout,
  });
  try {
    console.log(origin);
    console.log("Private one-time code:", code);
    const signal = AbortSignal.timeout(120000);
    await terminal.question("Press Enter to stop the model. ", { signal });
    await offline();
    await terminal.question("Search only. Press Enter again to finish. ", {
      signal,
    });
  } finally {
    terminal.close();
  }
}

async function review(device, width, height, full) {
  const started = performance.now();
  await withJourney(async (session) => {
    const { origin, code, offline, runtime, pin, put, lab } = session;
    const browser = await chromium.launch({
      executablePath: process.env.CHROME,
    });
    try {
      const size = { width, height };
      const record = full && !before && device === "desktop";
      const page = await browser.newPage({
        viewport: size,
        ...(record
          ? { recordVideo: { dir: "screenshots/journey", size } }
          : {}),
      });
      const errors = [];
      page.setDefaultTimeout(15000);
      page.on("pageerror", (e) => errors.push(e.message));
      page.on("request", (r) => {
        if (!r.url().startsWith(origin + "/"))
          errors.push("non-workspace request");
      });
      await page.addInitScript({
        path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
      });
      const wait = (selector, hasText) =>
        page.locator(selector, { hasText }).waitFor();
      const press = (selector) => page.locator(selector).press("Enter");
      async function inspect(name) {
        assert.equal(await page.inputValue("#code"), "");
        assert.doesNotMatch(
          await page.innerText("body"),
          /private\.md|synthetic-example|hidden\.md/,
        );
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        assert.deepEqual(
          await page.evaluate(async () =>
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
        await page.screenshot({
          path: "screenshots/journey/" + device + "-" + name + ".png",
          fullPage: true,
        });
      }
      let click = false;
      async function submit(selector, route) {
        const pending = page.waitForResponse(
          origin + "/workspace/chat/" + route,
        );
        if (click) await page.click(selector);
        else await press(selector);
        const response = await pending;
        assert.equal(response.status(), 200, route);
        return response.json();
      }
      async function preview(question) {
        const count = runtime.trace.length;
        await page.fill("#question", question);
        const plan = await submit("#preview-turn", "preview");
        await wait("#chat-status", "Ready to ask");
        assert.equal(plan.request, await page.textContent("#turn-request"));
        assert.deepEqual(
          plan.evidence.map((r) => r.text),
          lines,
        );
        assert.equal(plan.input + plan.reserve + plan.available, 2048);
        assert.equal(plan.reserve, 32);
        assert.equal(runtime.trace.length, count);
        return plan;
      }
      async function check(plan) {
        const checked = [];
        const count = runtime.trace.length;
        const result = await submit("#ask", "ask");
        assert.equal(result.status, "answered");
        assert.equal(runtime.trace.length, count + 1);
        const { body, data } = runtime.trace[count];
        assert.deepEqual(body.messages, JSON.parse(plan.request));
        assert.equal(body.max_tokens, 32);
        assert.equal(data.usage.total_tokens, result.usage.total);
        assert.ok(
          result.usage.input <= plan.input &&
            result.usage.output <= plan.reserve,
        );
        await wait("#answer", lines[1]);
        assert.equal(await page.textContent("#answer"), lines.join("\n"));
        assert.deepEqual(result.citations, ["1", "2"]);
        for (const [index, id] of result.citations.entries()) {
          const row = await submit(
            '#chat-evidence button[data-id="' + id + '"]',
            "citation",
          );
          await wait("#chat-citation", lines[index]);
          assert.equal(row.id, id);
          assert.equal(row.text, lines[index]);
          assert.equal(row.path, index ? "README.md" : "z/README.md");
          assert.equal(row.kind, index ? "folder" : "git");
          assert.equal(row.line, 2);
          assert.equal(row.start_byte, 14);
          assert.equal(row.end_byte, 14 + Buffer.byteLength(row.text));
          assert.equal(
            row.commit,
            index ? await page.textContent("#roots li:nth-child(2) code") : pin,
          );
          assert.ok(
            (await page.innerText("#chat-citation")).includes(row.commit),
          );
          assert.equal(row.commit, plan.evidence[index].commit);
          checked.push(row);
        }
        console.log(
          device,
          click ? "follow-up" : "first",
          Math.round(performance.now() - started),
          "ms since launch",
          result.usage,
          "model ms",
          Math.round(data.timings.prompt_ms + data.timings.predicted_ms),
        );
        return checked;
      }
      await page.goto(origin);
      await page.evaluate((value) => {
        const code = document.getElementById("code");
        code.value = value;
        code.form.requestSubmit();
        if (code.value) throw Error("pairing failed");
      }, code);
      await wait("#status", "Connected");
      await press("#preview");
      await page.waitForSelector("#confirm");
      await press("#confirm");
      await wait("#status", "Index ready");
      if (lab) {
        await page.fill("#query", "Contact");
        await press("#search");
        await wait("#results", "Contact [email]");
        assert.doesNotMatch(await page.innerText("body"), /@example\.invalid/);
        await inspect("masked");
      }
      await page.fill("#query", "automobile");
      await press("#search");
      if (mode === "lexical") {
        await wait("main > p", "Embeddings are off for ranking");
        await wait("#status", "No matches");
        await inspect("lexical");
      } else {
        await wait("main > p", new RegExp(mode + " search", "i"));
        await wait("#results", "Vehicle.");
        put("a.md", "Car.");
        await press("#results article:first-child button");
        await wait("#status", "preview again");
        assert.ok(await page.isHidden("#citation"));
        await press("#preview");
        await page.waitForSelector("#confirm");
        await press("#confirm");
        await wait("#status", "Index ready");
        await wait("#summary", lab ? "2 reused" : "155 reused");
        await page.fill("#query", "automobile");
        await press("#search");
        await wait("#results", "Car.");
        await press("#results article:first-child button");
        await wait("#status", "Citation checked");
        assert.equal(await page.textContent("#citation pre"), "Car.");
        await inspect("refresh");
        await press("#dismiss");
      }
      if (lab) await lab.search(page, origin, mode);
      await press("#models summary");
      await page.selectOption("#model", await page.textContent("#model-id"));
      await wait("#model-status", "Ready to test");
      await page.selectOption("#chat-file", { label: git });
      assert.equal(await page.inputValue("#chat-second"), "");
      await page.selectOption("#chat-second", { label: folder });
      const first = await preview(initialQuestion);
      if (before) {
        await inspect("before");
        if (lab) {
          await lab.withdrawWorkspace();
          const calls = runtime.trace.length;
          const rejected = page.waitForResponse(origin + "/workspace/chat/ask");
          await press("#ask");
          assert.equal((await rejected).status(), 409);
          await wait("#chat-status", "Source or session changed");
          assert.equal(await page.textContent("#results"), "");
          assert.equal(await page.textContent("#turn-request"), "");
          await inspect("denied");
          assert.equal(runtime.trace.length, calls);
          assert.equal(await page.textContent("#answer"), "");
          console.log(device, "SQL revocation blocked live dispatch");
        }
        await press("#close");
        await wait("#status", "Session closed");
        return;
      }
      const citations = await check(first);
      await lab?.parity(citations, mode);
      if (full) {
        assert.equal(
          await page.textContent("#turn-heading"),
          "This turn · 2 files",
        );
        await inspect("checked");
        const next = await preview("Can you quote both shipping dates?");
        assert.ok(
          JSON.parse(next.request).some(
            (m) => m.role === "assistant" && m.content === lines.join("\n"),
          ),
        );
        await press("#disclosure summary");
        assert.ok(
          await page
            .locator("#disclosure summary")
            .evaluate((el) => el.matches(":focus-visible")),
        );
        await inspect("focus");
        await press("#disclosure summary");
        click = true;
        await check(next);
        await inspect("follow-up");
        await page.fill("#question", "Gitlast");
        await submit("#preview-turn", "preview");
        await wait("#chat-status", "Both files");
        assert.ok(await page.isHidden("#ask"));
        await inspect("empty");
        const question = initialQuestion;
        await preview(question);
        const held = runtime.holdNext();
        await page.click("#ask");
        await wait("#chat-status", "Generating");
        await Promise.race([
          held,
          once(AbortSignal.timeout(12000), "abort").then(() => {
            throw Error("No reply to stop");
          }),
        ]);
        await page.click("#stop-turn");
        await wait("#chat-status", "Stopped");
        runtime.release();
        assert.equal(await page.inputValue("#question"), question);
        assert.equal(await page.textContent("#answer"), "");
        await inspect("stopped");
        await offline();
        const last = await submit("#retry", "preview");
        assert.equal(last.status, "ready");
        assert.deepEqual(
          last.evidence.map((row) => row.text),
          lines,
        );
        assert.equal((await submit("#ask", "ask")).status, "offline");
        await wait("#chat-status", "Search only");
        await inspect("offline");
        const oldLink = page.waitForRequest(
          origin + "/workspace/chat/citation",
        );
        await submit('#chat-evidence button[data-id="2"]', "citation");
        const previous = await oldLink;
        const checkLink = () =>
          page.evaluate(
            async ({ turn, proof }) => {
              const response = await fetch("/workspace/chat/citation", {
                method: "POST",
                headers: {
                  "Content-Type": "application/json",
                  "X-Workspace-CSRF": proof,
                },
                body: JSON.stringify({ turn, id: "2" }),
                signal: AbortSignal.timeout(5000),
              });
              return response.status;
            },
            {
              turn: last.turn,
              proof: previous.headers()["x-workspace-csrf"],
            },
          );
        assert.equal(await checkLink(), 200);
        if (lab) {
          await lab.withdrawWorkspace();
          assert.equal(await checkLink(), 409);
        }
        await page.click("#files summary");
        await page
          .getByRole("button", { name: "Withdraw " + folder, exact: true })
          .click();
        await wait("#status", "File withdrawn");
        await page.click("#files summary");
        assert.doesNotMatch(await page.textContent("#chat"), /Orchid|Friday/);
        assert.equal(await checkLink(), 409);
        await inspect("withdrawn");
        await lab?.withdrawAgent(mode);
        await page.selectOption("#chat-file", { label: git });
        await page.fill("#question", "When did Gitlast ship?");
        const single = await submit("#preview-turn", "preview");
        assert.doesNotMatch(single.request, /Orchid|Friday/);
        assert.equal((await submit("#ask", "ask")).status, "offline");
        await wait("#chat-status", "Search only");
        const retry = await submit("#retry", "preview");
        assert.equal(retry.request, single.request);
        assert.equal((await submit("#ask", "ask")).status, "offline");
        await wait("#chat-evidence", "Monday");
        await page.fill("#query", "Gitlast");
        await page.click("#search");
        await wait("#status", "Matching");
        await page.locator("#results article button").first().click();
        await wait("#status", "Citation checked");
        assert.equal(await page.textContent("#citation pre"), lines[0]);
        await inspect("retry");
      }
      await press("#close");
      await wait("#status", "Session closed");
      assert.deepEqual(errors, []);
      if (record) {
        const video = page.video();
        await page.close();
        await video.saveAs("screenshots/journey/desktop.webm");
      }
    } finally {
      await browser.close();
    }
  });
  console.log(device, "cleanup passed");
}
if (process.argv.includes("--manual")) {
  assert.ok(
    !process.argv.includes("--database"),
    "Database journeys require the synthetic driver.",
  );
  if (!process.stdout.isTTY || !process.stdin.isTTY)
    throw Error("Use a private terminal.");
  await withJourney(manual);
} else {
  for (const [device, width, height] of [
    ["desktop", 1440, 900],
    ["tablet", 820, 1024],
    ["phone", 390, 844],
  ]) {
    if (process.argv.includes("--desktop") && device !== "desktop") continue;
    await review(device, width, height, true);
    if (!before && device === "desktop" && !process.argv.includes("--quick"))
      for (let run = 1; run < 5; run++)
        await review(device, width, height, false);
  }
}
