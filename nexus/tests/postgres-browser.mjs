import assert from "node:assert/strict";
import { once } from "node:events";
import { createRequire } from "node:module";
import { join } from "node:path";
import { mkdirSync, readFileSync } from "node:fs";
import { chromium } from "playwright";
import { createWorkspace } from "../connected.mjs";
import { postgresSession } from "../postgres.mjs";
import { fixture } from "./postgres-fixture.mjs";

const destination = process.env.PG_SHOTS;
const axe = createRequire(import.meta.url).resolve("axe-core/axe.min.js");
async function started(signal) {
  const timeout = AbortSignal.timeout(5000);
  await Promise.race([
    signal.promise,
    once(timeout, "abort").then(() => timeout.throwIfAborted()),
  ]);
}

async function journey(browser, width, height, theme, observe) {
  const reader = fixture();
  const { server, code } = createWorkspace(undefined, {
    postgres: postgresSession(reader),
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const origin = "http://127.0.0.1:" + server.address().port;
  const page = await browser.newPage({
    viewport: { width, height },
    colorScheme: theme,
  });
  page.setDefaultTimeout(5000);
  const errors = [],
    ops = [];
  const el = (id) => page.locator("#pg-" + id);
  const click = async (id) => {
    if (width === 820) {
      await el(id).waitFor();
      await el(id).press("Enter");
    } else await el(id).click();
  };
  async function check(label) {
    const failures = await page.evaluate(async () => {
      const { violations } = await window.axe.run(document, {
        runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa"] },
      });
      return violations.map((v) => [v.id, v.nodes.map((n) => n.target)]);
    });
    assert.deepEqual(failures, [], label + " " + JSON.stringify(failures));
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      label + " overflow",
    );
    await page.evaluate(() => (document.documentElement.style.zoom = "200%"));
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      label + " zoom overflow " + width,
    );
    await page.evaluate(() => (document.documentElement.style.zoom = ""));
    if (destination) {
      mkdirSync(destination, { recursive: true });
      await page.screenshot({
        path: join(destination, label + "-" + width + "-" + theme + ".png"),
        fullPage: true,
        animations: "disabled",
      });
    }
  }
  try {
    await page.route("**/*", (route) => {
      const u = new URL(route.request().url());
      if (u.origin !== origin) {
        errors.push("external");
        return route.abort();
      }
      if (u.pathname === "/workspace/postgres/v1")
        ops.push(route.request().postDataJSON().op);
      else if (
        ![
          "/",
          "/workspace.css",
          "/workspace.mjs",
          "/workspace/session",
          "/workspace/close",
        ].includes(u.pathname)
      )
        errors.push("unexpected");
      return route.continue();
    });
    page.on("pageerror", () => errors.push("page"));
    await page.goto(origin);
    await page.evaluate(readFileSync(axe, "utf8"));
    await page.locator("#code").fill(code);
    await page.locator("#code").press("Enter");
    await el("add").waitFor();
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "pg-add",
    );
    await observe?.("before");
    await click("add");
    await page.keyboard.type("Lab notes");
    await page.keyboard.press("Tab");
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "pg-test",
    );
    if (width === 1440) {
      reader.visible = false;
      await click("test");
      await click("browse");
      await page.getByText(/No permitted views/).waitFor();
      reader.visible = true;
      reader.rights.delete("discover");
      await click("browse");
      await page.getByText(/Access denied/).waitFor();
      reader.rights.add("discover");
      await check("denied");
    }
    await click("test");
    await click("browse");
    await el("preview").waitFor();
    await check("choose");
    await click("preview");
    await el("approve").waitFor();
    await check("review");
    await click("page");
    await page.getByText("Fern", { exact: true }).waitFor();
    await click("approve");
    if (observe) {
      await el("query").fill("Cedar");
      await click("search");
      await page.getByText("Cedar", { exact: true }).waitFor();
      await observe("during");
    }
    await el("query").fill("Which note mentions Orchid?");
    await el("query").press("Enter");
    await page
      .getByRole("button", { name: "Inspect Note for Record B" })
      .click();
    await page.getByText(/UTF-8 bytes 7 to 14/).waitFor();
    await check("citation");
    await click("back");
    await click("count");
    await page.getByText("3 visible records", { exact: true }).waitFor();
    await el("query").fill("NoSuchIdentifierQWZT99");
    await click("search");
    await page.getByText(/No matching records/).waitFor();
    reader.rows[1].note = "Café. Violet.";
    reader.rows[2] = { tenant: "red", key: "104", note: "Mint", area: "East" };
    await el("query").fill("Fern");
    await click("search");
    await page.getByText(/Source changed/).waitFor();
    assert.equal(await el("output").textContent(), "");
    if (width === 1440) {
      await page.context().setOffline(true);
      await click("refresh");
      await page.getByText(/Workspace offline/).waitFor();
      await page.context().setOffline(false);
      const held = Promise.withResolvers();
      reader.wait = () => {
        reader.timer.fire();
        return held.promise;
      };
      await click("refresh");
      await page.getByText(/Time limit reached/).waitFor();
      held.resolve();
      reader.wait = async () => {};
    }
    await click("refresh");
    await page.getByText(/1 no longer visible/).waitFor();
    await check("changes");
    await click("approve");
    await el("query").fill("Violet");
    await click("search");
    await page.getByText("Violet.", { exact: true }).waitFor();
    const start = Promise.withResolvers(),
      release = Promise.withResolvers();
    reader.wait = () => {
      start.resolve();
      return release.promise;
    };
    await click("refresh");
    await started(start);
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "pg-cancel",
    );
    await click("cancel");
    release.resolve();
    reader.wait = async () => {};
    await page.getByText(/Operation cancelled/).waitFor();
    await check("cancelled");
    await click("refresh");
    await el("approve").waitFor();
    await click("approve");
    await el("query").waitFor();
    const pending = Promise.withResolvers(),
      late = Promise.withResolvers();
    reader.wait = () => {
      pending.resolve();
      return late.promise;
    };
    await click("search");
    await started(pending);
    await click("withdraw");
    await click("retire");
    late.resolve();
    await page.getByText(/Access withdrawn/).waitFor();
    await check("withdrawn");
    assert.equal(await page.locator("#pg-output").textContent(), "");
    assert.deepEqual(
      await page.evaluate(() => [localStorage.length, sessionStorage.length]),
      [0, 0],
    );
    assert.equal(reader.disposed, true);
    await observe?.("after");
    assert.deepEqual(errors, []);
    assert.deepEqual(
      [...new Set(ops)].sort(),
      "approve discover cancel cite count page preview refresh search test withdraw"
        .split(" ")
        .sort(),
    );
    await page.locator("#close").click();
    await page.locator("#pair").waitFor();
    console.log(
      width,
      theme,
      "approved, cited, refreshed, cancelled, withdrawn",
    );
  } finally {
    await page.close();
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
    assert.equal(server.listening, false);
  }
}
async function privacy(browser, mode) {
  const reader = fixture();
  const closed = Promise.withResolvers();
  let time = 0;
  const { server, code } = createWorkspace(undefined, {
    postgres: postgresSession(reader),
    now: () => time,
    onClose: closed.resolve,
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const origin = "http://127.0.0.1:" + server.address().port;
  const context = await browser.newContext();
  context.setDefaultTimeout(5000);
  const forbidden = /blue sentinel|private-column-sentinel/;
  reader.rows[0].secret = "private-column-sentinel";
  const failures = [];
  const scan = (value) => {
    if (forbidden.test(value)) failures.push("private field");
  };
  const cleared = async (tab) => {
    assert.equal(
      /Cedar|Café|Private review|blue sentinel|private-column-sentinel/.test(
        await tab.content(),
      ),
      false,
    );
    assert.deepEqual(
      await tab.evaluate(() => [
        localStorage.length,
        sessionStorage.length,
        document.querySelector("#pg-name").value,
      ]),
      [0, 0, ""],
    );
  };
  try {
    context.on("console", (msg) => scan(msg.text()));
    context.on("request", (request) => scan(request.postData()));
    await context.route(
      (url) => url.origin !== origin,
      (route) => {
        failures.push("external request");
        return route.abort();
      },
    );
    const page = await context.newPage();
    if (mode === "expiry") await page.clock.install();
    await page.goto(origin);
    await page.fill("#code", code);
    await page.press("#code", "Enter");
    await page.click("#pg-add");
    await page.fill("#pg-name", "Private review");
    for (const id of ["test", "browse", "preview"])
      await page.click("#pg-" + id);
    await page.getByText("Cedar", { exact: true }).waitFor();
    scan(await page.content());
    if (mode === "history") {
      const other = await context.newPage();
      await other.goto(origin);
      await cleared(other);
      assert.equal(
        await other.evaluate(
          async () =>
            (
              await fetch("/workspace/postgres/v1", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ op: "status" }),
              })
            ).status,
        ),
        403,
      );
      await other.close();
      await page.goto("about:blank");
      await started(closed);
      await page.goBack();
      await page.locator("#pair").waitFor();
    } else if (mode === "expiry") {
      time = 901000;
      await page.clock.fastForward(time);
      await page.getByText(/Session expired/).waitFor();
      await page.fill("#code", code);
      const replay = page.waitForResponse(
        (r) => r.url() === origin + "/workspace/session",
      );
      await page.press("#code", "Enter");
      assert.equal((await replay).status(), 403);
    } else {
      reader.fault.closed = false;
      await page.click("#pg-withdraw");
      await page.click("#pg-retire");
      await page.getByText(/Withdrawal unconfirmed/).waitFor();
      await page.click("#pg-check");
      await page.getByText(/Withdrawal unconfirmed/).waitFor();
    }
    await cleared(page);
    assert.equal(reader.disposed, true);
    assert.deepEqual(failures, []);
    console.log(mode, "no retained sample");
  } finally {
    await context.close();
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
}

export async function checkPostgres(observe) {
  const browser = await chromium.launch({ executablePath: process.env.CHROME });
  try {
    if (observe) return await journey(browser, 1440, 900, "light", observe);
    for (const mode of ["history", "expiry", "unconfirmed"])
      await privacy(browser, mode);
    for (const [w, h] of [
      [1440, 900],
      [820, 1024],
      [390, 844],
    ])
      for (const theme of ["light", "dark"])
        await journey(browser, w, h, theme);
  } finally {
    await browser.close();
  }
}

if (import.meta.main) await checkPostgres();
