import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { limits, passages } from "../../../../nexus/engine.mjs";

const fromNexus = createRequire(
  new URL("../../../../nexus/package.json", import.meta.url),
);
const { chromium } = fromNexus("playwright");
const { JSDOM } = fromNexus("jsdom");
const origin = "http://127.0.0.1:8776";
const old = Array.from(
  { length: 600 },
  (_, i) => "Archived note " + (i + 1),
).join("\n");
const command = '  avdmanager create avd -n Pixel7 -k "android-34"';
const readme = [
  "# Android setup",
  "",
  "## Create a test device",
  '  sdkmanager "platforms;android-34"',
  command,
  "",
  "## Verification checklist",
  ...Array.from({ length: 595 }, (_, i) => "- Device check " + (i + 1)),
].join("\n");

// Only the second Playwright page receives this design trial.
function preview(modal, selected, passages, limits) {
  modal.querySelector("h2").insertAdjacentHTML("beforeend", designLabel);
  const body = modal.querySelector("#body");
  body.spellcheck = false;
  modal.querySelector("p").textContent =
    "Choose a Markdown or text file, or paste text. It stays in this tab.";
  body.parentNode.firstChild.textContent = "Source preview";
  body.parentNode.insertAdjacentHTML(
    "afterend",
    `
    <style>
      #modal:has(#meter){width:min(92vw,580px);padding:22px}
      #modal #body{font:13px/1.5 Consolas, monospace;white-space:pre;background:var(--panel);padding:12px}
      #modal input::file-selector-button{border:0;border-radius:4px;background:var(--soft);color:var(--accent);padding:5px 10px;cursor:pointer;margin-right:10px}
      #modal [data-action=save]{float:right;padding:9px 16px}
      #meter{border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:13px}
      #meter progress:not([hidden]){width:100%;display:block;height:12px;accent-color:var(--accent);margin:5px 0}
      #meter div{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px;color:var(--muted)}
      #meter strong{color:var(--text)}
      #model{border-top:1px solid var(--line);padding-top:9px;margin-top:9px}
      @media(max-width:560px){
        #modal:has(#meter){padding:15px}
        #modal #body{white-space:pre-wrap;overflow-wrap:anywhere;min-height:130px}
        #meter div{flex-direction:column}
        #modal [data-action=save]{width:100%;min-height:44px}
      }
    </style>
    <section id="meter" aria-label="Preview for selected sources" aria-live="polite">
      <div><strong>Selected sources after adding</strong><strong id="count"></strong></div>
      <progress aria-label="Selected passages"></progress>
      <div><span id="chars"></span><span id="remaining"></span></div>
      <div id="model"><strong>Model tokens</strong><span>Unavailable · No model connected</span></div>
    </section>`,
  );
  const meter = modal.querySelector("#meter");
  const bar = meter.querySelector("progress");
  bar.max = limits.sentences;
  function update() {
    meter.hidden = !body.value.trim();
    if (meter.hidden) return;
    const all = [
      ...selected,
      { name: modal.querySelector("#name").value, text: body.value },
    ];
    const clean = all
      .map((d) => d.text)
      .join("")
      .replace(/\p{White_Space}/gu, "");
    modal.querySelector("#chars").textContent =
      [...clean].length.toLocaleString("en-US") + " non-space characters";
    try {
      const n = passages(all, all.length).length;
      bar.hidden = false;
      bar.value = n;
      modal.querySelector("#count").textContent =
        n + " / " + bar.max.toLocaleString("en-US") + " passages";
      modal.querySelector("#remaining").textContent =
        bar.max - n + " passages left";
    } catch (error) {
      bar.hidden = true;
      modal.querySelector("#count").textContent = "Check selection";
      modal.querySelector("#remaining").textContent = error.message;
    }
  }
  body.oninput = update;
  modal.querySelector("#name").oninput = update;
  update();
  return update;
}

const designLabel =
  '<small style="display:inline-block;vertical-align:middle;margin-left:10px;padding:3px 9px;font:600 12px Segoe UI,sans-serif;background:#eeeaff;color:#5234b4;border-radius:6px">Design trial</small>';
async function designTrial(route) {
  const response = await route.fetch({ timeout: 6000 });
  let source = await response.text();
  for (const [before, after] of [
    ["run, validate", "run, validate, passages, limits"],
    [
      "file.onchange = async",
      `const update = (${preview})(modal, docs.filter(d=>d.enabled), passages, limits); file.onchange = async`,
    ],
    ["body.value = text;", "body.value = text; update();"],
    [
      "[...docs, { name, text }]",
      "[...docs.filter(d=>d.enabled), { name, text }]",
    ],
    [
      '<article class="nx-answer"><h1>',
      '<article class="nx-answer">' + designLabel + "<h1>",
    ],
  ]) {
    assert(source.includes(before), "Recheck design hook: " + before);
    source = source.replace(before, () => after);
  }
  await route.fulfill({
    response,
    body: "const designLabel=" + JSON.stringify(designLabel) + ";\n" + source,
  });
}

