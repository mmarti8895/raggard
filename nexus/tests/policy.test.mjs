import test from "node:test";
import assert from "node:assert/strict";
import {
  inspectSource,
  inspectName,
  redact,
  project,
  defaults,
} from "../policy.mjs";

test("mandatory exclusions precede optional masking and reject uninspectable inputs", () => {
  for (const name of [
    ".env",
    ".env.local.md",
    "id_rsa.txt",
    "CONFIG/.npmrc",
    "keys\\tls.key.txt",
    "dist/priv.pfx",
    "settings.PEM.md",
    "credentials.json.txt",
    "jwt token=abc.md",
    "no\0name",
    "me@example.test",
  ])
    assert.throws(
      () => inspectName(name, { generated: false, personal: false }),
      /excluded/i,
    );
  for (const name of [
    "build/test.txt",
    "vendor/x",
    "node_modules\\src",
    "src/dist/y",
    "file.min.js.txt",
    "bundle.generated.md",
  ])
    assert.throws(() => inspectName(name, defaults), /excluded/i);
  assert.throws(
    () =>
      inspectSource(
        { name: "a", text: "-----BEGIN PRIVATE KEY-----" },
        defaults,
      ),
    /inspect/,
  );
  assert.throws(() => redact("x".repeat(100001), true), /100,000/);
  assert.equal(
    redact(
      'Bearer demoSynthetic\npassword = "mock only"\nAPI_KEY: synthetic\nsk-abcdefghijklmno\nabc@example.test',
      true,
    ),
    "[credential]\n[credential]\n[credential]\n[credential]\n[email]",
  );
  assert.equal(redact("test@example.test", false), "test@example.test");
  assert.equal(redact("DEMO_API_KEY=synthetic-fixture", false), "[credential]");
});

test("projection excludes stale grants and allows stricter source rules", () => {
  const enabled = { personal: false, generated: false };
  const original = { name: "demo", text: "text a@example.test" };
  assert.equal(
    inspectSource({ ...original, personal: true }, enabled).text,
    "text [email]",
  );
  assert.equal(inspectSource(original, enabled).text, original.text);
  const docs = [
    original,
    { name: "notes", generated: true, text: "blocked" },
    { name: "bad", text: "private\0content" },
  ];
  const { accepted, excluded, failed } = project(docs, defaults);
  assert.equal(excluded, 1);
  assert.equal(failed, 1);
  assert.deepEqual(
    accepted.map((d) => d.text),
    ["text [email]"],
  );
});

test("a growing projection cannot bypass aggregate tab limits or discard unchanged siblings", () => {
  const docs = [
    { name: "short", text: "a@b.co ".repeat(12000) },
    { name: "unchanged", text: "x".repeat(10000) },
  ];
  const result = project(docs, defaults);
  assert.equal(result.failed, 1);
  assert.deepEqual(
    result.accepted.map((d) => d.name),
    ["unchanged"],
  );
});
