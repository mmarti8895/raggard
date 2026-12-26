import http from "node:http";
import { readFileSync } from "node:fs";

const assets = new Map(
  [
    "/",
    "/app.css",
    "/studio.css",
    "/explore.css",
    "/app.mjs",
    "/source-manager.mjs",
    "/collection.mjs",
    "/studio.mjs",
    "/engine.mjs",
    "/budget.mjs",
    "/packing.mjs",
    "/policy.mjs",
    "/explore.mjs",
  ].map((path) => {
    const type =
      path === "/" ? "html" : path.endsWith("css") ? "css" : "javascript";
    return [
      path,
      {
        type,
        data: readFileSync(
          new URL(path === "/" ? "index.html" : path.slice(1), import.meta.url),
        ),
      },
    ];
  }),
);

export function createServer() {
  return http.createServer(
    { requestTimeout: 10000, headersTimeout: 5000 },
    (req, res) => {
      if (
        req.method !== "GET" ||
        req.headers.host !== "127.0.0.1:" + req.socket.localPort ||
        !assets.has(req.url)
      ) {
        res.writeHead(404).end();
        return;
      }
      const { type, data } = assets.get(req.url);
      res
        .writeHead(200, {
          "Content-Type": "text/" + type + "; charset=utf-8",
          "Cache-Control": "no-store",
          "X-Content-Type-Options": "nosniff",
          "Referrer-Policy": "no-referrer",
          "Content-Security-Policy":
            "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'",
        })
        .end(data);
    },
  );
}
