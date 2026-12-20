import assert from "node:assert/strict";
import { test } from "node:test";
import fs from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createHash } from "node:crypto";
import { potion, installModel, modelDirectory } from "../agents/potion.mjs";

function fixture(t) {
  const dir = fs.mkdtempSync(join(tmpdir(), "nexus-model-"));
  t.after(() => fs.rmSync(dir, { recursive: true }));
  const weights = Buffer.alloc(88 + 7 * 1024);
  weights.writeFloatLE(3, 88 + 5 * 1024);
  weights.writeFloatLE(4, 88 + 6 * 1024 + 4);
  const files = {
    "model.safetensors": weights,
    "tokenizer.json": Buffer.from(
      JSON.stringify({
        normalizer: null,
        pre_tokenizer: { type: "WhitespaceSplit" },
        post_processor: null,
        added_tokens: [],
        decoder: null,
        model: {
          type: "WordPiece",
          vocab: { abc: 5, xyz: 6, "[UNK]": 1 },
          unk_token: "[UNK]",
        },
      }),
    ),
    "tokenizer_config.json": Buffer.from("{}"),
  };
  const manifest = Object.fromEntries(
    Object.entries(files).map(([name, data]) => [
      name,
      [data.length, createHash("sha256").update(data).digest("hex")],
    ]),
  );
  async function request(url, options) {
    assert.match(
      url,
      /^https:\/\/huggingface\.co\/minishlab\/potion-base-8M\/resolve\/[a-f0-9]{40}\//,
    );
    assert.ok(options.signal);
    return new Response(files[url.split("/").pop()]);
  }
  return { dir, manifest, request };
}

test("setup verifies and reuses local artifacts, encoder normalizes bounded passages", async (t) => {
  const { dir, manifest, request } = fixture(t);
  await installModel(dir, manifest, request);
  await installModel(dir, manifest, assert.fail);
  const embed = potion.load(dir, manifest);
  assert.deepEqual(
    embed("abc xyz"),
    Float32Array.from([0.6, 0.8, ...Array(254).fill(0)]),
  );
  assert.deepEqual(embed("unknown"), new Float32Array(256));
  assert.deepEqual(embed("abc" + " ".repeat(4093) + "xyz"), embed("abc"));
  assert.match(modelDirectory("root"), /root/);
  assert.match(modelDirectory(""), /\.cache/);
  fs.writeFileSync(join(dir, "tokenizer_config.json"), "[]");
  assert.throws(() => potion.load(dir, manifest), /model/i);
  await assert.rejects(installModel(dir, manifest, request), /integrity/);
  fs.writeFileSync(join(dir, "tokenizer_config.json"), "");
  await assert.rejects(installModel(dir, manifest, request), /integrity/);
});
test("failed, oversized, truncated or corrupt downloads never install", async (t) => {
  const { dir, manifest } = fixture(t);
  for (const response of [
    new Response(null, { status: 500 }),
    new Response(Buffer.alloc(10000)),
    new Response("short"),
    new Response(Buffer.alloc(88 + 7 * 1024)),
  ]) {
    await assert.rejects(
      installModel(dir, manifest, async () => response),
      /download|integrity/,
    );
    assert.deepEqual(fs.readdirSync(dir), []);
  }
});
