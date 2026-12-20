import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import http from "node:http";
import { createInterface } from "node:readline";
import { generator } from "../agents/generator.mjs";

export async function isolatedModel() {
  const dir = process.env.RAGGARD_TEST_RUNTIME;
  if (!dir?.startsWith("/"))
    throw Error(
      "Set RAGGARD_TEST_RUNTIME to the isolated Linux runtime directory.",
    );
  const child = spawn(
    "wsl.exe",
    [
      "-d",
      "Ubuntu-24.04",
      "--exec",
      "unshare",
      "--net",
      "python3",
      "-I",
      "-B",
      "tests/isolated_model.py",
      dir,
    ],
    { windowsHide: true, timeout: 180000, stdio: ["pipe", "pipe", "inherit"] },
  );
  const exited = once(child, "exit");
  const lines = createInterface({ input: child.stdout })[
    Symbol.asyncIterator
  ]();
  async function read() {
    const { value, done } = await lines.next();
    assert.equal(done, false, "isolated model stopped");
    return JSON.parse(value);
  }
  const trace = [];
  let hold = false,
    failure;
  const server = http.createServer(async (req, res) => {
    try {
      if (
        req.headers.origin ||
        req.headers.host !== "127.0.0.1:" + server.address().port ||
        req.headers["content-type"] !== "application/json" ||
        !(
          (req.url === "/v1/models" && req.method === "GET") ||
          (req.url === "/v1/chat/completions" && req.method === "POST")
        )
      ) {
        res.writeHead(403).end();
        return;
      }
      let body = "";
      for await (const chunk of req) {
        body += chunk;
        if (body.length > 16384) throw Error("Request too large");
      }
      child.stdin.write(JSON.stringify([req.method, req.url, body]) + "\n");
      const data = await read();
      if (body) {
        trace.push({ body: JSON.parse(body), data });
        if (hold) {
          hold.resolve();
          return;
        }
      }
      res.end(JSON.stringify(data));
    } catch (error) {
      failure = error;
      res.destroy();
    }
  });
  async function close() {
    server.close();
    server.closeAllConnections();
    child.stdin.end();
    const [code] = await exited;
    assert.equal(code, 0);
    if (failure) throw failure;
  }
  try {
    const ready = await read();
    assert.deepEqual(ready.interfaces, [[1, "lo"]]);
    assert.equal(ready.sha256, generator("18181").sha256);
    server.listen(0, "127.0.0.1");
    await once(server, "listening");
    return {
      port: String(server.address().port),
      trace,
      close,
      holdNext() {
        hold = Promise.withResolvers();
        return hold.promise;
      },
      release() {
        hold = false;
      },
    };
  } catch (err) {
    child.stdin.end();
    throw err;
  }
}