async function review(browser, prototype) {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
  });
  page.setDefaultTimeout(6000);
  const button = (action) =>
    page.locator('[data-action="' + action + '"]').first();
  const snap = async (name) => {
    await page.locator("#notice:empty").waitFor({ state: "attached" });
    await page.screenshot({
      path: fileURLToPath(new URL(name + ".png", import.meta.url)),
    });
  };
  async function load(name, text) {
    await page.locator("#sources [data-action=add]").click();
    await page.locator("#file").setInputFiles({
      name,
      mimeType: "text/markdown",
      buffer: Buffer.from(text),
    });
    await page.locator('#modal [data-action="save"]:enabled').waitFor();
    assert.equal(await page.locator("#name").inputValue(), name);
    assert.equal(await page.locator("#body").inputValue(), text);
  }
  if (prototype) await page.route(origin + "/app.mjs", designTrial);
  await page.goto(origin);
  await button("all").click();
  await load("Archive.md", old);
  await button("save").click();
  await page.getByLabel("Include Archive.md").uncheck();
  assert.equal(await page.locator("[data-doc]:checked").count(), 0);
  await load("README.md", readme);
  if (!prototype) {
    await button("save").click();
    assert.equal(
      await page.locator("#feedback").innerText(),
      "Reduce the source selection to 1,000 sentences.",
    );
    await snap("01-current");
  } else {
    assert.equal(
      await page.locator("#count").innerText(),
      "600 / 1,000 passages",
    );
    const chars = await page.locator("#chars").innerText();
    assert.equal(chars, "8,945 non-space characters");
    await page.locator("#body").fill(readme + "\n" + old);
    assert.equal(await page.locator("#count").innerText(), "Check selection");
    assert.equal(await page.locator("#meter progress").isVisible(), false);
    await button("save").click();
    assert.match(
      await page.locator("#feedback").innerText(),
      /1,000 sentences/,
    );
    await button("close").click();
    await load("README.md", readme);
    await page.locator("#body").fill(readme + "\n  \n\t\u0085\u00a0");
    assert.equal(await page.locator("#chars").innerText(), chars);
    await page.locator("#body").fill(readme);
    await page.locator("#body").press("Control+Home");
    await page.locator("#dialogTitle").click();
    await snap("02-preview");
    for (const [width, height] of [
      [820, 1024],
      [390, 844],
    ]) {
      await page.setViewportSize({ width, height });
      const box = await button("save").boundingBox();
      assert.ok(box && box.y + box.height <= height);
      const dialog = await page.locator("#modal").elementHandle();
      const scroll = await dialog.getProperty("scrollWidth");
      const available = await dialog.getProperty("clientWidth");
      assert.ok((await scroll.jsonValue()) <= (await available.jsonValue()));
      await snap("preview-" + width);
    }
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.locator("#body").focus();
    await page.keyboard.press("Tab");
    assert.ok(await page.locator('[data-action="save"]:focus').isVisible());
    await page.keyboard.press("Enter");
    await page.locator("#modal").waitFor({ state: "hidden" });
    assert.equal(await page.locator("[data-doc]:checked").count(), 1);
    await page.getByTitle("Inspect README.md").click();
    assert.equal(await page.locator("#modal pre").textContent(), readme);
    await page.keyboard.press("Escape");
    await page.locator("#question").fill("How do I create a Pixel7 emulator?");
    await page.locator("#question").press("Enter");
    assert.equal(
      await page.locator(".nx-answer p").first().innerText(),
      command.trim(),
    );
    assert.equal(await button("cite:0").innerText(), "README.md");
    await snap("03-result");
    await button("cite:0").click();
    assert.equal(await page.locator("#modal pre").innerText(), command.trim());
  }
  await page.close();
}

function checkPreview() {
  const dom = new JSDOM(
    '<dialog><h2></h2><p></p><input id="name" value="demo.md"><label>Text<textarea id="body"></textarea></label></dialog>',
  );
  const modal = dom.window.document.querySelector("dialog");
  const update = preview(modal, [], passages, limits);
  assert.ok(modal.querySelector("#meter").hidden);
  const body = modal.querySelector("#body");
  body.value = "A\t\u0085\u00a0\n🌱";
  update();
  assert.equal(
    modal.querySelector("#chars").textContent,
    "2 non-space characters",
  );
  body.value = old + "\n" + readme;
  update();
  assert.ok(modal.querySelector("progress").hidden);
  dom.window.close();
}

checkPreview();
const browser = await chromium.launch({ executablePath: process.env.CHROME });
try {
  await review(browser, false);
  await review(browser, true);
} finally {
  await browser.close();
}
