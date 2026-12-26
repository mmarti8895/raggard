import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { Script } from "node:vm";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
const { JSDOM } = createRequire(
  new URL("../../../../nexus/package.json", import.meta.url),
)("jsdom");
test("offline tree subsets and review controls", () => {
  const url = new URL("./preview.html", import.meta.url);
  const dom = new JSDOM(readFileSync(url, "utf8"), {
    runScripts: "outside-only",
  });
  const { document } = dom.window,
    q = (s) => document.querySelector(s),
    click = (s) => q(s).click();
  new Script(q("script").textContent, {
    filename: fileURLToPath(new URL("./preview.inline.js", url)),
  }).runInContext(dom.getInternalVMContext());
  const dialog = q("dialog");
  dialog.showModal = () => {
    dialog.open = true;
  };
  dialog.close = () => {
    dialog.open = false;
  };
  assert(q("#review").disabled);
  click("#all");
  assert(q("#review").disabled);
  click(".branch>input");
  assert.equal(document.querySelectorAll("[data-file]:checked").length, 1);
  click("#clear");
  for (const guides of [true, false]) {
    if (!guides) click("#guides");
    for (let mask = 0; mask < 16; mask++) {
      click("#clear");
      for (let i = 0; i < 4; i++)
        if (mask & (1 << i)) click('[data-file="' + i + '"]');
      const sum = (v) =>
        v.reduce((t, n, i) => t + (mask & (1 << i) ? n : 0), 0);
      const folder = sum([266, 294, 46, 434]),
        total = folder + (guides ? 19 : 0);
      const expected = [
        sum([1, 1, 1, 1]) + (guides ? 3 : 0),
        sum([18991, 22294, 2810, 33967]) + (guides ? 1206 : 0),
        total,
      ];
      assert.deepEqual(
        Array.from(document.querySelectorAll(".meter strong"), (e) =>
          Number(e.textContent.split(" / ")[0].replaceAll(",", "")),
        ),
        expected,
      );
      assert.equal(q("#review").disabled, !mask || total > 1000);
      assert.ok(
        q("#subtotal").textContent.includes(
          sum([19071, 22297, 2818, 33969]).toLocaleString("en-US") + " bytes",
        ),
      );
      assert.equal(
        q(".branch>input").indeterminate,
        !!(mask & 7) && (mask & 7) !== 7,
      );
      assert.match(
        q("#total").textContent,
        new RegExp(
          "^" +
            sum([19071, 22297, 2818, 33969]).toLocaleString("en-US") +
            " bytes",
        ),
      );
      if (mask && total <= 1000) {
        click("#review");
        assert(dialog.open);
        assert.equal(document.querySelectorAll("li").length, sum([1, 1, 1, 1]));
        click("#back");
        assert(!dialog.open);
      }
    }
  }
  dom.window.close();
});
