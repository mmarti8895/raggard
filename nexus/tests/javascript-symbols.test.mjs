import test from "node:test";
import assert from "node:assert/strict";
import { findSymbols } from "../agents/javascript-symbols.mjs";

const file = (text, extension = ".mjs") => ({ text, extension });
function lines(text, navigation, query = "render") {
  return findSymbols({ files: [file(text)], query, navigation })[0];
}

test("reserved words and literals cannot be JavaScript identifiers", () => {
  for (const name of ["if", "return", "new", "class", "this", "null", "true"])
    assert.throws(() => lines("render()", "reference", name), SyntaxError);
});

test("definitions, direct calls and name reads have distinct source lines", () => {
  const text = [
    "\ufeff// render()",
    "throw Error('no source execution');",
    "export async function",
    "  render() { return 0; }",
    "render(); render();",
    "render?.();",
    "const value = render;",
    "widget.render();",
    'console.log("render");',
    "const alias = {render};",
    "widget[render]();",
    "const stub = function render() {};",
    "class Widget { render() {} }",
  ].join("\r\n");
  assert.deepEqual(lines(text, "definition"), [4]);
  assert.deepEqual(lines(text, "call"), [5, 6]);
  assert.deepEqual(lines(text, "reference"), [7, 10, 11]);
});

test("property names, bindings, labels and simple writes are not name reads", () => {
  const text = [
    'import { render as other } from "unused";',
    "let render;",
    "export {render as alias};",
    "render: while (true) break render;",
    "const obj = {render: other};",
    "render = other;",
    "({render} = obj);",
    "([render] = values);",
    "for (render of values) {}",
    "for (render in obj) {}",
    "try {} catch (render) {}",
    "function f(render = null, ...rest) {}",
    "const g = ({a: render, ...tail}) => null;",
    "const h = (...render) => 1;",
    "render.call(obj);",
    "const i = ({[render]: x}) => x;",
    "const j = (a = render) => null;",
    "const k = { [render]: 1 };",
  ].join("\n");
  assert.deepEqual(lines(text, "reference"), [15, 16, 17, 18]);
  assert.deepEqual(lines(text, "call"), []);
  assert.deepEqual(lines(text, "definition"), []);
  assert.deepEqual(lines('export * as render from "unused";', "reference"), []);
});

test("only exact spelling counts for declarations and reads", () => {
  const source = [
    "export class Café {}",
    "const x = new Café();",
    "const escaped = Caf\\u00e9;",
    "const other = café;",
    "console.log(import.meta.url);",
    "const z = class Café {};",
    "const r = /Café/;",
    "const t = `Café ${Café}`;",
  ].join("\n");
  assert.deepEqual(lines(source, "definition", "Café"), [1]);
  assert.deepEqual(lines(source, "reference", "Café"), [2, 8]);
  assert.deepEqual(lines(source, "reference", "meta"), []);
});

test("per-file hits stay ordered and bounded for script, module and CommonJS", () => {
  const files = [
    file("render();\nrender()\nrender()\nrender()\nrender()", ".js"),
    file("with (obj) { render(); }", ".js"),
    file("return render();", ".cjs"),
    file("const x = render;"),
  ];
  const request = { files, query: "render", navigation: "call" };
  assert.deepEqual(findSymbols(request), [[1, 2, 3, 4], [1], [1], []]);
  for (const extension of [".js", ".mjs", ".cjs"]) {
    assert.throws(
      () =>
        findSymbols({
          ...request,
          files: [...files, file("render(;", extension)],
        }),
      SyntaxError,
    );
  }
});
