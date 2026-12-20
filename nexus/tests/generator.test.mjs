import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { once } from "node:events";
import {
  generator,
  testConnection,
  completeTurn,
} from "../agents/generator.mjs";

const alias =
  "qwen2.5-0.5b-instruct-q4_k_m-74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db";
const info = { data: [{ id: alias, meta: { n_ctx: 2048 } }] };
const answer = {
  model: alias,
  choices: [{ message: { role: "assistant", content: "Blue." } }],
};
async function provider(t, respond) {
  const calls = [];
  const server = http.createServer(async (req, res) => {
    let body = "";
    for await (const chunk of req) body += chunk;
    calls.push([req.method, req.url, body && JSON.parse(body)]);
    respond(res, calls.length);
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const config = generator(String(server.address().port));
  return {
    calls,
    config,
    probe: (signal = AbortSignal.timeout(3000)) =>
      testConnection(config, signal),
  };
}
test("only an explicit unprivileged local port can enable inference", () => {
  assert.equal(generator(undefined), undefined);
  for (const port of [
    "",
    80,
    "08080",
    "443",
    "65536",
    "8080\n",
    "127.0.0.1:8080",
    "http://example.org",
    "8080/path",
  ])
    assert.throws(() => generator(port));
});
test("the test request contains only the fixed prompt and approved settings", async (t) => {
  const { calls, probe } = await provider(t, (res, n) =>
    res.end(JSON.stringify(n === 1 ? info : answer)),
  );
  assert.equal(await probe(), "Blue.");
  assert.deepEqual(calls, [
    ["GET", "/v1/models", ""],
    [
      "POST",
      "/v1/chat/completions",
      {
        model: alias,
        stream: false,
        temperature: 0,
        max_tokens: 32,
        messages: [
          {
            role: "user",
            content:
              "What color is the sky on a clear day? Reply with one word.",
          },
        ],
      },
    ],
  ]);
});
test("stop before dispatch for a redirect, wrong model, invalid context or oversized listing", async (t) => {
  for (const body of [
    null,
    {},
    { data: [{ id: "other" }] },
    { data: [{ id: alias, meta: { n_ctx: 4096 } }] },
    "a".repeat(16385),
  ]) {
    const { calls, probe } = await provider(t, (res) => {
      if (body === null) res.writeHead(307, { Location: "/other" });
      res.end(JSON.stringify(body));
    });
    await assert.rejects(probe());
    assert.equal(calls.length, 1);
  }
});
test("reject a changed model, wrong role, or missing, empty or oversized answer", async (t) => {
  for (const output of [
    { ...answer, model: "other" },
    { model: alias },
    ...[
      { role: "user", content: "Hi" },
      { role: "assistant" },
      { role: "assistant", content: "  " },
      { role: "assistant", content: "a".repeat(1025) },
    ].map((message) => ({ model: alias, choices: [{ message }] })),
  ]) {
    const { calls, probe } = await provider(t, (res, n) =>
      res.end(JSON.stringify(n === 1 ? info : output)),
    );
    await assert.rejects(probe());
    assert.equal(calls.length, 2);
  }
});
test("cancel a blocked local response", async (t) => {
  const waiting = Promise.withResolvers();
  const { probe } = await provider(t, () => waiting.resolve());
  const controller = new AbortController();
  const pending = probe(controller.signal);
  await waiting.promise;
  controller.abort();
  await assert.rejects(pending, { name: "AbortError" });
});

test("cancelling after headers while the reply is incomplete leaves the client usable", async (t) => {
  const headers = Promise.withResolvers();
  const channel = (await import("node:diagnostics_channel")).channel(
    "http.client.response.finish",
  );
  channel.subscribe(headers.resolve);
  t.after(() => channel.unsubscribe(headers.resolve));
  const { probe } = await provider(t, (res, n) =>
    n === 1 ? res.write("{") : res.end(JSON.stringify(n === 2 ? info : answer)),
  );
  const controller = new AbortController();
  const result = probe(controller.signal);
  const { response } = await headers.promise;
  await once(response, "data");
  controller.abort();
  await assert.rejects(result);
  assert.equal(await probe(), "Blue.");
});

test("a blank local answer can still report incurred usage", async (t) => {
  const usage = { prompt_tokens: 19, completion_tokens: 1, total_tokens: 20 };
  const { config } = await provider(t, (res, n) =>
    res.end(
      JSON.stringify(n === 1 ? info : { model: alias, usage, choices: [] }),
    ),
  );
  const result = await completeTurn(
    config,
    AbortSignal.timeout(3000),
    [],
    () => {},
  );
  assert.deepEqual(result.usage, usage);
  assert.deepEqual(result.choices, []);
});
