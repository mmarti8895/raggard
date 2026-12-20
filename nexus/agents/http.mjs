import http from "node:http";
import { createHash, timingSafeEqual } from "node:crypto";

const bodyLimit = 16_384;
const digest = (text) => createHash("sha256").update(text).digest();

export function createQueryServer(query, token) {
  if (typeof token !== "string" || !/^[A-Za-z0-9_-]{32,128}$/.test(token))
    throw new Error("A local evaluation token is required.");
  const expected = digest("Bearer " + token);
  return http.createServer(
    {
      requestTimeout: 10000,
      headersTimeout: 5000,
      connectionsCheckingInterval: 1000,
    },
    async (req, res) => {
      res.setHeader("Content-Type", "application/json; charset=utf-8");
      res.setHeader("Cache-Control", "no-store");
      res.setHeader("X-Content-Type-Options", "nosniff");
      function fail(status, error) {
        res
          .writeHead(status, { Connection: "close" })
          .end(JSON.stringify({ error }));
      }
      if (req.method !== "POST" || req.url !== "/eval/v1/query")
        return fail(404, "Not found.");
      const headers = req.headersDistinct;
      if (
        req.headers.host !== "127.0.0.1:" + req.socket.localPort ||
        headers.host.length !== 1 ||
        headers.origin
      )
        return fail(403, "Local clients only.");
      if (
        headers.authorization?.length !== 1 ||
        !timingSafeEqual(expected, digest(req.headers.authorization))
      ) {
        res.setHeader("WWW-Authenticate", "Bearer");
        return fail(401, "Authorization required.");
      }
      if (
        headers["content-type"]?.length !== 1 ||
        !/^application\/json(?:\s*;\s*charset=utf-8)?$/i.test(
          req.headers["content-type"],
        ) ||
        headers["content-encoding"]
      )
        return fail(415, "Expected UTF-8 JSON.");
      const chunks = [];
      let size = 0;
      let input;
      try {
        for await (const chunk of req) {
          size += chunk.length;
          if (size > bodyLimit) return fail(413, "Request too large.");
          chunks.push(chunk);
        }
        input = JSON.parse(
          new TextDecoder("utf-8", { fatal: true }).decode(
            Buffer.concat(chunks),
          ),
        );
      } catch {
        return fail(400, "Malformed JSON.");
      }
      try {
        res.end(JSON.stringify(await query(input)));
      } catch (error) {
        if (error?.status === 404 || error?.status === 422)
          return fail(error.status, error.message);
        if (error?.status === 503)
          return fail(503, "Local embeddings unavailable.");
        fail(500, "Query failed.");
      }
    },
  );
}
