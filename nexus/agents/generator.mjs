import { request } from "node:http";

export function generator(port) {
  if (port === undefined) return;
  if (
    typeof port !== "string" ||
    !/^[1-9][0-9]{3,4}$/.test(port) ||
    Number(port) < 1024 ||
    Number(port) > 65535
  )
    throw Error("Expected a local model port from 1024 to 65535.");
  return Object.freeze({
    id: "qwen2.5-0.5b-instruct-q4_k_m",
    sha256: "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    endpoint: "http://127.0.0.1:" + port,
    contextTokens: 2048,
    outputTokens: 32,
    prompt: "What color is the sky on a clear day? Reply with one word.",
  });
}

async function exchange(url, signal, body) {
  const res = await new Promise((resolve, reject) => {
    const req = request(
      url,
      {
        signal,
        agent: false,
        method: body ? "POST" : "GET",
        headers: { "Content-Type": "application/json" },
      },
      resolve,
    );
    req.on("error", reject);
    req.end(JSON.stringify(body));
  });
  if (res.statusCode !== 200) {
    res.destroy();
    throw Error("Local model unavailable.");
  }
  let size = 0;
  const chunks = [];
  for await (const chunk of res) {
    size += chunk.length;
    if (size > 16384) throw Error("Model response too large.");
    chunks.push(chunk);
  }
  return JSON.parse(
    new TextDecoder("utf-8", { fatal: true }).decode(Buffer.concat(chunks)),
  );
}

export async function testConnection(config, signal) {
  const result = await completeTurn(
    config,
    signal,
    [{ role: "user", content: config.prompt }],
    () => {},
  );
  if (!result.choices.length) throw Error("Missing model response.");
  return result.choices[0].message.content;
}

export async function completeTurn(config, signal, messages, authorize) {
  const { endpoint, id, sha256, contextTokens, outputTokens } = config;
  const model = id + "-" + sha256;
  const { data } = await exchange(endpoint + "/v1/models", signal);
  if (
    data?.length !== 1 ||
    data[0].id !== model ||
    data[0].meta?.n_ctx !== contextTokens
  )
    throw Error("Check the local model and context size.");
  await authorize();
  signal.throwIfAborted();
  const response = await exchange(endpoint + "/v1/chat/completions", signal, {
    model,
    stream: false,
    temperature: 0,
    max_tokens: outputTokens,
    messages,
  });
  if (response.model !== model) throw Error("Unexpected local model.");
  const message = response.choices?.[0]?.message;
  if (
    message?.role !== "assistant" ||
    typeof message.content !== "string" ||
    !message.content.trim() ||
    message.content.length > 1024
  )
    return { usage: response.usage, choices: [] };
  return response;
}
