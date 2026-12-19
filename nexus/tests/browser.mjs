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
        path: "screenshots/" + device + "-" + name + ".png",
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
    await view("runs");
    await p.getByText("No runs yet").waitFor();
    await view("ask");
    await press("Control+k");
    await p.fill("#query", "Add source");
    await press("Enter");
    await button("save").click();
    assert.match(await p.innerText("#feedback"), /name/);
    await p.setInputFiles("#file", {
      name: "brief.md",
      mimeType: "text/markdown",
      buffer: Buffer.from(
        "The kestrel arrives in April. <b>Harbor</b> permits are blue.",
      ),
    });
    await button("save").click();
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
    assert.deepEqual(errors, []);
    await p.close();
    console.log(device + " passed");
  }
} finally {
  await browser?.close();
  server.close();
}
