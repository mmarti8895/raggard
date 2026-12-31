import assert from "node:assert/strict";
import { once } from "node:events";
import { chromium } from "playwright";
import { createServer } from "../server.mjs";
import { createRequire } from "node:module";

const server = createServer();
server.listen(0, "127.0.0.1");
await once(server, "listening");
const origin = "http://127.0.0.1:" + server.address().port;
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROME });
  for (const [device, width, height] of [
    ["desktop", 1440, 900],
    ["tablet", 820, 1024],
    ["mobile", 390, 844],
  ]) {
    const p = await browser.newPage({ viewport: { width, height } });
    p.setDefaultTimeout(5000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("request", (r) => {
      if (!r.url().startsWith(origin + "/")) errors.push(r.url());
    });
    const button = (a) => p.locator('[data-action="' + a + '"]').first();
    const press = (key) => p.keyboard.press(key);
    const view = async (v) => {
      if (width <= 900) await p.locator("#bar [data-action=rail]").click();
      await p.locator('#links a[href="#' + v + '"]').click();
      await p
        .locator('#links a[href="#' + v + '"][aria-current]')
        .waitFor({ state: "attached" });
    };
    async function inspect(name) {
      const violations = await p.evaluate(async () =>
        (
          await window.axe.run({
            runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          })
        ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
      );
      assert.deepEqual(
        violations,
        [],
        device + " " + name + " " + JSON.stringify(violations),
      );
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await p.screenshot({
        path:
          (process.env.NEXUS_BROWSER_SHOTS ?? "screenshots") +
          "/" +
          device +
          "-" +
          name +
          ".png",
        animations: "disabled",
      });
    }
    await p.addInitScript({
      path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
    });
    let release;
    const gate = new Promise((resolve) => (release = resolve));
    await p.route(
      "**/app.mjs",
      async (route) => {
        await gate;
        await route.continue();
      },
      { times: 1 },
    );
    const opening = p.goto(origin);
    await p.getByText("Loading Raggard Nexus…").waitFor();
    release();
    await opening;
    await inspect("ask");
    const requests = [];
    const observe = (request) => requests.push(request.resourceType());
    p.on("request", observe);
    if (width <= 900) {
      await p.locator("#bar [data-action=rail]").focus();
      await press("Enter");
    }
    await button("dark").focus();
    await press("Tab");
    const help = p.getByRole("button", { name: "Help & shortcuts" });
    const focused = (target) =>
      target.evaluate(
        (el) =>
          el.matches(":focus-visible") &&
          getComputedStyle(el).outlineStyle !== "none",
      );
    assert.ok(await focused(help));
    await press("Enter");
    const guide = p.getByRole("dialog", { name: "Workspace guide" });
    const summary = guide.locator("summary");
    assert.equal(
      await summary.count(),
      1,
      "No keyboard-accessible stdio preview",
    );
    await press("Tab");
    assert.ok(await focused(summary));
    await press("Enter");
    await guide.locator("details[open]").waitFor();
    assert.match(await guide.innerText(), /context_query/);
    assert.ok(await guide.evaluate((el) => el.scrollWidth <= el.clientWidth));
    await inspect("stdio");
    if (await guide.evaluate((el) => el.scrollHeight > el.clientHeight)) {
      await press("End");
      await p.waitForFunction(() => {
        const panel = document.querySelector("dialog[open]");
        return panel.scrollTop + panel.clientHeight >= panel.scrollHeight - 1;
      });
      await inspect("stdio-recovery");
    }
    await press("Escape");
    await guide.waitFor({ state: "hidden" });
    assert.ok(await focused(help));
    p.off("request", observe);
    assert.deepEqual(requests, []);
    if (width <= 900) await press("Escape");
    const budget = p.locator("#turn summary");
    await budget.focus();
    await press("Enter");
    await p.locator("#turn[open]").waitFor();
    assert.match(await p.innerText("#turn"), /Unknown.*No model/);
    await inspect("budget");
    await press("Enter");
    await view("runs");
    await p.getByText("No runs yet").waitFor();
    await view("ask");
    await press("Control+k");
    await p.fill("#query", "Add source");
    await press("Enter");
    await p.check("[value=paste]");
    assert.ok(await p.isDisabled(".sm-submit"));
    assert.match(await p.innerText("#feedback"), /name/);
    await p.check("[value=files]");
    await p.setInputFiles("#file", {
      name: "brief.md",
      mimeType: "text/markdown",
      buffer: Buffer.from(
        "The kestrel arrives in April. <b>Harbor</b> permits are blue.",
      ),
    });
    await p.click(".sm-submit");
    await p.fill("#question", "kestrel");
    await press("Enter");
    assert.equal(
      await p.innerText(".nx-answer p"),
      "The kestrel arrives in April.",
    );
    await button("cite:0").click();
    await p.getByText("Matched kestrel").waitFor();
    await press("Escape");
    await p.fill("#question", "Harbor");
    await press("Enter");
    assert.equal(await p.locator(".nx-answer b").count(), 0);
    await press("Control+k");
    await p.fill("#query", "kestrel");
    await press("Enter");
    await button("knowledge").click();
    assert.equal(await p.inputValue("[name=run]"), "1");
    await inspect("knowledge");
    await p.selectOption("[name=relationship]", "excluded");
    await p.fill("[name=find]", "qzxzzz");
    await p.getByText(/No passages found/).waitFor();
    await view("runs");
    assert.equal(await p.inputValue("[name=run]"), "1");
    await p.selectOption("[name=compare]", "0");
    assert.equal(await p.locator(".nx-summary").count(), 2);
    await inspect("runs");
    await view("studio");
    await p.locator(".skip").focus();
    await press("Enter");
    assert.equal(await p.evaluate(() => document.activeElement.id), "main");
    await inspect("studio");
    const add = p.getByText("+ Filter", { exact: true });
    if (device === "desktop") await add.dragTo(p.locator(".st-canvas"));
    else await add.click();
    await p.getByLabel("Excerpt limit").fill("1");
    await p.getByText("Apply changes", { exact: true }).click();
    await p.getByText("Save snapshot", { exact: true }).click();
    await p.getByText("Reuse 1 saved filter", { exact: true }).click();
    await p.getByLabel("Connect output to").selectOption("filter1");
    assert.ok(await p.locator(".st-tools .primary").isDisabled());
    await p.getByTitle("Undo (Ctrl Z)").click();
    await p.locator(".st-tools .primary").click();
    await p.fill("#question", "source");
    await press("Enter");
    assert.equal(await p.locator(".nx-answer p").count(), 1);
    await p.fill("#question", '"kestrel arrives"');
    await press("Enter");
    assert.equal(
      await p.innerText(".nx-answer p"),
      "The kestrel arrives in April.",
    );
    await button("cite:0").click();
    await p.getByText("Exact phrase match").waitFor();
    await press("Escape");
    await p.fill("#question", "kestrel_arrives");
    await press("Enter");
    assert.match(await p.innerText(".nx-answer p"), /No matching passages/);
    await press("Control+k");
    await p.fill("#query", "Toggle theme");
    await press("Enter");
    await p.reload();
    assert.ok(await p.locator(".nx-dark").count());
    assert.equal(await p.locator("[data-doc]").count(), 3);
    assert.equal(await p.locator("#recent button").count(), 0);
    assert.doesNotMatch(
      await p.evaluate(() => JSON.stringify(localStorage)),
      /brief|harbor|kestrel/i,
    );
    await inspect("dark");
    const openSources = async () => {
      if (width <= 900) await p.locator("#bar [data-action=sources]").click();
    };
    await openSources();
    await button("all").click();
    assert.match(await budget.textContent(), /0 of 3.*0 passages/);
    const load = async (name, text) => {
      await button("add").click();
      await p.check("[value=files]");
      await p.setInputFiles("#file", {
        name,
        mimeType: "text/markdown",
        buffer: Buffer.from(text),
      });
      await p.locator("#modal .sm-submit:enabled").waitFor();
      assert.equal(await p.inputValue("#name"), name);
    };
    await load("Archive.md", "Archived note\n".repeat(600));
    await p.click(".sm-submit");
    await openSources();
    await p.getByLabel("Include Archive.md").uncheck();
    const command = '  avdmanager create avd -n Pixel7 -k "android-34"';
    const readme = command + "\n" + "Device checklist\n".repeat(599);
    await load("README.md", readme);
    // Exercise the user's real multiline paste path. Chromium's Playwright
    // fill/insertText sends an input event for each line and newline, even
    // when the textarea already contains the final value. A 1,001-line fill
    // therefore repeatedly revalidates the same draft and can time out.
    await p.context().grantPermissions(["clipboard-read", "clipboard-write"], {
      origin,
    });
    const pasteDraft = async (text) => {
      const editor = p.getByRole("textbox", { name: "Text for file 1" });
      assert.ok(await editor.isVisible());
      assert.ok(await editor.isEditable());
      // Synthetic clipboard only, in this isolated headless test context.
      await p.evaluate((value) => navigator.clipboard.writeText(value), text);
      try {
        await editor.click();
        assert.equal(await p.evaluate(() => document.activeElement.id), "body");
        await editor.evaluate((field) => {
          window.raggardPasteInput = null;
          field.addEventListener(
            "input",
            (event) => {
              window.raggardPasteInput = {
                type: event.inputType,
                trusted: event.isTrusted,
              };
            },
            { once: true },
          );
        });
        await press("ControlOrMeta+a");
        await press("ControlOrMeta+v");
        await p.waitForFunction(
          (value) => document.querySelector("#body").value === value,
          text,
        );
        assert.deepEqual(await p.evaluate(() => window.raggardPasteInput), {
          type: "insertFromPaste",
          trusted: true,
        });
      } finally {
        await p.evaluate(() => {
          delete window.raggardPasteInput;
          return navigator.clipboard.writeText("");
        });
      }
    };
    await pasteDraft("row\n".repeat(1001));
    assert.ok(await p.isDisabled(".sm-submit"));
    assert.match(await p.innerText("#feedback"), /1,000 passages/);
    await inspect("capacity-refused");
    await pasteDraft(readme);
    await p.context().clearPermissions();
    assert.ok(await p.locator(".sm-submit").isEnabled());
    assert.equal(await p.innerText("#remaining"), "400 passages left");
    await press("Tab");
    assert.ok(await p.locator(".sm-cancel:focus").count());
    await press("Tab");
    assert.ok(await p.locator(".sm-submit:focus").isVisible());
    await inspect("capacity");
    await press("Enter");
    await p.fill("#question", "How do I create a Pixel7 emulator?");
    assert.match(await budget.textContent(), /1 of 5.*600 passages/);
    await press("Enter");
    assert.equal(await p.innerText(".nx-answer p"), command.trim());
    await button("cite:0").click();
    assert.equal(await p.innerText("#modal pre"), command.trim());
    await press("Escape");
    await p.reload();
    await p.locator("#askForm").waitFor();
    const settings = async () => {
      await press("Control+k");
      await p.fill("#query", "Context privacy");
      await press("Enter");
      await p.locator("#personal").waitFor();
    };
    await settings();
    assert.ok(await p.locator("#tokens").isDisabled());
    await inspect("privacy");
    await p.uncheck("#personal");
    await button("applyPrivacy").click();
    await p.locator("#askForm [data-action=add]").click();
    await p.check("[value=files]");
    const upload = async (name) => {
      await p.setInputFiles("#file", {
        name,
        mimeType: "text/markdown",
        buffer: Buffer.from(
          "Oriole team@example.test\napi_key=demo_synthetic_value",
        ),
      });
      await p.locator("#file:enabled").waitFor({ state: "attached" });
    };
    await upload(".env.txt");
    assert.match(await p.innerText("#feedback"), /Excluded/);
    assert.equal(await p.locator("#body").count(), 0);
    assert.ok(await p.isDisabled(".sm-submit"));
    await upload("Oriole.md");
    assert.equal(
      await p.inputValue("#body"),
      "Oriole team@example.test\n[credential]",
    );
    await p.click(".sm-submit");
    await p.fill("#question", "Oriole");
    await press("Enter");
    assert.match(await p.innerText(".nx-answer p"), /team@example/);
    await settings();
    await p.check("#personal");
    assert.match(await p.innerText("#impact"), /1 with mask markers/);
    await button("applyPrivacy").click();
    assert.equal(await p.locator("#recent button").count(), 0);
    await p.fill("#question", "Oriole");
    await press("Enter");
    await button("cite:0").click();
    assert.equal(await p.innerText("#modal pre"), "Oriole [email]");
    await press("Escape");
    if (width <= 900) await p.locator("#bar [data-action=sources]").click();
    await p.getByTitle("Inspect Oriole.md").click();
    await button("remove:3").click();
    assert.doesNotMatch(
      await p.content(),
      /Oriole|team@example|demo_synthetic_value/,
    );
    await p.fill("#question", "pipeline");
    await press("Enter");
    assert.match(await p.innerText(".nx-answer p"), /pipeline/i);
    assert.deepEqual(errors, []);
    await p.close();
    console.log(device + " passed");
  }
} finally {
  await browser?.close();
  server.close();
}
